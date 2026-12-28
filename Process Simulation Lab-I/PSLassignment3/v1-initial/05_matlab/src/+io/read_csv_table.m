function T = read_csv_table(path, spec)
%IO.READ_CSV_TABLE  Read and validate a project CSV (Data_Schema §4).
%
% PURPOSE   Two formats:
%   'wide'  '# key: value' metadata lines, header row, units row, numeric rows (property grids)
%   'long'  header 'quantity,value,unit,T_K,P_Pa,source_id,...' with quoted text fields (02_data/processed)
% INPUTS    path  char;  spec struct: .format 'wide'|'long'; .required cellstr of required columns;
%           .units (wide only) cellstr of expected units in the same order as .required (optional)
% OUTPUTS   T struct: .file, .meta (struct of metadata, wide), .header (cellstr), .units (cellstr, wide),
%           .data (numeric matrix, wide) or .rows (struct array of char fields, long), .col (index map)
% ERRORS    ENERGY025:io:notFound, :badHeader, :missingColumn, :missingValue, :noProvenance
% TESTS     UT-IO-01, IV-04, IV-05 (tests/test_unit_io_units.m, tests/test_invalid_input.m)
% STATUS    P18 implemented.

if exist(path, 'file') ~= 2
    error('ENERGY025:io:notFound', 'Data file not found: %s', path);
end
if nargin < 2, spec = struct(); end
if ~isfield(spec, 'format'), spec.format = 'wide'; end
if ~isfield(spec, 'required'), spec.required = {}; end
txt = fileread(path);
lines = regexp(txt, '\r?\n', 'split');
lines = lines(~cellfun(@isempty, lines));
T = struct('file', path, 'meta', struct(), 'header', {{}}, 'units', {{}});
k = 1;
while k <= numel(lines) && ~isempty(lines{k}) && lines{k}(1) == '#'
    m = regexp(lines{k}, '^#\s*([^:]+):\s*(.*)$', 'tokens', 'once');
    if ~isempty(m)
        T.meta.(matlab.lang.makeValidName(strtrim(m{1}))) = strtrim(m{2});
    end
    k = k + 1;
end
if k > numel(lines)
    error('ENERGY025:io:badHeader', '%s has no header row.', path);
end
T.header = strsplit(lines{k}, ',');
for i = 1:numel(spec.required)
    if ~any(strcmp(T.header, spec.required{i}))
        error('ENERGY025:io:missingColumn', '%s: required column "%s" missing (header: %s).', path, spec.required{i}, lines{k});
    end
end
T.col = struct();
for i = 1:numel(T.header)
    T.col.(matlab.lang.makeValidName(T.header{i})) = i;
end
switch spec.format
    case 'wide'
        if ~isfield(T.meta, 'source_id') || isempty(T.meta.source_id)
            error('ENERGY025:io:noProvenance', '%s: "# source_id:" metadata line missing.', path);
        end
        T.units = strsplit(lines{k + 1}, ',');
        if numel(T.units) ~= numel(T.header)
            error('ENERGY025:io:badHeader', '%s: units row has %d entries, header has %d.', path, numel(T.units), numel(T.header));
        end
        if isfield(spec, 'units')
            for i = 1:numel(spec.units)
                j = find(strcmp(T.header, spec.required{i}));
                if ~strcmp(T.units{j}, spec.units{i})
                    error('ENERGY025:io:badHeader', '%s: column "%s" has unit "%s", expected "%s".', path, spec.required{i}, T.units{j}, spec.units{i});
                end
            end
        end
        body = strjoin(lines(k + 2:end), char(10));
        D = sscanf(strrep(body, ',', ' '), '%f');
        nc = numel(T.header);
        if mod(numel(D), nc) ~= 0 || numel(D) ~= nc * (numel(lines) - k - 1)
            error('ENERGY025:io:missingValue', '%s: non-numeric or missing cells (parsed %d values for %d rows x %d columns).', ...
                path, numel(D), numel(lines) - k - 1, nc);
        end
        T.data = reshape(D, nc, []).';
        if any(isnan(T.data(:)))
            error('ENERGY025:io:missingValue', '%s: NaN values present.', path);
        end
    case 'long'
        rows = struct([]);
        for r = k + 1:numel(lines)
            f = split_quoted(lines{r});
            if numel(f) ~= numel(T.header)
                error('ENERGY025:io:badHeader', '%s line %d: %d fields, header has %d.', path, r, numel(f), numel(T.header));
            end
            s = struct();
            for i = 1:numel(T.header)
                s.(matlab.lang.makeValidName(T.header{i})) = f{i};
            end
            if isfield(s, 'source_id') && isempty(s.source_id)
                error('ENERGY025:io:noProvenance', '%s line %d (%s): empty source_id.', path, r, f{1});
            end
            if isfield(s, 'value') && isempty(s.value)
                error('ENERGY025:io:missingValue', '%s line %d (%s): empty value.', path, r, f{1});
            end
            if isempty(rows), rows = s; else, rows(end + 1) = s; end %#ok<AGROW>
        end
        T.rows = rows;
    otherwise
        error('ENERGY025:io:badHeader', 'Unknown CSV format "%s".', spec.format);
end
end

function f = split_quoted(line)
% split one CSV line, honouring double-quoted fields with embedded commas
f = {}; cur = ''; q = false; i = 1; n = numel(line);
while i <= n
    c = line(i);
    if c == '"'
        if q && i < n && line(i + 1) == '"'
            cur(end + 1) = '"'; i = i + 1;            %#ok<AGROW>
        else
            q = ~q;
        end
    elseif c == ',' && ~q
        f{end + 1} = cur; cur = '';                   %#ok<AGROW>
    else
        cur(end + 1) = c;                              %#ok<AGROW>
    end
    i = i + 1;
end
f{end + 1} = cur;
end
