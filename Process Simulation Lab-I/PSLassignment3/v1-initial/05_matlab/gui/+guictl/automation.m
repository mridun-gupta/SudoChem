function A = automation(action, ctx, varargin)
%GUICTL.AUTOMATION  Automation-tab data from control_logic (the tested P19 logic engine; no logic in the GUI).
%   A = guictl.automation('tables', ctx)           states, alarms, interlocks, test list (control_logic 'tables')
%   A = guictl.automation('replay', ctx, testId, R) one fault-injection case of Control_Test_Cases.csv; R (optional
%       main result) supplies the sized plant parameters (sz) as in P19. Returns A.status, A.rows (criterion,
%       expected, actual, status), A.events (t, type, tag, text), A.states (time-ordered state sequence from the
%       event log), A.trace, A.first_out, A.source_text. Test GM-08.
%   The plant proxy is a logic test bed, not a validated process model (A-175…A-182); no SIL is claimed (SR-6).
switch action
    case 'tables'
        T = control_logic('tables', ctx);
        A = T;
    case 'replay'
        id = varargin{1}; sz = [];
        if numel(varargin) > 1 && ~isempty(varargin{2}) && isfield(varargin{2}, 'sz'), sz = varargin{2}.sz; end
        if isempty(sz), r = control_logic('run_test', ctx, id); else, r = control_logic('run_test', ctx, id, sz); end
        A = r;
        ev = r.events; st = {};
        for i = 1:numel(ev)
            if isfield(ev(i), 'type') && any(strcmpi(ev(i).type, {'STATE', 'state'})), st{end + 1} = sprintf('%.1f s  %s', ev(i).t, ev(i).text); end %#ok<AGROW>
        end
        A.states = st;
    otherwise
        error('ENERGY025:guictl:badAction', 'Unknown automation action %s.', action);
end
end
