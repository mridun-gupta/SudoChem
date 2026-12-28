function c = effective(S, i)
%CTL.EFFECTIVE  Effective command of element i: fail-safe value (power / I-O loss, ESD) > interlock override
%   (separate trip path) > forced BPCS output (fault) > BPCS command.
if S.flags.failsafe, c = S.el.fail(i);
elseif ~isnan(S.el.ovr(i)), c = S.el.ovr(i);
elseif ~isnan(S.el.forced(i)), c = S.el.forced(i);
else, c = S.el.bpcs(i);
end
end
