function app = energy025_app(varargin)
%ENERGY025_APP  ENERGY-025 GUI prototype — programmatic uifigure app (P17 decision G17-2, default applied).
%
% PURPOSE
%   Graphical front end for the tested engine: 13 tabs (assignment §21 ∪ Project Instructions §19, DR-01), unit-aware
%   validated inputs with provenance badges, Run / Reset / Load / Save case, load a finished run folder, status bar
%   with convergence, warnings and errors, results tables and plots, datasheet and report export, automation replay
%   of the fault-injection cases, and single-point sensitivity with constraint margins.
%
% USAGE (MATLAB R2020b or later [ASSUMED-ILLUSTRATIVE target, OI-64]; not supported by GNU Octave)
%   addpath('<root>/05_matlab'); ctx = START_HERE('GUI', true); app = energy025_app();
%   app = energy025_app('Visible', 'off', 'Case', 'A')   % programmatic / headless (smoke test)
%   app.loadCase('B'); app.run(); app.setField('design_basis.Q_dis', 2.5, 'MW'); app.reset(); app.close();
%
% INPUTS (name-value)
%   'Visible' 'on' (default) | 'off';  'Case' '' (default, nothing loaded) | 'A'…'D' | case file;  'Ctx' START_HERE ctx
%
% OUTPUTS
%   app  struct of function handles (the GUI API used by the buttons and by gui_smoke_test):
%     loadCase(src) loadRun(dir) setField(path, value, unit) reset() saveCase(file) run() replay(testId)
%     sensPoint(key, value, unit) exportReport(dir) exportDatasheets(dir) state() status() tabTitles() close()
%   and app.fig (uifigure handle).
%
% UNITS
%   Inputs are shown in display units chosen per field; conversion to and from the file unit is done by the engine
%   unit layer (guictl.convert → units.to_si). Results are SI converted for display only.
%
% ASSUMPTIONS
%   None of its own. The GUI performs no engineering calculation: every callback calls guictl.* (presenter, tested
%   headless under Octave, tests/test_p21_guictl.m) which calls only main, input_validation, control_logic,
%   sens.anchor/sens.evaluate and reporting_plots (lint GM-11). Results are labelled PRELIMINARY, NOT VALIDATED.
%
% DEPENDENCIES
%   MATLAB: uifigure, uigridlayout, uitabgroup, uitab, uitable, uiaxes, uibutton, uidropdown, uieditfield,
%   uitextarea, uilabel, uistyle/addStyle (R2019b+), uigetfile/uiputfile/uigetdir; gui/+ui, gui/+guictl; engine src/.
%
% ERROR HANDLING
%   ENERGY025:energy025_app:unsupported  run under Octave (uifigure missing)
%   Engine errors are caught by guictl and shown in the status bar (never silently ignored).
%
% TEST CASES
%   GT-01 gui_smoke_test (MATLAB only; NOT RUN in the P21 workspace); GUI_Manual_Test_Checklist.md (GT-M01…M20)
%
% TRACEABILITY
%   RTM A§21.1–21.16, P§19.1–19.10; Software_Architecture §9, §18
%
% STATUS
%   P21 written as text. NOT RUN: MATLAB is not available in the P21 workspace and Octave 8.4 has no uifigure.
op = struct('Visible', 'on', 'Case', '', 'Ctx', []);
for k = 1:2:numel(varargin), op.(varargin{k}) = varargin{k + 1}; end
if exist('uifigure', 'file') == 0 && exist('uifigure', 'builtin') == 0
    error('ENERGY025:energy025_app:unsupported', 'energy025_app needs MATLAB (uifigure); it is not supported by GNU Octave.');
end
ctx = op.Ctx; if isempty(ctx), ctx = START_HERE('GUI', true); end
TABS = guictl.tabs();
S = struct('C', [], 'C0', [], 'R', [], 'anc', [], 'ctl', [], 'msg', {{}});

% ---------------------------------------------------------------- layout
fig = uifigure('Name', 'ENERGY-025 — CSP thermal storage (PRELIMINARY ACADEMIC MODEL)', 'Visible', op.Visible, 'Position', [60 60 1360 860]);
G = uigridlayout(fig, [4 1]); G.RowHeight = {26, 36, '1x', 110};
uilabel(G, 'Text', 'PRELIMINARY ACADEMIC MODEL — results are verified against the stated equations only, NOT validated against plant data. ASSUMED values are illustrative (SR-2, SR-6).', ...
        'FontWeight', 'bold', 'FontColor', [0.70 0.10 0.10]);
TB = uigridlayout(G, [1 10]); TB.ColumnWidth = {90, 90, 90, 90, 90, 110, 120, 120, 60, '1x'}; TB.Padding = [0 0 0 0];
H.caseDrop = uidropdown(TB, 'Items', {'A', 'B', 'C', 'D'}, 'Value', 'A');
uibutton(TB, 'Text', 'Load case', 'ButtonPushedFcn', @(~, ~) loadCase(H.caseDrop.Value));
uibutton(TB, 'Text', 'Open file…', 'ButtonPushedFcn', @(~, ~) openFile());
uibutton(TB, 'Text', 'Save case…', 'ButtonPushedFcn', @(~, ~) saveCase(''));
uibutton(TB, 'Text', 'Reset to case', 'ButtonPushedFcn', @(~, ~) reset());
H.runBtn = uibutton(TB, 'Text', 'Run / Calculate', 'FontWeight', 'bold', 'ButtonPushedFcn', @(~, ~) run());
uibutton(TB, 'Text', 'Load run folder…', 'ButtonPushedFcn', @(~, ~) loadRun(''));
uibutton(TB, 'Text', 'Export report…', 'ButtonPushedFcn', @(~, ~) exportReport(''));
H.lamp = uilamp(TB, 'Color', [0.6 0.6 0.6]);
H.caseLbl = uilabel(TB, 'Text', 'No case loaded');
TG = uitabgroup(G);
for i = 1:numel(TABS)
    H.tab.(TABS(i).id) = uitab(TG, 'Title', TABS(i).title, 'Tag', TABS(i).id);
    H.grid.(TABS(i).id) = uigridlayout(H.tab.(TABS(i).id), [1 1], 'Scrollable', 'on');
end
H.status = uitextarea(G, 'Editable', 'off', 'Value', {'Ready. Load a case (A–D) or a run folder.'});
buildAutomationControls(); buildSensitivityControls();
app = struct('fig', fig, 'loadCase', @loadCase, 'loadRun', @loadRun, 'setField', @setField, 'reset', @reset, ...
             'saveCase', @saveCase, 'run', @run, 'replay', @replay, 'sensPoint', @sensPoint, 'exportReport', @exportReport, ...
             'exportDatasheets', @exportDatasheets, 'state', @getState, 'status', @getStatus, ...
             'tabTitles', @getTabTitles, 'close', @closeApp, 'handles', @getHandles);
if ~isempty(op.Case), loadCase(op.Case); end

% ================================================================ callbacks (no engineering calculations)
    function ok = loadCase(src)
        say(sprintf('Loading case %s …', txt(src)));
        S.C = guictl.load_case(src, ctx); S.C0 = S.C; ok = S.C.ok;
        H.caseLbl.Text = sprintf('Case %s (%s) %s', S.C.case_id, S.C.raw.meta.configuration, ternary(S.C.dirty, '[edited]', ''));
        renderInputs(); say(S.C.msg, ~ok);
    end
    function openFile()
        [f, p] = uigetfile('*.json', 'Open case JSON'); if isequal(f, 0), return; end
        loadCase(fullfile(p, f));
    end
    function [ok, msg] = setField(path, value, unit)
        if isempty(S.C), ok = false; msg = 'No case loaded.'; say(msg, true); return; end
        [S.C, ok, msg] = guictl.set_field(S.C, path, value, unit, ctx);
        H.caseLbl.Text = sprintf('Case %s %s', S.C.case_id, ternary(S.C.dirty, '[edited]', ''));
        renderInputs(); say(msg, ~ok);
    end
    function reset()
        if isempty(S.C0), say('Nothing to reset.', true); return; end
        S.C = S.C0; renderInputs(); H.caseLbl.Text = sprintf('Case %s (reset to file)', S.C.case_id); say('Reset to the loaded case file.');
    end
    function file = saveCase(file)
        if isempty(S.C), say('No case loaded.', true); file = ''; return; end
        if isempty(file)
            [f, p] = uiputfile('*.json', 'Save case as', sprintf('case_%s_edited.json', S.C.case_id)); if isequal(f, 0), file = ''; return; end
            file = fullfile(p, f);
        end
        file = guictl.save_case(S.C, file); say(['Case saved to ' file ' (never overwrites).']);
    end
    function R = run()
        if isempty(S.C), say('Load a case first.', true); R = []; return; end
        H.lamp.Color = [0.95 0.75 0.10]; H.runBtn.Enable = 'off'; say('Running main … (Case A ≈ 2.5 min, B/C ≈ 12 min)'); drawnow;
        [R, msg] = guictl.run_case(S.C, ctx);
        H.runBtn.Enable = 'on';
        if strncmp(R.meta.status, 'FAILED', 6)
            H.lamp.Color = [0.8 0.1 0.1]; say(msg, true); return;
        end
        S.R = R; S.anc = [];
        H.lamp.Color = ternary(strcmp(R.meta.status, 'COMPLETE'), [0.1 0.6 0.1], [0.9 0.6 0.1]);
        renderResults(); H.status.Value = guictl.status_lines(R);
    end
    function loadRun(d)
        if isempty(d), d = uigetdir(ctx.dirs.outputs, 'Select a main() run folder'); if isequal(d, 0), return; end, end
        try
            S.R = guictl.load_run(d, ctx); S.anc = [];
            renderResults(); H.status.Value = [{['Loaded run ' d]}, guictl.status_lines(S.R)];
            if isempty(S.C), S.C = guictl.load_case(S.R.cfg.meta.xCase, ctx); S.C0 = S.C; renderInputs(); end
        catch err
            say(sprintf('%s: %s', err.identifier, err.message), true);
        end
    end
    function A = replay(id)
        say(sprintf('Replaying %s (control_logic) …', id)); drawnow;
        try
            A = guictl.automation('replay', ctx, id, S.R);
            ui.render_view(H.autoOut, struct('title', id, 'tables', struct('title', {sprintf('%s: %s — expected vs actual', id, A.status), 'Events (time-stamped)', 'State sequence'}, ...
                'headers', {{'criterion', 'expected', 'actual', 'status'}, {'t', 'type', 'tag', 'text'}, {'state change'}}, 'units', {{'-', '-', '-', '-'}, {'s', '-', '-', '-'}, {'-'}}, ...
                'data', {rows4(A.rows), evrows(A.events), A.states(:)}), 'plots', struct('title', {}, 'xlabel', {}, 'ylabel', {}, 'kind', {}, 'series', {}), ...
                'notes', {{'Logic test bed with a lumped plant proxy (A-175…A-182) — not a validated process model; no SIL claimed (SR-6).'}}, 'datasheets', []));
            say(sprintf('%s replay %s', id, A.status), ~strcmp(A.status, 'PASS'));
        catch err
            A = []; say(sprintf('%s: %s', err.identifier, err.message), true);
        end
    end
    function P = sensPoint(key, value, unit)
        if isempty(S.R), say('Run or load a case first.', true); P = []; return; end
        if isempty(S.anc), say('Building sensitivity anchor …'); drawnow; S.anc = sens.anchor(S.R, ctx); end
        P = guictl.sens_point(S.anc, key, value, unit);
        ui.render_view(H.sensOut, struct('title', 'point', 'tables', struct('title', {sprintf('KPIs at %s = %s %s (status %s)', key, txt(value), unit, P.status), 'Constraint margins (≥ 0 met)'}, ...
            'headers', {{'metric', 'value', 'unit'}, {'constraint', 'value', 'limit', 'margin', 'status', 'note'}}, 'units', {{'-', 'SI', '-'}, {'-', 'SI', 'SI', 'SI', '-', '-'}}, ...
            'data', {P.metrics, P.constraints}), 'plots', struct('title', {}, 'xlabel', {}, 'ylabel', {}, 'kind', {}, 'series', {}), 'notes', {[{P.note}, P.flags]}, 'datasheets', []));
        say(sprintf('Sensitivity point %s: %s', key, P.status), strncmp(P.status, 'ERROR', 5));
    end
    function out = exportReport(d)
        if isempty(S.R), say('Nothing to export.', true); out = []; return; end
        if isempty(d), d = fullfile(ctx.dirs.outputs, ['gui_export_' datestr(now, 'yyyymmdd_HHMMSS')]); end
        out = guictl.export(S.R, 'report', d); say(sprintf('Report exported: %d files in %s (figures: %s)', numel(out.files), out.dir, out.render_status));
    end
    function out = exportDatasheets(d)
        if isempty(S.R), say('Nothing to export.', true); out = []; return; end
        if isempty(d), d = fullfile(ctx.dirs.outputs, ['gui_datasheets_' datestr(now, 'yyyymmdd_HHMMSS')]); end
        out = guictl.export(S.R, 'datasheets', d); say(sprintf('Datasheets exported to %s', out.dir));
    end
    function s = getState()
        s = S;
    end
    function v = getStatus()
        v = H.status.Value;
    end
    function h = getHandles()
        h = H;
    end
    function t = getTabTitles()
        t = arrayfun(@(x) x.Title, TG.Children, 'UniformOutput', false); t = t(:)';
    end
    function onKey(src)
        K2 = guictl.sens_keys(); H.sUnit.Value = K2{strcmp(K2(:, 1), src.Value), 2};
    end
    function closeApp()
        if isvalid(fig), delete(fig); end
    end

% ================================================================ rendering helpers (layout only)
    function renderInputs()
        for t = {'design_basis', 'operating'}
            V = guictl.view(S.R, t{1}, S.C);
            ui.render_view(H.grid.(t{1}), V, @(path, val, unit) setField(path, val, unit));
        end
    end
    function renderResults()
        for i2 = 1:numel(TABS)
            id = TABS(i2).id;
            if any(strcmp(id, {'design_basis', 'operating', 'automation', 'sensitivity'})), continue; end
            ui.render_view(H.grid.(id), guictl.view(S.R, id), [], @(D) exportDatasheets(''));
        end
        renderInputs();
    end
    function buildAutomationControls()
        g = H.grid.automation; g.RowHeight = {30, 220, '1x'}; g.ColumnWidth = {'1x'};
        r1 = uigridlayout(g, [1 3]); r1.ColumnWidth = {260, 100, '1x'}; r1.Padding = [0 0 0 0];
        try
            S.ctl = guictl.automation('tables', ctx); ids = {S.ctl.tests.id};
        catch err
            ids = {'(control config not loaded)'}; say(err.message, true);
        end
        H.ctDrop = uidropdown(r1, 'Items', ids);
        uibutton(r1, 'Text', 'Replay', 'ButtonPushedFcn', @(~, ~) replay(H.ctDrop.Value));
        uilabel(r1, 'Text', 'Fault-injection cases of Control_Test_Cases.csv run through control_logic (logic test bed).');
        st = S.ctl; d = {};
        if isstruct(st) && isfield(st, 'states')
            s = st.states; for i2 = 1:numel(s), d(end + 1, :) = {s(i2).id, txt(s(i2).name)}; end %#ok<AGROW>
        end
        uitable(g, 'Data', d, 'ColumnName', {'state', 'name'});
        H.autoOut = uigridlayout(g, [1 1], 'Scrollable', 'on');
    end
    function buildSensitivityControls()
        g = H.grid.sensitivity; g.RowHeight = {30, '1x'}; g.ColumnWidth = {'1x'};
        r1 = uigridlayout(g, [1 6]); r1.ColumnWidth = {160, 120, 90, 100, 140, '1x'}; r1.Padding = [0 0 0 0];
        K = guictl.sens_keys();
        H.sKey = uidropdown(r1, 'Items', K(:, 1)', 'ValueChangedFcn', @(src, ~) onKey(src));
        H.sVal = uieditfield(r1, 'text', 'Value', '');
        H.sUnit = uieditfield(r1, 'text', 'Value', K{1, 2});
        uibutton(r1, 'Text', 'Evaluate', 'ButtonPushedFcn', @(~, ~) sensPoint(H.sKey.Value, H.sVal.Value, H.sUnit.Value));
        uibutton(r1, 'Text', 'Show plan tables…', 'ButtonPushedFcn', @(~, ~) showPlan());
        uilabel(r1, 'Text', 'Surrogate around the loaded run (A-183) — screening only.');
        H.sensOut = uigridlayout(g, [1 1], 'Scrollable', 'on');
    end
    function showPlan()
        d = uigetdir(ctx.dirs.outputs, 'Select a sensitivity plan folder'); if isequal(d, 0), return; end
        V = guictl.read_tables(fullfile(d, 'tables'), {'operating_window.csv', 'tornado_all.csv', 'opt_summary.csv', 'm1_percentiles.csv'});
        ui.render_view(H.sensOut, V);
    end
    function say(m, isErr)
        if nargin < 2, isErr = false; end
        pre = ''; if isErr, pre = 'ERROR/REJECTED: '; end
        H.status.Value = [{[datestr(now, 'HH:MM:SS') '  ' pre m]}; H.status.Value(:)];
    end
end

% =====================================================================================================
function v = ternary(c, a, b)
if c, v = a; else, v = b; end
end

function s = txt(v)
if ischar(v), s = v; elseif isnumeric(v), s = num2str(v); else, s = '?'; end
end

function d = rows4(r)
d = cell(numel(r), 4);
for i = 1:numel(r), d(i, :) = {txt(r(i).criterion), txt(r(i).expected), txt(r(i).actual), txt(r(i).status)}; end
end

function d = evrows(e)
d = cell(numel(e), 4);
for i = 1:numel(e), d(i, :) = {e(i).t, e(i).type, e(i).tag, e(i).text}; end
end
