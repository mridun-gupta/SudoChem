function S = alarms(S, Y, Q, dt)
%CTL.ALARMS  Alarm evaluation with set point, deadband (hysteresis on clearing), on-delay, state-based
%   suppression (active_states) and masks (pump running), as Alarm_Interlock_Register.csv. A raised alarm with an
%   interlock reference triggers ctl.interlock. After an ESD/power-loss trip, consequential alarms are suppressed
%   (first-out recorded). Discrete diagnostics: PWRLOSS, COMMSLOSS, HBLOSS, ESD, HTFAULT, ZDA, SENFAULT, RECFAULT, YA201.
al = S.al; D = al.def; st = S.state; if strcmp(st, 'S6b'), st6 = 'S6'; else, st6 = st; end
iA = ctl.idx(S, 'P-201A'); iB = ctl.idx(S, 'P-201B');
runA = S.el.pos(iA) > 0.05; runAny = runA || S.el.pos(iB) > 0.05;
disc = struct('PWRLOSS', 1 - S.x.PWR, 'COMMSLOSS', 1 - S.x.COMMS, 'HBLOSS', 1 - S.x.HB, 'ESD', S.x.ESD, ...
              'HTFAULT', 1 - S.x.HTPWR, 'ZDA', double(S.diag.zda), 'SENFAULT', S.diag.sen, 'RECFAULT', S.diag.rec, 'YA201', S.x.YA201);
for k = 1:numel(D)
    a = D(k); sig = a.signal; good = true;
    switch sig
        case 'LS101', v = S.x.LEVEL;
        case 'LT101', v = Y.LEVEL; if isfield(Q, 'LEVEL'), good = Q.LEVEL; end
        otherwise
            if isfield(disc, sig), v = disc.(sig); else, v = Y.(sig); end
            if isfield(Q, sig), good = Q.(sig); end
    end
    enabled = good;
    if ~isempty(a.active_states), enabled = enabled && (any(strcmp(a.active_states, st)) || any(strcmp(a.active_states, st6))); end
    if strcmp(a.mask, 'pump_running')
        if any(strcmp(sig, {'PDT201', 'VT201', 'PT201'})), enabled = enabled && runA; else, enabled = enabled && runAny; end
    end
    if S.flags.esd && ~any(strcmp(a.tag, {'ESD-1', 'XA-PWR'})), enabled = false; end
    switch a.kind
        case 'H', if al.active(k), c = v > a.sp - a.db; else, c = v > a.sp; end
        case 'L', if al.active(k), c = v < a.sp + a.db; else, c = v < a.sp; end
        otherwise, c = v > 0.5;
    end
    c = c && enabled;
    if c
        al.timer(k) = al.timer(k) + dt;
        if ~al.active(k) && al.timer(k) >= a.delay - 1e-9
            al.active(k) = true; al.n(k) = al.n(k) + 1;
            if isnan(al.first(k)), al.first(k) = S.t; end
            S = ctl.logev(S, 'ALARM', a.tag, sprintf('%s raised (%s, set point %g)', a.tag, a.register_tag, a.sp));
            if ~isempty(a.il)
                if isempty(S.flags.first_out), S.flags.first_out = a.tag; end
                S.al = al; S = ctl.interlock(S, a.il, a.tag); al = S.al;
            end
        end
    else
        al.timer(k) = 0;
        if al.active(k)
            al.active(k) = false; S = ctl.logev(S, 'CLEAR', a.tag, [a.tag ' cleared']);
        end
    end
end
S.al = al;
end
