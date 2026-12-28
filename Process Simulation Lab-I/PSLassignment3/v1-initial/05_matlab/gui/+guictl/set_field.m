function [C, ok, msg] = set_field(C, path, value, unit, ctx)
%GUICTL.SET_FIELD  Apply one GUI edit (value in a display unit) and re-validate the whole case with
%   input_validation. On a validation error the edit is NOT applied (C returned unchanged) and the engine's
%   error identifier/message is returned for the status bar. The edited parameter keeps its file unit and is
%   marked provenance 'USER' with the previous value/source recorded (SR-2 traceability). Test GM-03/GM-04.
ok = false; msg = '';
dot = find(path == '.', 1); b = path(1:dot - 1); f = path(dot + 1:end);
if ~isfield(C.raw, b) || ~isfield(C.raw.(b), f)
    msg = sprintf('ENERGY025:guictl:unknownField: %s', path); return;
end
P = C.raw.(b).(f);
if ~(isnumeric(P.value) && isscalar(P.value))
    msg = sprintf('ENERGY025:guictl:notEditable: %s is not a scalar number', path); return;
end
if ischar(value), value = str2double(value); end
if ~isnumeric(value) || ~isscalar(value) || ~isfinite(value)
    msg = sprintf('ENERGY025:guictl:badNumber: %s needs a finite number', path); return;
end
try
    v = guictl.convert(value, unit, P.unit);
catch err
    msg = sprintf('%s: %s', err.identifier, err.message); return;
end
D = C; Pn = P; Pn.value = v; Pn.provenance = 'USER';
Pn.source = sprintf('GUI edit (was %.6g %s; %s)', P.value, P.unit, P.source);
D.raw.(b).(f) = Pn; D.file = ''; D.dirty = true;
D = guictl.revalidate(D, ctx);
if D.ok
    C = D; ok = true; msg = sprintf('%s = %.6g %s accepted (USER); %s', path, value, unit, D.msg);
else
    msg = ['Edit rejected by input_validation — ' D.msg];
end
end
