function r = seg_dp(H, s, mdot, T)
%HYDRAULICS.SEG_DP  Pressure change of one line segment (CALC-09 seg_dp): Darcy–Weisbach friction
%   Δp_f = f (L/D) ρv²/2, minor Δp_m = ΣK ρv²/2 (3-K), static Δp_z = ρ g Δz. mdot is the circuit flow; the
%   segment carries share·mdot. T in K (default the segment design temperature). These are LINE pressure losses,
%   not vessel pressure (SR-4).
if nargin < 4 || isempty(T), T = s.T; end
g = 9.80665;
[rho, mu, src] = hydraulics.fluid(H, s.fluid, T);
D = s.ID; A = pi * D ^ 2 / 4;
m = mdot * s.share; v = m / (rho * A); Re = max(rho * v * D / mu, 1e-9);
[f, fh, reg, code] = hydraulics.friction(Re, H.hy.roughness / D);
dpf = f * s.L / D * rho * v ^ 2 / 2;
K = hydraulics.kfit(s.fittings, Re, D, H.HN);
if isfield(H, 'scale'), K = K * H.scale.K; end            % P20 sensitivity: fitting-K multiplier (U-48)
dpm = K * rho * v ^ 2 / 2;
r = struct('v', v, 'Re', Re, 'f', f, 'f_check', fh, 'regime', reg, 'regime_code', code, 'dpf', dpf, 'dpm', dpm, 'K', K, ...
           'dps', rho * g * s.dz, 'rho', rho, 'mu', mu, 'src', src, 'D', D, 'm', m);
end
