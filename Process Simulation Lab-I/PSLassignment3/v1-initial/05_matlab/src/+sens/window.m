function W = window(OAT, OPTS, ancs)
%SENS.WINDOW  Final operating window from the OAT sweeps (feasible range) and the optimiser (recommended point).
%   For every window parameter the swept values are scanned outward from the anchor value; the window is the
%   contiguous feasible interval containing the anchor (all applicable CON-01…CON-16 satisfied, other inputs at
%   the anchor). Each bound records the constraint(s) violated at the next swept value ('end of swept range'
%   when the sweep itself ends). 2-D studies are sliced at the anchor value of the other parameter
%   (S-02: T_hot at anchor T_cold and vice versa; S-07: ambient at the design wind; S-11: D at anchor N).
%   The recommended value is the optimiser's x* where the parameter is a decision variable, else the anchor.
%   W: struct array case, parameter, key, unit, base, lower, upper, recommended, lower_by, upper_by, study, note.
W = struct('case', {}, 'parameter', {}, 'key', {}, 'unit', {}, 'base', {}, 'lower', {}, 'upper', {}, 'recommended', {}, ...
           'lower_by', {}, 'upper_by', {}, 'study', {}, 'note', {});
spec = {'S-01', 'Q_dis', 'Rated discharge power'; 'S-03', 'tau_dis', 'Storage duration'; 'S-02', 'T_hot', 'Hot storage temperature';
        'S-02', 'T_cold', 'Cold storage temperature'; 'S-16', 'T_ret', 'User return temperature'; 'S-16', 'T_cut', 'Discharge cut-off (Alt)';
        'S-13', 'r_flow', 'Storage-side flow / design flow'; 'S-04', 't_ins', 'Vessel insulation thickness';
        'S-05', 'nps_dis', 'P-201 discharge-line NPS'; 'S-07', 'T_amb', 'Ambient temperature (design wind)';
        'S-07', 'wind', 'Wind speed (design ambient)'; 'S-15', 'p_cushion', 'N2 cushion set point (Base)';
        'S-11', 'D_ves', 'Vessel diameter at anchor N (Base)'; 'S-11', 'HD_bed', 'Bed aspect ratio (Alt-1)';
        'S-08', 'eta_pump', 'Pump efficiency'; 'S-16', 'f_use', 'Usable fraction (assumption range)'};
cs = fieldnames(ancs);
for ic = 1:numel(cs)
    c = cs{ic}; anc = ancs.(c);
    for s = 1:size(spec, 1)
        fs = strrep(spec{s, 1}, '-', '_'); if ~isfield(OAT, fs), continue; end
        so = OAT.(fs); key = spec{s, 2};
        r = find(arrayfun(@(q) strcmp(q.case, c) && any(strcmp(q.params, key)), so.runs), 1);
        if isempty(r), continue; end
        run = so.runs(r); b = sens.base_value(anc, key);
        [vals, feas, viol, note] = slice(run, key, anc);
        if isempty(vals), continue; end
        [lo, hi, lby, hby, n2] = scan(vals, feas, viol, b);
        rec = b;
        if isfield(OPTS, c) && isfield(OPTS.(c).x, key), rec = OPTS.(c).x.(key); end
        W(end + 1) = struct('case', c, 'parameter', spec{s, 3}, 'key', key, 'unit', sens.metric_units(key), 'base', {b}, ...
                            'lower', {lo}, 'upper', {hi}, 'recommended', {rec}, 'lower_by', lby, 'upper_by', hby, ...
                            'study', spec{s, 1}, 'note', strtrim([note ' ' n2])); %#ok<AGROW>
    end
end
end

% =====================================================================================================
function [vals, feas, viol, note] = slice(run, key, anc)
R = run.R; note = '';
if strcmp(run.kind, '1D')
    vals = run.values{1}; feas = R.feasible(:)'; viol = R.violated(:)'; return;
end
ik = find(strcmp(run.params, key)); io = 3 - ik; other = run.params{io};
va = run.values{1}; vb = run.values{2}; na = numel(va); nb = numel(vb);
bo = sens.base_value(anc, other); vo = run.values{io};
if iscell(vo), j = find(strcmp(vo, bo), 1); else, [~, j] = min(abs(vo(:) - bo)); end
F = reshape(R.feasible, na, nb); V = reshape(R.violated, na, nb);
if ik == 1, vals = va; feas = F(:, j)'; viol = V(:, j)'; else, vals = vb; feas = F(j, :); viol = V(j, :); end
if iscell(vo), ov = vo{j}; else, ov = vo(j); end
note = sprintf('slice at %s = %s', other, num2s(ov));
end

function [lo, hi, lby, hby, note] = scan(vals, feas, viol, b)
n = numel(vals); note = '';
if iscell(vals), i0 = find(strcmp(vals, b), 1); if isempty(i0), i0 = 1; end
else, [~, i0] = min(abs(vals(:)' - b)); end
if ~feas(i0)
    f = find(feas);
    if isempty(f), lo = NaN; hi = NaN; lby = 'no feasible value in the swept range'; hby = lby; note = 'anchor infeasible'; return; end
    [~, k] = min(abs(f - i0)); i0 = f(k); note = 'anchor value infeasible — window around the nearest feasible value';
end
i1 = i0; while i1 > 1 && feas(i1 - 1), i1 = i1 - 1; end
i2 = i0; while i2 < n && feas(i2 + 1), i2 = i2 + 1; end
lo = pick(vals, i1); hi = pick(vals, i2);
if i1 > 1, lby = viol{i1 - 1}; else, lby = 'end of swept range'; end
if i2 < n, hby = viol{i2 + 1}; else, hby = 'end of swept range'; end
end

function v = pick(a, j)
if iscell(a), v = a{j}; else, v = a(j); end
end

function s = num2s(v)
if ischar(v), s = v; else, s = sprintf('%.6g', v); end
end
