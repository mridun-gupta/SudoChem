function tests = test_p20(ctx)
%TEST_P20  P20 tests: orchestration (main, START_HERE), reporting and sensitivity/optimisation.
%   Fast unit tests (category 'p20-unit'):
%     TS-RNG-01  Park–Miller: first draw 48271/M; 10 000th value from seed 1 = 399268537 (minstd check value)
%     TS-LHS-01  one point per stratum per column; same seed reproduces, other seed differs
%     TS-RK-01   average ranks for ties;   TS-PRCC-01 PRCC signs/magnitudes on a synthetic monotone model
%     MA-03      main unknown case / stage errors;   TS-EV-03 unknown override error
%   Integration tests (category 'p20-integration'; need the Case A chain, ≈ 2.5 min, cached):
%     MA-01  main('A') writes manifest/run.log/config_used/results.json/anchor.mat, log-line format, status
%     MA-02  a second run with the same stamp goes to <name>_2; the first folder is untouched (no overwrite)
%     MA-04  main('A') reproduces the P19 chain (chain_A.mat of run 20261125_035209) to 1e-9
%     MA-05  the 05_matlab folder copied elsewhere bootstraps from its own root and runs main
%     TS-EV-01  surrogate at the anchor reproduces the anchor (LCOH 1e-9: E_ch re-summed from its terms; P-201 Δp 1e-6: network re-solved with the final E-201 ΔP; others 1e-12)
%     TS-EV-02  expected trends (t_ins, Q_dis, eta_pump, ELEC, r_flow)
%     TS-CON-01/02  constraint enforcement: thin insulation violates CON-09/10; cushion 24 bar CON-16, 23 bar CON-04
%     TS-OAT-01 S-04 sweep contains the anchor value and writes header + units rows
%     TS-M1-01  M-1 (N = 40) twice with the fixed seed → identical outputs (reproducibility)
%     TS-OPT-01 optimiser: x* feasible, f* ≤ f(start), every accepted point feasible
%     TS-REP-01 reporting_plots: file set, header + units rows, KPI equals results, render NOT RUN reported
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
u = @(n, f) struct('name', n, 'fn', f, 'category', 'p20-unit', 'platform', 'any');
g = @(n, f) struct('name', n, 'fn', f, 'category', 'p20-integration', 'platform', 'any');
tests(end + 1) = u('TS-RNG-01', @() rng01());
tests(end + 1) = u('TS-LHS-01', @() lhs01());
tests(end + 1) = u('TS-RK-01', @() tf.assert_close(sens.rank_ties([10 20 20 5]'), [2 3.5 3.5 1]', 0, 'abs', 'TS-RK-01'));
tests(end + 1) = u('TS-PRCC-01', @() prcc01());
tests(end + 1) = u('MA-03', @() ma03(ctx));
tests(end + 1) = g('MA-01', @() ma01(ctx));
tests(end + 1) = g('MA-02', @() ma02(ctx));
tests(end + 1) = g('MA-04', @() ma04(ctx));
tests(end + 1) = g('TS-EV-01', @() ev01(ctx));
tests(end + 1) = g('TS-EV-02', @() ev02(ctx));
tests(end + 1) = g('TS-EV-03', @() tf.assert_error(@() sens.evaluate(anchorA(ctx), struct('nonsense', 1)), 'ENERGY025:sens:badOverride'));
tests(end + 1) = g('TS-CON-01', @() con01(ctx));
tests(end + 1) = g('TS-CON-02', @() con02(ctx));
tests(end + 1) = g('TS-OAT-01', @() oat01(ctx));
tests(end + 1) = g('TS-M1-01', @() m101(ctx));
tests(end + 1) = g('TS-OPT-01', @() opt01(ctx));
tests(end + 1) = g('TS-REP-01', @() rep01(ctx));
% MA-05 last: it removes src/ from the path for the copied-folder run; when the path is restored Octave reloads
% property_models, which invalidates handles to its subfunctions held by earlier results (e.g. water_psat in the
% cached Case A run) — an Octave session effect, not an engine defect (DR-104).
tests(end + 1) = g('MA-05', @() ma05(ctx));
end

% =====================================================================================================
function rng01()
M = 2147483647; [u, s] = sens.pm_rand(1, 2);
tf.assert_close(u(1), 48271 / M, 1e-15, 'abs', 'TS-RNG-01 first draw');
tf.assert_close(u(2) * M, 182605794, 1e-6, 'abs', 'TS-RNG-01 second draw');
[~, s] = sens.pm_rand(1, 10000);
tf.assert_true(s == 399268537, sprintf('TS-RNG-01: 10000th value %d, expected 399268537', s));
end

function lhs01()
N = 50; U = sens.lhs(N, 4, 20261122);
for j = 1:4
    tf.assert_true(isequal(sort(floor(U(:, j) * N))', 0:N - 1), sprintf('TS-LHS-01: column %d not stratified', j));
end
tf.assert_true(isequal(U, sens.lhs(N, 4, 20261122)), 'TS-LHS-01: same seed not reproduced');
tf.assert_true(~isequal(U, sens.lhs(N, 4, 20261123)), 'TS-LHS-01: different seed gave the same design');
end

function prcc01()
U = sens.lhs(200, 3, 7); y = 2 * U(:, 1) - U(:, 2) + 0 * U(:, 3);
p = sens.prcc(U, y);
tf.assert_true(p(1) > 0.9 && p(2) < -0.9 && abs(p(3)) < 0.15, sprintf('TS-PRCC-01: PRCC %s', mat2str(p, 3)));
end

function ma03(ctx)
tf.assert_error(@() main('Z', 'Ctx', ctx, 'Write', false), 'ENERGY025:main:unknownCase');
tf.assert_error(@() main('A', 'Ctx', ctx, 'Write', false, 'Stages', {'nonsense'}), 'ENERGY025:main:unknownStage');
end

% ---- shared Case A run (cached) -----------------------------------------------------------------------
function r = runA(ctx)
persistent cache
if isempty(cache)
    fprintf('  [main A → %s] ', ctx.testOut);
    cache = main('A', 'Ctx', ctx, 'OutRoot', ctx.testOut, 'LogLevel', 'ERROR', 'Stamp', 'p20test');
    fprintf('%s\n', cache.meta.status);
end
r = cache;
end

function a = anchorA(ctx)
persistent cache
if isempty(cache), cache = sens.anchor(runA(ctx), ctx); end
a = cache;
end

function ma01(ctx)
r = runA(ctx); d = r.meta.run_dir;
tf.assert_true(~strncmp(r.meta.status, 'FAILED', 6), ['MA-01 status ' r.meta.status]);
for f = {'manifest.json', 'run.log', 'config_used.json', 'results.json', 'anchor.mat', 'tables/kpi.csv', 'plotdata/fig_syscurve_P201.csv'}
    tf.assert_true(exist(fullfile(d, f{1}), 'file') == 2, ['MA-01 missing ' f{1}]);
end
L = strsplit(strtrim(fileread(fullfile(d, 'run.log'))), sprintf('\n'));
ok = cellfun(@(s) ~isempty(regexp(s, '^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d \| (DEBUG|INFO |WARN |ERROR) \| \S+ \| .+$', 'once')), L);
tf.assert_true(all(ok), sprintf('MA-01: %d log lines not in "timestamp | LEVEL | module | message" format', sum(~ok)));
m = jsondecode(fileread(fullfile(d, 'manifest.json')));
tf.assert_true(strcmp(m.meta.status, r.meta.status), 'MA-01 manifest status differs');
tf.assert_true(any(~cellfun(@isempty, strfind(L, 'cycle pass 2'))), 'MA-01 convergence of cycle pass 2 not logged');
end

function ma02(ctx)
r = runA(ctx); d1 = r.meta.run_dir; h1 = io.file_hash(fullfile(d1, 'manifest.json'));
r2 = main('A', 'Ctx', ctx, 'OutRoot', ctx.testOut, 'LogLevel', 'ERROR', 'Stamp', 'p20test', 'Passes', 1, 'Stages', {});
tf.assert_true(~strcmp(r2.meta.run_dir, d1) && ~isempty(regexp(r2.meta.run_dir, '_2$', 'once')), ['MA-02 second folder ' r2.meta.run_dir]);
tf.assert_true(strcmp(h1, io.file_hash(fullfile(d1, 'manifest.json'))), 'MA-02 first run folder was modified');
end

function ma04(ctx)
r = runA(ctx); f = fullfile(ctx.dirs.outputs, 'test_runs', '20261125_035209', 'chain_A.mat');
if exist(f, 'file') ~= 2, error('ENERGY025:tf:assertFailed', 'MA-04 reference %s missing', f); end
P = load(f);
tf.assert_close(r.ec.towler.LCOH, P.ec.towler.LCOH, 1e-9, 'rel', 'MA-04 LCOH (Towler)');
tf.assert_close(r.eb.E_ch, P.eb.E_ch, 1e-9, 'rel', 'MA-04 E_ch');
tf.assert_close(r.sz.hx.dP_storage, P.sz.hx.dP_storage, 1e-9, 'rel', 'MA-04 E-201 ΔP');
tf.assert_close(r.ut.annual.electricity_MWh.total, P.ut.annual.electricity_MWh.total, 1e-9, 'rel', 'MA-04 electricity');
end

function ma05(ctx)
dst = fullfile(tempdir, sprintf('energy025_copy_%s', datestr(now, 'yyyymmddHHMMSSFFF')));
mkdir(dst); items = {'START_HERE.m', 'energy025_project.json', 'src', 'config', 'data'};
for i = 1:numel(items), copyfile(fullfile(ctx.root, items{i}), fullfile(dst, items{i})); end
mkdir(fullfile(dst, 'outputs'));
old = path; c = onCleanup(@() path(old));
rmpath(fullfile(ctx.root, 'src')); if any(strcmp(strsplit(path, pathsep), ctx.root)), rmpath(ctx.root); end
addpath(dst);
c2 = START_HERE('Run', false);
tf.assert_true(strcmp(c2.root, dst), ['MA-05 root resolved to ' c2.root]);
w = which('main'); tf.assert_true(strncmp(w, dst, numel(dst)), ['MA-05 main resolves to ' w]);
r = main('A', 'Ctx', c2, 'LogLevel', 'ERROR', 'Passes', 1, 'Stages', {});
tf.assert_true(strncmp(r.meta.run_dir, fullfile(dst, 'outputs'), numel(fullfile(dst, 'outputs'))), ['MA-05 output in ' r.meta.run_dir]);
end

function ev01(ctx)
a = anchorA(ctx); m = a.base_metrics; r = runA(ctx);
tf.assert_close(m.LCOH_T, r.ec.towler.LCOH, 1e-9, 'rel', 'TS-EV-01 LCOH_T');
tf.assert_close(m.LCOH_L, r.ec.calibrated.LCOH, 1e-9, 'rel', 'TS-EV-01 LCOH_L');
tf.assert_close(m.E_el_yr, r.ut.annual.electricity_MWh.total, 1e-12, 'rel', 'TS-EV-01 electricity');
tf.assert_close(m.Q_loss, r.sz.thermal.ambient.case_ambient.Qtot, 1e-12, 'rel', 'TS-EV-01 heat loss');
tf.assert_close(m.dp_dis, r.sz.pumps.P201.dp.normal, 1e-6, 'rel', 'TS-EV-01 P-201 Δp');   % network re-solved once with the final E-201 ΔP
end

function ev02(ctx)
a = anchorA(ctx); e = @(o) sens.evaluate(a, o); b = a.base_metrics;
m = e(struct('t_ins', 0.45)); tf.assert_true(m.Q_loss < b.Q_loss, 'TS-EV-02 t_ins ↑ must lower heat loss');
m = e(struct('Q_dis', 3e6)); tf.assert_true(m.V_gross > b.V_gross, 'TS-EV-02 power ↑ must raise volume');
m = e(struct('eta_pump', 0.75)); tf.assert_true(m.P_el < b.P_el, 'TS-EV-02 η_pump ↑ must lower pump power');
m = e(struct('ELEC', 7.8)); tf.assert_true(m.LCOH_T > b.LCOH_T, 'TS-EV-02 tariff ↑ must raise LCOH');
m = e(struct('r_flow', 0.5)); tf.assert_true(m.dp_dis < b.dp_dis, 'TS-EV-02 flow ↓ must lower Δp');
end

function con01(ctx)
a = anchorA(ctx);
[~, ~, c0, i0] = sens.evaluate(a, struct()); tf.assert_true(strcmp(i0.status, 'OK'), 'TS-CON-01 anchor not feasible');
[~, ~, c, i] = sens.evaluate(a, struct('t_ins', 0.2)); bad = {c([c.applicable] & ~[c.ok]).id};
tf.assert_true(strcmp(i.status, 'INFEASIBLE') && any(strcmp(bad, 'CON-09')) && any(strcmp(bad, 'CON-10')), ['TS-CON-01 violated: ' strjoin(bad, ',')]);
tf.assert_true(numel(c) == numel(c0), 'TS-CON-01 constraint set changed');
end

function con02(ctx)
a = anchorA(ctx);
[~, ~, c] = sens.evaluate(a, struct('p_cushion', 24e5)); bad = {c([c.applicable] & ~[c.ok]).id};
tf.assert_true(any(strcmp(bad, 'CON-16')), ['TS-CON-02 24 bar: ' strjoin(bad, ',')]);
[~, ~, c] = sens.evaluate(a, struct('p_cushion', 23e5)); bad = {c([c.applicable] & ~[c.ok]).id};
tf.assert_true(any(strcmp(bad, 'CON-04')), ['TS-CON-02 23 bar: ' strjoin(bad, ',')]);
end

function oat01(ctx)
a = anchorA(ctx); d = fullfile(ctx.testOut, 'p20_oat');
so = sensitivity_optimisation('S-04', a, 'OutDir', d, 'Verbose', false);
v = so.runs(1).values{1}; tf.assert_true(any(abs(v - a.sz.thermal.t_ins) < 1e-12), 'TS-OAT-01 anchor value not swept');
L = strsplit(fileread(so.runs(1).file), sprintf('\n'));
tf.assert_true(strncmp(L{1}, 'point,case,t_ins', 16) && strncmp(L{2}, '-,-,m', 5), 'TS-OAT-01 header/units rows');
tf.assert_true(any(~so.feasible) && any(so.feasible), 'TS-OAT-01 sweep should contain feasible and infeasible points');
end

function m101(ctx)
a = anchorA(ctx);
s1 = sensitivity_optimisation('M-1', a, 'N', 40, 'Verbose', false);
s2 = sensitivity_optimisation('M-1', a, 'N', 40, 'Verbose', false);
y1 = [s1.cases.A.R.m.LCOH_T]; y2 = [s2.cases.A.R.m.LCOH_T];
tf.assert_true(isequal(y1, y2) && isequal(s1.cases.A.prcc, s2.cases.A.prcc), 'TS-M1-01 fixed-seed M-1 not reproducible');
tf.assert_true(numel(unique(y1)) > 30, 'TS-M1-01 samples not distinct');
end

function opt01(ctx)
a = anchorA(ctx); so = sensitivity_optimisation('OPT', a, 'Verbose', false); o = so.A;
tf.assert_true(o.feasible && strcmp(o.status, 'OK'), 'TS-OPT-01 optimum infeasible');
tf.assert_true(o.f <= o.start.f + 1e-12, 'TS-OPT-01 optimum worse than start');
[~, ~, c] = sens.evaluate(a, o.x); tf.assert_true(all([c([c.applicable]).ok]), 'TS-OPT-01 re-evaluated optimum violates a constraint');
tf.assert_true(o.n_infeasible_evaluated > 0, 'TS-OPT-01 no infeasible candidate was ever rejected (filter not exercised)');
end

function rep01(ctx)
r = runA(ctx); d = r.meta.run_dir;
for f = {'stream_table', 'energy_balance', 'exergy_by_source', 'line_dp', 'pumps', 'equipment_list', 'kpi', 'benchmark_comparison', 'capex', 'opex'}
    p = fullfile(d, 'tables', [f{1} '.csv']); tf.assert_true(exist(p, 'file') == 2, ['TS-REP-01 missing table ' f{1}]);
    L = strsplit(fileread(p), sprintf('\n')); tf.assert_true(numel(L) >= 3, ['TS-REP-01 ' f{1} ' lacks the units row']);
end
K = jsondecode(fileread(fullfile(d, 'results.json')));
tf.assert_close(K.kpi.LCOH_towler, r.ec.towler.LCOH, 1e-12, 'rel', 'TS-REP-01 KPI LCOH');
tf.assert_true(~isempty(strfind(r.rep.render_status, 'NOT RUN')) || ~isempty(strfind(r.rep.render_status, 'RENDERED')), 'TS-REP-01 render status');
end
