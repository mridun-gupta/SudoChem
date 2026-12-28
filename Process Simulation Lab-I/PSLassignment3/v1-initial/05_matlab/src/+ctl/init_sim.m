function S = init_sim(CC, conf, init_state, init, pp)
%CTL.INIT_SIM  Controller + plant-proxy state for a configuration and an initial process state.
%   conf 'Base'|'Alt-1'|'Alt-2'; init_state 'S4','S5','S6','S6b','S7'; init: struct of initial signal values;
%   pp: per-configuration plant parameters (CC.plant.per_config.<conf>, possibly overridden from the P19 sz).
P = CC.plant;
S = struct('t', 0, 'conf', conf, 'state', init_state, 'P', P, 'pp', pp, 'CC', CC);
% ---- final elements
E = CC.elements; n = numel(E);
S.el = struct('tag', {{E.tag}}, 'kind', {{E.kind}}, 'fail', [E.fail], 'stroke', [E.stroke_s], 'pos', zeros(1, n), ...
              'bpcs', zeros(1, n), 'ovr', nan(1, n), 'stuck', false(1, n), 'forced', nan(1, n), 'start_t', -inf(1, n), 'disc_t', nan(1, n));
% ---- true process signals
x = struct('TT101', pp.T_hot, 'TT201', pp.T_hot, 'TT302', P.T_user_supply_sp, 'LEVEL', 90.0, 'PT601', P.PIC_sp, ...
           'FT101', 0, 'FT201', 0, 'FT301', 0, 'PDT201', 0.10e5, 'PT201', pp.p_suction, 'VT201', 2.0, 'YA201', 0, ...
           'TTHT', pp.TTHT0, 'TTFND', 353.15, 'PWR', 1, 'COMMS', 1, 'HB', 1, 'ESD', 0, 'HTPWR', 1, 'FANS', 1, 'N2', 1, ...
           'T_amb', 300.15, 'demand', 1.0, 'SPeff', 0, 'Vg', pp.Vg0, 'mN2', 0, 'FT301_fault', NaN, 'gas_fixed', 0);
f = fieldnames(init);
for k = 1:numel(f)
    switch f{k}
        case 'T302', x.TT302 = init.T302;
        case 'LT101', x.LEVEL = init.LT101;
        otherwise, x.(f{k}) = init.(f{k});
    end
end
if strcmp(conf, 'Base') && pp.Vg0 > 0
    x.mN2 = (x.PT601 - pp.p_sat_top) * 0.0280134 * pp.Vg0 / (8.314462618 * pp.T_gas);
end
S.x = x;
% ---- measurement layer (faults), diagnostics, alarms, interlocks, events
S.meas = struct('freeze', struct(), 'mA', struct(), 'drift', struct(), 'bad', struct());
S.diag = struct('xc_timer', 0, 'sen', 0, 'rec', 0, 'm_meas', 0, 'm_true', 0, 'next_rec', 86400, 'zda', 0);
A = CC.alarms; keep = arrayfun(@(a) strcmp(a.cases, 'All') || strcmp(a.cases, conf) || ~isempty(strfind(a.cases, conf)), A);
A = A(keep);
S.al = struct('def', A, 'active', false(1, numel(A)), 'timer', zeros(1, numel(A)), 'first', nan(1, numel(A)), 'n', zeros(1, numel(A)));
S.il = struct('active', false(1, numel(CC.interlocks)), 't', nan(1, numel(CC.interlocks)), 'cause', {cell(1, numel(CC.interlocks))});
S.flags = struct('failsafe', false, 'duty', 'A', 'reset', false, 'first_out', '', 'esd', false, 'vessel', 'B');
S.ev = struct('t', {}, 'type', {}, 'tag', {}, 'text', {});
S.faults = struct('type', {}, 'target', {}, 't', {}, 'value', {}, 'rate', {}, 'limit', {}, 'done', {});
S.refused = {};
% ---- line-up for the initial state (BPCS commands); positions start at the commanded values
S = ctl.sequence(S, true);
S.el.pos = S.el.bpcs;
S.x.SPeff = S.el.pos(strcmp(S.el.tag, 'SP-101'));
S = ctl.plant(S, 0);
S.x.FT201 = S.x.FT201_target; S.x.FT101 = S.x.FT101_target;
if any(strcmp(init_state, {'S6', 'S6b', 'S7'})), S.x.FT301 = 11.5; end
if isfield(init, 'FT301'), S.x.FT301 = init.FT301; end
end
