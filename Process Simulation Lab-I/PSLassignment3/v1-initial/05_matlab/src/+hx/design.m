function d = design(props, X, hot, cold, Q, tag)
%HX.DESIGN  Preliminary shell-and-tube design by ε-NTU with a geometry search (CALC-11 design_hx).
%   hot/cold: struct fl, Tin, Tout [K], p [Pa], side ('tube'|'shell'), m [kg/s]. Q [W] duty (storage side).
%   Search: 1-2N with the first three N whose F ≥ F_min, Np = 2 and 4; then 1-1 counterflow N = 1…4; tube lengths
%   L_try; baffle spacing ratios. For each, U is iterated (relaxation 0.5) with Nt = ceil(A/(N π do L)/Np)·Np.
%   Acceptance: ΔP per stream ≤ budget (storage A-119 / user), tube v ≥ 0.5 m/s, Re_t ≥ 1e4, Re_s ≥ 2e3 and both
%   correlations inside range. Selection: feasible first, then fewest shells, then smallest installed area.
%   PRELIMINARY — no TEMA/ASME mechanical design, no vendor rating (SR-6).
% OUTPUT d: type, N, Np, L, B_Ds, Nt, Db, Ds, B, tube, shell, U, U_clean, A_req, A_inst, NTU, F, ok, Cr, eps,
%   LMTD, dP_tube, dP_shell (×N shells), margin, tube_stream, shell_stream, n_tried, shells (N, NTU, F)
DO = X.tube_OD; DI = DO - 2 * X.tube_wall; PITCH = X.pitch_ratio * DO; KW = X.k_wall;
RF = struct('water', X.Rf_water, 'oil', X.Rf_oil);
Ch = Q / (hot.Tin - hot.Tout); Cc = Q / (cold.Tout - cold.Tin);
Cmin = min(Ch, Cc); Cmax = max(Ch, Cc); Cr = Cmin / Cmax;
eps = Q / (Cmin * (hot.Tin - cold.Tin));
dT1 = hot.Tin - cold.Tout; dT2 = hot.Tout - cold.Tin;
LMTD = hx.lmtd(dT1, dT2);
NTU_cf = hx.ntu_for(eps, @(n) hx.effectiveness('counter', n, Cr));
shells = struct('N', {}, 'NTU', {}, 'F', {});
for N = 1:X.N_max
    ntu = hx.ntu_for(eps, @(n) hx.effectiveness('N', n, Cr, N));
    shells(N) = struct('N', N, 'NTU', ntu, 'F', NTU_cf / ntu);   % NaN when unattainable
end
if strcmp(hot.side, 'tube'), tube = hot; shell = cold; t_is_hot = true; else, tube = cold; shell = hot; t_is_hot = false; end
Tm_t = 0.5 * (tube.Tin + tube.Tout); Tm_s = 0.5 * (shell.Tin + shell.Tout);
if t_is_hot, lim_t = X.dp_storage_max; lim_s = X.dp_user_max; else, lim_t = X.dp_user_max; lim_s = X.dp_storage_max; end
okF = find(~isnan([shells.F]) & [shells.F] >= X.F_min);
okF = okF(1:min(3, numel(okF)));
cfgs = {};
for N = okF, cfgs(end + 1, :) = {'1-2N', N, 2}; end %#ok<AGROW>
for N = okF, cfgs(end + 1, :) = {'1-2N', N, 4}; end %#ok<AGROW>
for N = 1:4, cfgs(end + 1, :) = {'1-1', N, 1}; end %#ok<AGROW>
best = []; bscore = []; tried = 0;
for c = 1:size(cfgs, 1)
    typ = cfgs{c, 1}; N = cfgs{c, 2}; Np = cfgs{c, 3};
    if strcmp(typ, '1-1'), NTU = NTU_cf; F = 1; else, NTU = shells(N).NTU; F = NTU_cf / NTU; end
    for L = X.L_try(:)'
        for bfr = X.baffle_ratios(:)'
            U = X.U_start;
            for it = 0:X.it_max - 1
                A_inst = NTU * Cmin / U * (1 + X.area_margin);
                Nt = max(ceil(A_inst / (N * pi * DO * L) / Np) * Np, Np);
                Db = sqrt(4 * Nt * 0.866 * PITCH ^ 2 / X.bundle_fill / pi);
                Ds = Db + X.shell_clearance; B = bfr * Ds;
                t = hx.tube_side(props, tube.m, tube.fl, Tm_t, tube.p, Nt, Np, DI, L);
                s = hx.shell_side(props, shell.m, shell.fl, Tm_s, shell.p, Ds, B, PITCH, DO, L);
                Uo = 1 / (1 / s.h + RF.(shell.fl) + DO * log(DO / DI) / (2 * KW) + DO / DI * RF.(tube.fl) + DO / (DI * t.h));
                if abs(Uo - U) < X.tol_U, break; end
                U = 0.5 * (U + Uo);
            end
            Uc = 1 / (1 / s.h + DO * log(DO / DI) / (2 * KW) + DO / (DI * t.h));
            tried = tried + 1;
            A_i = N * Nt * pi * DO * L;
            ok = t.dP * N <= lim_t && s.dP * N <= lim_s && t.v >= X.tube_v_min && t.Re >= X.tube_Re_min && s.Re >= X.shell_Re_min ...
                 && t.valid && s.valid;
            score = [~ok, N, A_i];
            if isempty(best) || lexless(score, bscore)
                bscore = score;
                best = struct('type', typ, 'N', N, 'Np', Np, 'L', L, 'B_Ds', bfr, 'Nt', Nt, 'Db', Db, 'Ds', Ds, 'B', B, ...
                              'tube', t, 'shell', s, 'U', Uo, 'U_clean', Uc, 'A_req', NTU * Cmin / Uo, 'A_inst', A_i, ...
                              'NTU', NTU, 'F', F, 'it', it, 'ok', ok);
            end
        end
    end
end
d = best;
d.tag = tag; d.Q = Q; d.Ch = Ch; d.Cc = Cc; d.Cr = Cr; d.eps = eps; d.LMTD = LMTD; d.dT1 = dT1; d.dT2 = dT2;
d.NTU_cf = NTU_cf; d.shells = shells; d.n_tried = tried;
d.dP_tube = d.tube.dP * d.N; d.dP_shell = d.shell.dP * d.N; d.margin = d.A_inst / d.A_req - 1;
d.hot = hot; d.cold = cold; d.tube_fluid = tube.fl; d.shell_fluid = shell.fl;
if t_is_hot, d.tube_stream = 'storage'; d.shell_stream = 'user'; d.dP_storage = d.dP_tube;
else, d.tube_stream = 'user'; d.shell_stream = 'storage'; d.dP_storage = d.dP_shell; end
d.tube_OD_ = DO; d.tube_ID_ = DI; d.k_wall_ = KW; d.RF_ = RF;
d.note = 'PRELIMINARY thermal-hydraulic sizing (ε-NTU, Gnielinski, Kern); not a TEMA/vendor rating (SR-6)';
end

function tf = lexless(a, b)
tf = false;
for i = 1:numel(a)
    if a(i) < b(i), tf = true; return; elseif a(i) > b(i), return; end
end
end
