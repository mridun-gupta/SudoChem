function v = base_value(anc, key)
%SENS.BASE_VALUE  Anchor (base-case) value of a sensitivity/override key, SI units (NaN if not defined).
cfg = anc.cfg; st = anc.sz.vessel; EB = anc.basis.EB; segs = anc.sz.net.segs;
switch key
    case 'Q_dis', v = cfg.design_basis.Q_dis;
    case 'tau_dis', v = cfg.design_basis.tau_dis;
    case 'f_use', v = cfg.design_basis.f_use;
    case {'T_hot', 'T_cold'}, v = anc.base_metrics.(key);
    case 'T_ret', v = cfg.user.T_supply_in;
    case 'T_cut', v = cfg.user.T_supply_out;
    case 'r_flow', v = 1;
    case 't_ins', v = anc.sz.thermal.t_ins;
    case 'nps_dis', v = segs(strcmp({segs.tag}, 'L-201')).nps;
    case 'T_amb', v = cfg.design_basis.T_amb;
    case 'wind', v = EB.heat_loss.wind;
    case 'p_cushion', v = st.p_op;
    case 'D_ves', v = st.D;
    case 'N_ves', v = st.N;
    case 'HD_bed', v = st.H_bed / st.D;
    case 'eta_pump', v = EB.hydraulics.eta_pump;
    otherwise, v = NaN;
end
end

