function p = pv(H, name, T)
%HYDRAULICS.PV  Vapour pressure for NPSHa (CALC-09 pv()). T in K. Water: saturation table.
%   Oil: ln p–1/T between SRC-03 rows; at or below T_pv_clamp (149 °C) the 149 °C row value (380 Pa) is used —
%   conservative (overstates p_v at low T) and flagged (DR in P19 register).
if strcmp(name, 'water')
    p = H.props.water.psat(T);
elseif T <= H.hy.T_pv_clamp
    p = H.props.t66.pv(H.hy.T_pv_clamp);
else
    p = H.props.t66.pv(T);
end
end
