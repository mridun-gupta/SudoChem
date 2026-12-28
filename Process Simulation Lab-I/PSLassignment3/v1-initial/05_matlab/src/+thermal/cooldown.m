function cd = cooldown(G, t_ins, Ta, HL, props, thresholds)
%THERMAL.COOLDOWN  Lumped cool-down of one storage unit with no input (CALC-08 §6):
%   C dT/dt = −Q_unit(T), Q_unit from case_loss on 25 nodes T_a + 1 K … T_hot (linear interpolation; linear to zero
%   below T_a + 1 K). Integrated with ode45 (RelTol 1e-8, AbsTol 1e-6) over 3 years. Temperatures in K.
% OUTPUTS dT16, dT72 [K]; E16_frac (energy lost in 16 h / E_nom); t_cross [s] for each threshold (Inf = not reached).
Tg = linspace(Ta + 1, G.Ti, 25);
Qg = zeros(size(Tg));
for i = 1:numel(Tg)
    r = thermal.case_loss(G, t_ins, Ta, HL.wind, HL, props, Tg(i)); Qg(i) = r.Qunit;
end
Qf = @(T) (T > Ta + 1) .* interp1(Tg, Qg, min(max(T, Tg(1)), Tg(end))) + (T <= Ta + 1) .* Qg(1) .* (T - Ta);
tend = 3 * 365 * 86400;
tt = [0, 16 * 3600, 72 * 3600, linspace(4 * 86400, tend, 4000)];
tt = unique([tt, (0:3600:30 * 86400)]);
opt = odeset('RelTol', 1e-8, 'AbsTol', 1e-6);
[t, T] = ode45(@(t, y) -Qf(y) / G.C, tt, G.Ti, opt);
T16 = interp1(t, T, 16 * 3600); T72 = interp1(t, T, 72 * 3600);
cd = struct('dT16', G.Ti - T16, 'dT72', G.Ti - T72, 'E16_frac', G.C * (G.Ti - T16) * G.N / G.E_nom, ...
            'thresholds', thresholds, 't_cross', inf(size(thresholds)), 'C', G.C, 'Ta', Ta);
for j = 1:numel(thresholds)
    k = find(T <= thresholds(j), 1);
    if thresholds(j) > Ta && ~isempty(k) && k > 1
        cd.t_cross(j) = interp1(T(k - 1:k), t(k - 1:k), thresholds(j));
    end
end
cd.t = t; cd.T = T;
end
