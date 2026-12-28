function e = e701(conf, cy, vc, props, AX)
%AUXEQ.E701  Vent condenser E-701 screening area (CALC-11 §4; U from SRC-54 typical ranges, lower bounds):
%   Base : Q_avg = Q_rec/t_charge; Q_des = factor·Q_avg; coolant 1 kg/s at T_cold,max; LMTD counterflow;
%          A_inst = area_factor·Q_des/(U·LMTD), U 500 W/m²K (vapour with non-condensables – water)
%   Alt-1: duty = vapour condensation + sensible cooling of vapour and N2; Q_des = max(Q_min, 3·Q_avg);
%          U 20 W/m²K (gas cooler, gas-film controlled). Alt-2: not applicable.
tw = AX.charge_window_VC;
switch conf
    case 'Base'
        Th = cy.Th_range(2); Tc = cy.Tc_range(2);
        Qa = vc.Q_rec / tw; Qd = AX.E701_design_factor * Qa;
        y = props.water.transport(Tc, AX.p_cool); Tco = Tc + Qd / (AX.E701_m_cool * y(1));
        Tvo = vc.T_cond; L = hx.lmtd(Th - Tco, Tvo - Tc);
        e = struct('applicable', true, 'Q_avg', Qa, 'Q_des', Qd, 'U', AX.E701_U_base, 'LMTD', L, 'A_req', Qd / (AX.E701_U_base * L), ...
                   'A_inst', AX.E701_area_factor_base * Qd / (AX.E701_U_base * L), 'T_vin', Th, 'T_vout', Tvo, 'T_cin', Tc, 'T_cout', Tco, ...
                   'cond', vc.recovered, 'vent_after', vc.mv_out);
    case 'Alt-1'
        Th = cy.Th_range(2); Tc = cy.Tc_range(2); Tvo = vc.T_cond;
        po = hx.fprops(props, 'oil', 0.5 * (Th + Tvo), 1e5); cp = po.cp;
        E1 = cy.acc.m_V702v * (AX.dh_vap_T66_E701 + cp * (Th - Tvo)) + cy.acc.m_V702N * AX.cp_N2_E701 * (Th - Tvo);
        Qa = E1 / tw; Qd = max(AX.E701_Qmin_alt, AX.E701_alt_factor * Qa);
        Tco = Tc + AX.dT_cool_alt; L = hx.lmtd(Th - Tco, Tvo - Tc);
        e = struct('applicable', true, 'Q_avg', Qa, 'Q_des', Qd, 'U', AX.E701_U_alt, 'LMTD', L, 'A_req', Qd / (AX.E701_U_alt * L), ...
                   'A_inst', AX.E701_area_factor_alt * Qd / (AX.E701_U_alt * L), 'T_vin', Th, 'T_vout', Tvo, 'T_cin', Tc, 'T_cout', Tco, ...
                   'cond', vc.recovered, 'vent_after', vc.mv_out);
    otherwise
        e = struct('applicable', false, 'Q_avg', 0, 'Q_des', 0, 'A_inst', 0, 'cond', 0, 'vent_after', 0);
end
end
