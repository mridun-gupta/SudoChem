function mb = material_balance(cfg, props, cyc, sz)
%MATERIAL_BALANCE  Tank inventories, dM/dt and mass closure per period and per daily cycle.
%
% PURPOSE
%   Step 8 of the main sequence. From the cyclic-steady-state trajectory (energy_balance -> cyc) evaluate
%   the component and overall mass balances of the tank CV (vessel(s)/bed/modules + gas space (+TK-302))
%   and of the overall boundary (S-101…S-302, U-601, V-702, M-704, W-703), the closure metric of A§7.12
%   and the stream table (mass, mean temperature).
%
% INPUTS
%   cfg (SI), props (not used beyond units consistency; kept for the API), cyc (energy_balance output:
%   cyc.M, cyc.R), sz (equipment interface; storage inventory for reporting)
%
% OUTPUTS (SI: kg, kg/s, %)
%   mb.periods(k): name, mode, dt [s], m_in_t, m_out_t, dM_t, eps_t, eps_o, eps_N2, eps_medium [%],
%                  m_in_o, m_out_o, dMN, dMw, dMo [kg], dMdt [kg/s] (tank CV, period mean)
%   mb.cycle: same sums for the cycle, eps_t, eps_o, eps_N2 [%] with the A§7.12 definition
%             eps = 100 (Σm_in − Σm_out − ΔM) / max(Σm_in, eps_floor)
%   mb.inventory: t_h [h], Mh, Mc [kg], M_total [kg], Vg [m3], mN, mv [kg] (every record_every steps)
%   mb.streams: struct array id, m [kg/cycle], T_mean [K] (mass-weighted)
%   mb.makeup, mb.vent_N2, mb.vent_vap, mb.drain, mb.N2_in [kg/cycle]
%
% UNITS       SI.  eps in % (A§7.12 definition, not a fraction).
% ASSUMPTIONS eps_floor = cfg.numerics.eps_floor (A-114, DR-10). Oil cases: the oil inventory is carried
%             as make-up − drain − evaporation (CALC-10 §5), i.e. capacity held by make-up.
% EQUATIONS   EQ-A5.1, EQ-V01, EQ-V07, EQ-V08, EQ-B02, EQ-A7.12
% DEPENDENCIES none (post-processing of cyc)
% ERROR HANDLING ENERGY025:material_balance:badInput (cyc missing); warning
%             ENERGY025:material_balance:closureFail if any |eps| > 0.01 %
% TEST CASES  RG-A…D rows R-eps_t, R-eps_o, R-eps_N2; LT-15 (hold periods), UT-MB-01 (tests/test_limiting.m, tests/test_regression.m)
% TRACEABILITY RTM A§20.3, A§7.12, P§9; Python reference calc10_run.post (mass part)
% STATUS      P18 implemented; tested under GNU Octave 8.4.0. MATLAB NOT RUN.

if ~isfield(cyc, 'R') || ~isfield(cyc, 'M')
    error('ENERGY025:material_balance:badInput', 'cyc must come from energy_balance (fields M, R).');
end
M = cyc.M; R = cyc.R; floor_ = cfg.numerics.eps_floor;
np = numel(R.per);
P = struct('name', {}, 'mode', {}, 'dt', {}, 'm_in_t', {}, 'm_out_t', {}, 'dM_t', {}, 'eps_t', {}, 'eps_o', {}, 'eps_N2', {}, ...
           'eps_medium', {}, 'm_in_o', {}, 'm_out_o', {}, 'dMN', {}, 'dMw', {}, 'dMo', {}, 'dMdt', {}, 'mN_in', {}, 'mN_out', {});
for i = 1:np
    p = R.per(i); g = p.acc;
    mNa = p.gas(1, 1); mva = p.gas(1, 2); mNb = p.gas(2, 1); mvb = p.gas(2, 2);
    dt = p.t(2) - p.t(1);
    if M.water
        Mw_a = p.stA.Mh + p.stA.Mc + mva; Mw_b = p.stB.Mh + p.stB.Mc + mvb;
        dMw = Mw_b - Mw_a; dMo = 0;
        mw_in = g.m_S103 + g.m_S202 + g.m_M704; mw_out = g.m_S104 + g.m_S201t + g.m_V702v + g.m_W703;
        mo_in = 0; mo_out = 0;
        eps_c = 100 * (mw_in - mw_out - dMw) / max(mw_in, floor_);
    else
        d_oil_liq = g.m_M704 - g.m_W703 - g.m_evap;
        dMo = d_oil_liq + (mvb - mva); dMw = 0;
        mo_in = g.m_S103 + g.m_S202 + g.m_M704; mo_out = g.m_S104 + g.m_S201t + g.m_V702v + g.m_W703;
        mw_in = 0; mw_out = 0;
        eps_c = 100 * (mo_in - mo_out - dMo) / max(mo_in, floor_);
    end
    dMN = mNb - mNa;
    m_in_t = mw_in + mo_in + g.m_U601; m_out_t = mw_out + mo_out + g.m_V702N; dM_t = dMw + dMo + dMN;
    m_in_o = g.m_S101 + g.m_S301 + g.m_U601 + g.m_M704;
    m_out_o = g.m_S102 + g.m_S302 + g.m_V702N + g.m_V702v + g.m_W703;
    P(i) = struct('name', p.name, 'mode', p.mode, 'dt', dt, 'm_in_t', m_in_t, 'm_out_t', m_out_t, 'dM_t', dM_t, ...
        'eps_t', 100 * (m_in_t - m_out_t - dM_t) / max(m_in_t, floor_), 'eps_o', 100 * (m_in_o - m_out_o - dM_t) / max(m_in_o, floor_), ...
        'eps_N2', 100 * (g.m_U601 - g.m_V702N - dMN) / max(g.m_U601, floor_), 'eps_medium', eps_c, 'm_in_o', m_in_o, 'm_out_o', m_out_o, ...
        'dMN', dMN, 'dMw', dMw, 'dMo', dMo, 'dMdt', dM_t / dt, 'mN_in', g.m_U601, 'mN_out', g.m_V702N);
end
mb = struct();
mb.periods = P;
s = @(f) sum([P.(f)]);
c = struct('m_in_t', s('m_in_t'), 'm_out_t', s('m_out_t'), 'dM_t', s('dM_t'), 'm_in_o', s('m_in_o'), 'm_out_o', s('m_out_o'), ...
           'mN_in', s('mN_in'), 'mN_out', s('mN_out'), 'dMN', s('dMN'), 'dMw', s('dMw'), 'dMo', s('dMo'));
c.eps_t = 100 * (c.m_in_t - c.m_out_t - c.dM_t) / max(c.m_in_t, floor_);
c.eps_o = 100 * (c.m_in_o - c.m_out_o - c.dM_t) / max(c.m_in_o, floor_);
c.eps_N2 = 100 * (c.mN_in - c.mN_out - c.dMN) / max(c.mN_in, floor_);
c.definition = 'eps = 100 (sum m_in - sum m_out - dM) / max(sum m_in, eps_floor) [%] (EQ-A7.12, A-114)';
mb.cycle = c;
L = R.log;
mb.inventory = struct('t_h', L(:, 1), 'Mh', L(:, 4), 'Mc', L(:, 5), 'M_total', L(:, 4) + L(:, 5), 'Vg', L(:, 6), 'mN', L(:, 7), 'mv', L(:, 8));
a = R.acc;
ids = {'S101', 'S102', 'S103', 'S104', 'S201', 'S202', 'S301', 'S302'};
mb.streams = struct('id', {}, 'm', {}, 'T_mean', {});
for k = 1:numel(ids)
    m = a.(['m_' ids{k}]);
    if isfield(a, ['mT_' ids{k}]) && m > 0, Tm = a.(['mT_' ids{k}]) / m; else, Tm = NaN; end
    mb.streams(end + 1) = struct('id', ['S-' ids{k}(2:end)], 'm', m, 'T_mean', Tm);
end
if a.m_V702N + a.m_V702v > 0, Tv = a.mT_V702 / (a.m_V702N + a.m_V702v); else, Tv = NaN; end
mb.streams(end + 1) = struct('id', 'V-702', 'm', a.m_V702N + a.m_V702v, 'T_mean', Tv);
mb.streams(end + 1) = struct('id', 'U-601', 'm', a.m_U601, 'T_mean', M.T0);
mb.streams(end + 1) = struct('id', 'M-704', 'm', a.m_M704, 'T_mean', M.T_mu);
mb.streams(end + 1) = struct('id', 'W-703', 'm', a.m_W703, 'T_mean', NaN);
mb.makeup = a.m_M704; mb.drain = a.m_W703; mb.vent_N2 = a.m_V702N; mb.vent_vap = a.m_V702v; mb.N2_in = a.m_U601;
mb.storage_inventory = M.M_store;
allp = [[P.eps_t], [P.eps_o], [P.eps_N2], c.eps_t, c.eps_o, c.eps_N2];
mb.max_abs_eps = max(abs(allp));
if mb.max_abs_eps > 0.01
    warning('ENERGY025:material_balance:closureFail', 'Mass closure |eps| = %.3g %% exceeds 0.01 %%.', mb.max_abs_eps);
end
end
