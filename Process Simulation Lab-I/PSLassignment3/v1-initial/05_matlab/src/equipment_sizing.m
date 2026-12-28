function sz = equipment_sizing(cfg, props, stage, sz, eb, cyc)
%EQUIPMENT_SIZING  Staged preliminary equipment sizing: storage vessel(s), heat loss and insulation,
%   discharge heat exchanger E-201, hydraulics and pumps, auxiliaries, datasheet structs.
%
% PURPOSE
%   Steps 3–6 and 10 of the main sequence (Software_Architecture §6/§7.4). Reproduces CALC-07 (vessels),
%   CALC-08 (heat loss, insulation, cool-down), CALC-09 + P16 consistent engine (hydraulics, pumps, NPSH),
%   CALC-11 (E-201 design, pump update, E-701, PK-601, PK-704, tracing) and produces the equipment interface
%   sz consumed by energy_balance / material_balance / entropy_exergy (replaces the P18 fixture, OI-69).
%   All results are PRELIMINARY ACADEMIC CHECKS — no code compliance or certification is implied (SR-6).
%
% INPUTS
%   cfg    case configuration (input_validation, SI)
%   props  property_models output
%   stage  'storage' | 'heatloss' | 'hydraulics' | 'hx' | 'aux' | 'datasheets'
%   sz     stage 'storage': the ctx struct from START_HERE (basis files are read from config/);
%          other stages: the sz returned by the previous stages
%   eb     energy_balance output (stages 'hx', 'aux')        [optional otherwise]
%   cyc    energy_balance second output (stages 'hx', 'aux') [optional otherwise]
%
% OUTPUTS (sz, SI: K, Pa absolute unless _g, kg, m, s, J, W)
%   sz.basis      EB (equipment_basis.json, SI), HN (hydraulic_network.json), prov (source of every parameter)
%   sz.vessel     full CALC-07 sizing (geometry, inventory, volumes, fill fractions, hydrostatic pressure,
%                 preliminary thickness) — stage 'storage'
%   sz.storage    cycle interface (kind, V_total/M_water/M_act/p_op | parts, V_shell, V_solid, M_oil, V_tk …)
%   sz.thermal    geometry, insulation study and selection, standing losses (min/mean/max ambient, PP check),
%                 cool-down, foundation — stage 'heatloss'
%   sz.loss       cycle loss tables at cfg ambient (Data_Schema §10)
%   sz.net        hydraulic segments with selected NPS, elevations, flows; sz.lines (cycle interface)
%   sz.pumps      P-201 (and P-101 Alt-1) duty at min/normal/max, rated point, motor, NPSHa; cold-restart
%                 variants (Alt); installed motor = IEC ≥ SF × max(design, cold) shaft power
%   sz.charge     charge-circuit ΔP; sz.syscurve system curves; sz.hydraulics (cycle interface)
%   sz.hx         E-201 design (ε-NTU, Gnielinski, Kern), off-design ratings, storage-side ΔP — stage 'hx'
%   sz.aux        vent condenser screening (M4), E-701, PK-601, PK-704, heat tracing, FV-401 — stage 'aux'
%   sz.datasheets struct array (tag, service, rows {item, value, unit, basis}) — stage 'datasheets'
%   sz.flags      out-of-range / infeasibility / transitional-regime flags (never silently clipped)
%
% UNITS
%   SI throughout; reporting conversions happen only in reporting/tests.
%
% ASSUMPTIONS
%   All layout, fitting, allowance and cost-free design inputs are [ASSUMED-ILLUSTRATIVE] with A-IDs in
%   config/equipment_basis.json (A-045…A-099, A-115…A-126, A-171). Vessel pressure (p_op, design pressure,
%   hydrostatic head) is kept separate from line ΔP (SR-4). Correlations are applied inside their stated
%   ranges or flagged (SR-5): Churchill–Chu, flat-plate, Churchill–Bernstein (heat loss), Colebrook/Churchill/
%   laminar (pipe friction), Ergun (bed), Gnielinski, Kern (HX).
%
% EQUATIONS
%   EQ-V02…V05, V09, V10, A5.6b (storage); EQ-L01…L10 (heat loss); EQ-H01…H15, A5.3 (hydraulics);
%   EQ-X01…X08, A5.2b, A5.6a (HX); complete list in Module_Requirement_Map.csv.
%
% DEPENDENCIES
%   +vessel, +thermal, +hydraulics, +hx, +auxeq, +io, +ptab, energy_balance (capacity mode for E_nom)
%
% ERROR HANDLING
%   ENERGY025:equipment_sizing:unknownStage, :missingStage (stage order), :needCycle (hx/aux without cyc),
%   :infeasible (no geometry candidate), :noBracket, :tempCross, :motorRange, :badNPS, :badRule;
%   ENERGY025:property_models:outOfRange (propagated)
%
% TEST CASES
%   RG-A…D V-*, L01…L05, H-*, (benchmark rows via config/benchmark_map.csv); UT-ES-01…12; LT-01, LT-02,
%   LT-06…LT-12, LT-16 (tests/test_p19_units.m, tests/test_p19_limiting.m, tests/test_p19_regression.m)
%
% TRACEABILITY
%   RTM A§6.3–6.7, A§10, A§20.6; Python reference calc07/08/09/11_engine.py, p16_audit.py (consistent engine)
%
% STATUS
%   P19 implemented; tested under GNU Octave 8.4.0. MATLAB NOT RUN.

if nargin < 5, eb = []; end
if nargin < 6, cyc = []; end
switch stage
    case 'storage'
        sz = st_storage(cfg, props, sz);
    case 'heatloss'
        need(sz, 'vessel', stage); sz = st_heatloss(cfg, props, sz);
    case 'hydraulics'
        need(sz, 'vessel', stage); sz = st_hydraulics(cfg, props, sz);
    case 'hx'
        need(sz, 'vessel', stage);
        if isempty(cyc), error('ENERGY025:equipment_sizing:needCycle', 'Stage hx needs the cycle result (cyc).'); end
        sz = st_hx(cfg, props, sz, cyc);
    case 'aux'
        need(sz, 'thermal', stage); need(sz, 'pumps', stage);
        if isempty(cyc) || isempty(eb), error('ENERGY025:equipment_sizing:needCycle', 'Stage aux needs eb and cyc.'); end
        sz = st_aux(cfg, props, sz, eb, cyc);
    case 'datasheets'
        need(sz, 'pumps', stage); sz.datasheets = datasheets(cfg, sz);
    otherwise
        error('ENERGY025:equipment_sizing:unknownStage', 'Unknown stage %s.', stage);
end
end

% =====================================================================================================
function need(sz, f, stage)
if ~isstruct(sz) || ~isfield(sz, f)
    error('ENERGY025:equipment_sizing:missingStage', 'Stage %s needs sz.%s from an earlier stage.', stage, f);
end
end

function sz = st_storage(cfg, props, ctx)
if isfield(ctx, 'root')
    [EB, prov] = io.read_model('equipment_basis.json', ctx);
    HN = io.read_json(io.find_input('hydraulic_network.json', 'config', ctx));
elseif isfield(ctx, 'EB')
    EB = ctx.EB; HN = ctx.HN; prov = ctx.prov;                   % pre-loaded basis (sensitivity runs)
else
    error('ENERGY025:equipment_sizing:badInput', 'Stage storage needs ctx (START_HERE) or a basis struct.');
end
eb = energy_balance(cfg, props, [], 'Mode', 'capacity');
st = vessel.size_storage(cfg, props, EB, eb.capacity.E_nom);
sz = struct();
sz.meta = struct('case', cfg.meta.xCase, 'configuration', cfg.configuration, 'kind', 'EQUIPMENT-INTERFACE (computed)', ...
                 'produced_by', 'equipment_sizing.m (P19)', 'status', 'PRELIMINARY ACADEMIC SIZING — not code compliant (SR-6)');
sz.basis = struct('EB', EB, 'HN', HN, 'prov', prov);
sz.vessel = st;
switch st.kind
    case 'water'
        sz.storage = struct('kind', 'water', 'V_total', st.V_total, 'M_water', st.M_water, 'M_act', st.M_act, ...
                            'V_gross', st.V_gross, 'p_op', st.p_op);
    otherwise
        if strcmp(cfg.configuration, 'Alt-1')
            sz.storage = struct('kind', 'comp', 'parts', st.parts, 'V_shell', st.V_shell, 'V_solid', st.V_solid, ...
                                'M_oil', st.M_oil, 'V_gross', st.V_gross);
        else
            sz.storage = struct('kind', 'comp', 'parts', st.parts, 'V_tk', st.V_tk, 'V_inv', st.V_inv, ...
                                'V_reg_oil_cold', st.V_reg_oil_cold, 'M_oil', st.M_oil, 'V_gross', st.V_gross);
        end
end
sz.flags = {};
if strcmp(st.kind, 'water')
    % hydrostatic head at the bottom vs ullage pressure (vessel pressure, SR-4) and subcooling check
    rho_c = st.rho_c; g = 9.80665;
    sz.vessel.p_hydro_bottom = rho_c * g * st.H;
    sz.vessel.hydro_share = sz.vessel.p_hydro_bottom / st.P_bottom_g;
    % P23 (D22-08 / P22b-06): saturation temperature at the operating ullage pressure from the saturation table
    sz.vessel.T_sat_op = ptab.uinv(props.sat, 1, st.p_op);
    sz.vessel.subcooling_K = sz.vessel.T_sat_op - EB.vessel_base.T_hot;
    if sz.vessel.subcooling_K < EB.vessel_base.dT_sub - 0.05
        sz.flags{end + 1} = sprintf('storage: subcooling %.3f K < required %.1f K (EQ-V06)', sz.vessel.subcooling_K, EB.vessel_base.dT_sub);
    end
end
% P23 (P22b-09): EQ-V09 cool-down vacuum screening — closed vapour space, inert-gas supply lost, cooled to T_amb_min
sz.vessel.vacuum = vacuum_check(cfg, props, EB, st);
if sz.vessel.vacuum.evaluated && sz.vessel.vacuum.vacuum
    sz.flags{end + 1} = sprintf(['storage: EQ-V09 closed cool-down to %.1f °C gives %.3f bar(a) gas pressure (%.3f bar below atmosphere): ', ...
        'needs N2 make-up reliability, vacuum relief or an external-pressure rating (VERIFY)'], ...
        sz.vessel.vacuum.T_end - 273.15, sz.vessel.vacuum.p_end / 1e5, (sz.vessel.vacuum.P_atm - sz.vessel.vacuum.p_end) / 1e5);
end
end

function v = vacuum_check(cfg, props, EB, st)
% EQ-V09: p_g,end = p_inert,0 (T_g,end / T_g,0)(V_g,0 / V_g,end) + p_v(T_g,end). Screening only (SR-6).
% Start: hot full inventory at the maximum fill (gas at T_hot); end: whole inventory at T_amb_min, vapour condensed,
% inert gas trapped (supply lost, vent closed). Criterion: any sub-atmospheric pressure is flagged, because no
% external-pressure (vacuum) rating has been established for the vessels (P23 screening criterion).
P_atm = 101325; T_end = EB.heat_loss.T_amb_min;
v = struct('evaluated', false, 'vacuum', false, 'P_atm', P_atm, 'T_end', T_end, 'p_end', NaN, 'note', '');
switch st.kind
    case 'water'
        B = EB.vessel_base; T0 = B.T_hot;
        p_inert0 = st.p_op - props.water.psat(T0);
        Vg0 = st.V_gross - st.phi_max * st.V_gross;
        rho_end = 999.9;                         % water at about 2 °C, kg/m3 (below the property-table range; screening)
        Vg_end = st.V_gross - st.M_ves / rho_end;
        pv_end = 706;                            % Pa, saturation pressure of water at about 2 °C (screening)
        v.note = 'Base: N2 cushion trapped; water at 2 °C taken as 999.9 kg/m3, p_v 706 Pa';
    otherwise
        if ~strcmp(cfg.configuration, 'Alt-1')
            v.note = 'Alt-2: TK-302 expansion-tank gas space not evaluated in P23'; return;
        end
        A = EB.vessel_alt1; T0 = A.T_hot;
        p_inert0 = P_atm + A.p_blanket_g - props.t66.pv(T0);
        Ar = pi * st.D ^ 2 / 4; Vg0 = A.ullage * Ar;
        rho_end = props.t66.rho(300.15);         % T66 at the lowest SRC-03 row (27 °C); colder oil is denser (non-conservative)
        Vg_end = st.V_shell - st.V_solid - st.oil / rho_end;
        pv_end = 0;
        v.note = 'Alt-1: N2 blanket trapped; T66 density at 27 °C (table limit) used for the end state';
end
v.p_inert0 = p_inert0; v.Vg0 = Vg0; v.Vg_end = Vg_end; v.T0 = T0;
v.p_end = p_inert0 * (T_end / T0) * (Vg0 / Vg_end) + pv_end;
v.evaluated = true; v.vacuum = v.p_end < P_atm;
end

function sz = st_heatloss(cfg, props, sz)
EB = sz.basis.EB; HL = EB.heat_loss; st = sz.vessel;
G = thermal.geometry(cfg.configuration, st, EB);
[sel, study] = thermal.select_insulation(G, HL, props);
t = sel.t_sel;
if isfield(sz, 'sens') && isfield(sz.sens, 't_ins')            % P20 full-chain sensitivity check (sens.full_chain)
    t = sz.sens.t_ins; sel.t_sel = t; sel.governing = 'sensitivity override';
end
amb = struct('min', HL.T_amb_min, 'mean', HL.T_amb_mean, 'max', HL.T_amb_max);
fn = fieldnames(amb); res = struct();
for i = 1:numel(fn)
    r = thermal.case_loss(G, t, amb.(fn{i}), HL.wind, HL, props);
    T_if = NaN; if ~isempty(r.fnd), T_if = r.fnd.T_if; end
    res.(fn{i}) = struct('Ta', amb.(fn{i}), 'Qtot', r.Qtot, 'Qunit', r.Qunit, 'loss_frac_day', r.loss_frac_day, ...
                         'Ts_max', r.Ts_max, 'resid_max', r.resid_max, 'T_if', T_if, 'rows', r.rows, 'out_of_range', r.out_of_range);
end
rpp = thermal.case_loss(G, t, HL.T_PP, 0, HL, props);
rca = thermal.case_loss(G, t, cfg.design_basis.T_amb, HL.wind, HL, props);
T_if = NaN; if ~isempty(rca.fnd), T_if = rca.fnd.T_if; end
res.case_ambient = struct('Ta', cfg.design_basis.T_amb, 'Qtot', rca.Qtot, 'loss_frac_day', rca.loss_frac_day, ...
                          'Ts_max', rca.Ts_max, 'T_if', T_if);
res.pp = struct('Ta', HL.T_PP, 'wind', 0, 'Ts_max', rpp.Ts_max, 'limit', HL.Ts_PP_max, 'ok', rpp.Ts_max <= HL.Ts_PP_max + 1e-9);
for f2 = {'min', 'mean', 'max', 'case_ambient', 'pp'}               % reporting copies in °C (benchmark units)
    res.(f2{1}).Ts_max_C = res.(f2{1}).Ts_max - 273.15;
    if isfield(res.(f2{1}), 'T_if'), res.(f2{1}).T_if_C = res.(f2{1}).T_if - 273.15; end
end
thr = thresholds(cfg.configuration, EB, props);
cd = struct();
for i = 1:2
    c = thermal.cooldown(G, t, amb.(fn{i}), HL, props, thr);
    cd.(fn{i}) = rmfield(c, {'t', 'T'}); cd.([fn{i} '_trace']) = struct('t', c.t, 'T', c.T);
end
sz.thermal = struct('geometry', G, 'selection', sel, 'study', study, 't_ins', t, 'ambient', res, 'cooldown', cd, ...
                    'note', 'CALC-08 model: insulation k(T_mean) (SRC-45), mixed convection, radiation ε = 0.15, sky T − 20 K');
if any(arrayfun(@(k) res.(fn{k}).out_of_range, 1:numel(fn)))
    sz.flags{end + 1} = 'heatloss: a convection correlation is used outside its Ra/Re range (reported per surface)';
end
% cycle loss tables at the case ambient (CALC-10 LossModel)
HNp = sz.basis.HN.pipe.rows; od = struct();
for k = {'2', '3', '4', '5'}
    for j = 1:numel(HNp)
        if strcmp(HNp{j}{1}, k{1}), od.(['n' k{1}]) = HNp{j}{2} / 1e3; end
    end
end
sz.loss = thermal.loss_tables(G, t, cfg.design_basis.T_amb, HL, props, od, HL.pipe_t_ins);
end

function thr = thresholds(conf, EB, props)
% cool-down thresholds (CALC-08 §6): usefulness, T_cold, then technology limits
if strcmp(conf, 'Base')
    thr = [463.15, EB.vessel_base.T_cold, 373.15, 273.15];
else
    thr = [463.15, 433.15, 333.15, props.t66.T_pump_min];
end
end

function H = hyd_context(cfg, props, sz)
EB = sz.basis.EB; st = sz.vessel; conf = cfg.configuration;
if strcmp(conf, 'Base'), dh = st.dh; else, dh = st.dh_oil; end
H = struct('conf', conf, 'props', props, 'EB', EB, 'hy', EB.hydraulics, 'HN', sz.basis.HN, 'st', st, ...
           'z', hydraulics.elevations(conf, st, EB), ...
           'flow', struct('ch', EB.hydraulics.Q_charge / dh, 'dis', cfg.design_basis.Q_dis / EB.hydraulics.eta_dis / dh));
if isfield(sz, 'hx') && isfield(sz.hx, 'dP_storage')
    H.dp_hx_n = sz.hx.dP_storage; H.dp_hx_source = 'E-201 design (CALC-11, P16 INC-01)';
else
    H.dp_hx_n = EB.hydraulics.dp_HX_allowance; H.dp_hx_source = 'A-088 allowance (first pass)';
end
if isfield(sz, 'sens')                                  % P20 sensitivity hooks (sens.evaluate); absent in main runs
    so = sz.sens;
    if isfield(so, 'r_flow'), H.flow.ch = H.flow.ch * so.r_flow; H.flow.dis = H.flow.dis * so.r_flow; end
    if isfield(so, 'scale'), H.scale = so.scale; end
    if isfield(so, 'nps_force'), H.nps_force = so.nps_force; end
    if isfield(so, 'dp_hx_n'), H.dp_hx_n = so.dp_hx_n; H.dp_hx_source = so.dp_hx_source; end
end
end

function sz = st_hydraulics(cfg, props, sz)
H = hyd_context(cfg, props, sz);
H = hydraulics.build_network(H);
hy = H.hy;
P = struct();
P.P201 = hydraulics.pump_eval(H, 'P-201');
cold = [];
if ~strcmp(H.conf, 'Base')
    cold.P201 = hydraulics.pump_eval(H, 'P-201', hy.T_cold_restart);
end
if strcmp(H.conf, 'Alt-1')
    P.P101 = hydraulics.pump_eval(H, 'P-101');
    cold.P101 = hydraulics.pump_eval(H, 'P-101', hy.T_cold_restart);
end
% installed motor = IEC >= SF × max(design rated, cold-restart rated) shaft power (P16 D-16.1)
pn = fieldnames(P);
for i = 1:numel(pn)
    Ps = P.(pn{i}).P_shaft;
    if ~isempty(cold) && isfield(cold, pn{i}), Ps = max(Ps, cold.(pn{i}).P_shaft); end
    k = find(hy.IEC >= hy.SF * Ps * (1 - 1e-12), 1);
    if isempty(k)                                                        % P23 (D22-06 / P22b-05)
        error('ENERGY025:equipment_sizing:motorRange', ...
              '%s needs %.3g kW (SF x governing shaft power), above the largest IEC rating %.3g kW in the basis.', ...
              pn{i}, hy.SF * Ps / 1e3, max(hy.IEC) / 1e3);
    end
    P.(pn{i}).motor_installed = hy.IEC(k);
    P.(pn{i}).P_shaft_governing = Ps;
    if ~isempty(cold) && isfield(cold, pn{i})
        cold.(pn{i}).motor_ok = hy.SF * cold.(pn{i}).P_shaft <= P.(pn{i}).motor_installed;
    end
end
for i = 1:numel(pn)                                            % reporting copies in kW (exact IEC values)
    P.(pn{i}).motor_min_kW = P.(pn{i}).motor_min / 1000; P.(pn{i}).motor_installed_kW = P.(pn{i}).motor_installed / 1000;
end
ch = hydraulics.circuit(H, 'Charge', 'normal');
sz.net = struct('segs', H.segs, 'z', H.z, 'flow', H.flow, 'dp_hx_n', H.dp_hx_n, 'dp_hx_source', H.dp_hx_source);
sz.pumps = P; sz.pumps_cold = cold;
sz.charge = struct('fric', ch.fric, 'equip', ch.equip, 'static', ch.static, 'total', ch.fric + ch.equip + ch.static, ...
                   'm', ch.m, 'eq_names', {ch.eq_names}, 'eq', ch.eq, 'regimes', {ch.regimes});
sz.syscurve = struct('P201', hydraulics.system_curve(H, 'P-201'));
if isfield(P, 'P101'), sz.syscurve.P101 = hydraulics.system_curve(H, 'P-101'); end
% cycle interface (lines excl. R-401, CALC-10 A-168)
L = struct('tag', {}, 'nps', {}, 'ID_m', {}, 'OD_m', {}, 'L_m', {}, 'n', {}, 'T_nom_K', {});
for s = H.segs
    if strcmp(s.tag, 'R-401'), continue; end
    if s.share < 1, n = round(1 / s.share); else, n = 1; end
    L(end + 1) = struct('tag', s.tag, 'nps', s.nps, 'ID_m', s.ID, 'OD_m', s.OD, 'L_m', s.L, 'n', n, 'T_nom_K', s.T); %#ok<AGROW>
end
sz.lines = L;
hd = struct('dp_field_a', ch.fric + ch.equip, 'dp_field_b', ch.static, 'mdot_field_n', H.flow.ch, ...
            'pump_dis', struct('tag', 'P-201', 'dp_n', P.P201.dp.normal, 'mdot_n', H.flow.dis), ...
            'source', ['equipment_sizing hydraulics stage; HX-D ΔP from ' H.dp_hx_source]);
if isfield(P, 'P101')
    c1 = P.P101.circuits.normal;
    hd.pump_ch = struct('tag', 'P-101', 'dp_fixed', c1.p_end_minus_start + c1.static, 'dp_dyn', c1.fric + c1.equip, 'mdot_n', H.flow.ch);
end
sz.hydraulics = hd;
% flags (SR-5): transitional / laminar regimes and size-rule failures
for s = H.segs
    if ~s.size_ok, sz.flags{end + 1} = sprintf('hydraulics: %s exceeds the velocity limit at every candidate NPS', s.tag); end
end
for i = 1:numel(pn)
    rg = [P.(pn{i}).regimes.min, P.(pn{i}).regimes.normal, P.(pn{i}).regimes.max];
    if any(~cellfun(@isempty, strfind(rg, 'TRANSITIONAL')))
        sz.flags{end + 1} = sprintf('hydraulics: %s circuit has a transitional segment (Churchill used, flagged)', pn{i});
    end
end
end

function sz = st_hx(cfg, props, sz, cyc)
EB = sz.basis.EB; X = EB.hx; conf = cfg.configuration; R = cyc.R;
ip = find(strcmp({R.per.name}, X.period_design));
a = R.per(ip).acc; dt = diff(R.per(ip).t);
m_s = a.m_S201 / dt; Tin = a.mT_S201 / a.m_S201;
u = cfg.user;
if strcmp(conf, 'Base')
    fl = 'water'; p_s = sz.vessel.p_op; side = X.storage_side_base;
else
    fl = 'oil'; p_s = X.p_storage_oil; side = X.storage_side_alt;
end
x1 = props.water.state(u.T_supply_out, u.p_user); x0 = props.water.state(u.T_supply_in, u.p_user);
mu_user = u.Q_user / (x1(2) - x0(2));
Q = u.Q_user + u.Q_hx_shell;
hot = struct('fl', fl, 'Tin', Tin, 'Tout', cfg.storage.T_return_hx, 'p', p_s, 'side', side, 'm', m_s);
if strcmp(side, 'tube'), cs = 'shell'; else, cs = 'tube'; end
cold = struct('fl', 'water', 'Tin', u.T_supply_in, 'Tout', u.T_supply_out, 'p', u.p_user, 'side', cs, 'm', mu_user);
d = hx.design(props, X, hot, cold, Q, 'E-201');
d.checks = struct( ...
    'normal', hx.rate(props, d, d.hot.m, d.hot.Tin, d.cold.m, u.T_supply_in, u.p_user), ...
    'turndown_30', hx.rate(props, d, 0.3 * d.hot.m, d.hot.Tin, 0.3 * d.cold.m, u.T_supply_in, u.p_user), ...
    'upset_storage_m10K', hx.rate(props, d, 1.25 * d.hot.m, d.hot.Tin - 10, d.cold.m, u.T_supply_in, u.p_user), ...
    'upset_user_p10K', hx.rate(props, d, d.hot.m, d.hot.Tin, d.cold.m, u.T_supply_in + 10, u.p_user));
d.design_inputs = struct('period', X.period_design, 'm_storage', m_s, 'T_storage_in', Tin, 'm_user', mu_user, 'Q', Q);
if ~d.ok, sz.flags{end + 1} = 'hx: no E-201 candidate meets every ΔP/velocity/range criterion (best infeasible kept)'; end
if isfield(sz, 'hx') && isfield(sz.hx, 'dP_storage')
    d.dP_storage_prev = sz.hx.dP_storage; d.dP_change = d.dP_storage - sz.hx.dP_storage;
end
sz.hx = d;
end

function sz = st_aux(cfg, props, sz, eb, cyc)
EB = sz.basis.EB; AX = EB.aux; conf = cfg.configuration; R = cyc.R; M = cyc.M;
cy = struct('acc', R.acc, 'per', R.per, 'Th_range', eb.Th_range, 'Tc_range', eb.Tc_range);
cy.Vg_range = [min(R.log(:, 6)) max(R.log(:, 6))];
A = struct();
A.VC = auxeq.vent_condenser(conf, cy, props, AX, M.p);
A.E701 = auxeq.e701(conf, cy, A.VC, props, AX);
if strcmp(conf, 'Base')
    A.PK601 = auxeq.pk601(cy, AX, M.RU, cfg.design_basis.T0);
    A.PK704 = struct('without_M4', R.acc.m_M704, 'with_M4', A.VC.mv_out + cfg.operation.water_sample, ...
                     'design_kg_h', AX.PK704_design * 3600);
end
% heat tracing of oil lines (all lines incl. R-401, single pipe-length basis P16 INC-04)
HL = EB.heat_loss;
Lphys = 0;
for s = sz.net.segs
    if s.share < 1 && ~strcmp(s.tag, 'R-401'), n = round(1 / s.share); else, n = 1; end
    Lphys = Lphys + s.L * n;
end
A.L_physical = Lphys;
A.tracing = auxeq.tracing(HL, props, HL.pipe_OD_ref, Lphys);
if strcmp(conf, 'Base'), A.tracing.applicable = false; else, A.tracing.applicable = true; end
% minimum-flow valve FV-401 Kv (screening): 0.30 × discharge flow at 1.25 × rated head
p = sz.pumps.P201; rho = p.rho_s; Q = 0.30 * sz.net.flow.dis / rho * 3600;
dp = 1.25 * p.H_r * rho * 9.80665 / 1e5;
A.FV401 = struct('Q_m3h', Q, 'dp_bar', dp, 'Kv', Q * sqrt(rho / 1000 / dp), 'Kv_sel', 1.25 * Q * sqrt(rho / 1000 / dp));
A.cycle_summary = struct('Th_range', eb.Th_range, 'Tc_range', eb.Tc_range, 'Vg_range', cy.Vg_range, ...
                         'm_U601', R.acc.m_U601, 'm_V702N', R.acc.m_V702N, 'm_V702v', R.acc.m_V702v, 'm_M704', R.acc.m_M704, ...
                         'm_W703', R.acc.m_W703, 'per_names', {{R.per.name}}, 'per_dt', arrayfun(@(q) diff(q.t), R.per));
sz.aux = A;
end

% =====================================================================================================
function D = datasheets(cfg, sz)
EB = sz.basis.EB; st = sz.vessel; conf = cfg.configuration; c = 273.15;
D = struct('tag', {}, 'service', {}, 'type', {}, 'rows', {}, 'notes', {});
r = @(item, v, u, b) {item, v, u, b};
switch conf
    case 'Base'
        B = EB.vessel_base;
        rows = {r('Number of vessels', st.N, '-', 'CALC-07 CB.7 minimum steel'), r('Inside diameter', st.D, 'm', 'A-057 D <= 4.0 m'), ...
                r('Shell length (T/T)', st.L_shell, 'm', 'computed'), r('Overall height', st.H, 'm', 'computed'), ...
                r('Volume each', st.V_each, 'm3', 'computed'), r('Gross volume (all)', st.V_gross, 'm3', 'EQ-V03'), ...
                r('Water inventory in vessels', st.M_ves, 'kg', 'EQ-V02'), r('Active (swing) mass', st.M_act, 'kg', 'EQ-S01'), ...
                r('Fill fraction max / min', [st.phi_max st.phi_min], '-', 'all hot / all cold'), ...
                r('Operating pressure (ullage)', st.p_op, 'Pa', 'p_sat(T_hot + 10 K), A-053'), ...
                r('Design pressure (top)', B.P_design_g, 'Pa(g)', 'DBP-38 placeholder'), r('Bottom design pressure', st.P_bottom_g, 'Pa(g)', 'P_d + rho g H'), ...
                r('Hydrostatic share at bottom', sz.vessel.hydro_share, '-', 'vessel pressure (SR-4)'), ...
                r('Design temperature', st.T_design, 'K', 'A-055'), r('Shell thickness incl. CA (PRELIMINARY)', st.t_shell, 'm', 'EQ-V10 thin-wall screening'), ...
                r('Head thickness incl. CA (PRELIMINARY)', st.t_head, 'm', 'EQ-V10'), r('Steel mass shell+heads (all)', st.steel, 'kg', 'no nozzles/skirts'), ...
                r('Insulation thickness', sz.thermal.t_ins, 'm', sz.thermal.selection.governing), ...
                r('Standing loss at 27 °C, 5 m/s', sz.thermal.ambient.mean.Qtot, 'W', 'CALC-08 model'), ...
                r('Max surface T at 46 °C', sz.thermal.ambient.max.Ts_max, 'K', 'CALC-08')};
        D(end + 1) = struct('tag', 'TK-101A-D', 'service', 'Pressurised hot-water storage', 'type', 'vertical vessel, 2:1 ellipsoidal heads', ...
                            'rows', {rows}, 'notes', st.thickness_note);
    case 'Alt-1'
        rows = {r('Diameter', st.D, 'm', 'H_bed/D closest to 1'), r('Bed height', st.H_bed, 'm', 'computed'), r('Shell height', st.H_shell, 'm', 'computed'), ...
                r('Bed volume (incl. margin)', st.V_bed, 'm3', 'EQ-S04'), r('Filler mass', st.filler, 'kg', '(1-eps) rho_s V'), ...
                r('Oil in tank', st.oil, 'kg', 'pores + plenums'), r('Oil expansion', st.dV_oil, 'm3', 'EQ-V04'), ...
                r('Floor bearing', st.bearing, 'Pa', 'A-064 limit 200 kPa'), r('One-foot bottom course (SCREENING)', st.t_one_foot, 'm', 'outside API 650 scope (DR-55)'), ...
                r('Blanket pressure', EB.vessel_alt1.p_blanket_g, 'Pa(g)', 'A-067'), ...
                r('Insulation thickness', sz.thermal.t_ins, 'm', sz.thermal.selection.governing), ...
                r('Standing loss at 27 °C, 5 m/s', sz.thermal.ambient.mean.Qtot, 'W', 'CALC-08 model'), ...
                r('Soil interface T (no cooling)', sz.thermal.ambient.mean.T_if, 'K', 'EQ-L09')};
        D(end + 1) = struct('tag', 'TK-201', 'service', 'T66/quartzite thermocline storage', 'type', 'flat-bottom vertical tank', ...
                            'rows', {rows}, 'notes', st.thickness_note);
    case 'Alt-2'
        rows = {r('Modules', st.N_modules, '-', 'ceil(V/V_module)'), r('Module volume', st.V_module, 'm3', 'A-071'), ...
                r('Storage volume', st.V_storage, 'm3', 'computed'), r('Concrete mass', st.concrete, 'kg', 'computed'), ...
                r('Register tube length', st.tube_length, 'm', 'SRC-09 density'), r('Oil inventory', st.oil_inventory, 'm3', 'register + loop + headers'), ...
                r('Expansion tank TK-302', st.V_exp_tank, 'm3', 'CALC-07 C2'), r('Insulation thickness', sz.thermal.t_ins, 'm', sz.thermal.selection.governing), ...
                r('Standing loss at 27 °C, 5 m/s', sz.thermal.ambient.mean.Qtot, 'W', 'CALC-08 model')};
        D(end + 1) = struct('tag', 'TES-301A-D', 'service', 'Concrete storage modules with T66 registers', 'type', 'precast modules', ...
                            'rows', {rows}, 'notes', 'concrete cp/k screening values (U-10r)');
end
pn = fieldnames(sz.pumps);
for i = 1:numel(pn)
    p = sz.pumps.(pn{i}); tag = [pn{i}(1) '-' pn{i}(2:end) 'A/B'];
    rows = {r('Normal flow', p.m.normal, 'kg/s', 'design flow'), r('Min / max flow', [p.m.min p.m.max], 'kg/s', 'turndown 0.30 / 1.25'), ...
            r('Δp normal / min / max', [p.dp.normal p.dp.min p.dp.max], 'Pa', 'circuit (line + equipment + static)'), ...
            r('Head normal', p.H.normal, 'm', ''), r('Rated head (1.10 × H_max)', p.H_r, 'm', 'A-090'), r('Rated flow', p.Q_r, 'm3/s', ''), ...
            r('Shaft power at rated point', p.P_shaft, 'W', 'eta_p 0.60 (A-094)'), r('Installed motor (IEC)', p.motor_installed, 'W', 'SF 1.15 x max(design, cold)'), ...
            r('Electrical input at normal flow', p.P_in_normal, 'W', 'eta_m 0.90'), r('NPSHa minimum', p.NPSHa_min, 'm', ['NPSH3 ' num2str(EB.hydraulics.NPSH3) ' m assumed (A-097)']), ...
            r('Suction temperature', p.T_suct, 'K', ''), r('Max suction / discharge velocity', [p.vmax_s.max p.vmax_d.max], 'm/s', 'limits 1.0 / 2.5')};
    D(end + 1) = struct('tag', tag, 'service', 'storage circuit pump', 'type', 'centrifugal (no vendor curve, SR-2)', 'rows', {rows}, ...
                        'notes', 'No vendor model; duty point only'); %#ok<AGROW>
end
if isfield(sz, 'hx')
    d = sz.hx;
    rows = {r('Type / shells / passes', sprintf('%s, N = %d, Np = %d', d.type, d.N, d.Np), '-', 'search CALC-11'), r('Duty', d.Q, 'W', 'Q_user + casing loss'), ...
            r('Tubes per shell / length', [d.Nt d.L], '- / m', ''), r('Shell ID', d.Ds, 'm', ''), r('Installed area', d.A_inst, 'm2', ['margin ' num2str(round(100 * d.margin)) ' %']), ...
            r('U service / clean', [d.U d.U_clean], 'W/(m2*K)', 'fouling A-116'), r('LMTD / F', [d.LMTD d.F], 'K / -', ''), ...
            r('Storage-side ΔP', d.dP_storage, 'Pa', 'budget 50 kPa (A-119)'), r('Tube / shell Re', [d.tube.Re d.shell.Re], '-', 'Gnielinski / Kern ranges')};
    D(end + 1) = struct('tag', 'E-201', 'service', 'discharge heat exchanger', 'type', 'shell-and-tube', 'rows', {rows}, 'notes', d.note);
end
if isfield(sz, 'aux') && sz.aux.E701.applicable
    e = sz.aux.E701;
    rows = {r('Design duty', e.Q_des, 'W', ''), r('U (SRC-54 lower bound)', e.U, 'W/(m2*K)', ''), r('LMTD', e.LMTD, 'K', ''), r('Installed area', e.A_inst, 'm2', '')};
    D(end + 1) = struct('tag', 'E-701', 'service', 'vent condenser', 'type', 'double pipe (screening)', 'rows', {rows}, 'notes', 'screening');
end
for k = 1:numel(D), D(k).case = cfg.meta.xCase; end
end
