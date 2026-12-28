function rows = compare_benchmarks(caseId, res, ctx, owners)
%TF.COMPARE_BENCHMARKS  Compare model results with the frozen expected outputs (P16 rule, README):
%   rel: |M - E| <= tol |E|;  abs: |M - E| <= tol;  exact: M == E.
%   Rows are selected from config/benchmark_map.csv (owner module in OWNERS, IDs of case caseId).
%   Expected values are read from 06_tests/Benchmark_Cases/expected_outputs.csv (never edited).
%   Returns struct array: ID, quantity, expected, model, unit, tol_type, tol, abs_err, rel_err, status.
mp = read_simple_csv(fullfile(ctx.root, 'config', 'benchmark_map.csv'));
ep = read_simple_csv(io.find_input('expected_outputs.csv', 'benchmarks', ctx));
rows = struct('ID', {}, 'quantity', {}, 'expected', {}, 'model', {}, 'unit', {}, 'tol_type', {}, 'tol', {}, ...
              'abs_err', {}, 'rel_err', {}, 'status', {}, 'owner', {});
for i = 1:numel(mp.ID)
    id = mp.ID{i};
    if ~strncmp(id, [caseId '-'], 2) || ~any(strcmp(mp.owner_module{i}, owners)), continue; end
    j = find(strcmp(ep.ID, id), 1);
    if isempty(j)
        error('ENERGY025:tf:benchmarkMissing', 'Benchmark ID %s not in expected_outputs.csv.', id);
    end
    E = str2double(ep.Expected{j}); tol = str2double(ep.Tolerance{j}); tt = ep.Tol_type{j};
    v = res;
    parts = strsplit(mp.results_path{i}, '.');
    for k = 1:numel(parts), v = v.(parts{k}); end
    Mv = v * str2double(mp.conversion{i});
    ae = abs(Mv - E); re = ae / max(abs(E), realmin);
    switch tt
        case 'rel', ok = ae <= tol * abs(E);
        case 'abs', ok = ae <= tol;
        otherwise,  ok = Mv == E;
    end
    if ok, s = 'PASS'; else, s = 'FAIL'; end
    rows(end + 1) = struct('ID', id, 'quantity', ep.Quantity{j}, 'expected', E, 'model', Mv, 'unit', ep.Unit{j}, ...
        'tol_type', tt, 'tol', tol, 'abs_err', ae, 'rel_err', re, 'status', s, 'owner', mp.owner_module{i}); %#ok<AGROW>
end
end

function T = read_simple_csv(p)
txt = fileread(p); L = regexp(txt, '\r?\n', 'split'); L = L(~cellfun(@isempty, L));
h = split_q(L{1});
for k = 1:numel(h), T.(matlab.lang.makeValidName(h{k})) = cell(numel(L) - 1, 1); end
for i = 2:numel(L)
    f = split_q(L{i});
    for k = 1:numel(h), T.(matlab.lang.makeValidName(h{k})){i - 1} = f{k}; end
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
