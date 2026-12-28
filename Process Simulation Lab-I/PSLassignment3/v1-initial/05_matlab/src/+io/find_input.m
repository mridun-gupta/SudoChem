function p = find_input(name, kind, ctx)
%IO.FIND_INPUT  Resolve an input file by the P17 discovery rules (Software_Architecture §5.2).
%
% ORDER     1) explicit path (absolute, or relative to ctx.root) that exists;
%           2) exact file name, non-recursive, in the configured directories ctx.dirs.(kind).
% OUTPUTS   p  absolute path
% ERRORS    ENERGY025:io:notFound        no match (searched directories listed)
%           ENERGY025:io:ambiguousInput  more than one match (all candidates listed); never "first wins"
% TESTS     UT-IO-02, IV-06
% STATUS    P18 implemented.

if is_abs(name) && exist(name, 'file') == 2
    p = name; return;
end
cand = fullfile(ctx.root, name);
if any(name == '/' | name == '\') && exist(cand, 'file') == 2
    p = cand; return;
end
if ~isfield(ctx.dirs, kind)
    error('ENERGY025:io:notFound', 'No configured directory kind "%s" in config/paths.json.', kind);
end
dirs = ctx.dirs.(kind);
if ischar(dirs), dirs = {dirs}; end
hits = {};
for i = 1:numel(dirs)
    f = fullfile(dirs{i}, name);
    if exist(f, 'file') == 2
        hits{end + 1} = f; %#ok<AGROW>
    end
end
if isempty(hits)
    error('ENERGY025:io:notFound', 'Input "%s" not found. Searched: %s', name, strjoin(dirs, '; '));
elseif numel(hits) > 1
    error('ENERGY025:io:ambiguousInput', 'Input "%s" matches %d files: %s. Give an explicit path.', name, numel(hits), strjoin(hits, '; '));
end
p = hits{1};
end

function tf = is_abs(p)
tf = ~isempty(p) && (p(1) == '/' || p(1) == '\' || (numel(p) > 1 && p(2) == ':'));
end
