function L = loss_tables(G, t_ins, Ta, HL, props, pipe_od, t_pipe)
%THERMAL.LOSS_TABLES  Loss tables for the cycle model (CALC-10 LossModel): surface losses on the grid
%   grid_lo:grid_step:grid_hi (°C) at ambient Ta, foundation with ground = ambient, pipe losses per metre for each NPS.
%   Output is the sz.loss interface of the cycle (Data_Schema §10): Ta_K, N, ftb, t_ins_m, grid_C, surfaces(name, role,
%   Q_W), foundation(role, Q_W), pipe_nps, pipe_W_per_m.
gC = HL.grid_lo - 273.15:HL.grid_step:(HL.grid_hi - 273.15 + 1e-9);
gK = gC + 273.15;
surfs = struct('name', {}, 'role', {}, 'Q_W', {});
for i = 1:numel(G.surf)
    q = zeros(1, numel(gK));
    for j = 1:numel(gK)
        r = thermal.surface(gK(j), Ta, G.surf(i), t_ins, HL.wind, HL, props); q(j) = r.Q;
    end
    surfs(i) = struct('name', G.surf(i).name, 'role', G.roles{i}, 'Q_W', q);
end
fq = [];
if ~isempty(G.found)
    fq = zeros(1, numel(gK));
    for j = 1:numel(gK)
        r = thermal.foundation(gK(j), G.found.D, HL, Ta); fq(j) = r.Q;
    end
end
nps = fieldnames(pipe_od);
pw = cell(1, numel(nps));
for k = 1:numel(nps)
    p = struct('name', 'pipe', 'geo', 'cyl', 'kind', 'hcyl', 'Do', pipe_od.(nps{k}), 'L', 1, 'Ln', NaN, 'A', NaN, 'Lf', NaN);
    q = zeros(1, numel(gK));
    for j = 1:numel(gK)
        r = thermal.surface(gK(j), Ta, p, t_pipe, HL.wind, HL, props); q(j) = r.Q;
    end
    pw{k} = q;
end
L = struct('Ta_K', Ta, 'N', G.N, 'ftb', G.ftb, 't_ins_m', t_ins, 'grid_C', gC, 'surfaces', surfs, ...
           'foundation', struct('role', G.found_role, 'Q_W', fq), ...
           'source', 'equipment_sizing.m heatloss stage (thermal.surface / thermal.foundation, CALC-08 model)');
L.pipe_nps = cellfun(@(s) strrep(s, 'n', ''), nps', 'UniformOutput', false);
L.pipe_W_per_m = vertcat(pw{:});
end
