function S = sens_point(anc, key, value, unit)
%GUICTL.SENS_POINT  Sensitivity tab: one surrogate evaluation (sens.evaluate) for an override given in a display
%   unit. The unit is converted by the engine unit layer to the SI unit of the key (sens.metric_units).
%   S.metrics (table rows metric/value/unit for the main KPIs), S.constraints (id/value/limit/margin/status/note),
%   S.status (OK | INFEASIBLE | ERROR:<id>), S.flags, S.note (surrogate disclaimer). Test GM-09.
%   Build the anchor once per run: anc = sens.anchor(R, ctx) (R from main or guictl.load_run).
ovr = struct();
if ~isempty(key)
    if ischar(value) && ~isempty(str2double(value)) && ~isnan(str2double(value)) && ~any(strcmp(key, {'nps_dis', 'nps_suc'})), value = str2double(value); end
    su = sens.metric_units(key);
    if isnumeric(value) && ~isempty(unit) && ~any(strcmp(su, {'-', '1', 'NPS', unit})), value = guictl.convert(value, unit, su); end
    ovr.(key) = value;
end
[m, ~, con, info] = sens.evaluate(anc, ovr, struct('reselect_ins', any(strcmp(key, {'Q_dis', 'tau_dis', 'T_hot', 'T_cold', 'f_use', 'N_ves', 'D_ves', 'HD_bed'}))));
K = {'LCOH_T', 'LCOH_L', 'FCI_T', 'OPEX_T', 'E_nom', 'V_gross', 'Q_loss', 'f_loss', 'dp_dis', 'P_el', 'NPSH_margin_cold', 'eta_rt', 'eta_ex'};
d = cell(numel(K), 3);
for i = 1:numel(K), d(i, :) = {K{i}, m.(K{i}), sens.metric_units(K{i})}; end
c = cell(numel(con), 6);
for i = 1:numel(con)
    if ~con(i).applicable, s = 'NOT APPLICABLE'; elseif con(i).ok, s = 'met'; else, s = 'VIOLATED'; end
    c(i, :) = {con(i).id, con(i).value, con(i).limit, con(i).margin, s, con(i).note};
end
S = struct('metrics', {d}, 'constraints', {c}, 'status', info.status, 'flags', {info.flags}, 'override', ovr, ...
           'note', 'Surrogate evaluation around the loaded run (A-183; tier-2 error up to ≈ 3 % LCOH when the storage window moves). Screening only — not validated.');
end
