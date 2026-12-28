function S = goto(S, target, why)
%CTL.GOTO  State transition with logging; S11 is terminal until a manual reset (restart conditions, State_Table).
if strcmp(S.state, target), return; end
if strcmp(S.state, 'S11') && ~S.flags.reset
    S = ctl.logev(S, 'REFUSED', target, sprintf('transition S11 -> %s refused (manual reset required)', target)); return;
end
S = ctl.logev(S, 'STATE', target, sprintf('%s -> %s (%s)', S.state, target, why));
S.state = target;
S = ctl.sequence(S);
end
