function ex = entropy_exergy(cfg, props, cyc, eb, sz) %#ok<INUSD>
%ENTROPY_EXERGY  Entropy generation by source, exergy balance, exergy destruction and efficiencies.
%
% PURPOSE
%   Step 9 of the main sequence. For each period of the cyclic-steady-state cycle: entropy balance of the
%   tank CV and of the overall boundary (balance form) and the constructive S_gen by irreversibility
%   source; exergy of every stream (physical exergy relative to the dead state T0, P0 from cfg); exergy
%   destruction by the balance and by Gouy–Stodola (Ex_D = T0 S_gen); exergy efficiencies. Includes the
%   isenthalpic vent throttling to P0 (V-702) and the EQ-E05 stratification add-on (reported separately,
%   not added to the closure, as CALC-10 §8.4).
%
% INPUTS
%   cfg (SI: design_basis.T0, P0, f_use, operation.f_mix), props (property_models), cyc, eb (energy_balance)
%
% OUTPUTS (SI: J, J/K, -)
%   ex.T0, ex.P0                       dead state (declared in config, DBP-31)
%   ex.periods(k): name, mode, Sgen_t_bal, Sgen_t_con, Sgen_o_bal, Sgen_o_con, src (struct by source),
%                  X_* stream exergies, X_heat, dX_t, XD_o_bal, XD_o_gs, vent (Tv, S, X, yN, yv)
%   ex.Sgen_src (J/K per cycle by source: tank_loss, tank_internal, line_loss, friction_pump, drive, hxd,
%                vent_throttle); ex.Sgen_total = sum; ex.XD (J by source) = T0 Sgen_src; ex.XD_total
%   ex.XD_bal  exergy destruction from the exergy balance (sum of periods); ex.gs_residual = |XD_bal −
%              XD_total| / XD_total
%   ex.X_ch, ex.X_use, ex.X_N2, ex.X_mu, ex.X_waste (heat_loss, vent_gas, drain)
%   ex.eta_ex_KPI = X_use / (X_ch + W_el); ex.eta_ex_all = X_use / (X_ch + W_el + X_N2 + X_mu)
%   ex.strat   EQ-E05 add-on: applicable, M_tz, Th, Tc, Tmix, Sgen, XD
%   ex.min_src minimum source value over all periods (LT-04: ≥ −1e-9)
%
% UNITS       SI. Sign convention: S_gen = ΔS_cv + ΣS_out − ΣS_in − ΣQ/T_b ≥ 0 with Q > 0 into the CV.
% ASSUMPTIONS Water/user streams referenced to liquid water at (T0, P0); oil/composite referenced to h = s = 0
%             at T0; N2 referenced to pure N2 at (T0, P0); vapour in the vent referenced to its liquid at T0
%             (CALC-10 §8). Heat losses leave at T_amb (X_heat = Q (1 − T0/T_amb)).
% EQUATIONS   EQ-A5.4, EQ-A5.5a, EQ-A5.5b, EQ-E01…E09, EQ-X10
% DEPENDENCIES props.n2.state, props.steam.state, props.mat.T66, props.t66.pv, ptab.ui/uinv, fzero
% ERROR HANDLING ENERGY025:entropy_exergy:badInput; ENERGY025:entropy_exergy:negativeSgen (any source
%             below −1e-9 J/K per period); ENERGY025:property_models:outOfRange (propagated)
% TEST CASES  RG-A…D rows E07–E10; LT-04, LT-05, LT-13, UT-MB-01 (tests/test_limiting.m, tests/test_regression.m)
% TRACEABILITY RTM A§20.5, A§9/§10, P§7; Python reference calc10_run.post / vent_throttle
% STATUS      P18 implemented; tested under GNU Octave 8.4.0. MATLAB NOT RUN.

if ~isfield(cyc, 'R') || ~isfield(cyc, 'M')
    error('ENERGY025:entropy_exergy:badInput', 'cyc must come from energy_balance (fields M, R).');
end
M = cyc.M; R = cyc.R;
T0 = cfg.design_basis.T0; P0 = cfg.design_basis.P0; Ta = M.LM.Ta;
water = M.water;
h0m = M.h0f; s0m = M.s0f;
hN0 = M.hN0;
Xs = @(H, S, m, h0, s0) H - T0 * S - m * (h0 - T0 * s0);
hW0 = props.water.h0; sW0 = props.water.s0;
ex = struct('T0', T0, 'P0', P0);
np = numel(R.per);
srcn = {'tank_loss', 'tank_internal', 'line_loss', 'friction_pump', 'drive', 'hxd', 'vent_throttle'};
Ssrc = cell2struct(num2cell(zeros(numel(srcn), 1)), srcn, 1);
PR = cell(1, np);
min_src = Inf;
for i = 1:np
    p = R.per(i); g = p.acc;
    mNa = p.gas(1, 1); mva = p.gas(1, 2); mNb = p.gas(2, 1); mvb = p.gas(2, 2);
    vt = vent_throttle(M, props, g.m_V702N, g.m_V702v, g.H_V702, g.S_V702t, T0, P0);
    if isempty(vt), S_V_after = 0; Sg_vent = 0; X_V702 = 0; else, S_V_after = vt.S; Sg_vent = vt.S - g.S_V702t; X_V702 = vt.X; end
    Q_all = g.Q_tank + g.Q_line + g.Q_hx_shell + g.Q_drive;
    E_el = g.E_P201 + g.E_P101;
    S_in_t = g.S_S103 + g.S_S202 + g.S_M704 + g.S_U601;
    S_out_t = g.S_S104 + g.S_S201t + g.S_V702t + g.S_W703;
    dS_t = p.S(2) - p.S(1);
    r = struct('name', p.name, 'mode', p.mode);
    r.Sgen_t_bal = dS_t + S_out_t - S_in_t + g.Q_tank / Ta;
    r.Sgen_t_con = g.sg_tank_loss + g.sg_tank_mix + g.sg_tank_exch + g.sg_n2_adm;
    S_in_o = g.S_S101 + g.S_S301 + g.S_U601 + g.S_M704;
    S_out_o = g.S_S102 + g.S_S302 + S_V_after + g.S_W703;
    r.Sgen_o_bal = dS_t + S_out_o - S_in_o + Q_all / Ta;
    r.src = struct('tank_loss', g.sg_tank_loss, 'tank_internal', g.sg_tank_mix + g.sg_tank_exch + g.sg_n2_adm, ...
                   'line_loss', g.sg_line_loss, 'friction_pump', g.sg_friction, 'drive', g.sg_drive, 'hxd', g.sg_hxd, ...
                   'vent_throttle', Sg_vent);
    r.Sgen_o_con = sum(cell2mat(struct2cell(r.src)));
    for k = 1:numel(srcn)
        Ssrc.(srcn{k}) = Ssrc.(srcn{k}) + r.src.(srcn{k});
        min_src = min(min_src, r.src.(srcn{k}));
    end
    r.X_S101 = Xs(g.H_S101, g.S_S101, g.m_S101, h0m, s0m) + g.W_field;
    r.X_S102 = Xs(g.H_S102, g.S_S102, g.m_S102, h0m, s0m) + g.W_out_S102;
    r.X_S301 = Xs(g.H_S301, g.S_S301, g.m_S301, hW0, sW0);
    r.X_S302 = Xs(g.H_S302, g.S_S302, g.m_S302, hW0, sW0) - g.W_user;
    r.X_U601 = g.H_U601 - T0 * g.S_U601 - g.m_U601 * hN0;
    r.X_M704 = Xs(g.H_M704, g.S_M704, g.m_M704, h0m, s0m);
    r.X_W703 = Xs(g.H_W703, g.S_W703, g.m_W703, h0m, s0m);
    r.X_V702 = X_V702;
    r.X_heat = Q_all * (1 - T0 / Ta);
    if water
        Mw_a = p.stA.Mh + p.stA.Mc + mva; Mw_b = p.stB.Mh + p.stB.Mc + mvb;
        Xa = p.H(1) - T0 * p.S(1) - Mw_a * (h0m - T0 * s0m) - mNa * hN0;
        Xb = p.H(2) - T0 * p.S(2) - Mw_b * (h0m - T0 * s0m) - mNb * hN0;
    else
        Xa = p.H(1) - T0 * p.S(1) - mNa * hN0;
        Xb = p.H(2) - T0 * p.S(2) - mNb * hN0;
    end
    r.dX_t = Xb - Xa; r.X_t_start = Xa; r.X_t_end = Xb;
    X_in_o = r.X_S101 + r.X_S301 + r.X_U601 + r.X_M704 + E_el;
    X_out_o = r.X_S102 + r.X_S302 + r.X_V702 + r.X_W703 + r.X_heat;
    r.XD_o_bal = X_in_o - X_out_o - r.dX_t;
    r.XD_o_gs = T0 * r.Sgen_o_bal;
    r.vent = vt;
    PR{i} = r;
end
ex.periods = [PR{:}];
if min_src < -1e-9
    error('ENERGY025:entropy_exergy:negativeSgen', 'A source of entropy generation is negative (%.3g J/K): second-law violation.', min_src);
end
ex.min_src = min_src;
ex.Sgen_src = Ssrc;
ex.Sgen_total = sum(cell2mat(struct2cell(Ssrc)));
ex.XD = structfun(@(v) T0 * v, Ssrc, 'UniformOutput', false);
ex.XD_total = T0 * ex.Sgen_total;
ex.XD_bal = sum([ex.periods.XD_o_bal]);
ex.gs_residual = abs(ex.XD_bal - ex.XD_total) / ex.XD_total;
ex.Sgen_bal_total = sum([ex.periods.Sgen_o_bal]);
ex.X_ch = sum([ex.periods.X_S101] - [ex.periods.X_S102]);
ex.X_use = sum([ex.periods.X_S302] - [ex.periods.X_S301]);
ex.X_N2 = sum([ex.periods.X_U601]); ex.X_mu = sum([ex.periods.X_M704]);
ex.X_waste = struct('heat_loss', sum([ex.periods.X_heat]), 'vent_gas', sum([ex.periods.X_V702]), 'drain', sum([ex.periods.X_W703]));
ex.eta_ex_KPI = ex.X_use / (ex.X_ch + eb.W_el);
ex.eta_ex_all = ex.X_use / (ex.X_ch + eb.W_el + ex.X_N2 + ex.X_mu);
% ---------------------------------------------------------------- EQ-E05 stratification add-on (reported only)
Th_m = mean(R.log(:, 2)); Tc_m = mean(R.log(:, 3));
if strcmp(M.cn, 'Alt-2')
    ex.strat = struct('applicable', false, 'note', 'internal concrete–HTF approach (dT_internal) already modelled; no separate mixing zone');
else
    if water, Mtz = (1 - M.f_use) * M.M_act * M.f_mix; else, Mtz = (1 - M.f_use) * M.M_store * M.f_mix; end
    a = ptab.ui(M.S, Th_m); b = ptab.ui(M.S, Tc_m);
    Tmix = ptab.uinv(M.S, 1, 0.5 * (a(1) + b(1))); c = ptab.ui(M.S, Tmix);
    Sg = 0.5 * Mtz * (c(2) - a(2)) + 0.5 * Mtz * (c(2) - b(2));
    ex.strat = struct('applicable', true, 'M_tz', Mtz, 'Th', Th_m, 'Tc', Tc_m, 'Tmix', Tmix, 'Sgen', Sg, 'XD', T0 * Sg);
end
end

% =====================================================================================================
function vt = vent_throttle(M, props, mN, mv, H, S, T0, P0)
% Isenthalpic throttling of the vented gas to P0 (vent valve inside the boundary); component exergy with
% each component referred to its own dead state (pure N2 at T0, P0; liquid water / oil at T0, P0).
vt = [];
if mN + mv <= 0, return; end
M_N2 = 0.0280134; M_H2O = 0.01801528;      % kg/mol (molar masses, physical constants)
if M.water, Mv = M_H2O; else, Mv = props.t66.M; end
nN = mN / M_N2; nv = mv / Mv; yN = nN / (nN + nv); yv = nv / (nN + nv);
o66 = props.mat.T66;
f = @(T) mN * hN2(props, T, yN * P0) + mv * hvap(M, props, o66, T, yv * P0) - H;
if M.water, Tlo = 380.0; else, Tlo = 420.0; end
opts = optimset('TolX', 1e-6);
Tv = fzero(f, [Tlo 620.0], opts);
Sa = mN * sN2(props, Tv, yN * P0) + mv * svap(M, props, o66, Tv, yv * P0);
if M.water, h0v = props.water.h0; s0v = props.water.s0; else, h0v = 0; s0v = 0; end
X = H - T0 * Sa - mN * (M.hN0_h - T0 * M.hN0_s) - mv * (h0v - T0 * s0v);
vt = struct('Tv', Tv, 'S', Sa, 'X', X, 'yN', yN, 'yv', yv);
end

function h = hN2(props, T, p)
if p <= 0, h = 0; return; end
x = props.n2.state(T, p); h = x(2);
end

function s = sN2(props, T, p)
if p <= 0, s = 0; return; end
x = props.n2.state(T, p); s = x(3);
end

function h = hvap(M, props, o66, T, p)
if p <= 0, h = 0; return; end
if M.water
    x = props.steam.state(T, p); h = x(1);
else
    a = ptab.ui(o66, T); h = a(1) + props.t66.dh_vap;
end
end

function s = svap(M, props, o66, T, p)
if p <= 0, s = 0; return; end
if M.water
    x = props.steam.state(T, p); s = x(2);
else
    a = ptab.ui(o66, T);
    s = a(2) + props.t66.dh_vap / T - M.RU / props.t66.M * log(p / props.t66.pv(T));
end
end
