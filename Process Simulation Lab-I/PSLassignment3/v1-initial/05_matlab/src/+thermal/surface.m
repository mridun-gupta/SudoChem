function r = surface(Ti, Ta, s, t_ins, wind, HL, props, kscale)
%THERMAL.SURFACE  Converged outer surface temperature and heat loss of one insulated surface (CALC-08 surface()).
%   Conduction through insulation with k at the layer mean temperature (props.ins.k), cylinder or plane wall;
%   outer convection (thermal.h_conv) + grey radiation to T_sur (sky T_amb − ΔT_sky for upward faces).
%   Ts from f(Ts) = q_cond − q_out = 0 on [T_sur − 5 K, Ti] by fzero (bracketed; TolX 1e-10).
%   Ti, Ta in K. s: struct geo ('cyl'|'pl'), kind, Do, L, Ln, A, Lf. HL: heat_loss basis (eps_clad, dT_sky).
% OUTPUT r: Q [W], Ts [K], resid (relative), h, hr, Rins, Aout, k, Ra, Re, out_of_range
if nargin < 8, kscale = 1; end
SIG = 5.670374419e-8;
eps = HL.eps_clad;
if strcmp(s.kind, 'hup'), Tsur = Ta - HL.dT_sky; else, Tsur = Ta; end
P = struct('Ti', Ti, 'Ta', Ta, 's', s, 't_ins', t_ins, 'wind', wind, 'eps', eps, 'Tsur', Tsur, 'kscale', kscale);
f = @(Ts) parts(Ts, P, props);
lo = Tsur - 5; hi = Ti;
if f(lo) * f(hi) > 0
    error('ENERGY025:equipment_sizing:noBracket', 'surface(): no sign change on [%.3f, %.3f] K for %s.', lo, hi, s.kind);
end
Ts = fzero(f, [lo hi], optimset('TolX', 1e-10));
[~, qc, qo, h, d, Rins, Aout, km] = parts(Ts, P, props);
hr = eps * SIG * (Ts ^ 2 + Tsur ^ 2) * (Ts + Tsur);
r = struct('Q', qc, 'Ts', Ts, 'resid', abs(qc - qo) / max(qc, 1e-9), 'h', h, 'hr', hr, 'Rins', Rins, 'Aout', Aout, 'k', km, ...
           'Ra', d.Ra, 'Re', d.Re, 'out_of_range', d.out_of_range);
end

function [fv, qc, qo, h, d, Rins, Aout, km] = parts(Ts, P, props)
SIG = 5.670374419e-8; s = P.s;
km = P.kscale * props.ins.k(0.5 * (P.Ti + Ts));
if strcmp(s.geo, 'cyl')
    r1 = s.Do / 2; r2 = r1 + P.t_ins;
    Rins = log(r2 / r1) / (2 * pi * km * s.L); Aout = 2 * pi * r2 * s.L; Dout = 2 * r2;
else
    Rins = P.t_ins / (km * s.A); Aout = s.A; Dout = NaN;
end
if any(strcmp(s.kind, {'vcyl', 'hcyl'})), Lf = Dout; else, Lf = s.Lf; end
if strcmp(s.kind, 'hcyl'), Ln = Dout; else, Ln = s.Ln; end
[h, d] = thermal.h_conv(s.kind, Ts, P.Ta, Ln, Lf, P.wind, props);
qc = (P.Ti - Ts) / Rins;
qo = h * Aout * (Ts - P.Ta) + P.eps * SIG * Aout * (Ts ^ 4 - P.Tsur ^ 4);
fv = qc - qo;
end
