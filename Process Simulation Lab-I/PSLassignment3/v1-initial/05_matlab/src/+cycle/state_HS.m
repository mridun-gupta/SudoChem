function [H, S, mN, mv, Vg] = state_HS(M, st)
%CYCLE.STATE_HS  Enthalpy [J] and entropy [J/K] of the storage CV (zones + gas space) for state st.
Tg = cycle.Tgas(M, st); Vg = cycle.gas_volume(M, st);
[mN, mv, Hg, Sg] = cycle.gas_state(M, Tg, Vg);
a = ptab.ui(M.S, st.Th); b = ptab.ui(M.S, st.Tc);
H = st.Mh * a(1) + st.Mc * b(1) + Hg;
S = st.Mh * a(2) + st.Mc * b(2) + Sg;
end
