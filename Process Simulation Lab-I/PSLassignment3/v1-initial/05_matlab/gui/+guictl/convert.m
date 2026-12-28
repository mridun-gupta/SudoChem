function v_out = convert(v, from, to)
%GUICTL.CONVERT  Display conversion between two units of the same kind, through the engine's units.to_si.
%   v_out = (to_si(v, from) − offset_to) / factor_to. Non-numeric values pass through. Test GM-03.
if ~isnumeric(v) || strcmp(from, to), v_out = v; return; end
[si, kf] = units.to_si(v, from);
[~, kt] = units.to_si(1, to);
okkind = strcmp(kf, kt) || (any(strcmp(kf, {'pressure', 'pressure difference'})) && any(strcmp(kt, {'pressure', 'pressure difference'})));
if ~okkind
    error('ENERGY025:guictl:unitKind', 'Cannot convert %s (%s) to %s (%s).', from, kf, to, kt);
end
off = units.to_si(0, to); f = units.to_si(1, to) - off;
v_out = (si - off) / f;
end
