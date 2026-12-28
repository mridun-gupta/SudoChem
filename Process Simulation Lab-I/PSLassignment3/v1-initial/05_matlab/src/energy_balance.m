function [eb, cyc] = energy_balance(cfg, props, sz, varargin)
%ENERGY_BALANCE  Storage capacity (integral form), daily-cycle simulation and energy balances.
%
% PURPOSE
%   Step 7 of the main sequence (Software_Architecture §6).
%   (1) Required capacity: E_dis = Q_dis·tau; E_nom = E_dis / [eta_dis (f_use - f_hold)]; E_use = f_use E_nom
%       (EQ-S06, CALC-07 §1).
%   (2) Stored energy between two temperatures by the integral form E = m [h(T_hot) - h(T_cold)]
%       = m ∫cp dT (EQ-S01) for any medium (helper mode 'stored').
%   (3) Two-zone daily-cycle simulation to cyclic steady state (+cycle; CALC-10 model), giving charge,
%       discharge and user duties, losses (from the equipment interface sz.loss), pump electricity and the
%       energy closure per period and per cycle for the tank CV and the overall boundary (EQ-A8.15).
%
% INPUTS
%   cfg    validated SI config (input_validation)
%   props  property_models output
%   sz     equipment interface (P18: validated fixture; P19: equipment_sizing output); not needed for
%          'capacity' and 'stored'
%   Name-value: 'Mode' 'full' (default) | 'capacity' | 'stored'
%               'Stored' struct for Mode 'stored': medium ('water'|'T66'|'quartzite'|'concrete'|'steel'),
%                        m [kg], T_hot, T_cold [K], p [Pa] (water only)
%               'Log'    function handle @(msg) for convergence messages
%
% OUTPUTS (SI)
%   eb.capacity : E_dis_req, E_nom, E_use_cap, f_hold [J, -]
%   eb.E_ch, E_dis, E_use, W_el, W_field, W_out, Q_tank, Q_line, Q_line_restart, Q_hx, Q_drive, W_user [J/cycle]
%   eb.eta_st = E_dis/E_ch, eb.eta_rt = E_use/E_ch, eb.eta_HXD = E_use/E_dis [-]
%   eb.f_util = E_use / E_nom [-]; eb.kpi.v_E [m3/J], eb.kpi.e_pump [-] (per usable target energy)
%   eb.periods(k): name, mode, E_in_t, E_out_t, dE_t, res_t, E_in_o, E_out_o, res_o, Q_all, E_el [J]
%   eb.closure: res_t, res_o [J/cycle], max_rel (max |res|/E_ch over periods)
%   eb.mch [kg/s], eb.mu [kg/s], eb.conv (cycle convergence), eb.n_cycles, eb.n_unconv (gas iterations)
%   cyc : struct with fields M (model) and R (cycle.solve result: per-period accumulators, log, history)
%   Mode 'stored': eb.E_stored [J]
%
% UNITS       SI. Electricity and heat in J; kWh/MWh only in reporting.
% ASSUMPTIONS As listed in cfg.prov (A-049, A-051/A-061/A-068 f_use, A-103…A-114, A-070, A-112); sign
%             convention: Q > 0 into the CV, W > 0 out of the CV (DR-11).
% EQUATIONS   EQ-S01, EQ-S02 (approximation, not used), EQ-S06, EQ-S07, EQ-A5.2a, EQ-A8.15, EQ-L11 (zone
%             losses in time), EQ-T01…T04, EQ-B01, EQ-B03
% DEPENDENCIES cycle.build, cycle.solve, ptab.ui
% ERROR HANDLING ENERGY025:energy_balance:badMode, ENERGY025:energy_balance:badInput,
%             ENERGY025:cycle:notConverged, ENERGY025:property_models:outOfRange (propagated);
%             warning ENERGY025:energy_balance:closureFail if |res_o| > 0.1 % of E_ch for any period
% TEST CASES  RG-A…D rows E01–E06, E11, E12, R-E_res_o, K-vE, K-epump; LT-03, LT-14, UT-EB-01/02 (tests/test_limiting.m, tests/test_regression.m)
% TRACEABILITY RTM A§20.4, A§8.15, P§6.2; Python reference calc07_engine.section_common, calc10_engine, calc10_run.post
% STATUS      P18 implemented; regression under GNU Octave 8.4.0 (06_tests/logs). MATLAB NOT RUN.

op = struct('Mode', 'full', 'Stored', [], 'Log', []);
for k = 1:2:numel(varargin), op.(varargin{k}) = varargin{k + 1}; end
d = cfg.design_basis;
% ---------------------------------------------------------------- capacity (EQ-S06, CALC-07 §1)
eb = struct();
E_dis_req = d.Q_dis * d.tau_dis;
f_hold = d.f_loss_day * d.t_hold / 86400;
eb.capacity = struct('E_dis_req', E_dis_req, 'f_hold', f_hold, ...
    'E_nom', E_dis_req / (d.eta_dis * (d.f_use - f_hold)), 'E_use_cap', d.f_use * E_dis_req / (d.eta_dis * (d.f_use - f_hold)));
cyc = struct();
switch op.Mode
    case 'capacity'
        return;
    case 'stored'
        eb.E_stored = stored_energy(props, op.Stored);
        return;
    case 'full'
    otherwise
        error('ENERGY025:energy_balance:badMode', 'Mode must be full, capacity or stored.');
end
if nargin < 3 || isempty(sz)
    error('ENERGY025:energy_balance:badInput', 'Mode full needs the equipment interface sz.');
end
M = cycle.build(cfg, props, sz);
if isempty(op.Log), R = cycle.solve(M); else, R = cycle.solve(M, op.Log); end
cyc = struct('M', M, 'R', R);
% ---------------------------------------------------------------- per-period energy balances
np = numel(R.per);
pr = struct('name', {}, 'mode', {}, 'E_in_t', {}, 'E_out_t', {}, 'dE_t', {}, 'res_t', {}, 'E_in_o', {}, 'E_out_o', {}, ...
            'res_o', {}, 'Q_all', {}, 'E_el', {});
for i = 1:np
    g = R.per(i).acc;
    E_in_t = g.H_S103 + g.H_S202 + g.H_M704 + g.H_U601;
    E_out_t = g.H_S104 + g.H_S201t + g.H_V702 + g.H_W703 + g.Q_tank;
    dE_t = R.per(i).H(2) - R.per(i).H(1);
    Q_all = g.Q_tank + g.Q_line + g.Q_hx_shell + g.Q_drive;
    E_el = g.E_P201 + g.E_P101;
    E_in_o = g.H_S101 + g.W_field + g.H_S301 + g.H_U601 + g.H_M704 + E_el;
    E_out_o = g.H_S102 + g.W_out_S102 + g.H_S302 - g.W_user + g.H_V702 + g.H_W703 + Q_all;
    pr(i) = struct('name', R.per(i).name, 'mode', R.per(i).mode, 'E_in_t', E_in_t, 'E_out_t', E_out_t, 'dE_t', dE_t, ...
                   'res_t', E_in_t - E_out_t - dE_t, 'E_in_o', E_in_o, 'E_out_o', E_out_o, 'res_o', E_in_o - E_out_o - dE_t, ...
                   'Q_all', Q_all, 'E_el', E_el);
end
a = R.acc;
eb.periods = pr;
eb.E_ch = a.H_S101 + a.W_field - a.H_S102 - a.W_out_S102;
eb.E_dis = a.H_S201 - a.H_S202;
eb.E_use = a.H_S302 - a.H_S301;
eb.E_del = eb.E_use;          % P23 (D22-03 / P22b-12): delivered heat at S-302 per cycle; eb.E_use kept as an alias (deprecated name)
eb.W_el = a.E_P201 + a.E_P101;
eb.W_field = a.W_field; eb.W_out = a.W_out_S102;
eb.Q_tank = a.Q_tank; eb.Q_line = a.Q_line; eb.Q_line_restart = a.Q_line_restart;
eb.Q_hx = a.Q_hx_shell; eb.Q_drive = a.Q_drive; eb.W_user = a.W_user;
eb.eta_st = eb.E_dis / eb.E_ch; eb.eta_rt = eb.E_use / eb.E_ch; eb.eta_HXD = eb.E_use / eb.E_dis;
eb.f_util = eb.E_use / eb.capacity.E_nom;
eb.kpi = struct('v_E', sz.storage.V_gross / d.E_use_target, 'e_pump', eb.W_el / d.E_use_target);
cl_t = sum([pr.E_in_t]) - sum([pr.E_out_t]) - sum([pr.dE_t]);
cl_o = sum([pr.E_in_o]) - sum([pr.E_out_o]) - sum([pr.dE_t]);
eb.closure = struct('res_t', cl_t, 'res_o', cl_o, 'max_rel', max(abs([[pr.res_t], [pr.res_o]])) / eb.E_ch, ...
                    'limit_rel', 1e-3, 'definition', 'sum E_in - sum E_out - dE_cv (EQ-A8.15); limit 0.1 % of E_ch');
if eb.closure.max_rel > 1e-3
    warning('ENERGY025:energy_balance:closureFail', 'Energy residual %.3g of E_ch exceeds 0.1 %%.', eb.closure.max_rel);
end
eb.mch = R.mch; eb.mu = R.mu; eb.conv = R.conv; eb.n_cycles = R.n_cycles; eb.n_unconv = a.n_unconv; eb.unconv_dT = a.unconv_dT; eb.it_max = a.it_max;
eb.makeup = R.mk;
eb.Th_range = [min(R.log(:, 2)) max(R.log(:, 2))]; eb.Tc_range = [min(R.log(:, 3)) max(R.log(:, 3))];
end

% =====================================================================================================
function E = stored_energy(props, s)
need = {'medium', 'm', 'T_hot', 'T_cold'};
for k = 1:numel(need)
    if ~isfield(s, need{k})
        error('ENERGY025:energy_balance:badInput', 'Stored-energy input needs %s.', need{k});
    end
end
if s.m < 0
    error('ENERGY025:energy_balance:badInput', 'Mass must be non-negative.');
end
switch s.medium
    case 'water'
        x = props.water.state([s.T_hot; s.T_cold], [s.p; s.p]);
        dh = x(1, 2) - x(2, 2);
    otherwise
        if ~isfield(props.mat, s.medium)
            error('ENERGY025:energy_balance:badInput', 'Unknown medium %s.', s.medium);
        end
        t = props.mat.(s.medium);
        dh = ptab.ui(t, s.T_hot) * [1; 0] - ptab.ui(t, s.T_cold) * [1; 0];
end
E = s.m * dh;      % EQ-S01: m * int cp dT = m [h(T_hot) - h(T_cold)]
end
