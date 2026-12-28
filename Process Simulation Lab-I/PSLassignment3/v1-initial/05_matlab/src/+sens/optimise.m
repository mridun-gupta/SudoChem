function so = optimise(OPT, anc, op)
%SENS.OPTIMISE  Constrained minimisation of LCOH (Towler LF) for one case — derivative-free, no toolbox.
%
%   fmincon is not available in this environment (Optimization Toolbox absent under Octave 8.4; sqp is
%   Octave-only), and the decision vector is mixed-integer (NPS, vessel count). Method (documented, DR-96):
%     1. Block-coordinate grid search: each block of variables (t_ins | discharge NPS | suction NPS |
%        Base N×D or Alt-1 H/D | T_hot×T_cold (×p_cushion for Base)) is enumerated on its plan grid with the
%        other variables fixed; the best FEASIBLE point is kept; sweeps repeat until no block changes
%        (max OPT.tol.max_sweeps).
%     2. Compass (pattern) search on the continuous variables (D, H/D, T_hot, T_cold, p_cushion) from the block
%        optimum: poll ±step per variable, accept a feasible improvement, halve the step on failure, stop below
%        step/8. Insulation thickness stays on its 25 mm grid (slab/layer products, A-185).
%   Feasibility filter: a candidate is accepted only if every applicable constraint CON-01…CON-16 holds
%   (sens.constraints); infeasible candidates are rejected, never penalised or projected. Every evaluation
%   is cached and logged (so.history) with its violated constraints, which is the constraint-violation report.
%   Active constraints: those violated by a poll step that would have improved the objective; the finite-
%   difference shadow price is Δf/Δmargin of that step (INR/kWh_th per unit of the constraint quantity).
%   Robustness: OPT.robustness.N LHS samples (seed 20261124) of the technical inputs at x*: probability of
%   violating each constraint and LCOH P5/P50/P95.
c = anc.case; V = cellify(OPT.variables.(c));
x = x0(anc, V); cache = containers.Map(); hist = struct('x', {}, 'f', {}, 'status', {}, 'violated', {}, 'stage', {});
[f, ok, hist, cache] = evalx(anc, x, hist, cache, 'start');
start = struct('x', x, 'f', f, 'feasible', ok);
if ~ok
    % feasible start required: try the anchor without overrides of the infeasible part (reported)
    if op.verbose, fprintf('  OPT %s: anchor start infeasible (%s)\n', c, hist(end).violated); end
end
blocks = make_blocks(c, V);
for sweep = 1:OPT.tol.max_sweeps
    changed = false;
    for b = 1:numel(blocks)
        B = blocks{b}; grid = block_grid(V, B);
        best = struct('f', f, 'x', x, 'ok', ok);
        for g = 1:size(grid, 1)
            xt = x;
            for j = 1:numel(B), xt.(B{j}) = grid{g, j}; end
            [ft, okt, hist, cache] = evalx(anc, xt, hist, cache, sprintf('sweep %d block %s', sweep, strjoin(B, '×')));
            if okt && (~best.ok || ft < best.f - 1e-12), best = struct('f', ft, 'x', xt, 'ok', true); end
        end
        if best.ok && (~ok || best.f < f - 1e-12), x = best.x; f = best.f; ok = true; changed = true; end
    end
    if op.verbose, fprintf('  OPT %s sweep %d: LCOH %.4f, %d evaluations\n', c, sweep, f, numel(hist)); end
    if ~changed, break; end
end
nsweep = sweep;
% compass search on the continuous variables
cont = {}; step = [];
for j = 1:numel(V)
    if isfield(V{j}, 'step') && ~isempty(V{j}.step) && ~strcmp(V{j}.key, 't_ins')     % t_ins: 25 mm product steps (A-185)
        cont{end + 1} = V{j}.key; step(end + 1) = V{j}.step / 2; %#ok<AGROW>
    end
end
step0 = step;
while ok && any(step >= step0 / 4 - 1e-12)
    improved = false;
    for j = 1:numel(cont)
        if step(j) < step0(j) / 4 - 1e-12, continue; end
        for sgn = [1 -1]
            xt = x; xt.(cont{j}) = x.(cont{j}) + sgn * step(j);
            if ~inbounds(V, cont{j}, xt.(cont{j})), continue; end
            [ft, okt, hist, cache] = evalx(anc, xt, hist, cache, 'compass');
            if okt && ft < f - 1e-12, x = xt; f = ft; improved = true; break; end
        end
    end
    if ~improved, step = step / 2; end
end
% optimum, active constraints and shadow prices
[mx, ~, conx, infox] = sens.evaluate(anc, x, struct('reselect_ins', false));
act = struct('constraint', {}, 'variable', {}, 'direction', {}, 'delta_f', {}, 'delta_margin', {}, 'shadow_price', {});
for j = 1:numel(V)
    k = V{j}.key; vals = candidates(V{j}, x.(k));
    for t = 1:numel(vals)
        xt = x; xt.(k) = vals{t};
        [mt, ~, cont_, it] = sens.evaluate(anc, xt, struct('reselect_ins', false));
        if strcmp(it.status, 'INFEASIBLE') && isfinite(mt.LCOH_T) && mt.LCOH_T < f
            bad = cont_([cont_.applicable] & ~[cont_.ok]);
            for q = 1:numel(bad)
                i0 = find(strcmp({conx.id}, bad(q).id), 1); dm = bad(q).margin - conx(i0).margin;
                act(end + 1) = struct('constraint', bad(q).id, 'variable', k, 'direction', dirstr(vals{t}, x.(k)), ...
                                      'delta_f', mt.LCOH_T - f, 'delta_margin', dm, 'shadow_price', (mt.LCOH_T - f) / dm); %#ok<AGROW>
            end
        end
    end
end
rob = robustness(anc, x, OPT.robustness.N, op);
so = struct('study', 'OPT', 'case', c, 'method', OPT.method, 'objective', 'LCOH_T', 'start', start, 'x', x, 'f', f, ...
            'feasible', ok, 'metrics', mx, 'constraints', conx, 'status', infox.status, 'n_eval', numel(hist), ...
            'n_sweeps', nsweep, 'history', hist, 'active', act, 'robustness', rob, ...
            'n_infeasible_evaluated', sum(~strcmp({hist.status}, 'OK')));
end

% =====================================================================================================
function x = x0(anc, V)
x = struct(); st = anc.sz.vessel; segs = anc.sz.net.segs; tags = {segs.tag};
for j = 1:numel(V)
    k = V{j}.key;
    switch k
        case 't_ins', x.t_ins = anc.sz.thermal.t_ins;
        case 'nps_dis', x.nps_dis = segs(strcmp(tags, 'L-201')).nps;
        case 'nps_suc', x.nps_suc = segs(strcmp(tags, 'L-202')).nps;
        case 'N_ves', x.N_ves = st.N;
        case 'D_ves', x.D_ves = st.D;
        case 'T_hot', x.T_hot = anc.base_metrics.T_hot;
        case 'T_cold', x.T_cold = anc.base_metrics.T_cold;
        case 'p_cushion', x.p_cushion = st.p_op;
        case 'HD_bed', x.HD_bed = st.H_bed / st.D;
    end
end
end

function B = make_blocks(c, V)
keys = cellfun(@(v) v.key, V, 'UniformOutput', false); B = {};
has = @(k) any(strcmp(keys, k));
for k = {'t_ins', 'nps_dis', 'nps_suc'}, if has(k{1}), B{end + 1} = k; end, end %#ok<AGROW>
if has('N_ves'), B{end + 1} = {'N_ves', 'D_ves'}; end
if has('HD_bed'), B{end + 1} = {'HD_bed'}; end
if has('p_cushion'), B{end + 1} = {'T_hot', 'T_cold', 'p_cushion'};
elseif has('T_hot'), B{end + 1} = {'T_hot', 'T_cold'}; end
end

function G = block_grid(V, B)
keys = cellfun(@(v) v.key, V, 'UniformOutput', false); lists = cell(1, numel(B));
for j = 1:numel(B), lists{j} = candidates(V{strcmp(keys, B{j})}, []); end
G = lists{1}(:);
for j = 2:numel(B)
    n1 = size(G, 1); n2 = numel(lists{j}); H = cell(n1 * n2, j);
    for a = 1:n2
        H((a - 1) * n1 + (1:n1), 1:j - 1) = G; H((a - 1) * n1 + (1:n1), j) = lists{j}(a);
    end
    G = H;
end
end

function v = candidates(Vj, cur)
% plan grid of one variable; with cur given, only the two grid neighbours of cur (shadow-price poll)
if isfield(Vj, 'values') && ~isempty(Vj.values)
    v = Vj.values; if ~iscell(v), v = num2cell(v(:)'); end, v = v(:)';
    if ~isempty(cur)
        if ischar(cur), i = find(strcmp(v, cur)); else, i = find(abs([v{:}] - cur) < 1e-9); end
        if isempty(i), v = {}; else, v = v(max(i - 1, 1):min(i + 1, numel(v))); v(cellfun(@(z) isequal(z, cur), v)) = []; end
    end
else
    g = Vj.lo:Vj.step:(Vj.hi + Vj.step / 2); v = num2cell(g);
    if ~isempty(cur)
        v = {}; if cur + Vj.step <= Vj.hi + 1e-9, v{end + 1} = cur + Vj.step; end
        if cur - Vj.step >= Vj.lo - 1e-9, v{end + 1} = cur - Vj.step; end
    end
end
end

function tf = inbounds(V, k, val)
keys = cellfun(@(v) v.key, V, 'UniformOutput', false); Vj = V{strcmp(keys, k)};
tf = val >= Vj.lo - 1e-9 && val <= Vj.hi + 1e-9;
end

function [f, ok, hist, cache] = evalx(anc, x, hist, cache, stage)
key = keystr(x);
if isKey(cache, key)
    r = cache(key); f = r.f; ok = r.ok; return;
end
[m, ~, con, info] = sens.evaluate(anc, x, struct('reselect_ins', false));
f = m.LCOH_T; ok = strcmp(info.status, 'OK') && isfinite(f);
v = ''; if ~strcmp(info.status, 'OK'), v = info.status; end
if strcmp(info.status, 'INFEASIBLE'), bad = con([con.applicable] & ~[con.ok]); v = strjoin({bad.id}, '+'); end
hist(end + 1) = struct('x', x, 'f', f, 'status', info.status, 'violated', v, 'stage', stage);
cache(key) = struct('f', f, 'ok', ok);
end

function s = keystr(x)
f = fieldnames(x); s = '';
for i = 1:numel(f)
    v = x.(f{i}); if ischar(v), s = [s f{i} '=' v ';']; else, s = [s sprintf('%s=%.9g;', f{i}, v)]; end %#ok<AGROW>
end
end

function s = dirstr(a, b)
if ischar(a), s = ['to ' a]; elseif a > b, s = '+'; else, s = '-'; end
end

function rob = robustness(anc, x, N, op)
keys = {'mu_scale', 'cp_scale', 'k_ins_scale', 'K_scale', 'T_amb', 'wind', 'eta_pump'};
lo = [0.8 0.97 0.9 0.75 275.15 0 0.45]; hi = [1.5 1.03 1.2 1.5 319.15 10 0.75];
if strcmp(anc.configuration, 'Base'), u = 3:7; else, u = 1:7; end
U = sens.lhs(N, numel(keys), 20261124); ov = cell(N, 1);
for i = 1:N
    o = x;
    for j = u, o.(keys{j}) = lo(j) + U(i, j) * (hi(j) - lo(j)); end
    ov{i} = o;
end
R = sens.sweep(anc, ov, struct('reselect_ins', false), op.progress);
y = sort([R.m.LCOH_T]); y = y(isfinite(y)); n = numel(y);
q = @(p) y(max(1, min(n, round(p / 100 * (n - 1)) + 1)));
viol = struct();
for j = 1:numel(R.con_ids)
    mg = R.margin(:, j); viol.(strrep(R.con_ids{j}, '-', '_')) = sum(mg(~isnan(mg)) < 0) / N;
end
rob = struct('N', N, 'seed', 20261124, 'keys', {keys(u)}, 'p_feasible', mean(R.feasible), 'viol', viol, ...
             'LCOH_P5_P50_P95', [q(5) q(50) q(95)], 'R', R, 'note', 'nearest-rank percentiles of the feasible-or-not LCOH sample');
end

function c = cellify(x)
if iscell(x), c = x(:)'; elseif isstruct(x), c = num2cell(x(:)'); else, c = {x}; end
end
