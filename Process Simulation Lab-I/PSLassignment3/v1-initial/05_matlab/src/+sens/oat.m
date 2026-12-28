function so = oat(S, ancs, op)
%SENS.OAT  One-at-a-time study S (one element of sensitivity_config.json 'studies') over the anchors ancs.
%   Each parameter is swept over its plan values with every other input at the anchor; studies flagged
%   grid2d (S-02, S-07; S-11 Base with grid2d_A) sweep the first two parameters of the case as a full grid.
%   Infeasible points are kept and flagged. In 1-D sweeps the anchor value is inserted when it is not on the
%   plan grid, so every sweep contains the base point. Not-applicable combinations are listed, not run:
%   Base + T66 property multipliers (water is IAPWS-95), Alt-2 concrete conductivity (not in the surrogate).
%   so.runs(k): case, params, values, kind '1D'|'2D', R (sens.sweep). so.tornado: rows for the LCOH swing.
so = struct('study', S.id, 'title', S.title, 'plan', S.plan, 'note', S.note, 'metrics', {cellify(S.metrics)}, ...
            'runs', struct('case', {}, 'params', {}, 'values', {}, 'kind', {}, 'R', {}, 'file', {}), ...
            'not_applicable', {{}}, 'base', struct());
P = cellify(S.params); cases = cellify(S.cases); fl = S.flags;
resel = isfield(fl, 'reselect_ins') && fl.reselect_ins;
for ic = 1:numel(cases)
    c = cases{ic};
    if ~isfield(ancs, c), continue; end
    anc = ancs.(c); so.base.(c) = anc.base_metrics;
    keys = {}; vals = {};
    for j = 1:numel(P)
        if ~isfield(P{j}.values, c), continue; end
        k = P{j}.key; v = P{j}.values.(c);
        if strcmp(c, 'A') && any(strcmp(k, {'mu_scale', 'cp_scale', 'rho_scale'}))
            so.not_applicable{end + 1} = sprintf('%s %s: water (IAPWS-95) properties are not perturbed', c, k); continue;
        end
        if strcmp(k, 'k_conc')
            so.not_applicable{end + 1} = sprintf('%s %s: concrete conductivity acts through the thermocline usable fraction, which is an assumption (A-068) in this model', c, k); continue;
        end
        keys{end + 1} = k; vals{end + 1} = v; %#ok<AGROW>
    end
    if isempty(keys), continue; end
    grid = (isfield(fl, 'grid2d') && fl.grid2d) || (isfield(fl, 'grid2d_A') && fl.grid2d_A && strcmp(c, 'A'));
    if grid && numel(keys) >= 2
        groups = {[1 2]}; rest = 3:numel(keys);
        for r = rest, groups{end + 1} = r; end %#ok<AGROW>
    else
        groups = num2cell(1:numel(keys));
    end
    for gI = 1:numel(groups)
        idx = groups{gI}; ov = {};
        if numel(idx) == 2
            a = vals{idx(1)}; b = vals{idx(2)};
            for jb = 1:numel(b)
                for ja = 1:numel(a)
                    o = struct(); o.(keys{idx(1)}) = pick(a, ja); o.(keys{idx(2)}) = pick(b, jb); ov{end + 1} = o; %#ok<AGROW>
                end
            end
            kind = '2D';
        else
            a = vals{idx}; b0 = sens.base_value(anc, keys{idx});
            if isnumeric(a) && isfinite(b0) && ~any(abs(a - b0) <= 1e-9 * max(1, abs(b0)))
                a = sort([a(:); b0]); vals{idx} = a;            % the anchor value is always one of the swept points
            end
            for ja = 1:numel(a), o = struct(); o.(keys{idx}) = pick(a, ja); ov{end + 1} = o; end %#ok<AGROW>
            kind = '1D';
        end
        R = sens.sweep(anc, ov, struct('reselect_ins', resel), op.progress);
        f = '';
        if ~isempty(op.outdir)
            f = fullfile(op.outdir, sprintf('%s_%s_%s.csv', S.id, c, strjoin(keys(idx), '-')));
            sens.write_sweep(f, R, keys(idx));
        end
        so.runs(end + 1) = struct('case', c, 'params', {keys(idx)}, 'values', {vals(idx)}, 'kind', kind, 'R', R, 'file', f);
    end
end
so.tornado = tornado(so);
end

function t = tornado(so)
t = struct('case', {}, 'study', {}, 'param', {}, 'lo', {}, 'hi', {}, 'LCOH_lo', {}, 'LCOH_hi', {}, 'LCOH_base', {}, ...
           'LCOH_min', {}, 'LCOH_max', {}, 'n_infeasible', {});
for k = 1:numel(so.runs)
    r = so.runs(k);
    if ~strcmp(r.kind, '1D'), continue; end
    v = r.values{1}; y = [r.R.m.LCOH_T];
    if iscell(v), lo = v{1}; hi = v{end}; else, lo = v(1); hi = v(end); end
    t(end + 1) = struct('case', r.case, 'study', so.study, 'param', r.params{1}, 'lo', lo, 'hi', hi, 'LCOH_lo', y(1), ...
                        'LCOH_hi', y(end), 'LCOH_base', so.base.(r.case).LCOH_T, 'LCOH_min', min(y), 'LCOH_max', max(y), ...
                        'n_infeasible', sum(~r.R.feasible)); %#ok<AGROW>
end
end

function v = pick(a, j)
if iscell(a), v = a{j}; else, v = a(j); end
end

function c = cellify(x)
if iscell(x), c = x(:)'; elseif isstruct(x), c = num2cell(x(:)'); elseif ischar(x), c = {x}; else, c = num2cell(x(:)'); end
end
