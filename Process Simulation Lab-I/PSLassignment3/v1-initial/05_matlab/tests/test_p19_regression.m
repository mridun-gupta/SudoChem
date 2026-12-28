function tests = test_p19_regression(ctx)
%TEST_P19_REGRESSION  Full-chain benchmark regression (P19): every expected_outputs.csv row of Cases A–D
%   (222 rows: P18 energy/material/exergy rows with the COMPUTED equipment interface, plus the 152
%   equipment_sizing / utilities_model / economics rows) via config/benchmark_map.csv and the frozen P16
%   rule. Writes regression_p19_<case>.csv. Category 'regression'.
%   RG-x-P19-FX compares the computed equipment interface with the frozen P18 fixture (OI-69 closure).
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
for c = 'ABCD'
    tests(end + 1) = struct('name', ['RG-' c '-P19'], 'fn', @() t_case(c, ctx), 'category', 'regression', 'platform', 'any'); %#ok<AGROW>
    tests(end + 1) = struct('name', ['RG-' c '-P19-FX'], 'fn', @() t_fixture(c, ctx), 'category', 'regression', 'platform', 'any'); %#ok<AGROW>
end
end

function t_case(c, ctx)
r = tf.get_chain(c, ctx);
own = {'energy_balance', 'material_balance', 'entropy_exergy', 'equipment_sizing', 'utilities_model', 'economics'};
rows = tf.compare_benchmarks(c, r, ctx, own);
if isfield(ctx, 'testOut'), tf.write_rows(fullfile(ctx.testOut, sprintf('regression_p19_%s.csv', c)), rows); end
nf = sum(strcmp({rows.status}, 'FAIL'));
tf.assert_true(~isempty(rows), sprintf('no benchmark rows for case %s', c));
if nf > 0
    bad = rows(strcmp({rows.status}, 'FAIL'));
    error('ENERGY025:tf:benchmarkFail', 'case %s: %d of %d rows FAIL (first: %s model %.8g expected %.8g)', ...
        c, nf, numel(rows), bad(1).ID, bad(1).model, bad(1).expected);
end
fprintf('    case %s: %d/%d rows PASS; max |rel dev| %.2e; HX-D ΔP passes %s kPa\n', c, numel(rows), numel(rows), ...
    max([rows.rel_err]), mat2str(round([r.hx_history.dP_storage]) / 1e3, 6));
end

function t_fixture(c, ctx)
% computed sz vs the frozen P18 fixture: storage, loss tables, lines, hydraulic interface
r = tf.get_chain(c, ctx);
fx = io.read_json(io.find_input(sprintf('sz_case_%s.json', c), 'fixtures', ctx));
sz = r.sz; out = {};
d = @(a, b) abs(a - b) ./ max(abs(b), 1e-12);
f = fieldnames(fx.storage);
for k = 1:numel(f)
    if isnumeric(fx.storage.(f{k})) && isscalar(fx.storage.(f{k}))
        out(end + 1, :) = {['storage.' f{k}], d(sz.storage.(f{k}), fx.storage.(f{k}))}; %#ok<AGROW>
    end
end
for k = 1:numel(fx.loss.surfaces)
    out(end + 1, :) = {['loss.' fx.loss.surfaces(k).name], max(d(sz.loss.surfaces(k).Q_W(:), fx.loss.surfaces(k).Q_W(:)))}; %#ok<AGROW>
end
if ~isempty(fx.loss.foundation.Q_W)
    out(end + 1, :) = {'loss.foundation', max(d(sz.loss.foundation.Q_W(:), fx.loss.foundation.Q_W(:)))};
end
out(end + 1, :) = {'loss.pipe', max(max(d(sz.loss.pipe_W_per_m, fx.loss.pipe_W_per_m)))};
out(end + 1, :) = {'loss.t_ins', d(sz.loss.t_ins_m, fx.loss.t_ins_m)};
out(end + 1, :) = {'lines.L_m', max(d([sz.lines.L_m], [fx.lines.L_m]))};
out(end + 1, :) = {'lines.ID_m', max(d([sz.lines.ID_m], [fx.lines.ID_m]))};
tf.assert_true(isequal({sz.lines.nps}, {fx.lines.nps}), 'line NPS differ from the fixture');
h = fx.hydraulics;
out(end + 1, :) = {'hydraulics.dp_field_a', d(sz.hydraulics.dp_field_a, h.dp_field_a)};
out(end + 1, :) = {'hydraulics.dp_field_b', abs(sz.hydraulics.dp_field_b - h.dp_field_b) / 1e5};
out(end + 1, :) = {'hydraulics.mdot_field_n', d(sz.hydraulics.mdot_field_n, h.mdot_field_n)};
out(end + 1, :) = {'hydraulics.pump_dis.dp_n', d(sz.hydraulics.pump_dis.dp_n, h.pump_dis.dp_n)};
out(end + 1, :) = {'hydraulics.pump_dis.mdot_n', d(sz.hydraulics.pump_dis.mdot_n, h.pump_dis.mdot_n)};
if isfield(h, 'pump_ch')
    out(end + 1, :) = {'hydraulics.pump_ch.dp_fixed', d(sz.hydraulics.pump_ch.dp_fixed, h.pump_ch.dp_fixed)};
    out(end + 1, :) = {'hydraulics.pump_ch.dp_dyn', d(sz.hydraulics.pump_ch.dp_dyn, h.pump_ch.dp_dyn)};
end
if isfield(ctx, 'testOut')
    fid = fopen(fullfile(ctx.testOut, sprintf('fixture_vs_computed_%s.csv', c)), 'w');
    fprintf(fid, 'Item,Max_rel_dev\n');
    for k = 1:size(out, 1), fprintf(fid, '%s,%.6g\n', out{k, 1}, out{k, 2}); end
    fclose(fid);
end
mx = max([out{:, 2}]);
% the fixture carries rounded CALC-09 field Δp (21.29 / 0.30 kPa) and CoolProp air; 1 % covers both
tf.assert_true(mx <= 1e-2, sprintf('computed interface differs from the fixture by %.3g (max)', mx));
fprintf('    case %s: computed interface vs P18 fixture, max rel dev %.2e (%d items)\n', c, mx, size(out, 1));
end
