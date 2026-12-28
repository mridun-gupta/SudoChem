function r = case_loss(G, t_ins, Ta, wind, HL, props, Ti, kscale)
%THERMAL.CASE_LOSS  Standing loss of the storage unit(s) (CALC-08 case_loss): surfaces + thermal-bridge
%   allowance ftb·Σsurfaces + foundation (layer + soil, ground 27 °C; floor at mean of T_hot/T_cold when Ti = T_hot).
%   Temperatures in K. Returns rows (per surface), body, tb, fnd, Qunit, Qtot = N·Qunit [W].
if nargin < 7 || isempty(Ti), Ti = G.Ti; end
if nargin < 8, kscale = 1; end
rows = struct('name', {}, 'Q', {}, 'Ts', {}, 'resid', {}, 'h', {}, 'hr', {}, 'Rins', {}, 'Aout', {}, 'k', {}, 'Ra', {}, 'Re', {}, 'out_of_range', {});
for i = 1:numel(G.surf)
    q = thermal.surface(Ti, Ta, G.surf(i), t_ins, wind, HL, props, kscale);
    q.name = G.surf(i).name;
    rows(i) = orderfields(q, rows);
end
body = sum([rows.Q]); tb = G.ftb * body; fnd = [];
if ~isempty(G.found)
    if Ti == G.Ti, Tfl = 0.5 * (G.Ti + G.Tc); else, Tfl = Ti; end
    fnd = thermal.foundation(Tfl, G.found.D, HL, HL.T_ground);
end
Qunit = body + tb; if ~isempty(fnd), Qunit = Qunit + fnd.Q; end
r = struct('rows', rows, 'body', body, 'tb', tb, 'fnd', fnd, 'Qunit', Qunit, 'Qtot', Qunit * G.N, ...
           'Ts_max', max([rows.Ts]), 'resid_max', max([rows.resid]), 'out_of_range', any([rows.out_of_range]));
r.loss_frac_day = r.Qtot * 86400 / G.E_nom;
end
