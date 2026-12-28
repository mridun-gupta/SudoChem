function [h, d] = h_conv(kind, Ts, Ta, Lnat, Lforce, wind, props)
%THERMAL.H_CONV  External convection coefficient (CALC-08 EQ-L04…L08). Temperatures in K.
%   kind: 'vcyl' | 'vplate' | 'hup' | 'hdown' | 'hcyl'. Natural: Churchill–Chu (vertical; horizontal cylinder),
%   hot-up plate 0.54 Ra^1/4 (Ra < 1e7) / 0.15 Ra^1/3, hot-down 0.52 Ra^1/5. Forced: Churchill–Bernstein (cylinders),
%   flat plate laminar/turbulent. Mixed: (hN^3 + hF^3)^(1/3). Air at site pressure (props.air_site), film temperature.
%   d: Ra, Re, hN, hF, range flags (out-of-range is reported, not hidden: SR-5).
g = 9.80665;
Tf = 0.5 * (Ts + Ta);
a = ptab.ui(props.air_site, Tf); rho = a(1); mu = a(2); k = a(3); cp = a(4);
nu = mu / rho; al = k / (rho * cp); Pr = cp * mu / k;
dT = abs(Ts - Ta); beta = 1 / Tf;
if dT > 1e-6, Ra = g * beta * dT * Lnat ^ 3 / (nu * al); else, Ra = 0; end
out = false;
switch kind
    case {'vcyl', 'vplate'}
        NuN = (0.825 + 0.387 * Ra ^ (1 / 6) / (1 + (0.492 / Pr) ^ (9 / 16)) ^ (8 / 27)) ^ 2;
    case 'hcyl'
        NuN = (0.60 + 0.387 * Ra ^ (1 / 6) / (1 + (0.559 / Pr) ^ (9 / 16)) ^ (8 / 27)) ^ 2;
        out = Ra > 1e12;
    case 'hup'
        if Ra < 1e7, NuN = 0.54 * Ra ^ 0.25; else, NuN = 0.15 * Ra ^ (1 / 3); end
        out = Ra > 1e11 || (Ra > 0 && Ra < 1e4);
    case 'hdown'
        NuN = 0.52 * Ra ^ 0.2;
        out = Ra > 1e9 || (Ra > 0 && Ra < 1e4);
    otherwise
        error('ENERGY025:equipment_sizing:badKind', 'h_conv: unknown surface kind %s.', kind);
end
hN = NuN * k / Lnat;
Re = 0; hF = 0;
if wind > 0
    Re = wind * Lforce / nu;
    if any(strcmp(kind, {'vcyl', 'hcyl'}))
        NuF = 0.3 + 0.62 * Re ^ 0.5 * Pr ^ (1 / 3) / (1 + (0.4 / Pr) ^ (2 / 3)) ^ 0.25 * (1 + (Re / 282000) ^ 0.625) ^ 0.8;
    else
        if Re < 5e5, NuF = 0.664 * Re ^ 0.5 * Pr ^ (1 / 3); else, NuF = (0.037 * Re ^ 0.8 - 871) * Pr ^ (1 / 3); end
        out = out || Re > 1e8;
    end
    hF = NuF * k / Lforce;
    h = (hN ^ 3 + hF ^ 3) ^ (1 / 3);
else
    h = hN;
end
d = struct('Ra', Ra, 'Re', Re, 'hN', hN, 'hF', hF, 'out_of_range', out);
end
