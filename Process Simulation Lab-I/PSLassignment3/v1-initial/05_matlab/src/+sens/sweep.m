function R = sweep(anc, ovrs, opt, progress)
%SENS.SWEEP  Evaluate a list of override structs with sens.evaluate and collect a uniform result set.
%   R.ovr (cell), R.m (struct array of metrics), R.status (cellstr OK | INFEASIBLE | ERROR:<id>),
%   R.violated (cellstr, '+'-joined ids of applicable constraints with margin < 0), R.con_ids (cellstr),
%   R.margin (n × nc, NaN where not applicable), R.feasible (status OK), R.flags (cellstr, unique),
%   R.case, R.elapsed_s. Infeasible and failed points are kept (never dropped or clipped).
if nargin < 3 || isempty(opt), opt = struct(); end
if nargin < 4, progress = []; end
n = numel(ovrs); t0 = tic;
R = struct('case', anc.case, 'configuration', anc.configuration, 'ovr', {ovrs}, 'm', [], 'status', {cell(n, 1)}, ...
           'violated', {cell(n, 1)}, 'con_ids', {{}}, 'margin', NaN(n, 0), 'feasible', false(n, 1), 'flags', {{}}, 'elapsed_s', 0);
ids = {};
for i = 1:n
    [m, ~, con, info] = sens.evaluate(anc, ovrs{i}, opt);
    if i == 1, R.m = repmat(m, n, 1); end
    R.m(i) = m; R.status{i} = info.status;
    if isempty(con)
        R.violated{i} = info.msg;
    else
        bad = con([con.applicable] & ~[con.ok]); R.violated{i} = strjoin({bad.id}, '+');
        for k = 1:numel(con)
            j = find(strcmp(ids, con(k).id), 1);
            if isempty(j), ids{end + 1} = con(k).id; j = numel(ids); R.margin(:, j) = NaN(n, 1); end %#ok<AGROW>
            if con(k).applicable, R.margin(i, j) = con(k).margin; else, R.margin(i, j) = NaN; end
        end
    end
    R.feasible(i) = strcmp(info.status, 'OK');
    for k = 1:numel(info.flags)
        if ~any(strcmp(R.flags, info.flags{k})), R.flags{end + 1} = info.flags{k}; end
    end
    if ~isempty(progress) && mod(i, progress) == 0, fprintf('.'); end
end
R.con_ids = ids; R.elapsed_s = toc(t0);
end
