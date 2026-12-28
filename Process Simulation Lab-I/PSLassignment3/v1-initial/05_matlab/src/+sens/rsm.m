function so = rsm(M2, ancs, op)
%SENS.RSM  M-2 response surfaces RS-1 (t_ins × ambient), RS-2 (discharge NPS × flow ratio), RS-3 (T_hot × T_cold).
%   Full-factorial grids evaluated with sens.evaluate (feasibility mask from the listed constraints kept).
%   For numeric axes a full quadratic z = b0 + b1 x + b2 y + b3 x² + b4 y² + b5 xy is fitted by least squares
%   on the finite grid values (x, y scaled to [−1, 1]); coefficients and R² are reported (the grid values,
%   not the fit, are used for the contour plots and for the operating window).
%   so.surfaces(k): id, case, xkey, ykey, x, y, Z.(output) (ny × nx), feasible (ny × nx), violated (cell),
%   fit.(output) = struct(b, R2, xs, ys), R (sens.sweep).
so = struct('study', 'M-2', 'plan', M2.plan, 'surfaces', struct('id', {}, 'case', {}, 'xkey', {}, 'ykey', {}, 'x', {}, ...
            'y', {}, 'Z', {}, 'feasible', {}, 'violated', {}, 'fit', {}, 'cons', {}, 'R', {}, 'file', {}));
SF = cellify(M2.surfaces);
for s = 1:numel(SF)
    sf = SF{s}; cs = cellify(sf.cases); outs = cellify(sf.outputs);
    for ic = 1:numel(cs)
        c = cs{ic}; if ~isfield(ancs, c), continue; end
        x = axisvals(sf.x.values, c); y = axisvals(sf.y.values, c);
        ov = {};
        for jy = 1:numel(y)
            for jx = 1:numel(x)
                o = struct(); o.(sf.x.key) = pick(x, jx); o.(sf.y.key) = pick(y, jy); ov{end + 1} = o; %#ok<AGROW>
            end
        end
        resel = strcmp(sf.id, 'RS-3');
        R = sens.sweep(ancs.(c), ov, struct('reselect_ins', resel), op.progress);
        nx = numel(x); ny = numel(y); Z = struct(); fit = struct();
        for o = 1:numel(outs)
            Z.(outs{o}) = reshape([R.m.(outs{o})], nx, ny)';
            if isnumeric(x), fit.(outs{o}) = quadfit(x, y, Z.(outs{o})); end
        end
        F = reshape(R.feasible, nx, ny)'; V = reshape(R.violated, nx, ny)';
        f = '';
        if ~isempty(op.outdir)
            f = fullfile(op.outdir, sprintf('%s_%s.csv', sf.id, c)); sens.write_sweep(f, R, {sf.x.key, sf.y.key});
        end
        so.surfaces(end + 1) = struct('id', sf.id, 'case', c, 'xkey', sf.x.key, 'ykey', sf.y.key, 'x', {x}, 'y', {y}, 'Z', Z, ...
            'feasible', F, 'violated', {V}, 'fit', fit, 'cons', {cellify(sf.cons)}, 'R', R, 'file', f);
    end
end
end

function f = quadfit(x, y, Z)
[XX, YY] = meshgrid(x(:)', y(:)');
ok = isfinite(Z(:)); f = struct('b', NaN(6, 1), 'R2', NaN, 'xs', [min(x) max(x)], 'ys', [min(y) max(y)]);
if sum(ok) < 6, return; end
xs = 2 * (XX(:) - min(x)) / max(max(x) - min(x), eps) - 1; ys = 2 * (YY(:) - min(y)) / max(max(y) - min(y), eps) - 1;
A = [ones(numel(xs), 1) xs ys xs .^ 2 ys .^ 2 xs .* ys]; A = A(ok, :); z = Z(ok);
b = A \ z; r = z - A * b; f.b = b; f.R2 = 1 - sum(r .^ 2) / max(sum((z - mean(z)) .^ 2), eps);
end

function v = axisvals(vals, c)
if isstruct(vals), v = vals.(c); else, v = vals; end
if isnumeric(v), v = v(:)'; end
end

function v = pick(a, j)
if iscell(a), v = a{j}; else, v = a(j); end
end

function c = cellify(x)
if iscell(x), c = x(:)'; elseif isstruct(x), c = num2cell(x(:)'); elseif ischar(x), c = {x}; else, c = num2cell(x(:)'); end
end
