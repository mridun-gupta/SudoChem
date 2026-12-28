function res = gui_smoke_test(varargin)
%GUI_SMOKE_TEST  GT-01 programmatic GUI smoke test (MATLAB only): launch → load Case A → checks → run → outputs
%   exist → automation replay → sensitivity point → export → close. Writes
%   <outputs>/gui_smoke/<stamp>/smoke_log.csv (step, status, detail) and returns res (struct array).
%   Under GNU Octave (no uifigure) it records every step NOT RUN and returns — it never reports PASS without
%   having executed the step (SR-1).
%   Usage: addpath('<root>/05_matlab/gui'); res = gui_smoke_test();   ('Case', 'A' default; 'RunEngine', true)
op = struct('Case', 'A', 'RunEngine', true);
for k = 1:2:numel(varargin), op.(varargin{k}) = varargin{k + 1}; end
here = fileparts(mfilename('fullpath')); root = fileparts(here);
addpath(root); ctx = START_HERE('GUI', true); rmpath(root);
d = fullfile(ctx.dirs.outputs, 'gui_smoke', datestr(now, 'yyyymmdd_HHMMSS')); n = 1; b = d;
while exist(d, 'dir') == 7, n = n + 1; d = sprintf('%s_%d', b, n); end
mkdir(d);
steps = {'GS-01 launch (Visible off)', 'GS-02 13 tabs present in the order of guictl.tabs', 'GS-03 load Case A, input_validation OK, ASSUMED badges shown', ...
         'GS-04 invalid edit rejected, value unchanged', 'GS-05 valid unit-aware edit accepted (USER), Reset restores the file value', ...
         'GS-06 Run: status not FAILED, run folder with manifest/run.log/tables/kpi.csv', 'GS-07 GUI LCOH equals main LCOH (engine reused)', ...
         'GS-08 every results tab rendered ≥ 1 table', 'GS-09 automation replay CT-01 returns expected-vs-actual rows', ...
         'GS-10 sensitivity point t_ins = 0.40 m returns constraint margins', 'GS-11 report export writes files', 'GS-12 close deletes the figure'};
res = struct('step', steps, 'status', 'NOT RUN', 'detail', '');
isOct = exist('OCTAVE_VERSION', 'builtin') ~= 0;
if isOct || (exist('uifigure', 'file') == 0 && exist('uifigure', 'builtin') == 0)
    for i = 1:numel(res), res(i).detail = 'uifigure unavailable (GNU Octave / no MATLAB) — run in MATLAB R2020b+'; end
    writelog(d, res, ctx); fprintf('GUI smoke test NOT RUN (%s). Log: %s\n', ctx.platform, d); return;
end
app = []; T = guictl.tabs();
try
    app = energy025_app('Visible', 'off', 'Ctx', ctx); res = mark(res, 1, isvalid(app.fig), 'figure created');
    tt = app.tabTitles(); res = mark(res, 2, isequal(tt(:)', {T.title}), strjoin(tt, ' | '));
    ok = app.loadCase(op.Case); S = app.state(); na = sum(strcmp({S.C.fields.badge}, 'ASSUMED'));
    res = mark(res, 3, ok && na > 0, sprintf('%s; %d ASSUMED fields', S.C.msg, na));
    v0 = fieldval(S.C, 'user.T_supply_out');
    [okb, msg] = app.setField('user.T_supply_out', 100, 'degC'); S = app.state();
    res = mark(res, 4, ~okb && fieldval(S.C, 'user.T_supply_out') == v0, msg);
    [okg, msg] = app.setField('design_basis.Q_dis', 2.2, 'MW'); S = app.state(); q1 = fieldval(S.C, 'design_basis.Q_dis');
    app.reset(); S = app.state(); q2 = fieldval(S.C, 'design_basis.Q_dis');
    res = mark(res, 5, okg && abs(q1 - 2.2e6) < 1e-6 && abs(q2 - 2.0e6) < 1e-6, sprintf('%s; after reset %.6g W', msg, q2));
    if op.RunEngine
        R = app.run(); S = app.state(); rd = R.meta.run_dir;
        fs = {'manifest.json', 'run.log', 'tables/kpi.csv', 'anchor.mat'}; ex = cellfun(@(f) exist(fullfile(rd, f), 'file') == 2, fs);
        res = mark(res, 6, ~strncmp(R.meta.status, 'FAILED', 6) && all(ex), sprintf('%s in %s', R.meta.status, rd));
        res = mark(res, 7, isequal(S.R.ec.towler.LCOH, R.ec.towler.LCOH) && abs(R.ec.towler.LCOH - 12.2012797832) < 1e-6, sprintf('LCOH %.10g', R.ec.towler.LCOH));
        H = app.handles(); bad = {};
        for i = 1:numel(T)
            if any(strcmp(T(i).id, {'automation', 'sensitivity'})), continue; end
            if isempty(findobj(H.grid.(T(i).id), 'Type', 'uitable')), bad{end + 1} = T(i).id; end %#ok<AGROW>
        end
        res = mark(res, 8, isempty(bad), ['tabs without a table: ' strjoin(bad, ', ')]);
        A = app.replay('CT-01'); res = mark(res, 9, ~isempty(A) && ~isempty(A.rows), sprintf('CT-01 %s, %d criteria', A.status, numel(A.rows)));
        P = app.sensPoint('t_ins', 0.40, 'm'); res = mark(res, 10, ~isempty(P) && ~isempty(P.constraints), sprintf('status %s', P.status));
        X = app.exportReport(fullfile(d, 'export')); res = mark(res, 11, numel(X.files) > 20, sprintf('%d files', numel(X.files)));
    end
    f = app.fig; app.close(); res = mark(res, 12, ~isvalid(f), 'closed');
catch err
    i = find(strcmp({res.status}, 'NOT RUN'), 1); if ~isempty(i), res(i).status = 'FAIL'; res(i).detail = sprintf('%s: %s', err.identifier, err.message); end
    try, if ~isempty(app), app.close(); end, catch, end %#ok<NOCOM>
end
writelog(d, res, ctx);
fprintf('GUI smoke test: %d PASS, %d FAIL, %d NOT RUN — log %s\n', sum(strcmp({res.status}, 'PASS')), sum(strcmp({res.status}, 'FAIL')), sum(strcmp({res.status}, 'NOT RUN')), d);
end

function res = mark(res, i, ok, detail)
if ok, res(i).status = 'PASS'; else, res(i).status = 'FAIL'; end
res(i).detail = detail;
end

function v = fieldval(C, path)
dot = find(path == '.', 1); v = C.raw.(path(1:dot - 1)).(path(dot + 1:end)).value;
end

function writelog(d, res, ctx)
fid = fopen(fullfile(d, 'smoke_log.csv'), 'w');
fprintf(fid, 'step,status,detail,platform\n');
for i = 1:numel(res), fprintf(fid, '"%s",%s,"%s",%s\n', res(i).step, res(i).status, strrep(res(i).detail, '"', ''''), ctx.platform); end
fclose(fid);
end
