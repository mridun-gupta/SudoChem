function T = Tgas(M, st)
%CYCLE.TGAS  Gas-space temperature: hot zone (Base, Alt-1), cold zone (variant), or TK-302 fixed T (Alt-2).
switch M.gas
    case 'hot',  T = st.Th;
    case 'cold', T = st.Tc;
    otherwise,   T = M.T_tk;
end
end
