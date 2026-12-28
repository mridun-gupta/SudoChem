function [q, src] = quantities(CM, conf, mode, sz, ut, eb, props)
%COST.QUANTITIES  CALC-14 quantity set for one configuration (CALC-14 units: MWh_th, t, m, m², m³, kg, kW).
%   Static quantities (counts, typed design values) come from cost_model.json. Dynamic quantities are computed
%   from the engine chain (mode 'chain') or taken from the frozen Python values (mode 'reference', unit tests):
%     EUSE/ENOM/ECH (energy_balance, vessel), ELMWH/HTMWH/PEAK/DM/CW/OILMU/SPENT/HAZSOL/NHSOL/WW (utilities_model),
%     MV/AREG/NSH/ASH/L2–L5/VFINS/MWAT/MOIL/MQZ/MSAND/VCONC (equipment_sizing), VINS/AINS (utilities insulation),
%     INSPHEAT, HEATUP (first-fill heat; IAPWS tables / SRC-03 T66 h instead of CoolProp INCOMP — documented DR).
key = strrep(conf, '-', '');
q = struct(); src = struct();
S = CM.quantities_static;
for i = 1:numel(S), q.(S(i).id) = S(i).(key); src.(S(i).id) = 'static'; end
D = CM.quantities_dynamic;
if strcmp(mode, 'reference')
    for i = 1:numel(D), q.(D(i).id) = D(i).python_reference.(key); src.(D(i).id) = 'python_reference'; end
    return;
end
K = CM.constants; st = sz.vessel; E = ut.annual.electricity_MWh; MWh = 3.6e9;
q.EUSE = eb.E_use / MWh; q.ENOM = st.E_nom / MWh; q.ECH = eb.E_ch / MWh;
q.ELMWH = E.total - E.heat_tracing; q.HTMWH = E.heat_tracing; q.PEAK = ut.peak.coincident_kW;
q.DM = 0; q.CW = 0; q.OILMU = 0; q.SPENT = 0; q.HAZSOL = 0; q.WW = 0; q.INSPHEAT = 0;
mw = ut.waste.maintenance_kg_yr.total;
switch conf
    case 'Base'
        q.DM = ut.water.DM_total_t_yr; q.CW = ut.water.CW_SC701_m3_yr;
        q.WW = ut.waste.wastewater_t_yr.sample_drain + ut.waste.wastewater_t_yr.inspection_drain;
        q.NHSOL = (ut.waste.insulation.annual_repl_kg + mw) / 1e3;
        p = sz.basis.EB.hydraulics.p_ref_water;
        h1 = props.water.state(sz.basis.EB.vessel_base.T_cold, p); h0 = props.water.state(K.T_heatup_from, p);
        q.INSPHEAT = ut.water.inspection_refill_t_yr * 1e3 * (h1(2) - h0(2)) / MWh;
    case 'Alt-1'
        q.OILMU = ut.consumables.oil_makeup_t_yr_with_E701_return;
        q.SPENT = ut.waste.spent_oil_t_yr_if_condensate_returned;
        q.HAZSOL = mw / 1e3; q.NHSOL = ut.waste.insulation.annual_repl_kg / 1e3;
    otherwise
        q.OILMU = ut.consumables.oil_makeup_t_yr_with_E701_return;
        q.SPENT = ut.waste.spent_oil_t_yr;
        q.HAZSOL = mw / 1e3; q.NHSOL = ut.waste.insulation.annual_repl_kg / 1e3;
end
q.MV = 0; q.AREG = 0; q.MWAT = 0; q.MOIL = 0; q.MQZ = 0; q.MSAND = 0; q.VCONC = 0; q.VFINS = 0;
switch conf
    case 'Base'
        q.MV = st.steel / st.N; q.MWAT = st.M_tot / 1e3;
    case 'Alt-1'
        q.MOIL = sz.storage.M_oil / 1e3; q.MQZ = st.filler / 1e3 * (1 - K.sand_share); q.MSAND = st.filler / 1e3 * K.sand_share;
        q.VFINS = pi * (st.D / 2) ^ 2 * K.found_ins_t;
    otherwise
        q.MOIL = sz.storage.M_oil / 1e3; q.VCONC = st.concrete / 1e3 / K.rho_concrete_t;
        q.AREG = st.tube_length * pi * sz.basis.EB.vessel_alt2.tube_OD / st.N_modules;
        HL = sz.basis.EB.heat_loss; q.VFINS = HL.surf_alt2_L * HL.surf_alt2_W * K.found_ins_t;
end
q.NSH = sz.hx.N; q.ASH = sz.hx.A_inst / sz.hx.N;
for k = [2 3 4 5], q.(sprintf('L%d', k)) = 0; end
for s = sz.net.segs
    if s.share < 1 && ~strcmp(s.tag, 'R-401'), n = round(1 / s.share); else, n = 1; end
    f = ['L' strrep(s.nps, '.', '_')];
    if isfield(q, f), q.(f) = q.(f) + s.L * n;
    else, error('ENERGY025:economics:badQuantity', 'Pipe NPS %s has no cost quantity.', s.nps); end
end
q.VINS = ut.waste.insulation.V_vessel_m3 + ut.waste.insulation.V_pipe_m3;
q.AINS = ut.waste.insulation.A_clad_m2;
% first heat-up energy (memo for C18; multiplied by C_heat = 0 in the base selection)
T0 = K.T_heatup_from; o = props.mat.T66;
switch conf
    case 'Base'
        p = sz.basis.EB.hydraulics.p_ref_water;
        h1 = props.water.state(sz.basis.EB.vessel_base.T_cold, p); h0 = props.water.state(T0, p);
        q.HEATUP = st.M_tot * (h1(2) - h0(2)) / MWh;
    otherwise
        a = ptab.ui(o, K.rho_oil_ref_T); b = ptab.ui(o, T0); h_o = a(1) - b(1);
        if strcmp(conf, 'Alt-1')
            tf = K.T_fill_end - 273.15;
            q_fill = 0.5 * (K.cp_fill_a + (K.cp_fill_b * tf + K.cp_fill_a)) * K.dT_heatup_solid;
            q.HEATUP = (st.oil * h_o + sz.basis.EB.vessel_alt1.V_ext * K.rho_oil_heatup * h_o + st.filler * q_fill) / MWh;
        else
            q.HEATUP = (st.concrete * K.cp_concrete_heatup * K.dT_heatup_solid + st.oil_inventory * K.rho_oil_heatup * h_o ...
                        + K.m_steel_reg_heatup * sz.basis.EB.vessel_alt2.cp_steel * K.dT_heatup_solid) / MWh;
        end
end
for i = 1:numel(D), src.(D(i).id) = 'chain'; end
end
