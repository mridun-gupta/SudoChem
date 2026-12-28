function [mN, mv, H, S, g] = gas_state(M, Tg, Vg)
%CYCLE.GAS_STATE  N2 and condensable-vapour masses [kg], enthalpy [J] and entropy [J/K] in the gas space.
%   g = [pv pN hv sv rv hN sN rN] at Tg (gas table, controlled total pressure M.p; EQ-V07).
g = ptab.ui(M.GT, Tg);
mv = g(5) * Vg; mN = g(8) * Vg;
H = mN * g(6) + mv * g(3); S = mN * g(7) + mv * g(4);
end
