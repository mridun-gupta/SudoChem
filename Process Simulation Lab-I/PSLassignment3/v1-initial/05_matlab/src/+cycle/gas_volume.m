function V = gas_volume(M, st)
%CYCLE.GAS_VOLUME  Gas-space volume [m3] from the zone inventories (EQ-V02, EQ-V07; CALC-10 gas_volume).
%   Base: V_total - Mh/rho(Th) - Mc/rho(Tc).  Alt-1: V_shell - V_solid - V_oil.
%   Alt-2: V_tk - (f_tk V_inv + (V_oil - V_oil,ref)) with V_oil,ref at T_oil_ref.
if M.water
    a = ptab.ui(M.F, st.Th); b = ptab.ui(M.F, st.Tc);
    V = M.Vtot - st.Mh / a(3) - st.Mc / b(3);
    return;
end
a = ptab.ui(M.F, st.Th); b = ptab.ui(M.F, st.Tc);
Vo = st.Mh * M.w_oil / a(3) + st.Mc * M.w_oil / b(3);
if strcmp(M.cn, 'Alt-1')
    V = M.V_shell - M.V_solid - Vo;
else
    Vo_cold = M.M_store * M.w_oil / M.rho_oil_ref;
    V = M.V_tk - (M.tk_frac * M.V_inv + (Vo - Vo_cold));
end
end
