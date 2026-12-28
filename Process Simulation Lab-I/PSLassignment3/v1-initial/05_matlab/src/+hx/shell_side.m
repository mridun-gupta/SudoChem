function s = shell_side(props, m, fl, Tm, p, Ds, B, pitch, d_o, L)
%HX.SHELL_SIDE  Shell side by Kern (1950): h = 0.36 (k/De) Re^0.55 Pr^(1/3); ΔP = f Gs² Ds (Nb+1)/(2 ρ De),
%   f = exp(0.576 − 0.19 ln Re); triangular pitch De = 1.10/do (p_t² − 0.907 do²). valid: 2e3 ≤ Re ≤ 1e6.
%   Kern is a simplified method (±25 %, U-37).
pr = hx.fprops(props, fl, Tm, p);
As = (pitch - d_o) * Ds * B / pitch; De = 1.10 / d_o * (pitch ^ 2 - 0.907 * d_o ^ 2);
Gs = m / As; Re = Gs * De / pr.mu; Pr = pr.mu * pr.cp / pr.k;
s = pr; s.As = As; s.De = De; s.Gs = Gs; s.u = Gs / pr.rho; s.Re = Re; s.Pr = Pr;
s.h = 0.36 * pr.k / De * Re ^ 0.55 * Pr ^ (1 / 3);
s.Nb = max(floor(L / B) - 1, 1);
s.f = exp(0.576 - 0.19 * log(Re));
s.dP = s.f * Gs ^ 2 * Ds * (s.Nb + 1) / (2 * pr.rho * De);
s.valid = Re >= 2e3 && Re <= 1e6;
end
