function r = run_test(CC, T, pp)
%CTL.RUN_TEST  Execute one control test case (Control_Test_Cases.csv row, structured in control_config.json):
%   initialise the configuration in the initial state, inject the faults, simulate to t_end with step dt, and
%   compare every expectation (alarms and their delays, interlocks, final state, criteria, time to safe state)
%   with the simulated outcome. Returns r with per-criterion rows (expected, actual, status) and the
%   time-stamped event / alarm log.
S = ctl.init_sim(CC, T.config, T.init_state, T.init, pp);
F = T.faults; for k = 1:numel(F), F(k).done = false; end
S.faults = F;
tinj = min([F.t]);
dt = T.dt; n = round(T.t_end / dt);
tr = struct('t', zeros(n, 1), 'pos', zeros(n, numel(S.el.tag)), 'FT101', zeros(n, 1), 'FT201', zeros(n, 1), 'TT302', zeros(n, 1), ...
            'PT601', zeros(n, 1), 'LEVEL', zeros(n, 1), 'TTHT', zeros(n, 1), 'state', {cell(n, 1)});
for k = 1:n
    S = ctl.step(S, dt);
    tr.t(k) = S.t; tr.pos(k, :) = S.el.pos; tr.FT101(k) = S.x.FT101; tr.FT201(k) = S.x.FT201; tr.TT302(k) = S.x.TT302;
    tr.PT601(k) = S.x.PT601; tr.LEVEL(k) = S.x.LEVEL; tr.TTHT(k) = S.x.TTHT; tr.state{k} = S.state;
end
E = T.expect; rows = struct('criterion', {}, 'expected', {}, 'actual', {}, 'status', {});
add = @(rows, c, e, a, ok) [rows, struct('criterion', c, 'expected', e, 'actual', a, 'status', pf(ok))];
al = S.al; tags = {al.def.tag};
% ---- alarms
for k = 1:numel(E.alarms)
    a = E.alarms(k); j = find(strcmp(tags, a.tag));
    tf = min(al.first(j));
    if isempty(tf) || isnan(tf)
        rows = add(rows, ['alarm ' a.tag], expd(a), 'not raised', false);
    else
        d = tf - tinj;
        ok = isempty(a.max_delay) || d <= a.max_delay + 1e-9;
        rows = add(rows, ['alarm ' a.tag], expd(a), sprintf('raised at t_inj + %.1f s', d), ok);
    end
end
% ---- interlocks
ils = E.interlocks; if ischar(ils), ils = {ils}; end
for k = 1:numel(ils)
    j = find(strcmp(CC.il_ids, ils{k}));
    if S.il.active(j), act = sprintf('active at t_inj + %.1f s', S.il.t(j) - tinj); else, act = 'not activated'; end
    rows = add(rows, ['interlock ' ils{k}], 'activated', act, S.il.active(j));
end
% ---- final state and time to safe state
rows = add(rows, 'final state', E.final_state, S.state, strcmp(S.state, E.final_state));
% time to the final state counted from the onset of the abnormal condition that caused the first interlock
% (alarm time − alarm delay); for an injected step fault this equals the injection time
t0 = tinj; [til, kil] = min(S.il.t);
if ~isnan(til)
    ja = find(strcmp(tags, S.il.cause{kil}), 1);
    if ~isempty(ja)
        if strcmp(E.t_safe_ref, 'alarm'), t0 = al.first(ja); else, t0 = max(tinj, al.first(ja) - al.def(ja).delay); end
    end
end
tsafe = NaN; ks = find(strcmp(tr.state, E.final_state) & tr.t >= tinj, 1);
if ~isempty(ks) && ~strcmp(T.init_state, E.final_state), tsafe = tr.t(ks) - t0; end
if ~isempty(E.t_safe) && ~isnan(tsafe)
    rows = add(rows, 'time to final state', sprintf('<= %g s from the %s', E.t_safe, ref_text(E.t_safe_ref)), sprintf('%.1f s', tsafe), tsafe <= E.t_safe + 1e-9);
end
% ---- criteria
C = E.checks;
for k = 1:numel(C)
    [ok, ex, ac] = check(C(k), S, tr, tinj, al, tags, CC);
    rows = add(rows, [C(k).what ' ' C(k).target], ex, ac, ok);
end
r = struct('id', T.id, 'case', T.xCase, 'config', T.config, 'init_state', T.init_state, 'final_state', S.state, ...
           'rows', rows, 'status', pf(all(strcmp({rows.status}, 'PASS'))), 'events', S.ev, 't_inject', tinj, ...
           'first_out', S.flags.first_out, 'trace', tr, 'source_text', T.source_text, 'note', T.note);
end

function s = ref_text(r)
if strcmp(r, 'alarm'), s = 'interlock-causing alarm'; else, s = 'condition onset'; end
end

function s = pf(ok)
if ok, s = 'PASS'; else, s = 'FAIL'; end
end

function s = expd(a)
if isempty(a.max_delay), s = 'raised'; else, s = sprintf('raised <= %g s after injection', a.max_delay); end
end

function v = at(tr, field, t, col)
k = find(tr.t >= t - 1e-9, 1); if isempty(k), k = numel(tr.t); end
if nargin < 4, v = tr.(field)(k); else, v = tr.pos(k, col); end
end

function [ok, ex, ac] = check(c, S, tr, tinj, al, tags, CC)
op = c.op; val = c.value; by = c.by; tt = tinj; if ~isempty(by), tt = tinj + by; end
if strcmp(c.ref, 'end'), tt = tr.t(end); end
cmpf = @(x) cmpop(x, op, val);
ex = sprintf('%s %s %g', c.target, op, val); if ~isempty(by), ex = [ex sprintf(' by t_inj + %g s', by)]; end
switch c.what
    case 'elem_pos'
        if strcmp(c.target, 'XV-ALL')
            cols = find(~cellfun(@isempty, strfind(S.el.tag, 'XV-')) & S.el.fail == 0);   % isolation valves (XV-102 fails to DIVERT)
        else
            cols = find(strcmp(S.el.tag, c.target));
        end
        v = arrayfun(@(q) at(tr, '', tt, q), cols);
        ok = all(cmpf(v)); ac = sprintf('max %.3g / min %.3g', max(v), min(v));
    case 'elem_cmd'
        if isfield(S.flags, 'failsafe_t'), d = S.flags.failsafe_t - tinj; else, d = inf; end
        ok = d <= by + 1e-9; ac = sprintf('outputs fail-safe at t_inj + %.2f s', d); ex = sprintf('all outputs fail-safe by t_inj + %g s', by);
    case 'signal'
        v = at(tr, c.target, tt);
        if strcmp(op, 'restored'), ok = v >= val * S.pp.m_dis; ac = sprintf('%.3g kg/s', v); ex = sprintf('%s >= %g x design by t_inj + %g s', c.target, val, by);
        else, ok = cmpf(v); ac = sprintf('%.4g', v); end
    case 'signal_min'
        k = tr.t >= tinj; v = min(tr.(c.target)(k)); ok = cmpf(v); ac = sprintf('min %.4g', v);
    case 'signal_max'
        k = tr.t >= tinj; v = max(tr.(c.target)(k)); ok = cmpf(v); ac = sprintf('max %.6g', v);
    case 'event'
        ok = any(strcmp({S.ev.tag}, c.target)); ac = sprintf('%d events for %s', sum(strcmp({S.ev.tag}, c.target)), c.target); ex = [c.target ' time-stamped in the event log'];
    case 'start_refused'
        ok = any(strcmp(S.refused, c.target)); ac = sprintf('refused starts: %s', strjoin(S.refused, ',')); ex = ['start of ' c.target ' refused'];
    case 'no_interlock'
        ok = ~any(S.il.active); ac = strjoin(CC.il_ids(S.il.active), ','); if isempty(ac), ac = 'none'; end; ex = 'no interlock activated';
    case 'no_alarm'
        j = strcmp(tags, c.target); ok = all(isnan(al.first(j))); ac = sprintf('%s raised %d times', c.target, sum(al.n(j))); ex = [c.target ' not raised'];
    case 'detected_before'
        ta = min(al.first(strcmp(tags, c.target)));
        tb = first_below_for(tr.t, tr.TT302, val, by);
        ok = ~isnan(ta) && ta < tb; ac = sprintf('alarm %.1f s; true < %.1f K for %g s at %.1f s', ta, val, by, tb);
        ex = sprintf('%s before true TT-302 < %.2f K for > %g s', c.target, val, by);
    case 'alarm_after'
        ta = min(al.first(strcmp(tags, c.target)));
        k = find(tr.TT302 < val, 1); tb = tr.t(k); if isempty(tb), tb = NaN; end
        iB = ctl.idx(S, 'BACKUP'); kb = find(tr.pos(:, iB) >= 1, 1); tbk = tr.t(kb); if isempty(tbk), tbk = inf; end
        ok = tbk - tb <= by + 1e-9; ac = sprintf('true < %.2f K at %.1f s; %s at %.1f s; backup at %.1f s', val, tb, c.target, ta, tbk);
        ex = sprintf('user backup within %g s of true TT-302 < %.2f K', by, val);
    case 'zsc_before_level'
        i = ctl.idx(S, c.target); k = find(tr.t >= tinj & tr.pos(:, i) <= 0.02, 1);
        if isempty(k), ok = false; ac = 'never closed'; else, ok = tr.LEVEL(k) < val; ac = sprintf('ZSC at %.1f s, level %.2f %%', tr.t(k), tr.LEVEL(k)); end
        ex = sprintf('%s closed before level %g %%', c.target, val);
    case 'isolated_after'
        ta = min(al.first(strcmp(tags, c.target)));
        cols = [ctl.idx(S, ['XV-1' S.flags.vessel '1']) ctl.idx(S, ['XV-1' S.flags.vessel '2'])];
        k = find(tr.t >= ta & all(tr.pos(:, cols) <= 0.02, 2), 1);
        if isempty(k) || isnan(ta), ok = false; ac = 'not isolated'; else, d = tr.t(k) - ta; ok = d <= val; ac = sprintf('isolated %.1f s after %s', d, c.target); end
        ex = sprintf('vessel isolated <= %g s after %s', val, c.target);
    case 'alarm_before_true'
        ta = min(al.first(strcmp(tags, c.target))); k = find(tr.TTHT <= val, 1);
        if isempty(k), tb = inf; else, tb = tr.t(k); end
        ok = ~isnan(ta) && ta < tb; ac = sprintf('alarm %.0f s; true <= %.2f K at %.0f s', ta, val, tb); ex = sprintf('%s before true T <= %.2f K', c.target, val);
    case 'flash_margin'
        m = min(tr.PT601(tr.t >= tinj)) - S.pp.p_sat_top; ok = m >= val;
        ac = sprintf('min PT-601 - p_sat(top) = %.3f bar', m / 1e5); ex = sprintf('PT-601 >= p_sat(T_top) + %.2f bar', val / 1e5);
    case 'changeover_before'
        j = strcmp(tags, c.target); ta = min(al.first(j)); k8 = find(strcmp(CC.il_ids, 'IL-08')); t8 = S.il.t(k8);
        ok = ~isnan(t8) && (isnan(ta) || ta > t8); ac = sprintf('IL-08 at %.1f s; %s at %s', t8, c.target, num2str(ta)); ex = sprintf('change-over before %s', c.target);
    case 'zsc_after_alarm'
        ta = min(al.first(strcmp(tags, c.ref))); i = ctl.idx(S, c.target); k = find(tr.t >= ta & tr.pos(:, i) <= 0.02, 1);
        if isempty(k) || isnan(ta), ok = false; ac = 'not closed'; else, d = tr.t(k) - ta; ok = d <= val; ac = sprintf('ZSC %.1f s after %s', d, c.ref); end
        ex = sprintf('%s closed <= %g s after %s', c.target, val, c.ref);
    case 'flow_stop_after_alarm'
        ta = min(al.first(strcmp(tags, c.ref))); k = find(tr.t >= ta & tr.FT101 <= 0.05, 1);
        if isempty(k) || isnan(ta), ok = false; ac = 'flow not stopped'; else, d = tr.t(k) - ta; ok = d <= val; ac = sprintf('FT-101 < 0.05 kg/s %.1f s after %s', d, c.ref); end
        ex = sprintf('charge flow stopped <= %g s after %s', val, c.ref);
    case 'first_out'
        ok = strcmp(S.flags.first_out, c.target); ac = ['first-out ' S.flags.first_out]; ex = ['first-out = ' c.target];
    otherwise
        error('ENERGY025:control_logic:badTable', 'Unknown check %s.', c.what);
end
ok = logical(ok);
end

function tb = first_below_for(t, y, thr, dur)
tb = inf; below = y < thr; t0 = NaN;
for k = 1:numel(t)
    if below(k)
        if isnan(t0), t0 = t(k); end
        if t(k) - t0 >= dur, tb = t(k); return; end
    else
        t0 = NaN;
    end
end
end

function ok = cmpop(x, op, v)
switch op
    case '<=', ok = x <= v + 1e-9;
    case '>=', ok = x >= v - 1e-9;
    case '<', ok = x < v;
    case '>', ok = x > v;
    case '==', ok = x == v;
    otherwise, ok = false(size(x));
end
end
