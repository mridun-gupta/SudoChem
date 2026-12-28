function so = mc_lhs(M1, ancs, op)
%SENS.MC_LHS  M-1: Latin hypercube propagation with PRCC ranking (CALC-15 §4).
%   Inputs (M1.inputs): uniform on [lo, hi]; one common LHS design U (sens.lhs, Park–Miller, seed) is used for
%   all cases (common random numbers, so the case ranking is paired). Columns that do not act on a case are
%   left out of that case's PRCC: eps outside Alt-1; T66 multipliers and T66 price for Base (water is not
%   perturbed, no oil); concrete premium outside Alt-2; PK-601 N2 package cost outside Base (cost_model.json).
%   The location factor LF is passed as a custom LF to economics (LCOH_T then means "at the sampled LF").
%   so.cases.(c): X (N × k used), keys, R (sens.sweep), stats (P5/P50/P95 per output), prcc (outputs × keys),
%   viol (constraint id → fraction with margin < 0), p_feasible.
%   so.rank: P(rank 1) per case, P(Base < Alt-1), P(Base < Alt-2) on LCOH_T.
%   so.check: second, independent LHS (N_check, seed + 1): max |ΔPRCC| on LCOH_T, criterion 0.02 (plan).
%   Percentiles: linear interpolation of the order statistics (Hyndman–Fan type 7).
N = op.N; if isempty(N), N = M1.N; end
seed = op.seed; if isempty(seed), seed = M1.seed; end
outs = cellify(M1.outputs); inp = cellify(M1.inputs);
so = struct('study', 'M-1', 'N', N, 'seed', seed, 'generator', M1.generator, 'outputs', {outs}, ...
            'inputs', {cellfun(@(s) s.key, inp, 'UniformOutput', false)}, 'cases', struct());
[so.cases, so.U] = run_design(inp, ancs, N, seed, outs, op, 'main');
so.rank = ranking(so.cases);
Nc = M1.N_check; if ~isempty(op.N) && op.N < M1.N, Nc = max(round(op.N / 2), 20); end
if Nc > 0
    chk = run_design(inp, ancs, Nc, seed + 1, outs, op, 'check');
    cs = fieldnames(so.cases); so.check = struct('N', Nc, 'seed', seed + 1, 'criterion', 0.02, 'cases', struct());
    for i = 1:numel(cs)
        a = so.cases.(cs{i}); b = chk.(cs{i}); j = strcmp(outs, 'LCOH_T');
        d = abs(a.prcc(j, :) - b.prcc(j, :));
        so.check.cases.(cs{i}) = struct('prcc_N', a.prcc(j, :), 'prcc_check', b.prcc(j, :), 'abs_diff', d, ...
            'max_abs_diff', max(d), 'pass', max(d) < 0.02, 'P50_N', a.stats.LCOH_T(2), 'P50_check', b.stats.LCOH_T(2));
    end
end
end

% =====================================================================================================
function [C, U] = run_design(inp, ancs, N, seed, outs, op, tag)
k = numel(inp); U = sens.lhs(N, k, seed);
lo = cellfun(@(s) s.lo, inp); hi = cellfun(@(s) s.hi, inp); keys = cellfun(@(s) s.key, inp, 'UniformOutput', false);
X = repmat(lo, N, 1) + U .* repmat(hi - lo, N, 1);
C = struct(); cs = fieldnames(ancs);
for ic = 1:numel(cs)
    c = cs{ic}; anc = ancs.(c);
    use = true(1, k);
    for j = 1:k
        if strcmp(keys{j}, 'eps') && ~strcmp(anc.configuration, 'Alt-1'), use(j) = false; end
        if strcmp(anc.configuration, 'Base') && any(strcmp(keys{j}, {'mu_scale', 'cp_scale', 'T66L', 'CONCHT'})), use(j) = false; end
        if strcmp(anc.configuration, 'Alt-1') && any(strcmp(keys{j}, {'CONCHT', 'PK601'})), use(j) = false; end
        if strcmp(anc.configuration, 'Alt-2') && any(strcmp(keys{j}, {'PK601'})), use(j) = false; end
    end
    ov = cell(N, 1);
    for i = 1:N
        o = struct();
        for j = find(use), o.(keys{j}) = X(i, j); end
        ov{i} = o;
    end
    if op.verbose, fprintf('  M-1 %s case %s: N = %d ', tag, c, N); end
    R = sens.sweep(anc, ov, struct('reselect_ins', false), op.progress);
    if op.verbose, fprintf(' %.0f s\n', R.elapsed_s); end
    st = struct(); P = NaN(numel(outs), sum(use));
    for o = 1:numel(outs)
        y = [R.m.(outs{o})]'; st.(outs{o}) = pct(y, [5 50 95]);
        P(o, :) = sens.prcc(X(:, use), y);
    end
    viol = struct();
    for j = 1:numel(R.con_ids)
        mg = R.margin(:, j); okm = ~isnan(mg);
        viol.(strrep(R.con_ids{j}, '-', '_')) = sum(mg(okm) < 0) / N;
    end
    C.(c) = struct('X', X(:, use), 'keys', {keys(use)}, 'R', R, 'stats', st, 'prcc', P, 'viol', viol, ...
                   'p_feasible', mean(R.feasible), 'n_error', sum(strncmp(R.status, 'ERROR', 5)));
    if ~isempty(op.outdir)
        sens.write_sweep(fullfile(op.outdir, sprintf('M-1_%s_%s_N%d.csv', tag, c, N)), R, keys(use));
    end
end
end

function r = ranking(C)
cs = fieldnames(C); Y = [];
for i = 1:numel(cs), Y(:, i) = [C.(cs{i}).R.m.LCOH_T]'; end %#ok<AGROW>
ok = all(isfinite(Y), 2); Y = Y(ok, :); [~, b] = min(Y, [], 2);
r = struct('cases', {cs'}, 'n', size(Y, 1));
for i = 1:numel(cs), r.(['p_first_' cs{i}]) = mean(b == i); end
iA = find(strcmp(cs, 'A')); iB = find(strcmp(cs, 'B')); iD = find(strcmp(cs, 'D'));
if ~isempty(iA) && ~isempty(iB), r.p_A_lt_B = mean(Y(:, iA) < Y(:, iB)); end
if ~isempty(iA) && ~isempty(iD), r.p_A_lt_D = mean(Y(:, iA) < Y(:, iD)); end
if ~isempty(iB) && ~isempty(iD), r.p_B_lt_D = mean(Y(:, iB) < Y(:, iD)); end
end

function q = pct(y, p)
y = sort(y(isfinite(y))); n = numel(y); q = NaN(1, numel(p));
if n == 0, return; end
for i = 1:numel(p)
    h = (n - 1) * p(i) / 100 + 1; lo = floor(h); hi = min(lo + 1, n);
    q(i) = y(lo) + (h - lo) * (y(hi) - y(lo));
end
end

function c = cellify(x)
if iscell(x), c = x(:)'; elseif isstruct(x), c = num2cell(x(:)'); else, c = {x}; end
end
