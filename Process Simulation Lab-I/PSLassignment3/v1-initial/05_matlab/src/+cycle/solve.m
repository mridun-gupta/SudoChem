function R = solve(M, logfn)
%CYCLE.SOLVE  Cyclic steady state of the daily cycle (CALC-10 periodic / shift_to_reserve / periodic_from).
%
% METHOD   1) Fixed-point iteration on the charge flow: after each cycle the charge flow is corrected by the
%             energy equivalent of the hot-inventory mismatch dM; make-up = drained + vented condensables
%             (cycle average, applied in the next cycle). Stop when |dM|/M < tol_dM_rel, |dT| < tol_dT and the
%             make-up rate changes by <= tol_makeup_rel (max_cycles).
%          2) Shift the inventory so that min(hot inventory) = reserve = share x (heel + unusable fraction).
%          3) Refine with the inventory position held fixed (tol_dM_rel_refine, tol_dT_refine, max_cycles_refine).
%          4) Final recorded cycle.
% INPUTS   M (cycle.build); logfn optional handle @(msg) for convergence logging
% OUTPUTS  R: st0, st_end, mch [kg/s], mk [kg/s kg/s], acc, per, log, mu, hist [it mch dM dT], res_h [kg],
%          conv (logical), n_cycles
% ERRORS   ENERGY025:cycle:notConverged (warning if refinement stops at its limit; error if the first stage
%          ends without convergence — no silent acceptance)
% STATUS   P18 implemented (port of calc10_engine.solve; Python reference).

if nargin < 2, logfn = @(s) []; end
nm = M.num; HRd = M.t_day;
if M.water
    st = struct('Th', M.T101, 'Tc', M.Tret_hx, 'Mh', nm.init_hot_fraction * M.Mw, 'Mc', (1 - nm.init_hot_fraction) * M.Mw);
else
    st = struct('Th', M.T101 - M.dint, 'Tc', M.Tret_hx + M.dint, 'Mh', nm.init_hot_fraction * M.M_store, ...
                'Mc', (1 - nm.init_hot_fraction) * M.M_store);
end
mch = M.hyd.mdot_field_n * nm.init_charge_factor;
mk = [0 0];
hist = zeros(0, 4); conv = false; ncyc = 0;
for it = 0:nm.max_cycles - 1
    [st_end, acc] = cycle.run_cycle(M, st, mch, mk, false); ncyc = ncyc + 1;
    dM = st.Mh - st_end.Mh;
    dm = flow_update(M, st, dM);
    dT = max(abs(st_end.Th - st.Th), abs(st_end.Tc - st.Tc));
    hist(end + 1, :) = [it mch dM dT]; %#ok<AGROW>
    logfn(sprintf('cycle %d: mch = %.6f kg/s, dM = %.4g kg, dT = %.3g K', it, mch, dM, dT));
    mk_new = makeup(M, acc, HRd);
    conv = abs(dM) / M.M_store < nm.tol_dM_rel && dT < nm.tol_dT && ...
           abs(mk_new(1) - mk(1)) <= nm.tol_makeup_rel * max(mk_new(1), 1e-12) + 1e-12;
    mk = mk_new;
    mch = mch + dm;
    st = st_end;
    if conv, break; end
end
if ~conv
    error('ENERGY025:cycle:notConverged', 'Cyclic steady state not reached in %d cycles (last dM = %.3g kg, dT = %.3g K).', nm.max_cycles, dM, dT);
end
% ---------------------------------------------------------------- shift to reserve
if M.water
    res_h = M.reserve_share * M.dead + M.reserve_share * (1 - M.f_use) * M.M_act;
else
    res_h = M.reserve_share * (1 - M.f_use) * M.M_store;
end
for k = 1:nm.shift_iter
    [~, ~, ~, logm] = cycle.run_cycle(M, st, mch, mk, true); ncyc = ncyc + 1;
    shift = res_h - min(logm(:, 4));
    logfn(sprintf('shift %d: %.4g kg', k, shift));
    if abs(shift) < nm.shift_tol, break; end
    st.Mh = st.Mh + shift; st.Mc = st.Mc - shift;
end
% ---------------------------------------------------------------- refine with fixed inventory position
conv2 = false;
for it = 0:nm.max_cycles_refine - 1
    [st_end, acc] = cycle.run_cycle(M, st, mch, mk, false); ncyc = ncyc + 1;
    dM = st.Mh - st_end.Mh;
    dm = flow_update(M, st, dM);
    mk_new = makeup(M, acc, HRd);
    dT = max(abs(st_end.Th - st.Th), abs(st_end.Tc - st.Tc));
    hist(end + 1, :) = [100 + it mch dM dT]; %#ok<AGROW>
    logfn(sprintf('refine %d: mch = %.6f kg/s, dM = %.4g kg, dT = %.3g K', it, mch, dM, dT));
    dmk = abs(mk_new(1) - mk(1));
    mk = mk_new;
    if abs(dM) / M.M_store < nm.tol_dM_rel_refine && dT < nm.tol_dT_refine && dmk <= nm.tol_makeup_rel * mk(1) + 1e-12
        conv2 = true; break;
    end
    mch = mch + dm;
    st = st_end; st.Mh = st.Mh + dM; st.Mc = st.Mc - dM;
end
if ~conv2
    warning('ENERGY025:cycle:notConverged', 'Refinement stopped at %d cycles (dM = %.3g kg, dT = %.3g K); first-stage convergence met.', ...
        nm.max_cycles_refine, dM, dT);
end
[st_end, acc, per, logm, mu] = cycle.run_cycle(M, st, mch, mk, true); ncyc = ncyc + 1;
R = struct('st0', st, 'st_end', st_end, 'mch', mch, 'mk', mk, 'acc', acc, 'per', per, 'log', logm, 'mu', mu, ...
           'hist', hist, 'res_h', res_h, 'conv', conv && conv2, 'n_cycles', ncyc);
end

function dm = flow_update(M, st, dM)
a = ptab.ui(M.S, st.Th); b = ptab.ui(M.S, st.Tc); f = ptab.ui(M.F, M.T101);
if M.water
    dm = dM / M.t_charge * (a(1) - b(1)) / (f(1) - b(1));
else
    c = ptab.ui(M.F, st.Tc + M.dint);
    dm = dM / M.t_charge * (a(1) - b(1)) / (f(1) - c(1));
end
end

function mk = makeup(M, acc, HRd)
if M.water
    m_dr = M.water_sample / HRd;
    m_mu = (acc.m_V702v + M.water_sample) / HRd;
else
    m_dr = M.oil_degr * M.M_oil / M.cycles_yr / HRd;
    m_mu = m_dr + acc.m_V702v / HRd;
end
mk = [m_mu m_dr];
end
