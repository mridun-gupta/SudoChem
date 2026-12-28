function S = start_pump(S, tag, why)
%CTL.START_PUMP  Pump start request: refused when a start inhibit (IL-13) is active, in S11 (manual reset
%   required) or without power; otherwise the BPCS command is set and the start delay begins.
inh = S.el.ovr(ctl.idx(S, 'INH-PUMP')) == 1;
if inh || strcmp(S.state, 'S11') || S.x.PWR == 0 || S.flags.failsafe
    S.refused{end + 1} = tag;
    S = ctl.logev(S, 'REFUSED', tag, sprintf('start of %s refused (%s)', tag, why)); return;
end
i = ctl.idx(S, tag);
S.el.bpcs(i) = 1; S.el.ovr(i) = NaN; S.el.start_t(i) = S.t;
S = ctl.logev(S, 'CMD', tag, sprintf('start %s (%s)', tag, why));
end
