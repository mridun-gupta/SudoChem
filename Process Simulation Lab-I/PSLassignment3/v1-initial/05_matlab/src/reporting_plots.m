function rep = reporting_plots(results, runDir, varargin)
%REPORTING_PLOTS  Write report tables, datasheets, plot data and (where the engine can) figures for one run.
%
% PURPOSE
%   Turn engine results (main) or sensitivity results (sensitivity_optimisation) into the report artefacts:
%   CSV tables with a units row, Markdown/CSV datasheets, plot data for every figure, and figures when the
%   engine can draw them. The GUI and the Word report read these files; no value is recomputed here.
%
% USAGE
%   rep = reporting_plots(results, runDir)                         % results from main()
%   rep = reporting_plots(so, outDir, 'Kind', 'sensitivity')       % so from sensitivity_optimisation('all', ...)
%   rep = reporting_plots(results, runDir, 'Render', true)         % also try to draw PNG figures
%
% INPUTS
%   results  main() result struct (meta, cfg, sz, eb, mb, ex, ut, ec, vr) or a sensitivity result
%   runDir   existing output folder (the main() run folder)
%   Name-value:
%     'Kind'    'run' (default when results.sz exists) | 'sensitivity'
%     'Render'  logical (false). true: draw figures/*.png with the engine's graphics; if the engine cannot
%               render (Octave 8.4 in this workspace: ft_text_renderer error) the figures are NOT RUN and
%               warning ENERGY025:reporting_plots:renderUnavailable is issued — the plot data are always written
%               and tools/render_plotdata.py draws them off-engine (documented).
%     'Formats' cellstr, default {'csv'}; add 'xlsx' (MATLAB writecell; under Octave NOT RUN and
%               tools/csv_to_xlsx.py converts the CSV tables)
%     'Units'   'report' (default: kW, kPa, MWh, °C, INR crore/lakh in the tables) | 'si' (tables in SI)
%
% OUTPUTS (files under runDir)
%   tables/   stream_table, energy_balance, exergy_by_source, line_dp, pumps, equipment_list, kpi,
%             benchmark_comparison, capex, opex (.csv; header row + units row)
%   datasheets/<tag>.md (one per item in sz.datasheets) + datasheets/<tag>.csv
%   plotdata/<figId>.csv  header row + units row, SI units: fig_cooldown_*, fig_syscurve_*, fig_sankey_energy,
%             fig_grassmann_exergy, fig_heatloss_surfaces; sensitivity: fig_tornado_*, fig_oat_*, fig_contour_*,
%             fig_m1_*, fig_prcc_*, fig_opt_history_*
%   results.json  KPI summary and file index
%   rep.files (cellstr, relative paths), rep.figures (struct figId → status), rep.render_status
%
% ASSUMPTIONS
%   None of its own: values are copied from the result structs. 'report' units are display conversions only.
%
% DEPENDENCIES
%   jsonencode (MATLAB R2016b+/Octave 7+), +sens/metric_units; MATLAB writecell/readcell for XLSX (optional);
%   tools/render_plotdata.py and tools/csv_to_xlsx.py (Python, off-engine post-processing)
%
% UNITS
%   plotdata in SI (K, Pa, W, J, s, kg/s); report tables in the units given in their units row.
%
% ERROR HANDLING
%   ENERGY025:reporting_plots:badInput          results lacks the fields for the requested kind
%   ENERGY025:reporting_plots:renderUnavailable (warning) figures could not be drawn
%   ENERGY025:reporting_plots:xlsxUnavailable   (warning) XLSX requested but writecell absent
%
% TEST CASES
%   test_p20_report (TS-REP-01…04): file set complete, header + units rows, numeric content equals results,
%   renderUnavailable path reported as NOT RUN.
%
% TRACEABILITY
%   RTM A§24 (report tables/figures), A§20.13; Software_Architecture §7.13; Data_Schema §6.
%
% STATUS
%   P20 implemented and run under GNU Octave 8.4.0 (MATLAB NOT RUN). Figure rendering NOT RUN in Octave.
op = struct('Kind', '', 'Render', false, 'Formats', {{'csv'}}, 'Units', 'report');
for k = 1:2:numel(varargin), op.(varargin{k}) = varargin{k + 1}; end
if isempty(op.Kind)
    if isfield(results, 'sz'), op.Kind = 'run'; else, op.Kind = 'sensitivity'; end
end
for d = {'tables', 'plotdata', 'figures', 'datasheets'}
    if exist(fullfile(runDir, d{1}), 'dir') ~= 7, mkdir(fullfile(runDir, d{1})); end
end
W = struct('dir', runDir, 'files', {{}});
switch op.Kind
    case 'run'
        need = {'cfg', 'sz', 'eb', 'mb', 'ex', 'ut'};
        for i = 1:numel(need)
            if ~isfield(results, need{i}), error('ENERGY025:reporting_plots:badInput', 'results.%s missing (run main first).', need{i}); end
        end
        W = run_tables(results, W, op);
        W = run_plotdata(results, W);
        W = write_json(W, 'results.json', kpi_struct(results));
    case 'sensitivity'
        W = sens_outputs(results, W);
    otherwise
        error('ENERGY025:reporting_plots:badInput', 'Unknown Kind %s.', op.Kind);
end
rep = struct('files', {W.files}, 'figures', struct(), 'render_status', 'NOT RUN (Render false)', 'xlsx_status', 'NOT RUN (not requested)');
pd = W.files(strncmp(W.files, 'plotdata', 8));
for i = 1:numel(pd)
    [~, n] = fileparts(pd{i}); rep.figures.(strrep(n, '-', '_')) = 'NOT RUN';
end
if op.Render
    [rep.render_status, rep.figures, W] = render(W, pd, rep.figures);
    rep.files = W.files;
end
if any(strcmp(op.Formats, 'xlsx'))
    if exist('OCTAVE_VERSION', 'builtin') == 0 && exist('writecell', 'file') == 2
        rep.xlsx_status = write_xlsx(W); rep.files{end + 1} = 'tables/tables.xlsx';
    else
        warning('ENERGY025:reporting_plots:xlsxUnavailable', 'XLSX writer not available in %s; run tools/csv_to_xlsx.py on %s/tables.', ...
                platform(), runDir);
        rep.xlsx_status = 'NOT RUN (writecell unavailable; use tools/csv_to_xlsx.py)';
    end
end
end

% =====================================================================================================
% engine-run tables
function W = run_tables(r, W, op)
rp = strcmp(op.Units, 'report'); cfg = r.cfg; sz = r.sz; eb = r.eb; ex = r.ex; ut = r.ut;
kW = ifs(rp, 1e3, 1); kPa = ifs(rp, 1e3, 1); MWh = ifs(rp, 3.6e9, 1); dC = ifs(rp, 273.15, 0);
uW = ifs(rp, 'kW', 'W'); uP = ifs(rp, 'kPa', 'Pa'); uE = ifs(rp, 'MWh', 'J'); uT = ifs(rp, 'degC', 'K');
% stream table (cycle-integrated material streams, material_balance)
S = r.mb.streams; rows = cell(numel(S), 3);
for i = 1:numel(S), rows(i, :) = {S(i).id, S(i).m, S(i).T_mean - dC}; end
W = wcsv(W, 'tables/stream_table.csv', {'stream', 'mass_per_cycle', 'T_mean'}, {'-', 'kg/cycle', uT}, rows);
% energy balance
E = {'E_ch', 'charge heat (S-101 − S-102)'; 'E_use', 'heat delivered to user'; 'E_dis', 'storage discharge'; 'W_el', 'pump electricity'; ...
     'Q_tank', 'vessel heat loss'; 'Q_line', 'line heat loss'; 'Q_hx', 'E-201 casing loss'; 'Q_drive', 'drive losses'};
rows = {};
for i = 1:size(E, 1), if isfield(eb, E{i, 1}), rows(end + 1, :) = {E{i, 1}, E{i, 2}, eb.(E{i, 1}) / MWh}; end, end %#ok<AGROW>
rows(end + 1, :) = {'eta_rt', 'round-trip efficiency E_use/E_ch', eb.eta_rt};
rows(end + 1, :) = {'eta_st', 'storage efficiency', eb.eta_st};
rows(end + 1, :) = {'closure_max_rel', 'energy-balance closure (max relative residual)', eb.closure.max_rel};
W = wcsv(W, 'tables/energy_balance.csv', {'term', 'description', 'value'}, {'-', '-', [uE ' per cycle or 1']}, rows);
% exergy destruction by source
f = fieldnames(ex.XD); rows = cell(numel(f), 3);
for i = 1:numel(f), rows(i, :) = {f{i}, ex.XD.(f{i}) / MWh, ex.XD.(f{i}) / ex.XD_total}; end
rows(end + 1, :) = {'TOTAL (Gouy-Stodola)', ex.XD_total / MWh, 1};
rows(end + 1, :) = {'eta_ex_KPI', ex.eta_ex_KPI, NaN};
W = wcsv(W, 'tables/exergy_by_source.csv', {'source', 'X_destroyed', 'share'}, {'-', [uE ' per cycle'], '1'}, rows);
% line pressure drop (sizing velocity at 1.25 × flow; per-segment friction at normal flow from the circuits)
rows = {};
for s = sz.net.segs
    rows(end + 1, :) = {s.tag, s.circuit, s.service, s.fluid, s.T - dC, s.L, s.nps, s.ID, s.v_size, logical(s.size_ok), s.dz}; %#ok<AGROW>
end
W = wcsv(W, 'tables/line_dp.csv', {'segment', 'circuit', 'service', 'fluid', 'T', 'L', 'NPS', 'ID', 'v_at_1.25x', 'velocity_ok', 'dz'}, ...
         {'-', '-', '-', '-', uT, 'm', '-', 'm', 'm/s', '-', 'm'}, rows);
% pumps
P = sz.pumps; pn = fieldnames(P); rows = {};
for i = 1:numel(pn)
    p = P.(pn{i});
    rows(end + 1, :) = {strrep(pn{i}, 'P', 'P-'), 'design', p.m.normal, p.Q_r * 3600, p.H_r, p.dp.normal / kPa, p.fric.normal / kPa, ...
                        p.equip.normal / kPa, p.static.normal / kPa, p.P_shaft / kW, p.P_in_normal / kW, p.motor_installed / 1e3, ...
                        p.NPSHa_min, p.NPSH_margin}; %#ok<AGROW>
    if ~isempty(sz.pumps_cold) && isfield(sz.pumps_cold, pn{i})
        q = sz.pumps_cold.(pn{i});
        rows(end + 1, :) = {strrep(pn{i}, 'P', 'P-'), 'cold restart', q.m.normal, q.Q_r * 3600, q.H_r, q.dp.normal / kPa, q.fric.normal / kPa, ...
                            q.equip.normal / kPa, q.static.normal / kPa, q.P_shaft / kW, q.P_in_normal / kW, NaN, q.NPSHa_min, q.NPSH_margin}; %#ok<AGROW>
    end
end
W = wcsv(W, 'tables/pumps.csv', {'pump', 'condition', 'mdot_normal', 'Q_rated', 'H_rated', 'dp_normal', 'dp_friction', 'dp_equipment', ...
         'dp_static', 'P_shaft_rated', 'P_in_normal', 'motor_installed', 'NPSHa_min', 'NPSH_margin'}, ...
         {'-', '-', 'kg/s', 'm3/h', 'm', uP, uP, uP, uP, uW, uW, 'kW', 'm', 'm'}, rows);
% equipment list (datasheet index)
D = sz.datasheets; rows = {};
for i = 1:numel(D), rows(end + 1, :) = {D(i).tag, D(i).service, D(i).type, sprintf('datasheets/%s.md', safe(D(i).tag))}; end %#ok<AGROW>
W = wcsv(W, 'tables/equipment_list.csv', {'tag', 'service', 'type', 'datasheet'}, {'-', '-', '-', '-'}, rows);
W = datasheets(D, W);
% KPI
K = kpi_struct(r); f = fieldnames(K.kpi); rows = cell(numel(f), 3);
for i = 1:numel(f), rows(i, :) = {f{i}, K.kpi.(f{i}), K.units.(f{i})}; end
W = wcsv(W, 'tables/kpi.csv', {'kpi', 'value', 'unit'}, {'-', '-', '-'}, rows);
% benchmark comparison (validation_checks)
if isfield(r, 'vr') && ~isempty(r.vr)
    C = r.vr.checks; rows = cell(numel(C), 8);
    for i = 1:numel(C), rows(i, :) = {C(i).id, C(i).group, C(i).description, C(i).value, C(i).limit, C(i).status, C(i).severity, C(i).note}; end
    W = wcsv(W, 'tables/benchmark_comparison.csv', {'check', 'group', 'description', 'value', 'limit', 'status', 'severity', 'note'}, ...
             {'-', '-', '-', 'SI', 'SI', '-', '-', '-'}, rows);
end
% CAPEX / OPEX
if isfield(r, 'ec') && ~isempty(r.ec)
    names = {'storage equipment', 'process equipment', 'erection', 'electrical', 'C&I', 'structures', 'foundations', 'piping', ...
             'valves', 'instruments + PLC', 'insulation', 'heat tracing', 'storage media', 'ISBL subtotal', 'OSBL', 'design & engineering', ...
             'contingency', 'commissioning + first heat-up'};
    rows = {};
    for k = {'towler', 'calibrated'}
        m = r.ec.(k{1});
        for i = 1:numel(names), rows(end + 1, :) = {k{1}, sprintf('C%02d', i), names{i}, m.C(i), m.C(i) / 1e7}; end %#ok<AGROW>
        rows(end + 1, :) = {k{1}, 'FCI', 'fixed capital investment', m.FCI, m.FCI / 1e7}; %#ok<AGROW>
        for j = 1:numel(m.items), rows(end + 1, :) = {k{1}, 'item', m.items(j).tag, m.items(j).cost, m.items(j).cost / 1e7}; end %#ok<AGROW>
    end
    W = wcsv(W, 'tables/capex.csv', {'LF_basis', 'line', 'description', 'cost', 'cost_crore'}, {'-', '-', '-', 'INR', 'INR crore'}, rows);
    vn = {'electricity', 'heat-tracing electricity', 'demand charge', 'DM water', 'cooling water', 'chemicals', 'oil make-up', 'waste', 'charge heat'};
    fn = {'labour', 'overhead', 'maintenance', 'insurance', 'inspection', 'quality tests'}; rows = {};
    for k = {'towler', 'calibrated'}
        m = r.ec.(k{1});
        for i = 1:numel(vn), rows(end + 1, :) = {k{1}, 'variable', vn{i}, m.V(i), m.V(i) / 1e5}; end %#ok<AGROW>
        for i = 1:numel(fn), rows(end + 1, :) = {k{1}, 'fixed', fn{i}, m.F(i), m.F(i) / 1e5}; end %#ok<AGROW>
        rows(end + 1, :) = {k{1}, 'total', 'OPEX', m.OPEX, m.OPEX / 1e5}; %#ok<AGROW>
        rows(end + 1, :) = {k{1}, 'total', 'annualised capital (CRF × FCI)', m.ACC, m.ACC / 1e5}; %#ok<AGROW>
        rows(end + 1, :) = {k{1}, 'result', 'LCOH (INR/kWh_th)', m.LCOH, NaN}; %#ok<AGROW>
    end
    W = wcsv(W, 'tables/opex.csv', {'LF_basis', 'class', 'item', 'cost_per_yr', 'cost_lakh_per_yr'}, {'-', '-', '-', 'INR/yr', 'INR lakh/yr'}, rows);
end
end

function W = datasheets(D, W)
for i = 1:numel(D)
    t = safe(D(i).tag); R = D(i).rows;
    fid = fopen(fullfile(W.dir, 'datasheets', [t '.md']), 'w');
    fprintf(fid, '# Datasheet %s — %s\n\n', D(i).tag, D(i).service);
    fprintf(fid, 'Type: %s. Case: %s. PRELIMINARY ACADEMIC SIZING — not code compliant (SR-6).\n\n', D(i).type, tostr(D(i).case));
    fprintf(fid, '| Item | Value | Unit | Note |\n|---|---|---|---|\n');
    rows = {};
    if iscell(R) && ~isempty(R) && iscell(R{1}), RR = R(:); else, RR = num2cell(R, 2); end
    for k = 1:numel(RR)
        c = RR{k}; if iscell(c) && numel(c) == 1 && iscell(c{1}), c = c{1}; end
        c = [c repmat({''}, 1, max(0, 4 - numel(c)))];
        fprintf(fid, '| %s | %s | %s | %s |\n', tostr(c{1}), tostr(c{2}), tostr(c{3}), tostr(c{4}));
        rows(end + 1, :) = {tostr(c{1}), tostr(c{2}), tostr(c{3}), tostr(c{4})}; %#ok<AGROW>
    end
    if isfield(D(i), 'notes') && ~isempty(D(i).notes)
        fprintf(fid, '\nNotes: %s\n', tostr(D(i).notes));
    end
    fclose(fid);
    W.files{end + 1} = ['datasheets/' t '.md'];
    W = wcsv(W, ['datasheets/' t '.csv'], {'item', 'value', 'unit', 'note'}, {'-', '-', '-', '-'}, rows);
end
end

% =====================================================================================================
% engine-run plot data (SI)
function W = run_plotdata(r, W)
sz = r.sz; eb = r.eb; ex = r.ex;
c = sz.thermal.cooldown;
for a = {'min', 'mean'}
    if isfield(c, [a{1} '_trace'])
        tr = c.([a{1} '_trace']);
        W = wcsv(W, sprintf('plotdata/fig_cooldown_%s.csv', a{1}), {'t', 'T_storage', 'T_ambient'}, {'s', 'K', 'K'}, ...
                 num2cell([tr.t(:), tr.T(:), repmat(c.(a{1}).Ta, numel(tr.t), 1)]));
    end
end
sc = sz.syscurve; pn = fieldnames(sc);
for i = 1:numel(pn)
    s = sc.(pn{i}); p = sz.pumps.(pn{i});
    M = [s.fraction(:), s.mdot(:), s.dp(:), s.dp_static(:), s.dp_dynamic(:)];
    W = wcsv(W, sprintf('plotdata/fig_syscurve_%s.csv', pn{i}), {'fraction', 'mdot', 'dp_system', 'dp_static', 'dp_dynamic'}, ...
             {'1', 'kg/s', 'Pa', 'Pa', 'Pa'}, num2cell(M));
    W = wcsv(W, sprintf('plotdata/fig_syscurve_%s_points.csv', pn{i}), {'point', 'mdot', 'dp'}, {'-', 'kg/s', 'Pa'}, ...
             {'normal', p.m.normal, p.dp.normal; 'min', p.m.min, p.dp.min; 'max', p.m.max, p.dp.max; ...
              'rated', p.Q_r * p.rho_s, p.H_r * p.rho_s * 9.80665});
end
res = eb.E_ch - eb.E_use - eb.Q_tank - eb.Q_line - eb.Q_hx;
W = wcsv(W, 'plotdata/fig_sankey_energy.csv', {'source', 'target', 'value'}, {'-', '-', 'J/cycle'}, ...
         {'charge heat E_ch', 'storage', eb.E_ch; 'pump work W_el', 'storage', eb.W_el; 'storage', 'user E_use', eb.E_use; ...
          'storage', 'vessel loss Q_tank', eb.Q_tank; 'storage', 'line loss Q_line', eb.Q_line; 'storage', 'E-201 casing Q_hx', eb.Q_hx; ...
          'storage', 'other (inventory change, drains, vent; balance residual)', res + eb.W_el});
f = fieldnames(ex.XD); rows = {'input', 'X_ch + W_el', ex.X_ch + eb.W_el};
for i = 1:numel(f), rows(end + 1, :) = {'destroyed', f{i}, ex.XD.(f{i})}; end %#ok<AGROW>
wf = fieldnames(ex.X_waste);
for i = 1:numel(wf), rows(end + 1, :) = {'lost (waste)', wf{i}, ex.X_waste.(wf{i})}; end %#ok<AGROW>
rows(end + 1, :) = {'output', 'X_use', ex.X_use};
W = wcsv(W, 'plotdata/fig_grassmann_exergy.csv', {'stage', 'item', 'value'}, {'-', '-', 'J/cycle'}, rows);
a = sz.thermal.ambient.mean; R = a.rows; rows = cell(numel(R), 4);
for i = 1:numel(R), rows(i, :) = {R(i).name, R(i).Q, R(i).Ts, R(i).Aout}; end
W = wcsv(W, 'plotdata/fig_heatloss_surfaces.csv', {'surface', 'Q_per_unit', 'T_surface', 'A_out'}, {'-', 'W', 'K', 'm2'}, rows);
end

function K = kpi_struct(r)
eb = r.eb; sz = r.sz; k = struct(); u = struct();
add = @(n, v, un) deal(v, un);
[k.E_nom_MWh, u.E_nom_MWh] = add('', sz.vessel.E_nom / 3.6e9, 'MWh_th');
[k.E_use_MWh, u.E_use_MWh] = add('', eb.E_use / 3.6e9, 'MWh_th per cycle');
[k.V_gross_m3, u.V_gross_m3] = add('', sz.storage.V_gross, 'm3');
[k.t_ins_m, u.t_ins_m] = add('', sz.thermal.t_ins, 'm');
[k.Q_loss_case_kW, u.Q_loss_case_kW] = add('', sz.thermal.ambient.case_ambient.Qtot / 1e3, 'kW');
[k.loss_frac_day, u.loss_frac_day] = add('', sz.thermal.ambient.case_ambient.loss_frac_day, '1/day');
[k.dp_P201_kPa, u.dp_P201_kPa] = add('', sz.pumps.P201.dp.normal / 1e3, 'kPa');
[k.P201_P_in_kW, u.P201_P_in_kW] = add('', sz.pumps.P201.P_in_normal / 1e3, 'kW');
[k.P201_motor_kW, u.P201_motor_kW] = add('', sz.pumps.P201.motor_installed / 1e3, 'kW');
[k.NPSH_margin_m, u.NPSH_margin_m] = add('', sz.pumps.P201.NPSH_margin, 'm');
[k.E201_area_m2, u.E201_area_m2] = add('', sz.hx.A_inst, 'm2');
[k.E201_dp_storage_kPa, u.E201_dp_storage_kPa] = add('', sz.hx.dP_storage / 1e3, 'kPa');
[k.eta_rt, u.eta_rt] = add('', eb.eta_rt, '1');
[k.eta_ex_KPI, u.eta_ex_KPI] = add('', r.ex.eta_ex_KPI, '1');
[k.E_el_annual_MWh, u.E_el_annual_MWh] = add('', r.ut.annual.electricity_MWh.total, 'MWh/yr');
[k.N2_t_yr, u.N2_t_yr] = add('', r.ut.annual.N2_t, 't/yr');
if isfield(r, 'ec') && ~isempty(r.ec)
    [k.FCI_towler_crore, u.FCI_towler_crore] = add('', r.ec.towler.FCI / 1e7, 'INR crore');
    [k.FCI_LFcal_crore, u.FCI_LFcal_crore] = add('', r.ec.calibrated.FCI / 1e7, 'INR crore');
    [k.OPEX_towler_lakh, u.OPEX_towler_lakh] = add('', r.ec.towler.OPEX / 1e5, 'INR lakh/yr');
    [k.LCOH_towler, u.LCOH_towler] = add('', r.ec.towler.LCOH, 'INR/kWh_th');
    [k.LCOH_LFcal, u.LCOH_LFcal] = add('', r.ec.calibrated.LCOH, 'INR/kWh_th');
end
m = struct(); if isfield(r, 'meta'), m = r.meta; end
K = struct('case', r.cfg.meta.xCase, 'configuration', r.cfg.configuration, 'kpi', k, 'units', u, ...
           'status', getf(m, 'status', ''), 'run_id', getf(m, 'run_id', ''), ...
           'note', 'Preliminary academic model (SR-6); assumed values labelled ASSUMED-ILLUSTRATIVE in config/registers.');
if isfield(r, 'vr') && ~isempty(r.vr), K.validation = r.vr.summary; end
end

% =====================================================================================================
% sensitivity outputs
function W = sens_outputs(so, W)
f = fieldnames(so); T = {};
for i = 1:numel(f)
    s = so.(f{i});
    if ~isstruct(s) || ~isfield(s, 'runs'), continue; end
    for k = 1:numel(s.runs)
        r = s.runs(k); mets = s.metrics; if isempty(mets), mets = {'LCOH_T'}; end
        if ~any(strcmp(mets, 'LCOH_T')), mets{end + 1} = 'LCOH_T'; end %#ok<AGROW>
        if strcmp(r.kind, '1D')
            x = r.values{1}; n = numel(r.R.ovr); rows = cell(n, numel(mets) + 3);
            for j = 1:n
                rows{j, 1} = pick(x, j);
                for q = 1:numel(mets), rows{j, q + 1} = r.R.m(j).(mets{q}); end
                rows{j, end - 1} = double(r.R.feasible(j)); rows{j, end} = r.R.violated{j};
            end
            W = wcsv(W, sprintf('plotdata/fig_oat_%s_%s_%s.csv', s.study, r.case, r.params{1}), [r.params(1), mets, {'feasible', 'violated'}], ...
                     [{sens.metric_units(r.params{1})}, cellfun(@sens.metric_units, mets, 'UniformOutput', false), {'1', '-'}], rows);
        else
            W = grid_csv(W, sprintf('plotdata/fig_oat2d_%s_%s.csv', s.study, r.case), r.params, r.values, r.R, mets);
        end
    end
    if isfield(s, 'tornado'), T = [T; struct2cell_rows(s.tornado)]; end %#ok<AGROW>
end
if ~isempty(T)
    W = wcsv(W, 'tables/tornado_all.csv', {'case', 'study', 'param', 'lo', 'hi', 'LCOH_lo', 'LCOH_hi', 'LCOH_base', 'LCOH_min', 'LCOH_max', 'n_infeasible'}, ...
             {'-', '-', '-', 'SI', 'SI', 'INR/kWh_th', 'INR/kWh_th', 'INR/kWh_th', 'INR/kWh_th', 'INR/kWh_th', '1'}, T);
    cs = unique(T(:, 1));
    for i = 1:numel(cs)
        X = T(strcmp(T(:, 1), cs{i}), :); sw = cellfun(@(a, b) b - a, X(:, 9), X(:, 10)); [~, o] = sort(sw, 'descend'); X = X(o, :);
        W = wcsv(W, sprintf('plotdata/fig_tornado_%s.csv', cs{i}), {'label', 'LCOH_min', 'LCOH_max', 'LCOH_base', 'swing'}, ...
                 {'-', 'INR/kWh_th', 'INR/kWh_th', 'INR/kWh_th', 'INR/kWh_th'}, ...
                 [strcat(X(:, 2), {' '}, X(:, 3)), X(:, 9), X(:, 10), X(:, 8), num2cell(sw(o))]);
    end
end
if isfield(so, 'M_2')
    S = so.M_2.surfaces; rows = {};
    for k = 1:numel(S)
        outs = fieldnames(S(k).Z);
        W = grid_csv(W, sprintf('plotdata/fig_contour_%s_%s.csv', S(k).id, S(k).case), {S(k).xkey, S(k).ykey}, {S(k).x, S(k).y}, S(k).R, outs');
        for q = 1:numel(outs)
            if isfield(S(k).fit, outs{q}), ft = S(k).fit.(outs{q}); rows(end + 1, :) = [{S(k).id, S(k).case, outs{q}, ft.R2}, num2cell(ft.b(:)')]; end %#ok<AGROW>
        end
    end
    if ~isempty(rows)
        W = wcsv(W, 'tables/rsm_quadratic_fit.csv', {'surface', 'case', 'output', 'R2', 'b0', 'b_x', 'b_y', 'b_xx', 'b_yy', 'b_xy'}, ...
                 {'-', '-', '-', '1', 'out', 'out', 'out', 'out', 'out', 'out'}, rows);
    end
end
if isfield(so, 'M_1')
    M = so.M_1; cs = fieldnames(M.cases); rs = {}; rp = {}; rv = {};
    for i = 1:numel(cs)
        C = M.cases.(cs{i});
        for q = 1:numel(M.outputs)
            rs(end + 1, :) = [{cs{i}, M.outputs{q}, sens.metric_units(M.outputs{q})}, num2cell(C.stats.(M.outputs{q}))]; %#ok<AGROW>
            for j = 1:numel(C.keys), rp(end + 1, :) = {cs{i}, M.outputs{q}, C.keys{j}, C.prcc(q, j)}; end %#ok<AGROW>
        end
        vf = fieldnames(C.viol); for j = 1:numel(vf), rv(end + 1, :) = {cs{i}, strrep(vf{j}, '_', '-'), C.viol.(vf{j})}; end %#ok<AGROW>
        rv(end + 1, :) = {cs{i}, 'ALL (P feasible)', C.p_feasible}; %#ok<AGROW>
        y = [C.R.m.LCOH_T]'; W = wcsv(W, sprintf('plotdata/fig_m1_lcoh_%s.csv', cs{i}), {'sample', 'LCOH_T', 'feasible'}, {'-', 'INR/kWh_th', '1'}, ...
                                       num2cell([(1:numel(y))', y, double(C.R.feasible(:))]));
        j = strcmp(M.outputs, 'LCOH_T');
        W = wcsv(W, sprintf('plotdata/fig_prcc_%s.csv', cs{i}), {'input', 'PRCC_LCOH_T'}, {'-', '1'}, [C.keys(:), num2cell(C.prcc(j, :)')]);
    end
    W = wcsv(W, 'tables/m1_percentiles.csv', {'case', 'output', 'unit', 'P5', 'P50', 'P95'}, {'-', '-', '-', 'unit', 'unit', 'unit'}, rs);
    W = wcsv(W, 'tables/m1_prcc.csv', {'case', 'output', 'input', 'PRCC'}, {'-', '-', '-', '1'}, rp);
    W = wcsv(W, 'tables/m1_violation_fraction.csv', {'case', 'constraint', 'fraction_violated'}, {'-', '-', '1'}, rv);
    rk = M.rank; fk = fieldnames(rk); rows = {};
    for i = 1:numel(fk), if isnumeric(rk.(fk{i})), rows(end + 1, :) = {fk{i}, rk.(fk{i})}; end, end %#ok<AGROW>
    W = wcsv(W, 'tables/m1_ranking.csv', {'statistic', 'value'}, {'-', '1'}, rows);
    if isfield(M, 'check')
        rows = {}; cc = fieldnames(M.check.cases);
        for i = 1:numel(cc)
            k = M.check.cases.(cc{i}); rows(end + 1, :) = {cc{i}, M.N, M.check.N, k.max_abs_diff, M.check.criterion, ifs(k.pass, 'PASS', 'FAIL'), k.P50_N, k.P50_check}; %#ok<AGROW>
        end
        W = wcsv(W, 'tables/m1_convergence.csv', {'case', 'N', 'N_check', 'max_abs_dPRCC_LCOH', 'criterion', 'status', 'P50_N', 'P50_check'}, ...
                 {'-', '1', '1', '1', '1', '-', 'INR/kWh_th', 'INR/kWh_th'}, rows);
    end
end
if isfield(so, 'OPT')
    cs = fieldnames(so.OPT); rows = {}; ra = {};
    for i = 1:numel(cs)
        o = so.OPT.(cs{i}); xf = fieldnames(o.x);
        for j = 1:numel(xf)
            rows(end + 1, :) = {cs{i}, xf{j}, tostr(o.start.x.(xf{j})), tostr(o.x.(xf{j})), sens.metric_units(xf{j})}; %#ok<AGROW>
        end
        rows(end + 1, :) = {cs{i}, 'LCOH_T', tostr(o.start.f), tostr(o.f), 'INR/kWh_th'}; %#ok<AGROW>
        rows(end + 1, :) = {cs{i}, 'evaluations (infeasible)', '', sprintf('%d (%d)', o.n_eval, o.n_infeasible_evaluated), '-'}; %#ok<AGROW>
        for j = 1:numel(o.active)
            a = o.active(j); ra(end + 1, :) = {cs{i}, a.constraint, a.variable, a.direction, a.delta_f, a.delta_margin, a.shadow_price}; %#ok<AGROW>
        end
        h = o.history; hr = cell(numel(h), 5);
        for j = 1:numel(h), hr(j, :) = {j, h(j).f, h(j).status, h(j).violated, h(j).stage}; end
        W = wcsv(W, sprintf('plotdata/fig_opt_history_%s.csv', cs{i}), {'evaluation', 'LCOH_T', 'status', 'violated', 'stage'}, {'-', 'INR/kWh_th', '-', '-', '-'}, hr);
        rb = o.robustness; vf = fieldnames(rb.viol); rr = {};
        for j = 1:numel(vf), rr(end + 1, :) = {cs{i}, strrep(vf{j}, '_', '-'), rb.viol.(vf{j})}; end %#ok<AGROW>
        rr(end + 1, :) = {cs{i}, 'ALL (P feasible)', rb.p_feasible}; %#ok<AGROW>
        W = wcsv(W, sprintf('tables/opt_robustness_%s.csv', cs{i}), {'case', 'constraint', 'fraction_violated'}, {'-', '-', '1'}, rr);
    end
    W = wcsv(W, 'tables/opt_summary.csv', {'case', 'variable', 'start', 'optimum', 'unit'}, {'-', '-', 'SI', 'SI', '-'}, rows);
    if ~isempty(ra)
        W = wcsv(W, 'tables/opt_active_constraints.csv', {'case', 'constraint', 'variable', 'direction', 'delta_LCOH', 'delta_margin', 'shadow_price'}, ...
                 {'-', '-', '-', '-', 'INR/kWh_th', 'constraint unit', 'INR/kWh_th per constraint unit'}, ra);
    end
end
if isfield(so, 'WINDOW') && ~isempty(so.WINDOW)
    w = so.WINDOW; rows = cell(numel(w), 12);
    for i = 1:numel(w)
        rows(i, :) = {w(i).case, w(i).parameter, w(i).key, w(i).unit, tostr(w(i).base), tostr(w(i).lower), tostr(w(i).upper), ...
                      tostr(w(i).recommended), w(i).lower_by, w(i).upper_by, w(i).study, w(i).note};
    end
    W = wcsv(W, 'tables/operating_window.csv', {'case', 'parameter', 'key', 'unit', 'base', 'lower', 'upper', 'recommended', ...
             'lower_bound_set_by', 'upper_bound_set_by', 'study', 'note'}, {'-', '-', '-', '-', 'SI', 'SI', 'SI', 'SI', '-', '-', '-', '-'}, rows);
end
if isfield(so, 'TIER2') && ~isempty(so.TIER2)
    t = so.TIER2; rows = {};
    for i = 1:numel(t)
        k = fieldnames(t(i).rel_err);
        if isempty(k), rows(end + 1, :) = {t(i).case, ovr_str(t(i).ovr), 'ERROR', NaN, NaN, NaN, 'FAIL'}; end %#ok<AGROW>
        for j = 1:numel(k)
            rows(end + 1, :) = {t(i).case, ovr_str(t(i).ovr), k{j}, t(i).surrogate.(k{j}), t(i).full.(k{j}), t(i).rel_err.(k{j}), ifs(t(i).pass, 'PASS', 'FAIL')}; %#ok<AGROW>
        end
    end
    W = wcsv(W, 'tables/tier2_surrogate_check.csv', {'case', 'override', 'metric', 'surrogate', 'full_chain', 'rel_error', 'point_status'}, ...
             {'-', '-', '-', 'SI', 'SI', '1', '-'}, rows);
end
W = write_json(W, 'sensitivity_summary.json', sens_summary(so));
end

function W = grid_csv(W, file, keys, vals, R, mets)
n = numel(R.ovr); rows = cell(n, numel(mets) + 4);
for j = 1:n
    rows{j, 1} = R.ovr{j}.(keys{1}); rows{j, 2} = R.ovr{j}.(keys{2});
    for q = 1:numel(mets), rows{j, q + 2} = R.m(j).(mets{q}); end
    rows{j, end - 1} = double(R.feasible(j)); rows{j, end} = R.violated{j};
end
W = wcsv(W, file, [keys, mets, {'feasible', 'violated'}], [cellfun(@sens.metric_units, keys, 'UniformOutput', false), ...
         cellfun(@sens.metric_units, mets, 'UniformOutput', false), {'1', '-'}], rows);
end

function s = sens_summary(so)
s = struct('meta', getf(so, 'meta', struct()));
f = fieldnames(so);
for i = 1:numel(f)
    x = so.(f{i});
    if isstruct(x) && isfield(x, 'runs')
        s.(f{i}) = struct('study', x.study, 'n_points', sum(arrayfun(@(r) numel(r.R.ovr), x.runs)), ...
                          'n_infeasible', sum(arrayfun(@(r) sum(~r.R.feasible), x.runs)), 'not_applicable', {x.not_applicable});
    end
end
if isfield(so, 'M_1'), s.M_1 = struct('N', so.M_1.N, 'seed', so.M_1.seed, 'rank', so.M_1.rank); end
if isfield(so, 'OPT')
    cs = fieldnames(so.OPT);
    for i = 1:numel(cs), o = so.OPT.(cs{i}); s.OPT.(cs{i}) = struct('x', o.x, 'LCOH_T', o.f, 'start_LCOH_T', o.start.f, 'n_eval', o.n_eval); end
end
end

% =====================================================================================================
% rendering
function [st, figs, W] = render(W, pd, figs)
try
    h = figure('visible', 'off'); plot(1:3, 1:3); xlabel('x'); drawnow;
    tf = [tempname '.png']; print(h, tf, '-dpng'); close(h); delete(tf);
catch err
    warning('ENERGY025:reporting_plots:renderUnavailable', ['Figures not rendered (%s): %s. Plot data are in plotdata/; ' ...
            'draw them with tools/render_plotdata.py.'], platform(), err.message);
    st = sprintf('NOT RUN (engine cannot render: %s)', err.message);
    try, close all; catch, end %#ok<NOCOM>
    return;
end
for i = 1:numel(pd)
    [~, n] = fileparts(pd{i});
    try
        [hd, M] = read_numeric(fullfile(W.dir, pd{i}));
        if size(M, 2) < 2 || all(isnan(M(:))), figs.(strrep(n, '-', '_')) = 'NOT APPLICABLE (non-numeric plot data)'; continue; end
        h = figure('visible', 'off'); plot(M(:, 1), M(:, 2:end), '-'); grid on; xlabel(strrep(hd{1}, '_', ' '));
        legend(strrep(hd(2:end), '_', ' ')); title(strrep(n, '_', ' '));
        print(h, fullfile(W.dir, 'figures', [n '.png']), '-dpng', '-r150'); close(h);
        W.files{end + 1} = ['figures/' n '.png']; figs.(strrep(n, '-', '_')) = 'RENDERED (engine, generic line plot)';
    catch err
        figs.(strrep(n, '-', '_')) = ['FAIL: ' err.message];
    end
end
st = 'RENDERED (engine graphics)';
end

function [hd, M] = read_numeric(f)
txt = fileread(f); L = strsplit(strtrim(txt), sprintf('\n'));
hd = strsplit(L{1}, ','); M = NaN(numel(L) - 2, numel(hd));
for i = 3:numel(L)
    c = strsplit(L{i}, ',');
    for j = 1:min(numel(c), numel(hd)), v = str2double(c{j}); M(i - 2, j) = v; end
end
end

function s = write_xlsx(W)
f = fullfile(W.dir, 'tables', 'tables.xlsx'); t = W.files(strncmp(W.files, 'tables/', 7) & ~cellfun(@isempty, strfind(W.files, '.csv')));
for i = 1:numel(t)
    [~, n] = fileparts(t{i}); C = readcell(fullfile(W.dir, t{i}));
    writecell(C, f, 'Sheet', n(1:min(31, end)));
end
s = sprintf('WRITTEN (%d sheets)', numel(t));
end

% =====================================================================================================
% helpers
function W = wcsv(W, rel, hdr, units, rows)
fid = fopen(fullfile(W.dir, rel), 'w');
if fid < 0, error('ENERGY025:reporting_plots:writeFailed', 'Cannot write %s.', rel); end
fprintf(fid, '%s\n', strjoin(cellfun(@q, hdr, 'UniformOutput', false), ','));
fprintf(fid, '%s\n', strjoin(cellfun(@q, units, 'UniformOutput', false), ','));
for i = 1:size(rows, 1)
    c = cellfun(@cellstr1, rows(i, :), 'UniformOutput', false);
    fprintf(fid, '%s\n', strjoin(c, ','));
end
fclose(fid);
W.files{end + 1} = rel;
end

function s = cellstr1(v)
if ischar(v), s = q(v);
elseif islogical(v), s = sprintf('%d', v);
elseif isempty(v), s = '';
elseif isnumeric(v) && isscalar(v), if isnan(v), s = ''; else, s = sprintf('%.10g', v); end
else, s = q(tostr(v));
end
end

function s = q(s)
if any(s == ',' | s == '"' | s == sprintf('\n')), s = ['"' strrep(s, '"', '""') '"']; end
end

function s = tostr(v)
if ischar(v), s = v;
elseif iscell(v), s = strjoin(cellfun(@tostr, v, 'UniformOutput', false), '; ');
elseif isnumeric(v) || islogical(v)
    if isempty(v), s = ''; elseif isscalar(v), s = sprintf('%.6g', v); else, s = mat2str(v, 6); end
elseif isstruct(v), s = '[struct]';
else, s = '?';
end
end

function W = write_json(W, rel, s)
fid = fopen(fullfile(W.dir, rel), 'w'); fprintf(fid, '%s', jsonencode(s)); fclose(fid); W.files{end + 1} = rel;
end

function c = struct2cell_rows(t)
if isempty(t), c = {}; return; end
c = squeeze(struct2cell(t(:)))'; if size(c, 2) == 1, c = c'; end
end

function s = ovr_str(o)
f = fieldnames(o); p = cell(1, numel(f));
for i = 1:numel(f), p{i} = sprintf('%s=%s', f{i}, tostr(o.(f{i}))); end
s = strjoin(p, ' ');
end

function v = pick(a, j)
if iscell(a), v = a{j}; else, v = a(j); end
end

function s = safe(t)
s = regexprep(t, '[^A-Za-z0-9_\-]', '_');
end

function v = ifs(c, a, b)
if c, v = a; else, v = b; end
end

function v = getf(s, f, d)
if isstruct(s) && isfield(s, f), v = s.(f); else, v = d; end
end

function p = platform()
if exist('OCTAVE_VERSION', 'builtin') ~= 0, p = ['Octave ' OCTAVE_VERSION]; else, p = ['MATLAB ' version('-release')]; end
end
