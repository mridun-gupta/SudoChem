function tests = test_p19_validation(ctx)
%TEST_P19_VALIDATION  validation_checks report on the full chain (category 'validation'):
%   UT-VC-01-<c>  report produced for Cases A–D; no error-severity FAIL; benchmark comparison inside the report
%                 agrees with the regression harness; report written to validation_<c>.csv
%   UT-VC-02      a corrupted result (negative entropy source, broken closure, velocity limit) flips the
%                 affected checks to FAIL (the checks can fail)
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
for c = 'ABCD'
    tests(end + 1) = struct('name', ['UT-VC-01-' c], 'fn', @() t_report(c, ctx), 'category', 'validation', 'platform', 'any'); %#ok<AGROW>
end
tests(end + 1) = struct('name', 'UT-VC-02', 'fn', @() t_corrupt(ctx), 'category', 'validation', 'platform', 'any');
end

function t_report(c, ctx)
r = tf.get_chain(c, ctx);
res = struct('sz', r.sz, 'eb', r.eb, 'mb', r.mb, 'ex', r.ex, 'ut', r.ut, 'ec', r.ec);
vr = validation_checks(res, r.cfg, ctx, 'Benchmarks', c);
if isfield(ctx, 'testOut')
    fid = fopen(fullfile(ctx.testOut, sprintf('validation_%s.csv', c)), 'w');
    fprintf(fid, 'Check_ID,Group,Description,Value,Limit,Status,Severity,Note\n');
    for q = vr.checks
        fprintf(fid, '%s,%s,"%s",%.8g,"%s",%s,%s,"%s"\n', q.id, q.group, q.description, q.value, q.limit, q.status, q.severity, strrep(q.note, '"', ''''));
    end
    fclose(fid);
end
nb = sum(strcmp({vr.benchmarks.status}, 'FAIL')) + sum(strcmp({vr.benchmarks.status}, 'NOT RUN'));
fprintf('    case %s: %d checks, %d PASS, %d FAIL (error), %d FAIL (warning), %d NOT RUN; benchmarks %d rows, %d not PASS; verdict %s\n', ...
    c, vr.summary.n, vr.summary.n_pass, vr.summary.n_fail_error, vr.summary.n_fail_warning, vr.summary.n_not_run, numel(vr.benchmarks), nb, vr.summary.verdict);
bad = vr.checks(strcmp({vr.checks.status}, 'FAIL') & strcmp({vr.checks.severity}, 'error'));
tf.assert_true(isempty(bad), sprintf('error-severity FAIL: %s', strjoin({bad.id}, ', ')));
tf.assert_true(nb == 0, sprintf('%d benchmark rows not PASS inside validation_checks', nb));
end

function t_corrupt(ctx)
r = tf.get_chain('A', ctx);
res = struct('sz', r.sz, 'eb', r.eb, 'mb', r.mb, 'ex', r.ex, 'ut', r.ut, 'ec', r.ec);
f = fieldnames(res.ex.Sgen_src); res.ex.Sgen_src.(f{1}) = -1;
res.eb.closure.max_rel = 0.01;
res.sz.pumps.P201.vmax_s.max = 5;
vr = validation_checks(res, r.cfg, ctx);
st = @(id) vr.checks(strcmp({vr.checks.id}, id)).status;
tf.assert_true(strcmp(st('VC-S-01'), 'FAIL') && strcmp(st('VC-E-01'), 'FAIL') && strcmp(st('VC-H-vs-P201'), 'FAIL'), 'corruption not detected');
tf.assert_true(strcmp(vr.summary.verdict, 'FAIL'), 'verdict should be FAIL');
end
