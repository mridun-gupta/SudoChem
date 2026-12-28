function T = read_text_csv(p)
%IO.READ_TEXT_CSV  Read a plain CSV with a header row and quoted text fields into a struct of cellstr columns
%   (field names made valid with matlab.lang.makeValidName). Used for registers, benchmark maps and bounds.
% ERRORS ENERGY025:io:notFound
if exist(p, 'file') ~= 2, error('ENERGY025:io:notFound', 'CSV not found: %s', p); end
txt = fileread(p); L = regexp(txt, '\r?\n', 'split'); L = L(~cellfun(@isempty, L));
h = split_q(L{1});
for k = 1:numel(h), T.(matlab.lang.makeValidName(h{k})) = cell(numel(L) - 1, 1); end
for i = 2:numel(L)
    f = split_q(L{i});
    for k = 1:numel(h)
        if k <= numel(f), T.(matlab.lang.makeValidName(h{k})){i - 1} = f{k}; else, T.(matlab.lang.makeValidName(h{k})){i - 1} = ''; end
    end
end
end

function f = split_q(line)
f = {}; cur = ''; q = false;
for i = 1:numel(line)
    c = line(i);
    if c == '"', q = ~q;
    elseif c == ',' && ~q, f{end + 1} = cur; cur = ''; %#ok<AGROW>
    else, cur(end + 1) = c; %#ok<AGROW>
    end
end
f{end + 1} = cur;
end
