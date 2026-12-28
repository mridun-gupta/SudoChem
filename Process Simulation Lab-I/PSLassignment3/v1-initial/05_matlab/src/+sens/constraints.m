function con = constraints(conf, m, st, EB, cfg, sz, aux)
%SENS.CONSTRAINTS  Evaluate the P15 design constraints CON-01…CON-16 (CALC-15 §6) at one point.
%   con(i): id, value, limit, margin (≥ 0 means satisfied, in the unit of the value), ok, applicable, note.
%   Infeasible points are never clipped or penalised: sweeps keep them and report the violated constraints.
%   Limits are read from equipment_basis.json except the pressure-protection numbers of CON-04/CON-16
%   (PALL = p_cushion − 2.2 bar, PAHH = p_cushion + 1.3 bar, PSV-101 set 26.0 bar(a) = 25 bar(g) design;
%   control_config.json alarm matrix, CALC-12) and the 16.0 MWh / 180 °C requirements (DBP-01/DBP-05).
con = struct('id', {}, 'value', {}, 'limit', {}, 'margin', {}, 'ok', {}, 'applicable', {}, 'note', {});
if isempty(conf), return; end
B = conf; isB = strcmp(B, 'Base'); isA1 = strcmp(B, 'Alt-1'); hy = EB.hydraulics; HL = EB.heat_loss; tol = 1e-9;
E_req = 16.0 * 3.6e9 * aux.kE;
con = add(con, 'CON-01', m.E_use, E_req, m.E_use - E_req * (1 - 1e-9), true, 'usable energy per cycle ≥ Q_dis·τ requirement (met by the sizing rule)');
if isB
    con = add(con, 'CON-02', st.phi_max, 0.95, 0.95 - st.phi_max, true, 'φ_max ≤ 0.95 (LAHH margin)');
    con = add(con, 'CON-02b', st.phi_min, 0.88, st.phi_min - 0.88, true, 'φ_min ≥ 0.85 + 0.03 (LAL margin)');
else
    con = add(con, 'CON-03', 1, 1, 0, true, 'Alt ullage / TK-302 swing fixed by the sizing rule (met by construction)');
end
con = add(con, 'CON-04', m.subcool, 10, m.subcool - 10, isB, 'subcooling T_sat(p_cushion) − T_hot ≥ 10 K (Base)');
con = add(con, 'CON-04b', m.subcool_PALL, 0, m.subcool_PALL, isB, 'no flashing at PALL (p_cushion − 2.2 bar) (Base)');
con = add(con, 'CON-05', m.T_hot, 603.15, 603.15 - m.T_hot, ~isB, 'T_hot ≤ 330 °C design (Alt)');
con = add(con, 'CON-06', m.v_suc_max, hy.v_suction_max, hy.v_suction_max - m.v_suc_max + tol, true, 'suction velocity at 1.25 × flow');
con = add(con, 'CON-07', m.v_dis_max, hy.v_discharge_max, hy.v_discharge_max - m.v_dis_max + tol, true, 'discharge velocity at 1.25 × flow');
con = add(con, 'CON-08', m.NPSH_margin_cold, 1.0, m.NPSH_margin_cold - 1.0, true, 'NPSHa − NPSH3 ≥ 1 m incl. cold restart');
con = add(con, 'CON-09', m.Ts_pp, HL.Ts_PP_max, HL.Ts_PP_max - m.Ts_pp + tol, true, 'surface ≤ 60 °C at 49 °C calm');
con = add(con, 'CON-10', m.f_loss, 0.02, 0.02 - m.f_loss + tol, true, 'standing loss ≤ 2 %/day at the design ambient');
mg = min(aux.T_src - cfg.user.T_supply_out, cfg.storage.T_return_hx - cfg.user.T_supply_in);
if ~isfinite(aux.lmtd), mg = min(mg, -1); end
con = add(con, 'CON-11', aux.T_src, cfg.user.T_supply_out, mg + tol, true, 'E-201 can deliver 180 °C: hot source (T_hot Base / cut-off Alt) ≥ 180 °C and cold-end approach > 0');
con = add(con, 'CON-12', m.T_cold, cfg.user.T_supply_in + 10, m.T_cold - cfg.user.T_supply_in - 10 + tol, true, 'T_cold ≥ T_return + 10 K');
con = add(con, 'CON-13', 1, 1, 0, ~isB, 'oil ≥ 20 °C: heat tracing installed (design check, met by the tracing rule)');
Tif = m.T_if; mgf = 0; if isfinite(Tif), mgf = 363.15 - Tif; end
con = add(con, 'CON-14', Tif, 363.15, mgf, false, 'foundation interface without cooling (REPORT ONLY: > 90 °C requires active cooling, FC-201/301)');
if isB
    V = EB.vessel_base;
    mg = min([V.D_max - st.D, V.H_max - st.H, st.H / st.D - V.HD_min, V.HD_max - st.H / st.D]);
    con = add(con, 'CON-15a', st.D, V.D_max, mg + tol, true, sprintf('Base geometry: D ≤ %.1f m, H ≤ %.0f m, %.1f ≤ H/D ≤ %.1f', V.D_max, V.H_max, V.HD_min, V.HD_max));
elseif isA1
    V = EB.vessel_alt1; hd = st.H_bed / st.D;
    mg = min([(V.q_bearing_max - st.bearing) / 1e3, V.D_max - st.D, hd - V.HD_min, V.HD_max - hd]);
    con = add(con, 'CON-15a', st.bearing, V.q_bearing_max, mg + tol, true, sprintf('Alt-1: bearing ≤ %.0f kPa, D ≤ %.1f m, %.2f ≤ H_bed/D ≤ %.2f', V.q_bearing_max / 1e3, V.D_max, V.HD_min, V.HD_max));
end
mot = 1; if any(isnan(m.motor_kW)), mot = -1; end
con = add(con, 'CON-15b', m.motor_kW, NaN, mot, true, 'installed motor ≥ SF × governing shaft power (IEC step exists)');
rr = 1; if isfield(aux, 'r'), rr = aux.r; end                  % CON-15c is the CALC-11 design criterion: at design flow
dpd = m.dp_hx / rr ^ 2;
con = add(con, 'CON-15c', dpd, EB.hx.dp_storage_max, EB.hx.dp_storage_max - dpd + tol, true, 'E-201 storage-side ΔP ≤ 0.5 bar at design flow (CALC-11 design criterion; off-design flow ratios are covered by the pump head, CON-08/15b)');
con = add(con, 'CON-16', m.margin_PAHH, 0, m.margin_PAHH + 1e3, isB, 'PAHH = p_cushion + 1.3 bar ≤ PSV 26.0 bar(a) − 1.5 bar (Base)');
pd = EB.vessel_base.P_design_g;
con = add(con, 'CON-16b', m.p_bottom_g, pd, pd - m.p_bottom_g, isB, 'bottom operating pressure ≤ 25 bar(g) design (Base)');
end

function con = add(con, id, v, lim, mg, app, note)
con(end + 1) = struct('id', id, 'value', v, 'limit', lim, 'margin', mg, 'ok', ~(mg < 0) || ~app, 'applicable', logical(app), 'note', note);
end
