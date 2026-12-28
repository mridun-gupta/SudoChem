function tests = test_unit_props(ctx)
%TEST_UNIT_PROPS  Unit tests for property_models (UT-PR-01…05). Category 'unit'.
%   Check values come from tests/fixtures/property_checkpoints.csv, written by tools/make_tables.py
%   directly from CoolProp (not from the tables), so the table + interpolation is tested independently.
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
tests(end + 1) = mk('UT-PR-01', @() t_water_n2_sat(ctx));
tests(end + 1) = mk('UT-PR-02', @() t_t66_nodes(ctx));
tests(end + 1) = mk('UT-PR-03', @() t_range(ctx));
tests(end + 1) = mk('UT-PR-04', @() t_integrals(ctx));
tests(end + 1) = mk('UT-PR-05', @() t_vector(ctx));
end

function t = mk(n, f)
t = struct('name', n, 'fn', f, 'category', 'unit', 'platform', 'any');
end

function p = P(ctx)
persistent pp
if isempty(pp)
    cfg = load_cfg(ctx);
    ws = warning('off', 'ENERGY025:property_models:extrapolated');
    pp = property_models(cfg, ctx);
    warning(ws);
end
p = pp;
end

function cfg = load_cfg(ctx)
ws = warning('off', 'ENERGY025:input_validation:assumedData');
cfg = input_validation('case_A.json', ctx);
warning(ws);
end

function t_water_n2_sat(ctx)
p = P(ctx);
txt = fileread(fullfile(ctx.root, 'tests', 'fixtures', 'property_checkpoints.csv'));
L = regexp(txt, '\n', 'split'); L = L(~cellfun(@isempty, L) & ~strncmp(L, '#', 1));
for i = 3:numel(L)
    f = strsplit(L{i}, ','); v = str2double(f(2:end));
    switch f{1}
        case 'water'
            x = p.water.state(v(1), v(2));
            tf.assert_close(x, v(3:5), 1e-5, 'rel', sprintf('water (%g K, %g Pa)', v(1), v(2)));
        case 'n2'
            x = p.n2.state(v(1), v(2));
            tf.assert_close(x, v(3:5), 2e-5, 'rel', sprintf('N2 (%g K, %g Pa)', v(1), v(2)));
        case 'sat'
            x = ptab.ui(p.sat, v(1));
            tf.assert_close(x, v(2:5), 1e-5, 'rel', sprintf('sat (%g K)', v(1)));
    end
end
end

function t_t66_nodes(ctx)
p = P(ctx);
L = io.read_csv_table(fullfile(ctx.root, 'data', 'src', 'therminol66_manufacturer.csv'), struct('format', 'long'));
q = {'T66_cp', 'cp'; 'T66_rho', 'rho'; 'T66_pv', 'pv'; 'T66_mu', 'mu'; 'T66_k', 'k'};
for i = 1:size(q, 1)
    r = L.rows(strcmp({L.rows.quantity}, q{i, 1}));
    for j = 1:numel(r)
        T = str2double(r(j).T_K); v = str2double(r(j).value);
        tf.assert_close(p.t66.(q{i, 2})(T), v, 1e-12, 'rel', [q{i, 1} ' node']);
    end
end
end

function t_range(ctx)
p = P(ctx);
tf.assert_error(@() p.water.state(510, 3e6), 'ENERGY025:property_models:outOfRange');            % above table
tf.assert_error(@() p.water.state(483.15, 1.5e6), 'ENERGY025:property_models:outOfRange');       % vapour (p < psat)
tf.assert_error(@() p.t66.cp(650), 'ENERGY025:property_models:outOfRange');
tf.assert_error(@() p.t66.pv(400), 'ENERGY025:property_models:outOfRange');                      % below first p_v row
tf.assert_error(@() p.n2.state(700, 1e5), 'ENERGY025:property_models:outOfRange');
tf.assert_error(@() ptab.ui(p.sat, 360), 'ENERGY025:property_models:outOfRange');
end

function t_integrals(ctx)
p = P(ctx);
% h(T0) = s(T0) = 0 for materials; trapezoid integral of piecewise-linear cp
for m = {'T66', 'quartzite', 'concrete', 'steel'}
    x = ptab.ui(p.mat.(m{1}), p.T0);
    tf.assert_close(x, [0 0], 1e-9, 'abs', [m{1} ' reference']);
end
% steel: h = cp (T - T0) exactly, s = cp ln(T/T0)
x = ptab.ui(p.mat.steel, 500);
tf.assert_close(x, [500 * (500 - p.T0), 500 * log(500 / p.T0)], 1e-5, 'rel', 'steel h, s');
% T66 between nodes 422.15 and 433.15: cp linear, analytic integral
a = ptab.ui(p.mat.T66, 433.15); b = ptab.ui(p.mat.T66, 422.15);
tf.assert_close(a(1) - b(1), 0.5 * (2010 + 2050) * 11, 1e-6, 'rel', 'T66 Δh between SRC-03 rows');
% composite = mass-weighted
c = p.composite(struct('material', {'quartzite', 'T66'}, 'mass_kg', {3, 1}));
q = ptab.ui(p.mat.quartzite, 550); o = ptab.ui(p.mat.T66, 550); y = ptab.ui(c, 550);
tf.assert_close(y, 0.75 * q + 0.25 * o, 1e-12, 'rel', 'composite');
% water at fixed p table equals point function
t = p.water.at_p(2.3e6); y = ptab.ui(t, 450.0); z = p.water.state(450.0, 2.3e6);
tf.assert_close(y(1:3), z([2 3 1]), 1e-12, 'rel', 'at_p table vs state');
% inverse
T = ptab.uinv(t, 1, y(1)); tf.assert_close(T, 450.0, 1e-9, 'abs', 'inverse T(h)');
end

function t_vector(ctx)
p = P(ctx);
T = (300:10:600)';
c = p.t66.cp(T); tf.assert_true(isequal(size(c), size(T)) && all(diff(c) > 0), 'T66 cp vectorised, increasing');
x = p.water.state([300; 350; 400], 1.5e6); tf.assert_true(isequal(size(x), [3 3]), 'water vectorised');
end
