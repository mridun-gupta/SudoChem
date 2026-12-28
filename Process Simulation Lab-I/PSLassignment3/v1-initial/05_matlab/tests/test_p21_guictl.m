function tests = test_p21_guictl(ctx)
%TEST_P21_GUICTL  P21 GUI tests. The presenter layer gui/+guictl (everything the GUI shows or triggers) is
%   testable headless and runs under GNU Octave; the uifigure layer itself is MATLAB-only (GT-01).
%   Category 'gui-model' (platform any):
%     GM-01  13 tabs, union of A§21 and P§19, in the P17 order
%     GM-02  load Case A: input_validation OK; every ASSUMED-ILLUSTRATIVE field of vrep carries the ASSUMED badge
%     GM-03  unit-aware edit: 2.2 MW accepted, stored as 2.2e6 W in the file unit, provenance USER, old value traced;
%            display round trip °C ↔ K exact
%     GM-04  invalid edits rejected by input_validation (supply-out below supply-in; non-numeric; unknown field;
%            wrong unit kind); the case is unchanged
%     GM-05  save/reload round trip (edited value, provenance, meta.case) and no overwrite of an existing file
%     GM-06  every results tab has ≥ 1 table with header+units for a loaded run (Cases A, B, D); values equal the
%            stored results (spot checks); NOT-VALIDATED note on every tab
%     GM-07  guictl.run_case on the unedited Case A struct reproduces the official run (engine reuse; LCOH 1e-12)
%            and the edited-struct path writes case_input.json with case id A-edit
%     GM-08  automation replay CT-01 equals control_logic('run_test') status and rows
%     GM-09  sensitivity point t_ins 0.40 m equals sens.evaluate; °C override converted by the unit layer
%     GM-10  export writes a NEW folder with datasheets and tables; read_tables reads them back
%     GM-11  lint: no engineering package/module calls or numerical solvers in gui/ outside the allowlist
%     GM-12  every gui/ file parses
%   Category 'gui' (platform matlab): GT-01 gui_smoke_test (NOT RUN under Octave).
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
g = @(n, f) struct('name', n, 'fn', f, 'category', 'gui-model', 'platform', 'any');
tests(end + 1) = g('GM-01', @() gm01(ctx));
tests(end + 1) = g('GM-02', @() gm02(ctx));
tests(end + 1) = g('GM-03', @() gm03(ctx));
tests(end + 1) = g('GM-04', @() gm04(ctx));
tests(end + 1) = g('GM-05', @() gm05(ctx));
tests(end + 1) = g('GM-06', @() gm06(ctx));
tests(end + 1) = g('GM-07', @() gm07(ctx));
tests(end + 1) = g('GM-08', @() gm08(ctx));
tests(end + 1) = g('GM-09', @() gm09(ctx));
tests(end + 1) = g('GM-10', @() gm10(ctx));
tests(end + 1) = g('GM-11', @() gm11(ctx));
tests(end + 1) = g('GM-12', @() gm12(ctx));
tests(end + 1) = struct('name', 'GT-01', 'fn', @() gt01(ctx), 'category', 'gui', 'platform', 'matlab');
end

% =====================================================================================================
function c = withgui(ctx)
p = fullfile(ctx.root, 'gui'); addpath(p); c = onCleanup(@() rmpath(p));
end

function d = official(ctx, c)
L = dir(fullfile(ctx.dirs.outputs, ['*_' c '_*'])); L = L([L.isdir]);
f = arrayfun(@(x) exist(fullfile(ctx.dirs.outputs, x.name, 'anchor.mat'), 'file') == 2 && isempty(strfind(x.name, 'edit')), L);
L = L(f);
if isempty(L), error('ENERGY025:tf:assertFailed', 'No main() run folder for case %s under outputs/.', c); end
d = fullfile(ctx.dirs.outputs, L(1).name);       % earliest = the P20 official run
end

function gm01(ctx)
c = withgui(ctx); T = guictl.tabs();
want = {'Design basis', 'Streams', 'Operating conditions', 'Storage vessel', 'Pressure drop and hydraulics', 'Equipment', ...
        'Material and energy balances', 'Entropy and exergy', 'Utilities', 'Economics', 'Automation', 'Sensitivity', 'Reports'};
tf.assert_true(isequal({T.title}, want), ['GM-01 tabs: ' strjoin({T.title}, ' | ')]);
end

function gm02(ctx)
c = withgui(ctx); C = guictl.load_case('A', ctx);
tf.assert_true(C.ok, ['GM-02 ' C.msg]);
a = C.vrep.assumed(:, 1); F = C.fields; miss = {};
for i = 1:numel(a)
    k = find(strcmp({F.path}, a{i}), 1);
    if ~isempty(k) && ~strcmp(F(k).badge, 'ASSUMED'), miss{end + 1} = a{i}; end %#ok<AGROW>
end
shown = sum(ismember(a, {F.path}));
tf.assert_true(isempty(miss) && shown > 0, sprintf('GM-02 %d assumed fields shown; without badge: %s', shown, strjoin(miss, ',')));
end

function gm03(ctx)
c = withgui(ctx); C = guictl.load_case('A', ctx);
[C2, ok, msg] = guictl.set_field(C, 'design_basis.Q_dis', 2.2, 'MW', ctx);
P = C2.raw.design_basis.Q_dis;
tf.assert_true(ok && abs(P.value - 2.2e6) < 1e-6 && strcmp(P.unit, 'W') && strcmp(P.provenance, 'USER') && ~isempty(strfind(P.source, 'was 2e+06 W')), ['GM-03 ' msg]);
tf.assert_close(C2.cfg.design_basis.Q_dis, 2.2e6, 1e-12, 'rel', 'GM-03 validated SI value');
tf.assert_close(guictl.convert(guictl.convert(483.15, 'K', 'degC'), 'degC', 'K'), 483.15, 1e-12, 'rel', 'GM-03 °C round trip');
tf.assert_close(guictl.convert(23.2, 'bar_a', 'kPa'), 2320, 1e-12, 'rel', 'GM-03 bar(a) → kPa');
end

function gm04(ctx)
c = withgui(ctx); C = guictl.load_case('A', ctx);
v0 = C.raw.user.T_supply_out.value;
[C2, ok, msg] = guictl.set_field(C, 'user.T_supply_out', 100, 'degC', ctx);
tf.assert_true(~ok && C2.raw.user.T_supply_out.value == v0 && ~isempty(strfind(msg, 'ENERGY025:input_validation')), ['GM-04 T_supply_out: ' msg]);
[~, ok2, m2] = guictl.set_field(C, 'design_basis.Q_dis', 'abc', 'MW', ctx);
[~, ok3, m3] = guictl.set_field(C, 'design_basis.nonsense', 1, 'W', ctx);
[~, ok4, m4] = guictl.set_field(C, 'design_basis.Q_dis', 2, 'degC', ctx);
tf.assert_true(~ok2 && ~ok3 && ~ok4, sprintf('GM-04 others: %s | %s | %s', m2, m3, m4));
end

function gm05(ctx)
c = withgui(ctx); C = guictl.load_case('B', ctx);
[C, ok] = guictl.set_field(C, 'design_basis.T_amb', 30, 'degC', ctx); tf.assert_true(ok, 'GM-05 edit');
f = fullfile(ctx.testOut, 'gui_case_B_edited.json');
f1 = guictl.save_case(C, f); f2 = guictl.save_case(C, f);
tf.assert_true(~strcmp(f1, f2) && exist(f2, 'file') == 2, 'GM-05 second save must not overwrite');
C3 = guictl.load_case(f1, ctx);
tf.assert_true(C3.ok && strcmp(C3.case_id, 'B') && strcmp(C3.raw.design_basis.T_amb.provenance, 'USER'), ['GM-05 reload: ' C3.msg]);
tf.assert_close(C3.cfg.design_basis.T_amb, 303.15, 1e-12, 'rel', 'GM-05 T_amb');
end

function gm06(ctx)
c = withgui(ctx); T = guictl.tabs();
for cs = {'A', 'B', 'D'}
    R = guictl.load_run(official(ctx, cs{1}), ctx);
    for i = 1:numel(T)
        id = T(i).id;
        if any(strcmp(id, {'design_basis', 'operating'})), V = guictl.view(R, id, guictl.load_case(cs{1}, ctx));
        else, V = guictl.view(R, id); end
        tf.assert_true(~isempty(strfind(V.notes{1}, 'NOT validated')), ['GM-06 note missing on ' id]);
        if ~any(strcmp(id, {'automation', 'sensitivity'}))
            tf.assert_true(~isempty(V.tables), sprintf('GM-06 %s %s: no table', cs{1}, id));
            for k = 1:numel(V.tables)
                t = V.tables(k);
                tf.assert_true(numel(t.headers) == numel(t.units) && size(t.data, 2) == numel(t.headers), sprintf('GM-06 %s %s table %d shape', cs{1}, id, k));
            end
        end
    end
    V = guictl.view(R, 'economics'); x = V.tables(2).data;
    tf.assert_close(x{3, 2}, R.ec.towler.LCOH, 1e-12, 'rel', ['GM-06 LCOH ' cs{1}]);
    V = guictl.view(R, 'hydraulics'); x = V.tables(2).data;
    tf.assert_close(x{1, 4}, R.sz.pumps.P201.dp.normal / 1e3, 1e-12, 'rel', ['GM-06 P-201 dp ' cs{1}]);
end
end

function gm07(ctx)
c = withgui(ctx); C = guictl.load_case('A', ctx); C.dirty = true;     % force the edited-struct path
[R, msg] = guictl.run_case(C, ctx, 'LogLevel', 'ERROR', 'OutRoot', ctx.testOut);
tf.assert_true(~strncmp(R.meta.status, 'FAILED', 6), ['GM-07 ' msg]);
P = load(fullfile(official(ctx, 'A'), 'anchor.mat'));
tf.assert_close(R.ec.towler.LCOH, P.ec.towler.LCOH, 1e-12, 'rel', 'GM-07 LCOH vs official run');
tf.assert_true(strcmp(R.meta.case, 'A-edit') && exist(fullfile(R.meta.run_dir, 'case_input.json'), 'file') == 2, 'GM-07 edited-struct run folder');
end

function gm08(ctx)
c = withgui(ctx); A = guictl.automation('replay', ctx, 'CT-01'); r = control_logic('run_test', ctx, 'CT-01');
tf.assert_true(strcmp(A.status, r.status) && numel(A.rows) == numel(r.rows) && ~isempty(A.states), sprintf('GM-08 %s vs %s', A.status, r.status));
T = guictl.automation('tables', ctx); tf.assert_true(numel(T.tests) == 25, 'GM-08 25 control test cases listed');
end

function gm09(ctx)
c = withgui(ctx); R = guictl.load_run(official(ctx, 'A'), ctx); anc = sens.anchor(R, ctx);
S = guictl.sens_point(anc, 't_ins', 0.40, 'm'); m = sens.evaluate(anc, struct('t_ins', 0.40));
tf.assert_close(S.metrics{1, 2}, m.LCOH_T, 1e-12, 'rel', 'GM-09 LCOH');
tf.assert_true(strcmp(S.status, 'OK') && size(S.constraints, 1) > 10, 'GM-09 constraint rows');
S2 = guictl.sens_point(anc, 'T_amb', 2, 'degC'); m2 = sens.evaluate(anc, struct('T_amb', 275.15));
tf.assert_close(S2.metrics{7, 2}, m2.Q_loss, 1e-12, 'rel', 'GM-09 °C override');
end

function gm10(ctx)
c = withgui(ctx); R = guictl.load_run(official(ctx, 'A'), ctx);
d = fullfile(ctx.testOut, 'gui_export'); o1 = guictl.export(R, 'report', d); o2 = guictl.export(R, 'datasheets', d);
tf.assert_true(~strcmp(o1.dir, o2.dir), 'GM-10 export must not overwrite');
tf.assert_true(any(strncmp(o1.files, 'datasheets/', 11)) && exist(fullfile(o1.dir, 'tables', 'kpi.csv'), 'file') == 2, 'GM-10 files');
V = guictl.read_tables(fullfile(o1.dir, 'tables'), {'kpi.csv'});
k = find(strcmp(V.tables(1).data(:, 1), 'LCOH_towler'));
tf.assert_close(V.tables(1).data{k, 2}, R.ec.towler.LCOH, 1e-9, 'rel', 'GM-10 read back');
end

function gm11(ctx)
% Lint: the GUI layer may call only the allowlisted engine entry points; no internal packages, no solvers.
B = '(^|[^A-Za-z0-9_.])';                                      % token boundary (PCRE has no \\<)
forbid = strcat(B, {'hydraulics\.', 'thermal\.', 'hx\.', 'cost\.', 'vessel\.', 'cycle\.', 'ptab\.', 'ctl\.', 'auxeq\.', ...
          'equipment_sizing\(', 'energy_balance\(', 'material_balance\(', 'entropy_exergy\(', 'utilities_model\(', ...
          'economics\(', 'validation_checks\(', 'fzero\(', 'ode45\(', 'interp1\(', 'fminsearch\(', 'exp\(', 'log\(', 'sqrt\('});
F = [dir(fullfile(ctx.root, 'gui', '*.m')); dir(fullfile(ctx.root, 'gui', '+ui', '*.m')); dir(fullfile(ctx.root, 'gui', '+guictl', '*.m'))];
bad = {};
for i = 1:numel(F)
    L = strsplit(fileread(fullfile(F(i).folder, F(i).name)), sprintf('\n'));
    for j = 1:numel(L)
        s = regexprep(L{j}, '%.*$', ''); s = regexprep(s, '''[^'']*''', '''''');      % drop comments and strings
        for k = 1:numel(forbid)
            if ~isempty(regexp(s, forbid{k}, 'once')), bad{end + 1} = sprintf('%s:%d %s', F(i).name, j, forbid{k}); end %#ok<AGROW>
        end
    end
end
tf.assert_true(isempty(bad) && numel(F) >= 18, sprintf('GM-11 %d files; violations: %s', numel(F), strjoin(bad, '; ')));
end

function gm12(ctx)
F = [dir(fullfile(ctx.root, 'gui', '*.m')); dir(fullfile(ctx.root, 'gui', '+ui', '*.m')); dir(fullfile(ctx.root, 'gui', '+guictl', '*.m'))];
bad = {};
for i = 1:numel(F)
    f = fullfile(F(i).folder, F(i).name);
    try
        if exist('OCTAVE_VERSION', 'builtin') ~= 0, feval('__parse_file__', f);
        else, m = checkcode(f, '-id'); if any(arrayfun(@(x) strncmp(x.id, 'SYNER', 5), m)), error('syntax'); end, end
    catch err
        bad{end + 1} = [F(i).name ': ' err.message]; %#ok<AGROW>
    end
end
tf.assert_true(isempty(bad), ['GM-12 ' strjoin(bad, '; ')]);
end

function gt01(ctx)
c = withgui(ctx); res = gui_smoke_test('Case', 'A');
bad = res(~strcmp({res.status}, 'PASS'));
tf.assert_true(isempty(bad), ['GT-01 ' strjoin(strcat({bad.step}, ': ', {bad.status}, ' ', {bad.detail}), ' || ')]);
end
