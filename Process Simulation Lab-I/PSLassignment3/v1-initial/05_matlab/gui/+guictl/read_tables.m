function V = read_tables(dir_, names)
%GUICTL.READ_TABLES  Read report tables written by reporting_plots (row 1 header, row 2 units) into a view
%   model for display (Sensitivity tab "Show plan tables", Reports tab). Values are shown as written. Test GM-10.
V = struct('title', 'tables', 'tables', struct('title', {}, 'headers', {}, 'units', {}, 'data', {}), ...
           'plots', struct('title', {}, 'xlabel', {}, 'ylabel', {}, 'kind', {}, 'series', {}), 'notes', {{}}, 'datasheets', []);
for i = 1:numel(names)
    f = fullfile(dir_, names{i});
    if exist(f, 'file') ~= 2, V.notes{end + 1} = ['missing: ' f]; continue; end
    L = strsplit(strtrim(fileread(f)), sprintf('\n'));
    h = splitcsv(L{1}); u = splitcsv(L{2}); d = cell(numel(L) - 2, numel(h));
    for r = 3:numel(L)
        c = splitcsv(L{r});
        for j = 1:min(numel(c), numel(h))
            x = str2double(c{j}); if isnan(x) || isempty(regexp(c{j}, '^[-+0-9.eE]+$', 'once')), d{r - 2, j} = c{j}; else, d{r - 2, j} = x; end
        end
    end
    V.tables(end + 1) = struct('title', names{i}, 'headers', {h}, 'units', {u}, 'data', {d});
end
end

function c = splitcsv(s)
% comma split honouring double quotes
c = {}; cur = ''; q = false; s = strtrim(s); if ~isempty(s) && s(end) == sprintf('\r'), s(end) = []; end
for k = 1:numel(s)
    ch = s(k);
    if ch == '"', q = ~q;
    elseif ch == ',' && ~q, c{end + 1} = cur; cur = ''; %#ok<AGROW>
    else, cur(end + 1) = ch; %#ok<AGROW>
    end
end
c{end + 1} = cur;
end
