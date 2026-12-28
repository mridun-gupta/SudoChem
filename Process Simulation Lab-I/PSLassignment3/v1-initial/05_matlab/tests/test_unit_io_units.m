function tests = test_unit_io_units(ctx)
%TEST_UNIT_IO_UNITS  Unit tests for +units and +io (UT-UN-01/02, UT-IO-01/02). Category 'unit'.
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
tests(end + 1) = mk('UT-UN-01', @() t_units_roundtrip());
tests(end + 1) = mk('UT-UN-02', @() t_units_errors());
tests(end + 1) = mk('UT-IO-01', @() t_csv(ctx));
tests(end + 1) = mk('UT-IO-02', @() t_find(ctx));
tests(end + 1) = mk('UT-IO-03', @() t_hash(ctx));
end

function t = mk(n, f)
t = struct('name', n, 'fn', f, 'category', 'unit', 'platform', 'any');
end

function t_units_roundtrip()
tf.assert_close(units.to_si(27, 'degC'), 300.15, 1e-12, 'abs', 'degC');
tf.assert_close(units.to_si(5, 'delta_degC'), 5, 0, 'abs', 'delta_degC');
tf.assert_close(units.to_si(15, 'bar_a'), 1.5e6, 0, 'abs', 'bar_a');
tf.assert_close(units.to_si(25, 'bar_g'), 2.5e6, 0, 'abs', 'bar_g');
tf.assert_close(units.to_si(16, 'MWh'), 5.76e10, 0, 'abs', 'MWh');
tf.assert_close(units.to_si(1, 'kWh'), 3.6e6, 0, 'abs', 'kWh');
tf.assert_close(units.to_si(36, 'm3/h'), 0.01, 1e-15, 'abs', 'm3/h');
tf.assert_close(units.to_si(325, 'mm'), 0.325, 1e-15, 'abs', 'mm');
tf.assert_close(units.to_si(8, 'h'), 28800, 0, 'abs', 'h');
tf.assert_close(units.to_si(2, 'kW'), 2000, 0, 'abs', 'kW');
end

function t_units_errors()
tf.assert_error(@() units.to_si(1, 'furlong'), 'ENERGY025:units:unknownUnit');
tf.assert_error(@() units.to_si(5, 'degC', 'temperature difference'), 'ENERGY025:units:kindMismatch');
tf.assert_error(@() units.to_si(5, 'bar_a', 'temperature'), 'ENERGY025:units:kindMismatch');
[v, k] = units.to_si(5, 'K', 'temperature difference');   % K is valid for a difference
tf.assert_true(v == 5 && strcmp(k, 'temperature'), 'K as temperature difference');
end

function t_csv(ctx)
T = io.read_csv_table(fullfile(ctx.root, 'data', 'tables', 'water_sat.csv'), ...
    struct('format', 'wide', 'required', {{'T_K', 'Psat'}}, 'units', {{'K', 'Pa'}}));
tf.assert_true(size(T.data, 2) == 5 && size(T.data, 1) > 2000 && isfield(T.meta, 'source_id'), 'wide table structure');
L = io.read_csv_table(fullfile(ctx.root, 'data', 'src', 'therminol66_manufacturer.csv'), struct('format', 'long'));
tf.assert_true(numel(L.rows) == 59, 'T66 rows');
r = L.rows(strcmp({L.rows.quantity}, 'T66_rho'));
tf.assert_true(strcmp(r(1).data_type, 'manufacturer (typical, not guaranteed)'), 'quoted field with comma parsed');
end

function t_find(ctx)
p = io.find_input('case_A.json', 'config', ctx);
tf.assert_true(strcmp(p, fullfile(ctx.root, 'config', 'case_A.json')), 'exact name in configured dir');
p2 = io.find_input(fullfile(ctx.root, 'config', 'case_B.json'), 'config', ctx);
tf.assert_true(exist(p2, 'file') == 2, 'explicit absolute path');
tf.assert_error(@() io.find_input('nope.json', 'config', ctx), 'ENERGY025:io:notFound');
% ambiguous: two configured dirs holding the same name
d1 = tempname; d2 = tempname; mkdir(d1); mkdir(d2);
fclose(fopen(fullfile(d1, 'x.csv'), 'w')); fclose(fopen(fullfile(d2, 'x.csv'), 'w'));
c2 = ctx; c2.dirs.tmpk = {d1, d2};
tf.assert_error(@() io.find_input('x.csv', 'tmpk', c2), 'ENERGY025:io:ambiguousInput');
delete(fullfile(d1, 'x.csv')); delete(fullfile(d2, 'x.csv')); rmdir(d1); rmdir(d2);
end

function t_hash(ctx)
% manifest hash of water_sat.csv must equal the recomputed hash
txt = fileread(fullfile(ctx.root, 'data', 'manifest.csv'));
m = regexp(txt, 'data/tables/water_sat.csv,[^\n]*?([0-9a-f]{64})', 'tokens', 'once');
h = io.file_hash(fullfile(ctx.root, 'data', 'tables', 'water_sat.csv'));
tf.assert_true(strcmp(h, m{1}), 'SHA-256 equals manifest');
end
