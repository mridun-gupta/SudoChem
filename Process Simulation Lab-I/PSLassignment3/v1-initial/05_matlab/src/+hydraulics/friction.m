function [f, f_check, regime, code] = friction(Re, rr)
%HYDRAULICS.FRICTION  Darcy friction factor with explicit regime checks (CALC-09):
%   Re < 2300        laminar 64/Re                                  (code 0)
%   2300 ≤ Re < 4000 Churchill (1977) all-regime, TRANSITIONAL flag  (code 1; check value Haaland at Re 4000)
%   Re ≥ 4000        Colebrook–White by Newton iteration (|Δx| < 1e-12), Haaland as independent check (code 2)
%   rr = ε/D. Colebrook/Haaland are not applied below Re 4000 (SR-5).
if Re < 2300
    f = 64 / Re; f_check = f; regime = 'laminar 64/Re'; code = 0;
elseif Re < 4000
    f = churchill(Re, rr); f_check = haaland(4000, rr); regime = 'TRANSITIONAL - Churchill (flag)'; code = 1;
else
    f = colebrook(Re, rr); f_check = haaland(Re, rr); regime = 'turbulent Colebrook (Haaland check)'; code = 2;
end
end

function f = colebrook(Re, rr)
x = 1 / sqrt(0.25 / log10(rr / 3.7 + 5.74 / Re ^ 0.9) ^ 2);
for k = 1:50
    F = x + 2 * log10(rr / 3.7 + 2.51 * x / Re);
    dF = 1 + 2 / log(10) * (2.51 / Re) / (rr / 3.7 + 2.51 * x / Re);
    xn = x - F / dF;
    if abs(xn - x) < 1e-12, x = xn; break; end
    x = xn;
end
f = 1 / x ^ 2;
end

function f = haaland(Re, rr)
f = (-1.8 * log10((rr / 3.7) ^ 1.11 + 6.9 / Re)) ^ -2;
end

function f = churchill(Re, rr)
A = (2.457 * log(1 / ((7 / Re) ^ 0.9 + 0.27 * rr))) ^ 16; B = (37530 / Re) ^ 16;
f = 8 * ((8 / Re) ^ 12 + (A + B) ^ -1.5) ^ (1 / 12);
end
