function M = build(cfg, props, sz)
%CYCLE.BUILD  Assemble the two-zone storage model (tables, constants, equipment interface) for one case.
%
% PURPOSE   Pre-compute everything the time stepper needs so that the inner loop only does table look-ups.
%           Model definition: CALC-10 §2 (two well-mixed zones per configuration, gas phase in the hot zone
%           (Base, Alt-1) or in TK-302 at fixed T (Alt-2), rigid vessel at controlled gas pressure).
% INPUTS    cfg (input_validation, SI), props (property_models), sz (equipment interface, validated)
% OUTPUTS   M struct (SI). Tables are uniform-grid structs for ptab.ui / ptab.uinv:
%           M.F   flowing medium table (water at p_gas: cols h s rho | T66: cols h s rho cp)
%           M.S   storage material table (water: = M.F; composite: cols h s)
%           M.Wu  user-side water at p_user (cols h s rho);  M.GT gas-space table (cols pv pN hv sv rv hN sN rN)
%           M.LM  heat-loss tables (W, x in K);  M.lines, M.circ (line indices per circuit)
% UNITS     SI.  ERRORS: ENERGY025:property_models:outOfRange (propagated)
% EQUATIONS EQ-T03 (two-zone water), EQ-T01/T02 (Alt-1 zone approach δ), EQ-T04 (Alt-2), EQ-B01, EQ-V07
% STATUS    P18 implemented (port of calc10_engine.build/GasTab/LossModel lookup; Python reference).

s = cfg.storage; d = cfg.design_basis; o = cfg.operation; u = cfg.user; nm = cfg.numerics;
M = struct();
M.cn = cfg.configuration;
M.water = strcmp(M.cn, 'Base');
M.T0 = d.T0; M.P0 = d.P0; M.Ta = d.T_amb; M.RU = 8.314462618;     % J/(mol K), CODATA 2018 exact
M.T101 = s.T_charge_in; M.Tret_hx = s.T_return_hx; M.dint = s.dT_internal;
M.gas = s.gas_location; M.T_tk = s.T_gas_tank; M.p = s.p_gas; M.p102 = s.p_return;
M.f_use = d.f_use; M.reserve_share = o.reserve_share;
M.cp_steel = s.cp_steel; M.rho_steel = s.rho_steel;
% ---------------------------------------------------------------- fluid and storage material tables
if M.water
    M.F = props.water.at_p(M.p);
    M.S = M.F;
    M.Vtot = sz.storage.V_total; M.Mw = sz.storage.M_water; M.M_act = sz.storage.M_act;
    M.M_store = M.Mw; M.dead = s.dead_fraction * M.Mw; M.M_oil = 0;
    M.h0f = props.water.h0; M.s0f = props.water.s0;
else
    o66 = props.mat.T66;
    rho = props.t66.rho(props.mat_grid); cp = props.t66.cp(props.mat_grid);
    M.F = o66; M.F.y = [o66.y, rho(:), cp(:)]; M.F.name = 'T66 (h s rho cp)';
    parts = sz.storage.parts;
    M.S = props.composite(parts);
    M.M_store = M.S.M; M.w_oil = M.S.w.T66; M.M_oil = sz.storage.M_oil; M.dead = 0;
    M.h0f = 0; M.s0f = 0;
    if strcmp(M.cn, 'Alt-1')
        M.V_shell = sz.storage.V_shell; M.V_solid = sz.storage.V_solid;
    else
        M.V_tk = sz.storage.V_tk; M.V_inv = sz.storage.V_inv; M.tk_frac = s.tk_inventory_fraction;
        M.rho_oil_ref = props.t66.rho(s.T_oil_ref);
    end
end
% ---------------------------------------------------------------- user side, make-up, drives
M.Wu = props.water.at_p(u.p_user);
M.Q_user = u.Q_user; M.T301 = u.T_supply_in; M.T302 = u.T_supply_out; M.dp_u = u.dp_user; M.Q_shell = u.Q_hx_shell;
M.T_mu = o.T_makeup; M.water_sample = o.water_sample; M.oil_degr = o.oil_degr_frac_yr; M.cycles_yr = d.cycles_per_yr;
M.f_mix = o.f_mix; M.vfd = logical(o.vfd); M.dp_cv = o.dp_cv_throttle;
M.eta_p = cfg.drives.eta_pump; M.eta_m = cfg.drives.eta_motor; M.eta_vfd = cfg.drives.eta_vfd;
M.hyd = sz.hydraulics;
M.has_pump_ch = isfield(sz.hydraulics, 'pump_ch');
% ---------------------------------------------------------------- schedule
M.sched = struct('name', o.schedule_names(:)', 't_a', num2cell(o.schedule_start(:)'), 't_b', num2cell(o.schedule_end(:)'), ...
                 'mode', o.schedule_mode(:)');
M.idle = struct('D1', o.idle_before_D1, 'D2', o.idle_before_D2, 'C', o.idle_before_C);
ich = find(strcmp({M.sched.mode}, 'ch'));
M.t_charge = sum([M.sched(ich).t_b] - [M.sched(ich).t_a]);   % s (charge window, used in the flow update)
M.t_day = M.sched(end).t_b - M.sched(1).t_a;
M.num = nm;
% ---------------------------------------------------------------- gas space table (CALC-10 GasTab)
Tg = (nm.T_gas_table_lo:nm.dT_gas_table:nm.T_gas_table_hi + 1e-9)';
if M.water
    ys = zeros(numel(Tg), 4);
    for k = 1:numel(Tg), ys(k, :) = ptab.ui(props.sat, Tg(k)); end
    pv = ys(:, 1); rv = ys(:, 2); hv = ys(:, 3); sv = ys(:, 4);
else
    pv = props.t66.pv(Tg);
    o66 = props.mat.T66;
    hs = zeros(numel(Tg), 2);
    for k = 1:numel(Tg), hs(k, :) = ptab.ui(o66, Tg(k)); end
    dh = props.t66.dh_vap;
    hv = hs(:, 1) + dh; sv = hs(:, 2) + dh ./ Tg; rv = pv * props.t66.M ./ (M.RU * Tg);
end
pN = M.p - pv;
N = props.n2.state(Tg, pN);
M.GT = struct('x0', Tg(1), 'dx', nm.dT_gas_table, 'n', numel(Tg), 'y', [pv pN hv sv rv N(:, 2) N(:, 3) N(:, 1)], ...
              'name', sprintf('gas space at p = %.6g Pa (pv pN hv sv rv hN sN rN)', M.p));
a = props.n2.state(M.T0, M.p); M.h_adm = a(2); M.s_adm = a(3);
b = props.n2.state(M.T0, M.P0); M.hN0 = b(2) - M.T0 * b(3);   % N2 dead-state h - T0 s
M.hN0_h = b(2); M.hN0_s = b(3);
% ---------------------------------------------------------------- heat-loss tables (equipment interface)
L = sz.loss;
xK = L.grid_C(:) + 273.15;
mk = @(y, nmx) struct('x0', xK(1), 'dx', xK(2) - xK(1), 'n', numel(xK), 'y', y(:), 'name', nmx);
roles = {L.surfaces.role};
zero = zeros(numel(xK), 1);
sumrole = @(r) sum_role(L.surfaces, roles, r, zero);
M.LM = struct('N', L.N, 'ftb', L.ftb, 'Ta', L.Ta_K, 'found_role', L.foundation.role);
M.LM.split = mk(sumrole('split'), 'loss split surfaces'); M.LM.hot = mk(sumrole('hot'), 'loss hot-only surfaces');
M.LM.cold = mk(sumrole('cold'), 'loss cold-only surfaces'); M.LM.half = mk(sumrole('half'), 'loss half surfaces');
if strcmp(L.foundation.role, 'none'), M.LM.fnd = mk(zero, 'foundation (none)'); else, M.LM.fnd = mk(L.foundation.Q_W(:), 'foundation'); end
M.LM.pipe = struct('nps', {L.pipe_nps}, 'tab', []);
for k = 1:numel(L.pipe_nps)
    M.LM.pipe.tab{k} = mk(L.pipe_W_per_m(k, :)', ['pipe loss NPS ' L.pipe_nps{k}]);
end
% ---------------------------------------------------------------- lines and circuits
M.lines = sz.lines;
for k = 1:numel(M.lines)
    M.lines(k).ipipe = find(strcmp(L.pipe_nps, M.lines(k).nps));
end
cn = fieldnames(cfg.circuits);
for k = 1:numel(cn)
    M.circ.(cn{k}) = find(ismember({M.lines.tag}, cfg.circuits.(cn{k})));
end
end

function q = sum_role(S, roles, r, zero)
q = zero;
for k = find(strcmp(roles, r))
    q = q + S(k).Q_W(:);
end
end
