function out = p23_sandia_engine()
%P23_SANDIA_ENGINE  P23b validation: the ENGINE heat-loss functions (thermal.surface, thermal.h_conv, thermal.foundation)
% applied to the Sandia 2.3 MWh thermocline tank of SRC-06 as described in CALC-08 §6 (dimensions as read in P05, VERIFY):
% D 3.0 m x H 6.1 m, 0.23 m fibreglass on the shell, 0.20 m calcium silicate on the roof, salt ≈ 340 °C (290–390 °C),
% ambient 20 °C, wind 2 m/s. Reported: ≈ 20 kW measured over 41 h, 12 kW predicted by the authors.
% The engine has no fibreglass or calcium-silicate k(T); the SRC-45 mineral-wool k(T) is used as a proxy and scaled
% (k multiplier 1.0, 1.25, 1.5) as a material sensitivity. The floor uses the engine foundation model with the
% project Alt-1 foundation basis (proxy; the Sandia foundation was not accessed).
here = fileparts(mfilename('fullpath')); root = fullfile(here, '..', '..', '05_matlab');
addpath(root); ctx = START_HERE(); ws = warning('off', 'all');
cfg = input_validation('case_B.json', ctx); props = property_models(cfg, ctx); warning(ws);
EB = io.read_model('equipment_basis.json', ctx); HL = EB.heat_loss;
Ti = 340 + 273.15; Ta = 20 + 273.15; wind = 2.0; D = 3.0; H = 6.1;
shell = struct('name', 'shell', 'geo', 'cyl', 'kind', 'vcyl', 'Do', D, 'L', H, 'Ln', H, 'A', NaN, 'Lf', NaN);
roof = struct('name', 'roof', 'geo', 'pl', 'kind', 'hup', 'Do', NaN, 'L', NaN, 'Ln', D / 4, 'A', pi * D ^ 2 / 4, 'Lf', D);
ks = [1.0 1.25 1.5]; rows = zeros(numel(ks), 6);
for i = 1:numel(ks)
    s = thermal.surface(Ti, Ta, shell, 0.23, wind, HL, props, ks(i));
    r = thermal.surface(Ti, Ta, roof, 0.20, wind, HL, props, ks(i));
    f = thermal.foundation(Ti, D, HL, Ta);
    rows(i, :) = [ks(i), s.Q, r.Q, f.Q, s.Q + r.Q, s.Q + r.Q + f.Q];
end
fid = fopen(fullfile(here, 'p23_sandia_engine.csv'), 'w');
fprintf(fid, 'k_multiplier,Q_shell_W,Q_roof_W,Q_floor_proxy_W,Q_walls_roof_W,Q_total_with_floor_W,ratio_to_measured_20kW,ratio_to_predicted_12kW\n');
for i = 1:size(rows, 1)
    fprintf(fid, '%.2f,%.1f,%.1f,%.1f,%.1f,%.1f,%.4f,%.4f\n', rows(i, :), rows(i, 6) / 20e3, rows(i, 6) / 12e3);
end
fclose(fid);
disp(rows); out = rows;
end
