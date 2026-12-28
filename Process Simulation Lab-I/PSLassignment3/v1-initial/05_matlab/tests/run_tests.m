function summary = run_tests(which_set)
%RUN_TESTS  ENERGY-025 test entry point (MATLAB and GNU Octave).
%
% PURPOSE
%   Discover tests/test_*.m, run the selected category or set with the +tf harness, write
%   outputs/test_runs/<stamp>/summary.csv (+ per-case regression CSVs) and copy them to
%   ../06_tests/logs/ (P18 instruction 8).
%
% USAGE
%   summary = run_tests()            % = run_tests('all'): the full suite (P17 layout, P18, P19, P20)
%   summary = run_tests('all' | 'full' | 'P18' | 'P19' | 'P19-fast' | 'P20' | 'P20-fast' | <category> | <Test_ID>)
%   'P18' = layout + unit + limiting + invalid input + regression from the P18 test files
%   'P19' = layout + every test_p19_* test (unit, limiting, control, regression, validation)
%   'P19-fast' = P19 without the full-chain regression/validation tests
%   'P21' = layout + test_p21_guictl (GUI presenter tests GM-01…12, and GT-01 = MATLAB-only GUI smoke test)
%   'P20' = layout + test_p20 (main/START_HERE, reporting, sensitivity, optimiser); 'P20-fast' = P20 unit tests
%   Writes summary.csv (one row per test) and summary_by_category.csv (PASS/FAIL/NOT RUN counts per category,
%   with a TOTAL row) to the run folder and copies both to ../06_tests/logs/<run>_*.csv.
%
% OUTPUTS
%   summary  struct array: id, category, status (PASS/FAIL/NOT RUN), message, elapsed_s, platform
%
% DEPENDENCIES  START_HERE, tests/+tf, tests/test_*.m
% ERROR HANDLING Test errors are caught and recorded as FAIL with identifier and message.
%   ENERGY025:run_tests:noTests  no test matched the selection.
% STATUS  P20 version (adds P20, P20-fast, full; writes summary_by_category.csv).

if nargin < 1, which_set = 'all'; end
here = fileparts(mfilename('fullpath'));
entryPath = path;
root = fileparts(here);
addpath(root);                            % only long enough to call START_HERE ...
ctx = START_HERE('Tests', true);
pp = strsplit(path, pathsep);             % ... root itself is never left on the path. P25 (P25-01): not rmpath(root),
pp(strcmp(pp, root)) = [];                %   which Octave 8.4 maps to "." and refuses when pwd == root
path(strjoin(pp, pathsep));
cleanup = onCleanup(@() path(entryPath)); %#ok<NASGU>

stamp = datestr(now, 'yyyymmdd_HHMMSS');
outDir = fullfile(ctx.dirs.outputs, 'test_runs', stamp);
n = 1;
while exist(outDir, 'dir') == 7
    n = n + 1;
    outDir = fullfile(ctx.dirs.outputs, 'test_runs', sprintf('%s_%d', stamp, n));
end
mkdir(outDir);
ctx.testOut = outDir;

files = dir(fullfile(ctx.root, 'tests', 'test_*.m'));
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
srcs = {};
for k = 1:numel(files)
    [~, nm] = fileparts(files(k).name);
    t = feval(nm, ctx);
    tests = [tests, t]; %#ok<AGROW>
    srcs(end + 1:end + numel(t)) = {nm}; %#ok<AGROW>
end
cats = {tests.category};
switch which_set
    case 'all'
    case 'P18'
        tests = tests(ismember(cats, {'layout', 'unit', 'limiting', 'invalid input', 'regression'}) & ~strncmp(srcs, 'test_p19', 8));
    case 'P19'
        tests = tests(strncmp(srcs, 'test_p19', 8) | strcmp(cats, 'layout'));
    case 'P20'
        tests = tests(strncmp(srcs, 'test_p20', 8) | strcmp(cats, 'layout'));
    case 'P20-fast'
        tests = tests(strcmp(cats, 'p20-unit') | strcmp(cats, 'layout'));
    case 'P21'
        tests = tests(strncmp(srcs, 'test_p21', 8) | strcmp(cats, 'layout'));
    case 'full'
        % every test of every phase (P17 layout, P18, P19, P20)
    case 'P19-fast'
        tests = tests((strncmp(srcs, 'test_p19', 8) & ~ismember(cats, {'regression', 'validation'})) | strcmp(cats, 'layout'));
    otherwise
        sel = strcmp(cats, which_set) | strcmp({tests.name}, which_set);
        tests = tests(sel);
end
if isempty(tests)
    error('ENERGY025:run_tests:noTests', 'No tests in selection "%s".', which_set);
end
fprintf('ENERGY-025 run_tests(''%s''): %d tests on %s, output %s\n', which_set, numel(tests), ctx.platform, outDir);
summary = tf.run(tests, ctx);

fid = fopen(fullfile(outDir, 'summary.csv'), 'w');
fprintf(fid, 'Test_ID,Category,Status,Message,Elapsed_s,Platform\n');
for k = 1:numel(summary)
    s = summary(k);
    fprintf(fid, '%s,%s,%s,"%s",%.3f,%s\n', s.id, s.category, s.status, ...
        strrep(s.message, '"', ''''), s.elapsed_s, s.platform);
end
fclose(fid);
cats = unique({summary.category}); st = {summary.status};
fid = fopen(fullfile(outDir, 'summary_by_category.csv'), 'w');
fprintf(fid, 'Category,Tests,PASS,FAIL,NOT_RUN,Elapsed_s\n');
for k = 1:numel(cats)
    m = strcmp({summary.category}, cats{k});
    fprintf(fid, '%s,%d,%d,%d,%d,%.1f\n', cats{k}, sum(m), sum(m & strcmp(st, 'PASS')), sum(m & strcmp(st, 'FAIL')), ...
            sum(m & strcmp(st, 'NOT RUN')), sum([summary(m).elapsed_s]));
end
fprintf(fid, 'TOTAL,%d,%d,%d,%d,%.1f\n', numel(summary), sum(strcmp(st, 'PASS')), sum(strcmp(st, 'FAIL')), ...
        sum(strcmp(st, 'NOT RUN')), sum([summary.elapsed_s]));
fclose(fid);
logs = fullfile(fileparts(ctx.root), '06_tests', 'logs');
if exist(logs, 'dir') ~= 7, mkdir(logs); end
[~, runName] = fileparts(outDir);          % unique run-folder name (stamp or stamp_n): never overwrite logs
fl = dir(fullfile(outDir, '*.csv'));
for k = 1:numel(fl)
    dst = fullfile(logs, sprintf('%s_%s', runName, fl(k).name));
    if exist(dst, 'file') == 2
        error('ENERGY025:run_tests:logExists', 'Log %s already exists; not overwritten.', dst);
    end
    copyfile(fullfile(outDir, fl(k).name), dst);
end
fprintf('%d tests: %d PASS, %d FAIL, %d NOT RUN  ->  %s\n', numel(summary), ...
    sum(strcmp({summary.status}, 'PASS')), sum(strcmp({summary.status}, 'FAIL')), ...
    sum(strcmp({summary.status}, 'NOT RUN')), outDir);
end
