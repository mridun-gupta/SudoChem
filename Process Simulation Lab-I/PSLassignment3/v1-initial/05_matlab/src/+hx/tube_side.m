function t = tube_side(props, m, fl, Tm, p, Nt, Np, di, L)
%HX.TUBE_SIDE  Tube-side film coefficient (Gnielinski with Petukhov f) and ΔP = Np (f L/di + 4) ρv²/2 (A-118).
%   valid flag: 3000 ≤ Re ≤ 5e6 and 0.5 ≤ Pr ≤ 2000 (Gnielinski range, SR-5).
pr = hx.fprops(props, fl, Tm, p); A1 = pi / 4 * di ^ 2;
v = m / (pr.rho * A1 * Nt / Np); Re = pr.rho * v * di / pr.mu; Pr = pr.mu * pr.cp / pr.k;
f = (0.790 * log(Re) - 1.64) ^ -2;
Nu = (f / 8) * (Re - 1000) * Pr / (1 + 12.7 * sqrt(f / 8) * (Pr ^ (2 / 3) - 1));
t = pr; t.v = v; t.Re = Re; t.Pr = Pr; t.f = f; t.Nu = Nu; t.h = Nu * pr.k / di;
t.dP = Np * (f * L / di + 4.0) * pr.rho * v ^ 2 / 2;
t.valid = Re >= 3000 && Re <= 5e6 && Pr >= 0.5 && Pr <= 2000;
end
