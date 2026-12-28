function vc = vent_condenser(conf, cy, props, AX, p_gas)
%AUXEQ.VENT_CONDENSER  Screening of vent condenser M4 (CALC-10 report §M4): vent gas cooled to
%   T_cond = max T_cold (cycle) + VC_dT; non-condensable N2 leaves saturated with vapour,
%   y = p_v(T_cond)/p; vapour still vented mv_out = n_N2·y/(1−y)·M_v; recovered = m_V702v − mv_out;
%   Q_rec = recovered × (h_vap(T̄_hot) − h_liq(T_cond)). Base: water/steam; Alt-1: T66 (Δh_vap A-112).
%   Per cycle quantities [kg, J]. Not applicable to Alt-2 (vent via TK-302, no condenser in the design).
a = cy.acc; Tcd = cy.Tc_range(2) + AX.VC_dT; Thm = mean(cy.Th_range);
switch conf
    case 'Base'
        ps = props.water.psat(Tcd); y = ps / p_gas;
        mv_out = a.m_V702N / AX.M_N2 * y / (1 - y) * AX.M_H2O;
        sv = ptab.ui(props.sat, Thm); hg = sv(3);
        hl = props.water.state(Tcd, p_gas); hl = hl(2);
        rec = a.m_V702v - mv_out; Q = rec * (hg - hl);
    case 'Alt-1'
        y = props.t66.pv(Tcd) / p_gas;
        mv_out = a.m_V702N / AX.M_N2 * y / (1 - y) * AX.M_T66_VC;
        o = props.mat.T66; h1 = ptab.ui(o, Thm); h0 = ptab.ui(o, Tcd);
        rec = a.m_V702v - mv_out; Q = rec * (h1(1) + props.t66.dh_vap - h0(1));
    otherwise
        vc = struct('applicable', false, 'T_cond', NaN, 'mv_out', 0, 'recovered', 0, 'Q_rec', 0); return;
end
vc = struct('applicable', true, 'T_cond', Tcd, 'y_out', y, 'mv_out', mv_out, 'recovered', rec, 'Q_rec', Q);
end
