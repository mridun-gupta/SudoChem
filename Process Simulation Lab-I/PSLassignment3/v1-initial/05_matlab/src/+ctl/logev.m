function S = logev(S, type, tag, text)
%CTL.LOGEV  Append a time-stamped event (t [s], type ALARM|CLEAR|INTERLOCK|STATE|CMD|REFUSED|FAULT, tag, text).
S.ev(end + 1) = struct('t', S.t, 'type', type, 'tag', tag, 'text', text);
end
