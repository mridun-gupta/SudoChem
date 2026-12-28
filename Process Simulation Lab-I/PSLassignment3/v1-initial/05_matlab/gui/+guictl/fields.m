function F = fields(raw)
%GUICTL.FIELDS  Editable/visible parameter list of a decoded case for the input tabs.
%   F(k): tab ('design_basis' | 'operating'), block, name, path, value (file unit), unit (file unit), disp_unit,
%   disp_value, choices (cellstr), source, provenance, badge ('ASSUMED' | 'SOURCED' | 'CALCULATED' | 'USER'),
%   editable (numeric scalar only), text (non-scalar values as text). No calculation: display values come from
%   guictl.convert (engine unit layer).
blocks = {'design_basis', 'design_basis'; 'storage', 'design_basis'; 'user', 'operating'; 'operation', 'operating'; 'drives', 'operating'};
F = struct('tab', {}, 'block', {}, 'name', {}, 'path', {}, 'value', {}, 'unit', {}, 'disp_unit', {}, 'disp_value', {}, ...
           'choices', {}, 'source', {}, 'provenance', {}, 'badge', {}, 'editable', {}, 'text', {});
for b = 1:size(blocks, 1)
    bn = blocks{b, 1}; if ~isfield(raw, bn), continue; end
    fn = fieldnames(raw.(bn));
    for i = 1:numel(fn)
        P = raw.(bn).(fn{i});
        if ~isstruct(P) || ~isfield(P, 'value'), continue; end
        ed = isnumeric(P.value) && isscalar(P.value);
        du = P.unit; ch = {P.unit}; dv = P.value;
        if ed
            try, [ch, du] = guictl.units_for(P.unit); dv = guictl.convert(P.value, P.unit, du); catch, du = P.unit; ch = {P.unit}; end
        end
        switch P.provenance
            case 'ASSUMED-ILLUSTRATIVE', bg = 'ASSUMED';
            otherwise, bg = P.provenance;
        end
        F(end + 1) = struct('tab', blocks{b, 2}, 'block', bn, 'name', fn{i}, 'path', [bn '.' fn{i}], 'value', {P.value}, 'unit', P.unit, ...
                            'disp_unit', du, 'disp_value', {dv}, 'choices', {ch}, 'source', P.source, 'provenance', P.provenance, ...
                            'badge', bg, 'editable', ed, 'text', valtext(P.value)); %#ok<AGROW>
    end
end
end

function s = valtext(v)
if ischar(v), s = v;
elseif iscell(v), s = strjoin(cellfun(@valtext, v(:)', 'UniformOutput', false), ', ');
elseif isnumeric(v) && isscalar(v), s = sprintf('%.6g', v);
elseif isnumeric(v), s = mat2str(v(:)', 6);
elseif islogical(v), s = mat2str(v);
else, s = '?';
end
end
