function so = sensitivity_optimisation(study, anchors, varargin)
%SENSITIVITY_OPTIMISATION  Sensitivity studies, Latin-hypercube propagation, response surfaces, constrained
%   optimisation and operating-window derivation for ENERGY-025 (Software_Architecture §7.11; CALC-15).
%
% PURPOSE
%   Execute the P15 sensitivity plan (Sensitivity_Plan.csv) on full-chain anchors: one-at-a-time studies
%   S-01…S-16 with constraint checks, the multivariable method M-1 (LHS + PRCC, fixed seed), response
%   surfaces M-2, constrained optimisation of LCOH, the final operating window, and the tier-2 full-chain
%   check of the surrogate.
%
% USAGE
%   anc = sens.anchor(main('A'), ctx);                        % or sens.anchor('<run folder>', ctx)
%   so  = sensitivity_optimisation('S-04', anc);              % one OAT study on one anchor
%   ancs = struct('A', ancA, 'B', ancB, 'D', ancD);
%   so  = sensitivity_optimisation('all', ancs, 'OutDir', d);  % full plan: S-01…S-16, M-2, M-1, OPT, WINDOW
%   so  = sensitivity_optimisation('M-1', ancs, 'N', 200);    % smaller LHS (tests)
%   so  = sensitivity_optimisation('TIER2', ancs);            % full-chain check of the surrogate (slow)
%
% INPUTS
%   study    'S-01'…'S-16' | 'M-1' | 'M-2' | 'OPT' | 'WINDOW' | 'TIER2' | 'all'  (cellstr allowed)
%   anchors  one anchor (sens.anchor) or a struct of anchors with fields A, B, D (case letters)
%   Name-value:
%     'Ctx'      START_HERE context (needed only when anchors are run folders)
%     'Config'   sensitivity configuration (default config/sensitivity_config.json)
%     'N'        M-1 sample size (default from config: 1000; check design N/2)
%     'Seed'     M-1 seed (default 20261122)
%     'OutDir'   folder for per-sweep CSV files ('' = none); created if missing
%     'Progress' print a dot every n evaluations (default 0 = silent)
%     'Verbose'  logical (default true)
%     'Prior'    struct of earlier study results (so from a previous call) used by 'WINDOW'
%
% OUTPUTS
%   so.study, so.param, so.range, so.samples, so.metrics, so.feasible, so.active_constraints, so.prcc, so.rsm,
%   so.opt, so.base (§7.11), plus so.runs (OAT sweeps), so.tornado, so.window, and for 'all' one field per study
%   (S_01 … S_16, M_1, M_2, OPT, WINDOW). so.meta: evaluator note, seed, timings, environment.
%
% UNITS
%   SI for every technical quantity (K, Pa, m, W, J, s); costs INR; LCOH INR/kWh_th.
%
% DEPENDENCIES
%   +sens (anchor, evaluate, apply_overrides, constraints, sweep, oat, mc_lhs, rsm, optimise, window, full_chain,
%   pm_rand, lhs, prcc, rank_ties, scale_props, base_value, metric_units, write_sweep); equipment_sizing,
%   energy_balance (capacity), utilities_model, economics, property_models; config/sensitivity_config.json
%
% METHOD / ASSUMPTIONS
%   Point evaluations: sens.evaluate (steady surrogate around the full-chain anchor, A-183, error measured by
%   'TIER2'). Multivariable method: Latin hypercube (Park–Miller generator, fixed seed) + PRCC. Optimiser:
%   block-coordinate grid + compass pattern search with a feasibility filter (fmincon not available; DR-96).
%   Constraints CON-01…CON-16 (sens.constraints) are evaluated at every point; infeasible points are kept.
%
% ERROR HANDLING
%   ENERGY025:sensitivity_optimisation:unknownStudy   study id not in the plan
%   ENERGY025:sens:notConverged                        optimiser ends without a feasible point
%   ENERGY025:sens:badOverride                         unknown override key (from sens.evaluate)
%
% TEST CASES
%   test_p20_sens (TS-RNG-01, TS-LHS-01, TS-RK-01, TS-PRCC-01, TS-EV-01…05, TS-CON-01…03, TS-OPT-01, TS-REP-01)
%
% TRACEABILITY
%   RTM A§16.1–16.10, A§20.11; Sensitivity_Plan.csv; CALC-15 §4–§6; Software_Architecture §7.11.
%
% STATUS
%   P20 implemented and run under GNU Octave 8.4.0 (MATLAB NOT RUN).
op = struct('Ctx', [], 'Config', 'sensitivity_config.json', 'N', [], 'Seed', [], 'OutDir', '', 'Progress', 0, ...
            'Verbose', true, 'Prior', struct());
for k = 1:2:numel(varargin)
    if ~isfield(op, varargin{k}), error('ENERGY025:sensitivity_optimisation:badOption', 'Unknown option %s.', varargin{k}); end
    op.(varargin{k}) = varargin{k + 1};
end
ancs = norm_anchors(anchors, op.Ctx);
SC = load_config(op, ancs);
ids = [cellfun(@(s) s.id, cellify(SC.studies), 'UniformOutput', false), {'M-1', 'M-2', 'OPT', 'WINDOW', 'TIER2'}];
if ischar(study) && strcmp(study, 'all')
    list = [ids(1:end - 2) {'WINDOW'}];
elseif ischar(study)
    list = {study};
else
    list = study;
end
for i = 1:numel(list)
    if ~any(strcmp(list{i}, ids))
        error('ENERGY025:sensitivity_optimisation:unknownStudy', 'Unknown study "%s" (known: %s, all).', list{i}, strjoin(ids, ', '));
    end
end
if ~isempty(op.OutDir) && exist(op.OutDir, 'dir') ~= 7, mkdir(op.OutDir); end
o2 = struct('outdir', op.OutDir, 'progress', op.Progress, 'verbose', op.Verbose, 'N', op.N, 'seed', op.Seed);
res = op.Prior; t0 = tic; tim = struct();
for i = 1:numel(list)
    id = list{i}; f = strrep(id, '-', '_'); t1 = tic;
    if op.Verbose, fprintf('[sensitivity_optimisation] %s ...\n', id); end
    switch id
        case 'M-1'
            res.(f) = sens.mc_lhs(SC.M1, ancs, o2);
        case 'M-2'
            res.(f) = sens.rsm(SC.M2, ancs, o2);
        case 'OPT'
            cs = fieldnames(ancs); res.OPT = struct();
            for c = 1:numel(cs)
                if ~isfield(SC.OPT.variables, cs{c}), continue; end
                r = sens.optimise(SC.OPT, ancs.(cs{c}), o2);
                if ~r.feasible
                    error('ENERGY025:sens:notConverged', 'OPT %s: no feasible point found (%d evaluations).', cs{c}, r.n_eval);
                end
                res.OPT.(cs{c}) = r;
            end
        case 'WINDOW'
            opts = struct(); if isfield(res, 'OPT'), opts = res.OPT; end
            res.WINDOW = sens.window(res, opts, ancs);
        case 'TIER2'
            res.TIER2 = tier2(SC.tier2, ancs, op);
        otherwise
            S = cellify(SC.studies); S = S{strcmp(cellfun(@(s) s.id, S, 'UniformOutput', false), id)};
            res.(f) = sens.oat(S, ancs, o2);
    end
    tim.(f) = toc(t1);
    if op.Verbose, fprintf('[sensitivity_optimisation] %s done in %.0f s\n', id, tim.(f)); end
end
meta = struct('evaluator', SC.meta.evaluator, 'seed', SC.meta.seed, 'timings_s', tim, 'total_s', toc(t0), ...
              'cases', {fieldnames(ancs)'}, 'config', op.Config, 'platform', platform(), ...
              'optimiser', 'block-coordinate grid + compass pattern search with feasibility filter (fmincon not available)');
if numel(list) == 1 && any(strcmp(list{1}, {'WINDOW', 'TIER2'}))
    so = struct('study', list{1}); so.(list{1}) = res.(list{1}); so.meta = meta;
elseif numel(list) == 1
    so = std_fields(res.(strrep(list{1}, '-', '_')), list{1}); so.meta = meta;
else
    so = res; so.meta = meta;
end
end

% =====================================================================================================
function ancs = norm_anchors(a, ctx)
if isstruct(a) && isfield(a, 'base_metrics')
    ancs = struct(); ancs.(a.case) = a;
elseif isstruct(a)
    ancs = a; f = fieldnames(a);
    for i = 1:numel(f), if ischar(a.(f{i})), ancs.(f{i}) = sens.anchor(a.(f{i}), ctx); end, end
elseif ischar(a)
    x = sens.anchor(a, ctx); ancs = struct(); ancs.(x.case) = x;
else
    error('ENERGY025:sensitivity_optimisation:badInput', 'anchors must be an anchor, a struct of anchors or a run folder.');
end
end

function SC = load_config(op, ancs)
f = fieldnames(ancs); a = ancs.(f{1});
if isfield(a, 'sens_config_file'), file = a.sens_config_file;
else
    here = fileparts(mfilename('fullpath')); file = fullfile(fileparts(here), 'config', op.Config);
end
if exist(op.Config, 'file') == 2, file = op.Config; end
SC = jsondecode(fileread(file));
end

function so = std_fields(r, id)
so = r; so.study = id;
if ~isfield(so, 'feasible')
    if isfield(r, 'runs') && ~isempty(r.runs), so.feasible = cell2mat(arrayfun(@(q) q.R.feasible(:), r.runs(:), 'UniformOutput', false));
    elseif isfield(r, 'cases'), c = fieldnames(r.cases); so.feasible = cell2mat(cellfun(@(x) r.cases.(x).R.feasible(:), c, 'UniformOutput', false));
    elseif isfield(r, 'surfaces') && ~isempty(r.surfaces), so.feasible = cell2mat(arrayfun(@(q) q.R.feasible(:), r.surfaces(:), 'UniformOutput', false));
    else, so.feasible = []; end
end
so.active_constraints = active(r);
end

function a = active(r)
v = {};
if isfield(r, 'runs'), for k = 1:numel(r.runs), v = [v; r.runs(k).R.violated(:)]; end, end %#ok<AGROW>
if isfield(r, 'surfaces'), for k = 1:numel(r.surfaces), v = [v; r.surfaces(k).R.violated(:)]; end, end %#ok<AGROW>
ids = {}; for k = 1:numel(v), if ~isempty(v{k}), ids = [ids strsplit(v{k}, '+')]; end, end %#ok<AGROW>
u = unique(ids); a = struct('id', u, 'count', num2cell(cellfun(@(x) sum(strcmp(ids, x)), u)));
end

function T = tier2(cfgT, ancs, op)
P = cellify(cfgT.points); T = struct('case', {}, 'ovr', {}, 'surrogate', {}, 'full', {}, 'rel_err', {}, 'pass', {}, 'elapsed_s', {});
tol = cfgT.tol_rel; tk = fieldnames(tol);
for i = 1:numel(P)
    if isfield(P{i}, 'xCase'), c = P{i}.xCase; else, c = P{i}.case; end   % jsondecode renames the keyword 'case'
    if ~isfield(ancs, c), continue; end
    ovr = P{i}.ovr; anc = ancs.(c);
    ms = sens.evaluate(anc, ovr, struct('reselect_ins', ~isfield(ovr, 't_ins')));
    if op.Verbose, fprintf('  TIER2 %d/%d case %s ...', i, numel(P), c); end
    try
        mf = sens.full_chain(anc, ovr, op.Ctx);
    catch err
        if op.Verbose, fprintf(' ERROR %s\n', err.identifier); end
        T(end + 1) = struct('case', c, 'ovr', ovr, 'surrogate', ms, 'full', struct('error', err.message), 'rel_err', struct(), ...
                            'pass', false, 'elapsed_s', NaN); %#ok<AGROW>
        continue;
    end
    if op.Verbose, fprintf(' %.0f s\n', mf.elapsed_s); end
    e = struct(); ok = true;
    for k = 1:numel(tk)
        e.(tk{k}) = (ms.(tk{k}) - mf.(tk{k})) / mf.(tk{k}); ok = ok && abs(e.(tk{k})) <= tol.(tk{k});
    end
    T(end + 1) = struct('case', c, 'ovr', ovr, 'surrogate', ms, 'full', mf, 'rel_err', e, 'pass', ok, 'elapsed_s', mf.elapsed_s); %#ok<AGROW>
end
end

function p = platform()
if exist('OCTAVE_VERSION', 'builtin') ~= 0, p = ['Octave ' OCTAVE_VERSION]; else, p = ['MATLAB ' version('-release')]; end
end

function c = cellify(x)
if iscell(x), c = x(:)'; elseif isstruct(x), c = num2cell(x(:)'); else, c = {x}; end
end
