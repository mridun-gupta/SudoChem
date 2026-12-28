function S = interlock(S, ilid, cause)
%CTL.INTERLOCK  Activate (latch) an interlock: apply its Cause_Effect_Matrix actions as overrides on the final
%   elements (separate trip path — they win over BPCS and forced outputs), the duty/standby change-over (IL-08),
%   fail-safe of all outputs (IL-16, IL-17) and the state target (HOLD → S4, SAFE STATE → S11). Re-triggering an
%   active interlock has no further effect. Reset is manual only (not automatic).
CC = S.CC; k = find(strcmp(CC.il_ids, ilid), 1);
if isempty(k), error('ENERGY025:control_logic:badTable', 'Interlock %s not in the C&E matrix.', ilid); end
if S.il.active(k) && ~strcmp(ilid, 'IL-08'), return; end
S.il.active(k) = true; if isnan(S.il.t(k)), S.il.t(k) = S.t; S.il.cause{k} = cause; end
I = CC.interlocks(k);
S = ctl.logev(S, 'INTERLOCK', ilid, sprintf('%s activated by %s: %s', ilid, cause, strjoin(I.actions, '; ')));
AM = CC.action_map;
for a = 1:numel(I.actions)
    j = find(strcmp({AM.action}, I.actions{a}), 1);
    if isempty(j), error('ENERGY025:control_logic:badTable', 'Action %s has no element mapping.', I.actions{a}); end
    cmds = AM(j).commands;
    for c = 1:numel(cmds)
        e = cmds(c).element; v = cmds(c).value;
        switch e
            case 'STANDBY'
                if strcmp(S.flags.duty, 'A'), off = 'P-201A'; on = 'P-201B'; S.flags.duty = 'B';
                else, off = 'P-201B'; on = 'P-201A'; S.flags.duty = 'A'; end
                S.el.ovr(ctl.idx(S, off)) = 0;
                S = ctl.start_pump(S, on, 'IL-08 standby start');
            case 'XV-VESSEL'
                for q = '12', S.el.ovr(ctl.idx(S, ['XV-1' S.flags.vessel q])) = 0; end
            case 'XV-1ALL'
                for vv = 'ABCD', for q = '12', S.el.ovr(ctl.idx(S, ['XV-1' vv q])) = 0; end, end
            otherwise
                S.el.ovr(ctl.idx(S, e)) = v;
        end
    end
end
if any(strcmp(ilid, {'IL-16', 'IL-17'}))
    S.flags.failsafe = true; S = ctl.logev(S, 'INTERLOCK', ilid, 'all outputs to configured fail-safe values');
end
if strcmp(ilid, 'IL-17') && S.x.ESD > 0, S.flags.esd = true; end
if strcmp(I.target, 'S11'), S = ctl.goto(S, 'S11', ilid);
elseif strcmp(I.target, 'S4') && ~strcmp(S.state, 'S11'), S = ctl.goto(S, 'S4', ilid); end
end
