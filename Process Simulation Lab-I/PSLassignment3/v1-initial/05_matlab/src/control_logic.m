function out = control_logic(action, varargin)
%CONTROL_LOGIC  Discrete-time PLC/DCS logic model: operating states, permissives and transitions, alarms with
%   deadband/delay/suppression, interlocks from the cause-and-effect matrix, fail-safe final elements, and a
%   fault-injection harness for every case in Control_Test_Cases.csv.
%
% PURPOSE
%   A§12–A§13 / P§12–P§13: execute the control philosophy as data (control_config.json generated from
%   State_Table.csv, Cause_Effect_Matrix.csv, Alarm_Interlock_Register.csv and Control_Test_Cases.csv) against a
%   first-order lumped plant proxy, and report expected vs actual behaviour with time-stamped event/alarm logs.
%   This tests LOGIC, not process dynamics; BPCS and candidate SIS functions are both modelled as logic and
%   no SIL or safety integrity is claimed (SR-6).
%
% INPUTS (by action)
%   'tables'   T  = control_logic('tables', ctx)                     → states, interlocks, alarms, elements, tests
%   'init'     S  = control_logic('init', ctx, conf, state, init, pp) → controller + plant state
%   'step'     S  = control_logic('step', S, dt)                      → one scan (dt [s])
%   'run_test' r  = control_logic('run_test', ctx, testId, sz)        → one CT case (sz optional: plant parameters
%                                                                       from the P19 sizing override the defaults)
%   'run_all'  R  = control_logic('run_all', ctx, szmap)              → all 25 cases; szmap optional struct with
%                                                                       fields Base/Alt_1/Alt_2 holding sz
%   ctx: START_HERE context (or struct with field CC = loaded control configuration)
%
% OUTPUTS
%   run_test: r.id, r.status (PASS/FAIL), r.rows (criterion, expected, actual, status), r.events (t, type, tag,
%   text), r.first_out, r.trace (t, positions, key signals), r.source_text (CSV wording)
%   run_all : R.results (struct array as above), R.summary (n_pass, n_fail), R.table (cell rows for CSV export)
%
% UNITS
%   SI (K, Pa, kg/s, s); level in %, vibration in mm/s RMS, positions 0–1.
%
% ASSUMPTIONS
%   Stroke times, start delays, lags and vent capacity are [ASSUMED-ILLUSTRATIVE] (A-175…A-182, control_config
%   plant.notes). Set points are the register values. The plant proxy is not a validated process model.
%
% EQUATIONS
%   none from the Equation_Register (logic); proxy relations documented in +ctl/plant.m
%
% DEPENDENCIES
%   +ctl (load_config, init_sim, step, sequence, plant, measure, diagnostics, alarms, interlock, goto,
%   start_pump, inject, run_test), io.read_json
%
% ERROR HANDLING
%   ENERGY025:control_logic:unknownAction, :unknownTest, :badTable
%
% TEST CASES
%   CT-01…CT-25 (tests/test_p19_control.m — every case, expected vs actual); UT-CL-01 (config integrity:
%   every C&E action mapped, every alarm interlock exists)
%
% TRACEABILITY
%   RTM A§12, A§13, A§20.9; Control_Philosophy.md, HMI_Spec.md, Automation_State_Diagram.mmd
%
% STATUS
%   P19 implemented; tested under GNU Octave 8.4.0. MATLAB NOT RUN.

switch action
    case 'tables'
        CC = ctl.load_config(varargin{1});
        out = struct('states', CC.states, 'interlocks', CC.interlocks, 'alarms', CC.alarms, 'elements', CC.elements, ...
                     'action_map', CC.action_map, 'tests', CC.tests, 'meta', CC.meta);
    case 'init'
        CC = ctl.load_config(varargin{1});
        out = ctl.init_sim(CC, varargin{2}, varargin{3}, varargin{4}, varargin{5});
    case 'step'
        out = ctl.step(varargin{1}, varargin{2});
    case 'run_test'
        CC = ctl.load_config(varargin{1}); id = varargin{2};
        sz = []; if numel(varargin) >= 3, sz = varargin{3}; end
        k = find(strcmp(CC.test_ids, id), 1);
        if isempty(k), error('ENERGY025:control_logic:unknownTest', 'Unknown control test %s.', id); end
        T = CC.tests(k);
        out = ctl.run_test(CC, T, plant_params(CC, T.config, sz));
    case 'run_all'
        CC = ctl.load_config(varargin{1});
        szmap = struct(); if numel(varargin) >= 2 && ~isempty(varargin{2}), szmap = varargin{2}; end
        res = [];
        for k = 1:numel(CC.tests)
            T = CC.tests(k); key = strrep(T.config, '-', '_'); sz = [];
            if isfield(szmap, key), sz = szmap.(key); end
            r = ctl.run_test(CC, T, plant_params(CC, T.config, sz));
            r = rmfield(r, 'trace');
            if isempty(res), res = r; else, res(end + 1) = r; end %#ok<AGROW>
        end
        rows = {};
        for k = 1:numel(res)
            for j = 1:numel(res(k).rows)
                q = res(k).rows(j);
                rows(end + 1, :) = {res(k).id, res(k).config, q.criterion, q.expected, q.actual, q.status}; %#ok<AGROW>
            end
        end
        out = struct('results', res, 'table', {rows}, 'summary', struct('n', numel(res), ...
            'n_pass', sum(strcmp({res.status}, 'PASS')), 'n_fail', sum(strcmp({res.status}, 'FAIL'))));
    otherwise
        error('ENERGY025:control_logic:unknownAction', 'Unknown action %s.', action);
end
end

function pp = plant_params(CC, conf, sz)
pp = CC.plant.per_config.(strrep(conf, '-', '_'));
pp.from_sz = false;
if isempty(sz), return; end
% P19 engine values replace the frozen defaults (consistency is checked in validation_checks)
pp.m_dis = sz.net.flow.dis; pp.m_ch = sz.net.flow.ch;
pp.p_suction = sz.pumps.P201.circuits.normal.p_suction;
if strcmp(conf, 'Base')
    pp.rho_h = sz.vessel.rho_h; pp.rho_c = sz.vessel.rho_c;
    pp.M_per_pct = sz.vessel.V_each * sz.vessel.rho_c / 100;
    if isfield(sz, 'aux'), pp.Vg0 = sz.aux.cycle_summary.Vg_range(1); end
end
pp.from_sz = true;
end
