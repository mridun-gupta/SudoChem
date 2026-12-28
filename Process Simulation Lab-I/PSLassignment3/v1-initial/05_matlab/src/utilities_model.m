function ut = utilities_model(cfg, sz, eb, mb, ctx, varargin)
%UTILITIES_MODEL  Utilities per operating scenario and per year, peak demand, thermal losses, emissions,
%   off-gas, water/medium make-up, consumables and wastes (CALC-13).
%
% PURPOSE
%   Step 11 of the main sequence. Converts the cycle results (eb, cyc accumulators via eb.periods and
%   sz.aux.cycle_summary) and the equipment sizing (sz.pumps, sz.aux, sz.thermal, sz.vessel) into
%   utility demands: electricity (pumps, N2 supply, instrument air, controls, foundation fans, heat tracing,
%   make-up and transfer pumps), nitrogen, instrument air, water, and environmental outputs.
%
% INPUTS
%   cfg  case configuration (SI)        sz  equipment_sizing output (stages through 'aux')
%   eb   energy_balance output          mb  material_balance output (drains, vents)
%   ctx  START_HERE context (reads config/utilities_basis.json) or a pre-loaded basis struct (field UB)
%   Name-value: 'ColdDay' eb of the design-minimum ambient run (optional; cold-day loss is NOT RUN otherwise)
%
% OUTPUTS (SI internally; reported fields carry the unit in the name)
%   ut.scenario.<charge|hold|discharge|discharge_D1|hold_H1>: period, hours, P_*_W, P_total_W, N2_kg_h, Q_loss_W
%   ut.annual.electricity_MWh.<pumps, N2_supply, instrument_air, controls_instr, foundation_fans,
%             heat_tracing, makeup_pumps, transfer_pump, immersion_heaters, total>
%   ut.annual.N2_t, N2_Nm3, IA_Nm3, E_N2_range_MWh, E_ctrl_range_MWh
%   ut.peak: coincident_kW, connected_kW, annual_average_kW, peak_period_avg_kW
%   ut.env: thermal_loss_per_cycle_kWh, thermal_loss_annual_MWh, idle_day_loss_kWh, delivered_heat_annual_MWh,
%           loss_fraction_of_delivered, drive_losses_annual_MWh, CO2_t, CO2_t_sens, vent
%   ut.water, ut.consumables, ut.waste (insulation, maintenance), ut.basis_prov
%
% UNITS
%   SI inside; annual energy in MWh, masses in t/yr as the CALC-13 tables (names carry the unit).
%
% ASSUMPTIONS
%   A-131…A-148 in config/utilities_basis.json (all [ASSUMED-ILLUSTRATIVE] except the grid emission factor
%   SRC-21). Annual = N_cyc design cycles + N_idle standby days at the H2 (hold) loss rate. Base vent loss uses
%   the CALC-10 vent energy without M4 (166 kWh, A-148 note) minus the E-701 recovered duty.
%
% EQUATIONS
%   EQ-B03, EQ-U01…U05 (CALC-13)
%
% DEPENDENCIES
%   io.read_model; no property calls except T66 density for inventory reporting
%
% ERROR HANDLING
%   ENERGY025:utilities_model:badInput (missing sz.aux / eb periods)
%
% TEST CASES
%   RG-A…D U01…U04 (benchmark_map); UT-UT-01 (hand recomputation of the annual electricity sum);
%   UT-UT-02 (zero cycles ⇒ only standby terms) (tests/test_p19_units.m)
%
% TRACEABILITY
%   RTM A§14, A§20.7; Python reference calc13_engine.py
%
% STATUS
%   P19 implemented; tested under GNU Octave 8.4.0. MATLAB NOT RUN.

op = struct('ColdDay', []);
for k = 1:2:numel(varargin), op.(varargin{k}) = varargin{k + 1}; end
if ~isfield(sz, 'aux') || ~isfield(eb, 'periods')
    error('ENERGY025:utilities_model:badInput', 'utilities_model needs sz.aux (equipment_sizing aux stage) and eb.periods.');
end
if isfield(ctx, 'UB'), U = ctx.UB; prov = ctx.prov; else, [U, prov] = io.read_model('utilities_basis.json', ctx); end
conf = cfg.configuration; kWh = 3.6e6; A = sz.aux; cs = A.cycle_summary;

tab = @(t) t.rows{find(cellfun(@(r) strcmp(r{1}, conf), t.rows))}{2};
eta_drive = cfg.drives.eta_motor * cfg.drives.eta_vfd;
per = eb.periods; pnames = {per.name};
pdt = arrayfun(@(i) cs_dt(A.cycle_summary, pnames{i}), 1:numel(per));
ut = struct('configuration', conf, 'basis_prov', prov);

% ---------------- N2
m_N2_day = cs.m_U601;
if strcmp(conf, 'Base')
    r = A.PK601.rates_kg_h;
    iH = find(strcmp({per.mode}, 'hold'));
    hrs = pdt(iH) / 3600;
    idle_rate = sum(arrayfun(@(i) r.(pnames{i}), iH) .* hrs) / sum(hrs);     % hold-period average (A-136)
    m_N2_idle = idle_rate * 24;
    w_boost = A.PK601.W_est / (A.PK601.design_kg_h / 3600) / kWh;          % kWh per kg
else
    m_N2_idle = U.idle_N2_frac_alt * m_N2_day; w_boost = 0;
end
e_N2_kg = U.e_N2 / U.rho_N2_n + w_boost;                                    % kWh/kg (A-133)
N2_yr = U.N_cyc * m_N2_day + U.N_idle * m_N2_idle;                          % kg/yr

% ---------------- instrument air, controls, fans
IA_Nm3h = (tab(U.n_mod) * U.IA_bleed + tab(U.n_xv) * U.strokes_day * U.stroke_L / 24) * (1 + U.IA_leak);
P_IA = IA_Nm3h * U.e_air * 1e3;                                             % W
P_ctrl = U.P_ctrl;
if strcmp(conf, 'Base'), P_fan = 0; else, P_fan = U.fan_avg; end

% ---------------- scenarios (period averages)
nmap = {'charge', 'C'; 'hold', 'H2'; 'discharge', 'D2'; 'discharge_D1', 'D1'; 'hold_H1', 'H1'};
tot_day = 0;
for k = 1:size(nmap, 1)
    i = find(strcmp(pnames, nmap{k, 2})); dt = pdt(i); hrs = dt / 3600;
    P_pump = per(i).E_el / dt;
    if strcmp(conf, 'Base'), mN2h = A.PK601.rates_kg_h.(nmap{k, 2});
    elseif strcmp(per(i).mode, 'ch'), mN2h = 0;
    else, mN2h = m_N2_day / (U.N2_hours_alt / 3600); end
    P_N2 = mN2h * e_N2_kg * 1e3;
    P_704 = 0;
    if strcmp(conf, 'Base') && strcmp(per(i).mode, 'ch')
        P_704 = U.P704 * (A.PK704.with_M4 / U.P704_kgh) / hrs;
    end
    tot = P_pump + P_N2 + P_IA + P_ctrl + P_fan + P_704;
    ut.scenario.(nmap{k, 1}) = struct('period', nmap{k, 2}, 'hours', hrs, 'P_pumps_W', P_pump, 'P_N2_W', P_N2, 'P_IA_W', P_IA, ...
        'P_controls_W', P_ctrl, 'P_fan_W', P_fan, 'P_makeup_W', P_704, 'P_tracing_W', 0, 'P_total_W', tot, ...
        'N2_kg_h', mN2h, 'Q_loss_W', per(i).Q_all / dt);
    tot_day = tot_day + tot * hrs;
end
ut.daily_cycle_kWh_el = tot_day / 1e3;

% ---------------- annual electricity (MWh)
E = struct();
E.pumps = U.N_cyc * eb.W_el / kWh / 1e3;
E.N2_supply = N2_yr * e_N2_kg / 1e3;
E.instrument_air = P_IA * 8760 / 1e6;
E.controls_instr = P_ctrl * 8760 / 1e6;
E.foundation_fans = P_fan * 8760 / 1e6;
if strcmp(conf, 'Base')
    E.heat_tracing = U.HT_base * U.HT_base_h / kWh / 1e3;
    E.makeup_pumps = U.N_cyc * U.P704 / 1e3 * A.PK704.with_M4 / U.P704_kgh / 1e3;
    E.transfer_pump = 0;
    P_HT = 0;
else
    P_HT = A.tracing.P_W;
    E.heat_tracing = P_HT * U.HT_days * 24 * U.HT_duty / 1e6;
    E.makeup_pumps = 0;
    E.transfer_pump = U.P703 * U.P703_h / kWh / 1e3;
end
E.immersion_heaters = 0;
fe = fieldnames(E); E.total = sum(cellfun(@(f) E.(f), fe));
ut.annual = struct('electricity_MWh', E, 'N2_t', N2_yr / 1e3, 'N2_Nm3', N2_yr / U.rho_N2_n, ...
                   'N2_cylinders_if_bottled', N2_yr / U.rho_N2_n / U.cyl_Nm3, 'IA_Nm3', IA_Nm3h * 8760, ...
                   'E_N2_range_MWh', N2_yr * ([0.19 0.50] / U.rho_N2_n + w_boost) / 1e3, ...
                   'E_ctrl_range_MWh', [0.8 3.0] * 8760 / 1e3);
ut.IA_Nm3h = IA_Nm3h; ut.e_N2_kWh_kg = e_N2_kg;

% ---------------- peak demand (kW)
pr = @(name) sz.pumps.(name).P_shaft / eta_drive / 1e3;
mot = @(name) sz.pumps.(name).motor_installed / 1e3;
switch conf
    case 'Base'
        pk_N2 = A.PK601.design_kg_h * e_N2_kg;
        coinc = pr('P201') + pk_N2 + (P_IA + P_ctrl) / 1e3;
        conn = 2 * mot('P201') + 2 * U.motor_PK601_conn / 1e3 + pk_N2 + 2 * U.P704 / 1e3 + U.HT_base / 1e3 + (P_ctrl + P_IA) / 1e3;
    case 'Alt-1'
        coinc = max(pr('P101'), pr('P201')) + (P_IA + P_ctrl + U.fan_rated + P_HT) / 1e3;
        conn = 2 * mot('P101') + 2 * mot('P201') + (U.P703 + P_HT + 2 * U.fan_rated + P_ctrl + P_IA) / 1e3;
    otherwise
        coinc = pr('P201') + (P_IA + P_ctrl + U.fan_rated + P_HT) / 1e3;
        conn = 2 * mot('P201') + (U.P703 + P_HT + 2 * U.fan_rated + P_ctrl + P_IA) / 1e3;
end
ut.peak = struct('coincident_kW', coinc, 'connected_kW', conn, 'annual_average_kW', E.total * 1e3 / 8760, ...
                 'peak_period_avg_kW', max(cellfun(@(s) ut.scenario.(s).P_total_W, fieldnames(ut.scenario))) / 1e3);

% ---------------- thermal losses and emissions
vent_kWh = 0;
if strcmp(conf, 'Base')
    vent_kWh = (U.vent_noM4 - A.E701.Q_avg * sz.basis.EB.aux.charge_window_VC) / kWh;
end
q = struct('vessels', eb.Q_tank / kWh, 'piping', eb.Q_line / kWh, 'HX_casing', eb.Q_hx / kWh, 'vent', vent_kWh);
q.total = q.vessels + q.piping + q.HX_casing + q.vent;
iH2 = find(strcmp(pnames, 'H2'));
idle_kW = per(iH2).Q_all / pdt(iH2) / 1e3;
Q_yr = (U.N_cyc * q.total + U.N_idle * idle_kW * 24) / 1e3;
E_use_yr = U.N_cyc * eb.E_use / kWh / 1e3;
env = struct('thermal_loss_per_cycle_kWh', q, 'thermal_loss_annual_MWh', Q_yr, 'idle_day_loss_kWh', idle_kW * 24, ...
             'delivered_heat_annual_MWh', E_use_yr, 'loss_fraction_of_delivered', Q_yr / E_use_yr, ...
             'drive_losses_annual_MWh', U.N_cyc * eb.Q_drive / kWh / 1e3, 'CO2_t', E.total * U.EF, 'CO2_t_sens', E.total * U.EF_sens);
if isempty(op.ColdDay)
    env.thermal_loss_cold_day_kWh = NaN; env.cold_day_status = 'NOT RUN (no cold-day eb passed)';
else
    c = op.ColdDay; env.thermal_loss_cold_day_kWh = (c.Q_tank + c.Q_line + c.Q_hx) / kWh + vent_kWh; env.cold_day_status = 'computed';
end
if strcmp(conf, 'Base')
    env.vent = struct('N2_t_yr', U.N_cyc * cs.m_V702N / 1e3, 'steam_t_yr_noM4', U.N_cyc * cs.m_V702v / 1e3, ...
                      'steam_t_yr_M4', U.N_cyc * A.E701.vent_after / 1e3, 'organic_t_yr', 0);
else
    v = cs.m_V702v; cond = 0; if strcmp(conf, 'Alt-1'), cond = A.E701.cond; end
    env.vent = struct('N2_t_yr', U.N_cyc * cs.m_V702N / 1e3, 'T66_vapour_t_yr_no_condenser', U.N_cyc * v / 1e3, ...
                      'T66_vapour_t_yr_with_E701', U.N_cyc * max(v - cond, 0) / 1e3, 'T66_condensate_t_yr', U.N_cyc * min(cond, v) / 1e3);
end
ut.env = env;

% ---------------- water, medium make-up, consumables
st = sz.vessel; W = struct(); C = struct(); WS = struct();
if strcmp(conf, 'Base')
    insp = U.insp_vessel_per_yr * st.M_ves / st.N / 1e3;
    mu_M4 = U.N_cyc * A.PK704.with_M4 / 1e3; mu_no = U.N_cyc * cs.m_M704 / 1e3;
    W = struct('DM_makeup_t_yr_M4', mu_M4, 'DM_makeup_t_yr_noM4', mu_no, 'inspection_refill_t_yr', insp, ...
               'DM_total_t_yr', mu_M4 + insp, 'raw_water_m3_yr', (mu_M4 + insp) * U.raw_per_DM, ...
               'DM_reject_m3_yr', (mu_M4 + insp) * (U.raw_per_DM - 1), ...
               'CW_SC701_m3_yr', U.CW_m3h * U.samp_h_day / 3600 * U.N_cyc, 'chemicals_kg_yr', U.chem_kg_yr);
    WS.wastewater_t_yr = struct('sample_drain', U.N_cyc * cs.m_W703 / 1e3, 'inspection_drain', insp, ...
                                'DM_reject', (mu_M4 + insp) * (U.raw_per_DM - 1));
else
    rho25 = 1005;                                     % reporting only (CALC-13 uses CoolProp INCOMP::T66 at 25 °C)
    if strcmp(conf, 'Alt-1'), inv_t = st.oil / 1e3 + sz.basis.EB.vessel_alt1.V_ext * rho25 / 1e3;
    else, inv_t = st.oil_inventory * rho25 / 1e3; end
    C.oil_inventory_t = inv_t;
    C.oil_degradation_t_yr = U.N_cyc * cs.m_W703 / 1e3;
    C.oil_makeup_t_yr_no_condenser = U.N_cyc * cs.m_M704 / 1e3;
    C.oil_makeup_t_yr_with_E701_return = C.oil_degradation_t_yr + env.vent.T66_vapour_t_yr_with_E701;
    W = struct('DM_total_t_yr', 0, 'CW_m3_yr', 0, 'note', 'No process water; fire water and wash-down excluded (host plant)');
    WS.spent_oil_t_yr = C.oil_degradation_t_yr;
    if strcmp(conf, 'Alt-1'), WS.spent_oil_t_yr = WS.spent_oil_t_yr + env.vent.T66_condensate_t_yr; end
    WS.spent_oil_t_yr_if_condensate_returned = C.oil_degradation_t_yr;
end
% insulation and maintenance waste (A-142, A-143)
t_ins = sz.thermal.t_ins; HL = sz.basis.EB.heat_loss;
switch conf
    case 'Base'
        A_in = st.N * (pi * st.D * st.L_shell + 2 * sz.basis.EB.vessel_base.head_area_factor * st.D ^ 2);
    case 'Alt-1'
        A_in = pi * st.D * st.H_shell + pi * st.D ^ 2 / 4;
    otherwise
        Lb = HL.surf_alt2_L; Wb = HL.surf_alt2_W; Hb = HL.surf_alt2_H;
        A_in = 2 * (Lb * Wb) * 2 + 2 * Wb * Hb - Lb * Wb;       % CALC-13 expression (block 12.0 × 4.8 × 4.8 m, floor excluded)
end
V_v = A_in * t_ins * 1.1;
Do = U.pipe_OD + 2 * U.pipe_ins_t; Lp = A.L_physical;
V_p = Lp * pi / 4 * (Do ^ 2 - U.pipe_OD ^ 2);
A_clad = A_in * 1.2 + Lp * pi * Do;
m_ins = (V_v + V_p) * U.rho_ins; m_clad = A_clad * U.clad_t * U.rho_al;
mrow = U.maint.rows{find(cellfun(@(r) strcmp(r{1}, conf), U.maint.rows))};
mw = struct('strainer', mrow{2}, 'filters', mrow{3}, 'gaskets', mrow{4}, 'absorbents', mrow{5}, 'fines', mrow{6});
mw.total = mrow{2} + mrow{3} + mrow{4} + mrow{5} + mrow{6};
WS.insulation = struct('A_vessel_m2', A_in, 'V_vessel_m3', V_v, 'V_pipe_m3', V_p, 'A_clad_m2', A_clad, 'mass_total_t', m_ins / 1e3, ...
                       'cladding_t', m_clad / 1e3, 'annual_repl_kg', U.ins_repl * (m_ins + m_clad));
WS.maintenance_kg_yr = mw;
ut.water = W; ut.consumables = C; ut.waste = WS;
ut.mb_check = struct('drain_kg_cycle', mb.drain, 'vent_N2_kg_cycle', mb.vent_N2);
end

function dt = cs_dt(cs, name)
dt = cs.per_dt(strcmp(cs.per_names, name));
end
