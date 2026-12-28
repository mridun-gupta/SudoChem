function [S, prov] = read_model(name, ctx)
%IO.READ_MODEL  Read a model-data JSON (config/equipment_basis.json, hydraulic_network.json, utilities_basis.json,
%   cost_model.json) and convert every parameter object {value, unit, source, provenance} to its SI value.
%   Tables ({columns, units, rows, source}) and plain fields are returned unchanged.
%   prov: struct array path/source/provenance/unit_in for every converted parameter (traceability).
% ERRORS  ENERGY025:io:notFound, ENERGY025:io:badJson, ENERGY025:units:*, ENERGY025:io:noProvenance (missing source)
p = io.find_input(name, 'config', ctx);
raw = io.read_json(p);
prov = struct('path', {}, 'source', {}, 'provenance', {}, 'unit_in', {});
[S, prov] = walk(raw, '', prov);
end

function [x, prov] = walk(x, pth, prov)
if isstruct(x) && isscalar(x) && isfield(x, 'value') && isfield(x, 'unit') && isfield(x, 'source')
    if isempty(x.source)
        error('ENERGY025:io:noProvenance', 'Model parameter %s has no source.', pth);
    end
    pr = '';
    if isfield(x, 'provenance'), pr = x.provenance; end
    prov(end + 1) = struct('path', pth, 'source', x.source, 'provenance', pr, 'unit_in', x.unit);
    [x, ~] = units.to_si(x.value, x.unit);
    return;
end
if isstruct(x) && isscalar(x)
    f = fieldnames(x);
    for i = 1:numel(f)
        [x.(f{i}), prov] = walk(x.(f{i}), [pth '.' f{i}], prov);
    end
end
end
