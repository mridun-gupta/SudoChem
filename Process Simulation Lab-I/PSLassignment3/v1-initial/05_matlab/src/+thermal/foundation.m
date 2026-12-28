function r = foundation(Tfl, D, HL, Tg)
%THERMAL.FOUNDATION  Floor loss through an insulating layer into soil (CALC-08 EQ-L09): layer R1 = t/(k A),
%   soil spreading resistance of a disk on a semi-infinite medium Rs = 1/(2 D k_soil). Temperatures in K.
%   Tg: ground temperature (CALC-08 uses 27 °C; the cycle loss tables use the ambient, as CALC-10).
A = pi * D ^ 2 / 4;
R1 = HL.T_found / (HL.k_found * A); Rs = 1 / (2 * D * HL.k_soil);
Q = (Tfl - Tg) / (R1 + Rs);
r = struct('Q', Q, 'T_if', Tg + Q * Rs, 'R1', R1, 'Rs', Rs);
end
