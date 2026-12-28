function tests = test_invalid_input(ctx)
%TEST_INVALID_INPUT  Invalid-input tests (IV-01…IV-08, IV-11…IV-13). Category 'invalid input'.
%   Each test perturbs a copy of case_A/B config (or a data file in a temporary copy) and asserts the
%   documented error identifier (Software_Architecture §4).
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
tests(end + 1) = mk('IV-01', @() t_missing(ctx));
tests(end + 1) = mk('IV-02', @() t_unit(ctx));
tests(end + 1) = mk('IV-03', @() t_bounds(ctx));
tests(end + 1) = mk('IV-04', @() t_nan(ctx));
tests(end + 1) = mk('IV-05', @() t_noprov(ctx));
tests(end + 1) = mk('IV-06', @() t_ambiguous(ctx));
tests(end + 1) = mk('IV-08', @() t_phase(ctx));
tests(end + 1) = mk('IV-11', @() t_inconsistent(ctx));
tests(end + 1) = mk('IV-12', @() t_interface(ctx));
tests(end + 1) = mk('IV-13', @() t_param_object(ctx));
end

function t = mk(n, f)
t = struct('name', n, 'fn', f, 'category', 'invalid input', 'platform', 'any');
end

function raw = rawcfg(ctx, c)
raw = io.read_json(fullfile(ctx.root, 'config', ['case_' c '.json']));
end

function v(raw, ctx, id)
ws = warning('off', 'ENERGY025:input_validation:assumedData');
c = onCleanup(@() warning(ws));
tf.assert_error(@() input_validation(raw, ctx), id);
end

function t_missing(ctx)
raw = rawcfg(ctx, 'A'); raw.user = rmfield(raw.user, 'T_supply_in');
v(raw, ctx, 'ENERGY025:input_validation:missingField');
raw = rawcfg(ctx, 'A'); raw = rmfield(raw, 'drives');
v(raw, ctx, 'ENERGY025:input_validation:missingField');
end

function t_unit(ctx)
raw = rawcfg(ctx, 'A'); raw.storage.T_charge_in.unit = 'bar_a';
v(raw, ctx, 'ENERGY025:units:kindMismatch');
raw = rawcfg(ctx, 'A'); raw.storage.dT_internal.unit = 'degC';      % offset unit for a difference
v(raw, ctx, 'ENERGY025:units:kindMismatch');
raw = rawcfg(ctx, 'A'); raw.user.p_user.unit = 'psi';
v(raw, ctx, 'ENERGY025:units:unknownUnit');
end

function t_bounds(ctx)
raw = rawcfg(ctx, 'B'); raw.storage.T_charge_in.value = 620;          % > T66 max bulk 345 °C (618.15 K)
v(raw, ctx, 'ENERGY025:input_validation:outOfBounds');
raw = rawcfg(ctx, 'A'); raw.drives.eta_pump.value = 1.2;
v(raw, ctx, 'ENERGY025:input_validation:outOfBounds');
end

function t_nan(ctx)
d = tempname; mkdir(d);
src = fileread(fullfile(ctx.root, 'data', 'tables', 'water_sat.csv'));
L = regexp(src, '\n', 'split'); L{12} = regexprep(L{12}, ',[^,]*$', ',NaN');
f = fullfile(d, 'bad.csv'); fid = fopen(f, 'w'); fprintf(fid, '%s\n', L{:}); fclose(fid);
tf.assert_error(@() io.read_csv_table(f, struct('format', 'wide')), 'ENERGY025:io:missingValue');
L2 = regexp(src, '\n', 'split'); L2{12} = regexprep(L2{12}, ',[^,]*$', ',');
fid = fopen(f, 'w'); fprintf(fid, '%s\n', L2{:}); fclose(fid);
tf.assert_error(@() io.read_csv_table(f, struct('format', 'wide')), 'ENERGY025:io:missingValue');
delete(f); rmdir(d);
end

function t_noprov(ctx)
d = tempname; mkdir(d);
src = fileread(fullfile(ctx.root, 'data', 'tables', 'water_sat.csv'));
src = regexprep(src, '# source_id:[^\n]*\n', '');
f = fullfile(d, 'noprov.csv'); fid = fopen(f, 'w'); fprintf(fid, '%s', src); fclose(fid);
tf.assert_error(@() io.read_csv_table(f, struct('format', 'wide')), 'ENERGY025:io:noProvenance');
s2 = fileread(fullfile(ctx.root, 'data', 'src', 'thermocline_filler.csv'));
s2 = strrep(s2, ',SRC-28,correlation', ',,correlation');
fid = fopen(f, 'w'); fprintf(fid, '%s', s2); fclose(fid);
tf.assert_error(@() io.read_csv_table(f, struct('format', 'long')), 'ENERGY025:io:noProvenance');
delete(f); rmdir(d);
end

function t_ambiguous(ctx)
d1 = tempname; mkdir(d1);
copyfile(fullfile(ctx.root, 'config', 'case_A.json'), fullfile(d1, 'case_A.json'));
c2 = ctx; c2.dirs.config = [ctx.dirs.config(:)', {d1}];
ws = warning('off', 'ENERGY025:input_validation:assumedData');
tf.assert_error(@() input_validation('case_A.json', c2), 'ENERGY025:io:ambiguousInput');
warning(ws);
delete(fullfile(d1, 'case_A.json')); rmdir(d1);
end

function t_phase(ctx)
raw = rawcfg(ctx, 'A'); raw.storage.p_gas.value = 1.5e6;      % p_sat(483.15 K) ≈ 1.906 MPa -> boiling
v(raw, ctx, 'ENERGY025:input_validation:phaseViolation');
end

function t_inconsistent(ctx)
raw = rawcfg(ctx, 'A'); raw.storage.T_return_hx.value = 485;     % cold above hot
v(raw, ctx, 'ENERGY025:input_validation:inconsistent');
raw = rawcfg(ctx, 'A'); raw.operation.schedule_end.value(end) = 23;    % cycle does not close at 24 h
v(raw, ctx, 'ENERGY025:input_validation:inconsistent');
raw = rawcfg(ctx, 'B'); raw.design_basis.f_use.value = 0.01;    % below hold-loss fraction (and bounds)
v(raw, ctx, 'ENERGY025:input_validation:outOfBounds');
end

function t_interface(ctx)
ws = warning('off', 'ENERGY025:input_validation:assumedData');
cfg = input_validation('case_A.json', ctx); warning(ws);
sz = io.read_json(fullfile(ctx.root, 'tests', 'fixtures', 'sz_case_A.json'));
s1 = sz; s1.lines = s1.lines(2:end);                    % circuit refers to a missing line
tf.assert_error(@() input_validation(s1, ctx, 'interface', cfg), 'ENERGY025:input_validation:badInterface');
s2 = sz; s2.loss.Ta_K = 275.15;                         % loss tables at another ambient
tf.assert_error(@() input_validation(s2, ctx, 'interface', cfg), 'ENERGY025:input_validation:badInterface');
s3 = sz; s3.storage.M_act = -1;
tf.assert_error(@() input_validation(s3, ctx, 'interface', cfg), 'ENERGY025:input_validation:badInterface');
end

function t_param_object(ctx)
raw = rawcfg(ctx, 'A'); raw.user.Q_user = rmfield(raw.user.Q_user, 'source');
v(raw, ctx, 'ENERGY025:input_validation:badParameter');
raw = rawcfg(ctx, 'A'); raw.user.Q_user.provenance = 'GUESS';
v(raw, ctx, 'ENERGY025:input_validation:badParameter');
end
