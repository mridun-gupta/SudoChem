function tests = test_p19_control(ctx)
%TEST_P19_CONTROL  Every case of Control_Test_Cases.csv (CT-01…CT-25) through control_logic('run_test'):
%   expected vs actual for each detection, interlock, final state, time-to-safe-state and pass criterion.
%   Writes control_results.csv (all criteria) and control_events.csv (time-stamped event/alarm logs).
%   Category 'control'. A FAIL is a finding about the control design or the test expectation, reported as is.
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
CC = ctl.load_config(ctx);
for k = 1:numel(CC.tests)
    id = CC.tests(k).id;
    tests(end + 1) = struct('name', id, 'fn', @() t_ct(id, ctx, CC), 'category', 'control', 'platform', 'any'); %#ok<AGROW>
end
end

function t_ct(id, ctx, CC)
r = control_logic('run_test', struct('CC', CC), id);
if isfield(ctx, 'testOut')
    f1 = fullfile(ctx.testOut, 'control_results.csv'); new = exist(f1, 'file') ~= 2;
    fid = fopen(f1, 'a');
    if new, fprintf(fid, 'Test_ID,Config,Criterion,Expected,Actual,Status\n'); end
    for q = r.rows
        fprintf(fid, '%s,%s,"%s","%s","%s",%s\n', r.id, r.config, q.criterion, strrep(q.expected, '"', ''''), strrep(q.actual, '"', ''''), q.status);
    end
    fclose(fid);
    f2 = fullfile(ctx.testOut, 'control_events.csv'); new = exist(f2, 'file') ~= 2;
    fid = fopen(f2, 'a');
    if new, fprintf(fid, 'Test_ID,t_s,Type,Tag,Text\n'); end
    for e = r.events
        fprintf(fid, '%s,%.3f,%s,%s,"%s"\n', r.id, e.t, e.type, e.tag, strrep(e.text, '"', ''''));
    end
    fclose(fid);
end
bad = r.rows(strcmp({r.rows.status}, 'FAIL'));
if ~isempty(bad)
    msg = strjoin(arrayfun(@(b) sprintf('%s: expected %s, actual %s', b.criterion, b.expected, b.actual), bad, 'UniformOutput', false), ' | ');
    error('ENERGY025:tf:controlFail', '%s', msg);
end
end
