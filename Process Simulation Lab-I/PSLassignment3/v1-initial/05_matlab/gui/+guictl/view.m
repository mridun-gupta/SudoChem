function V = view(R, tabId, C)
%GUICTL.VIEW  View model of one GUI tab: tables and plot series taken from engine results (no calculation).
%
%   V = guictl.view(R, tabId)        R = main() result or guictl.load_run result; tabId from guictl.tabs
%   V = guictl.view([], tabId, C)    input tabs before any run (C from guictl.load_case)
%
%   V.title, V.tables(k): title, headers (cellstr), units (cellstr), data (cell n × m);
%   V.plots(k): title, xlabel, ylabel, kind ('line' | 'bar'), series(j): name, x, y; V.notes (cellstr);
%   V.datasheets (equipment tab: struct array tag/service/type/rows).
%   Values are copied from R; the only operation is display-unit conversion through guictl.convert (the
%   engine's unit layer). Every tab carries the PRELIMINARY / not-validated note (SR-6). Test GM-06.
T = guictl.tabs(); k = find(strcmp({T.id}, tabId), 1);
if isempty(k), error('ENERGY025:guictl:unknownTab', 'Unknown tab %s.', tabId); end
V = struct('title', T(k).title, 'tables', struct('title', {}, 'headers', {}, 'units', {}, 'data', {}), ...
           'plots', struct('title', {}, 'xlabel', {}, 'ylabel', {}, 'kind', {}, 'series', {}), 'notes', {{}}, 'datasheets', []);
V.notes{end + 1} = 'PRELIMINARY ACADEMIC MODEL — verified against the stated equations, NOT validated (SR-6).';
if nargin < 3, C = []; end
switch tabId
    case {'design_basis', 'operating'}
        if isempty(C), error('ENERGY025:guictl:needCase', 'Input tabs need the loaded case (C).'); end
        F = C.fields(strcmp({C.fields.tab}, tabId)); d = cell(numel(F), 7);
        for i = 1:numel(F)
            if F(i).editable, val = F(i).disp_value; else, val = F(i).text; end
            d(i, :) = {F(i).path, val, F(i).disp_unit, F(i).badge, F(i).source, logical(F(i).editable), F(i).unit};
        end
        V = addt(V, 'Parameters (edit value/unit; validated by input_validation)', {'parameter', 'value', 'unit', 'provenance', 'source', 'editable', 'file unit'}, ...
                 {'-', '-', '-', '-', '-', '-', '-'}, d);
        na = sum(strcmp({F.badge}, 'ASSUMED'));
        V.notes{end + 1} = sprintf('%d of %d parameters on this tab are ASSUMED-ILLUSTRATIVE (badge ASSUMED) — not plant or vendor data.', na, numel(F));
        if strcmp(tabId, 'operating') && isfield(C.raw, 'operation')
            o = C.raw.operation; n = numel(o.schedule_names.value); d = cell(n, 4);
            for i = 1:n
                d(i, :) = {o.schedule_names.value{i}, o.schedule_mode.value{i}, guictl.convert(o.schedule_start.value(i), o.schedule_start.unit, 'h'), ...
                           guictl.convert(o.schedule_end.value(i), o.schedule_end.unit, 'h')};
            end
            V = addt(V, 'Daily schedule', {'period', 'mode', 'start', 'end'}, {'-', '-', 'h', 'h'}, d);
        end
        if ~isempty(R), V.notes{end + 1} = 'Results below refer to the last run; edits since then are not reflected until Run.'; end
        return;
end
if isempty(R) || ~isfield(R, 'sz')
    V.notes{end + 1} = 'No results yet — load a case and press Run, or load a finished run folder.'; return;
end
sz = R.sz; cfg = R.cfg; conf = cfg.configuration;
switch tabId
    case 'streams'
        S = R.mb.streams; d = cell(numel(S), 3);
        for i = 1:numel(S), d(i, :) = {S(i).id, guictl.convert(S(i).m, 'kg', 't'), guictl.convert(S(i).T_mean, 'K', 'degC')}; end
        V = addt(V, 'Material streams per cycle (material_balance)', {'stream', 'mass per cycle', 'mean T'}, {'-', 't/cycle', 'degC'}, d);
        if isfield(cfg, 'circuits')
            cf = fieldnames(cfg.circuits); d = cell(numel(cf), 2);
            for i = 1:numel(cf), d(i, :) = {cf{i}, txt(cfg.circuits.(cf{i}))}; end
            V = addt(V, 'Circuit definitions (case file)', {'circuit', 'definition'}, {'-', '-'}, d);
        end
        V.notes{end + 1} = sprintf('Material-balance max relative residual: %.3g', R.mb.max_abs_eps);
    case 'vessel'
        st = sz.vessel;
        spec = {'N', '1', 'vessels'; 'N_modules', '1', 'modules'; 'D', 'm', 'diameter'; 'H', 'm', 'height'; 'L_shell', 'm', 'shell length';
                'H_bed', 'm', 'bed height'; 'H_shell', 'm', 'shell height'; 'V_gross', 'm3', 'gross volume'; 'V_storage', 'm3', 'storage volume';
                'V_exp_tank', 'm3', 'expansion tank'; 'phi_max', '1', 'max fill fraction'; 'phi_min', '1', 'min fill fraction';
                'p_op', 'bar_a', 'operating (vessel) pressure'; 'P_design_g', 'bar_g', 'design pressure'; 'P_bottom_g', 'bar_g', 'bottom design pressure (P_d + rho g H)';
                'T_design', 'degC', 'design temperature'; 't_shell', 'mm', 'shell thickness (PRELIMINARY)'; 't_head', 'mm', 'head thickness (PRELIMINARY)';
                't_one_foot', 'mm', 'shell course (one-foot, SCREENING)'; 'bearing', 'kPa', 'foundation bearing'; 'M_tot', 't', 'water inventory';
                'filler', 't', 'filler mass'; 'oil', 't', 'oil mass'; 'concrete', 't', 'concrete mass'; 'oil_inventory', 'm3', 'oil inventory';
                'steel', 't', 'vessel steel'; 'E_nom', 'MWh', 'nominal capacity'};
        V = addt(V, sprintf('Storage vessel (%s) — vessel quantities', conf), {'quantity', 'value', 'unit'}, {'-', '-', '-'}, pick(st, spec));
        th = sz.thermal; a = th.ambient; f = {'min', 'mean', 'max', 'case_ambient'}; d = cell(0, 5);
        for i = 1:numel(f)
            if isfield(a, f{i}), x = a.(f{i}); d(end + 1, :) = {f{i}, guictl.convert(x.Ta, 'K', 'degC'), guictl.convert(x.Qtot, 'W', 'kW'), 100 * x.loss_frac_day, guictl.convert(x.Ts_max, 'K', 'degC')}; end %#ok<AGROW>
        end
        V = addt(V, sprintf('Insulation %.3f m (%s) — vessel heat loss', th.t_ins, th.selection.governing), {'ambient case', 'T_amb', 'Q_loss', 'loss per day', 'max surface T'}, ...
                 {'-', 'degC', 'kW', '% of E_nom', 'degC'}, d);
        if isfield(th, 'cooldown')
            P = struct('title', 'Cool-down with circulation stopped', 'xlabel', 'time [d]', 'ylabel', 'storage temperature [degC]', 'kind', 'line', 'series', struct('name', {}, 'x', {}, 'y', {}));
            for c = {'min', 'mean'}
                if isfield(th.cooldown, [c{1} '_trace'])
                    tr = th.cooldown.([c{1} '_trace']);
                    P.series(end + 1) = struct('name', [c{1} ' ambient'], 'x', guictl.convert(tr.t(:)', 's', 'd'), 'y', guictl.convert(tr.T(:)', 'K', 'degC'));
                end
            end
            V.plots(end + 1) = P;
        end
    case 'hydraulics'
        d = cell(numel(sz.net.segs), 9); i = 0;
        for s = sz.net.segs
            i = i + 1; d(i, :) = {s.tag, s.circuit, s.service, s.nps, s.L, guictl.convert(s.T, 'K', 'degC'), s.v_size, logical(s.size_ok), s.dz};
        end
        V = addt(V, 'Line segments (velocity at 1.25 × design flow)', {'segment', 'circuit', 'service', 'NPS', 'L', 'T', 'v', 'velocity ok', 'dz'}, ...
                 {'-', '-', '-', '-', 'm', 'degC', 'm/s', '-', 'm'}, d);
        pn = fieldnames(sz.pumps); d = cell(0, 9);
        for i = 1:numel(pn)
            p = sz.pumps.(pn{i});
            d(end + 1, :) = {pn{i}, 'design', p.m.normal, guictl.convert(p.dp.normal, 'Pa', 'kPa'), p.H_r, guictl.convert(p.P_shaft, 'W', 'kW'), ...
                             guictl.convert(p.P_in_normal, 'W', 'kW'), p.motor_installed / 1e3, p.NPSH_margin}; %#ok<AGROW>
            if ~isempty(sz.pumps_cold) && isfield(sz.pumps_cold, pn{i})
                q = sz.pumps_cold.(pn{i});
                d(end + 1, :) = {pn{i}, 'cold restart', q.m.normal, guictl.convert(q.dp.normal, 'Pa', 'kPa'), q.H_r, guictl.convert(q.P_shaft, 'W', 'kW'), ...
                                 guictl.convert(q.P_in_normal, 'W', 'kW'), NaN, q.NPSH_margin}; %#ok<AGROW>
            end
        end
        V = addt(V, 'Pumps (line + equipment + static Δp; NOT vessel pressure)', {'pump', 'condition', 'flow', 'Δp normal', 'rated head', 'shaft power', 'input power', 'motor', 'NPSH margin'}, ...
                 {'-', '-', 'kg/s', 'kPa', 'm', 'kW', 'kW', 'kW', 'm'}, d);
        V = addt(V, 'Vessel / blanket pressure (separate from line Δp, SR-4)', {'quantity', 'value', 'unit'}, {'-', '-', '-'}, ...
                 pick(sz.vessel, {'p_op', 'bar_a', 'vessel operating pressure'; 'P_design_g', 'bar_g', 'vessel design pressure'; 'p_hydro_bottom', 'kPa', 'hydrostatic head at bottom'}));
        V = addt(V, 'Discharge-circuit E-201 storage-side Δp', {'quantity', 'value', 'unit'}, {'-', '-', '-'}, ...
                 {'E-201 storage-side Δp', guictl.convert(sz.hx.dP_storage, 'Pa', 'kPa'), 'kPa'; 'E-201 installed area', sz.hx.A_inst, 'm2'});
        sc = fieldnames(sz.syscurve);
        for i = 1:numel(sc)
            s = sz.syscurve.(sc{i}); p = sz.pumps.(sc{i});
            P = struct('title', ['System curve ' sc{i}], 'xlabel', 'mass flow [kg/s]', 'ylabel', 'circuit Δp [kPa]', 'kind', 'line', ...
                       'series', struct('name', {'total', 'static', 'operating points'}, 'x', {s.mdot(:)', s.mdot(:)', [p.m.min p.m.normal p.m.max]}, ...
                       'y', {guictl.convert(s.dp(:)', 'Pa', 'kPa'), guictl.convert(s.dp_static(:)', 'Pa', 'kPa'), guictl.convert([p.dp.min p.dp.normal p.dp.max], 'Pa', 'kPa')}));
            V.plots(end + 1) = P;
        end
    case 'equipment'
        D = sz.datasheets; d = cell(numel(D), 3);
        for i = 1:numel(D), d(i, :) = {D(i).tag, D(i).service, D(i).type}; end
        V = addt(V, 'Equipment list (select a row to view its datasheet; Export writes .md/.csv)', {'tag', 'service', 'type'}, {'-', '-', '-'}, d);
        V.datasheets = D;
        V.notes{end + 1} = 'Datasheets are PRELIMINARY ACADEMIC SIZING — not code compliant, not vendor data (SR-6, SR-8).';
    case 'balances'
        eb = R.eb; E = {'E_ch', 'charge heat'; 'E_use', 'heat delivered'; 'E_dis', 'storage discharge'; 'W_el', 'pump electricity';
                        'Q_tank', 'vessel loss'; 'Q_line', 'line loss'; 'Q_hx', 'E-201 casing loss'; 'Q_drive', 'drive losses'};
        d = cell(0, 3);
        for i = 1:size(E, 1), if isfield(eb, E{i, 1}), d(end + 1, :) = {E{i, 1}, E{i, 2}, guictl.convert(eb.(E{i, 1}), 'J', 'MWh')}; end, end %#ok<AGROW>
        V = addt(V, 'Energy balance per cycle', {'term', 'description', 'value'}, {'-', '-', 'MWh'}, d);
        V = addt(V, 'Efficiencies and closure', {'quantity', 'value'}, {'-', '1'}, {'round-trip efficiency', eb.eta_rt; 'storage efficiency', eb.eta_st; ...
                 'energy closure (max relative residual)', eb.closure.max_rel; 'material closure (max relative residual)', R.mb.max_abs_eps});
        S = R.mb.streams; d = cell(numel(S), 2);
        for i = 1:numel(S), d(i, :) = {S(i).id, guictl.convert(S(i).m, 'kg', 't')}; end
        V = addt(V, 'Material streams per cycle', {'stream', 'mass'}, {'-', 't/cycle'}, d);
    case 'exergy'
        ex = R.ex; f = fieldnames(ex.XD); d = cell(numel(f), 3); y = zeros(1, numel(f));
        for i = 1:numel(f), y(i) = guictl.convert(ex.XD.(f{i}), 'J', 'MWh'); d(i, :) = {f{i}, y(i), ex.XD.(f{i}) / ex.XD_total}; end
        V = addt(V, sprintf('Exergy destruction by source (T0 = %.2f K)', ex.T0), {'source', 'X_destroyed', 'share'}, {'-', 'MWh/cycle', '1'}, d);
        V = addt(V, 'Exergy efficiencies', {'quantity', 'value'}, {'-', '1'}, {'eta_ex (KPI) = X_use/(X_ch + W_el)', ex.eta_ex_KPI; ...
                 'eta_ex (all inputs)', ex.eta_ex_all; 'Gouy-Stodola residual', ex.gs_residual});
        V.plots(end + 1) = struct('title', 'Exergy destruction by source', 'xlabel', 'source', 'ylabel', 'MWh per cycle', 'kind', 'bar', ...
                                  'series', struct('name', {'X_destroyed'}, 'x', {{f{:}}}, 'y', {y}));
    case 'utilities'
        u = R.ut.annual.electricity_MWh; f = fieldnames(u); d = cell(numel(f), 2);
        for i = 1:numel(f), d(i, :) = {f{i}, u.(f{i})}; end
        V = addt(V, 'Annual electricity', {'item', 'electricity'}, {'-', 'MWh/yr'}, d);
        V = addt(V, 'Other utilities', {'item', 'value', 'unit'}, {'-', '-', '-'}, {'N2', R.ut.annual.N2_t, 't/yr'; 'instrument air', R.ut.annual.IA_Nm3, 'Nm3/yr'; ...
                 'peak coincident demand', R.ut.peak.coincident_kW, 'kW'; 'connected load', R.ut.peak.connected_kW, 'kW'; ...
                 'thermal loss', R.ut.env.thermal_loss_annual_MWh, 'MWh/yr'; 'CO2 (electricity)', R.ut.env.CO2_t, 't/yr'});
    case 'economics'
        ec = R.ec; nm = {'storage equipment', 'process equipment', 'erection', 'electrical', 'C&I', 'structures', 'foundations', 'piping', ...
                         'valves', 'instruments + PLC', 'insulation', 'heat tracing', 'storage media', 'ISBL subtotal', 'OSBL', 'design & engineering', ...
                         'contingency', 'commissioning + first heat-up'};
        d = cell(numel(nm), 3);
        for i = 1:numel(nm), d(i, :) = {nm{i}, guictl.convert(ec.towler.C(i), 'INR', 'INR_Cr'), guictl.convert(ec.calibrated.C(i), 'INR', 'INR_Cr')}; end
        V = addt(V, 'CAPEX build-up (screening estimate, AACE Class 4 −30 %/+50 %)', {'line', 'Towler LF', 'calibrated LF'}, {'-', 'INR crore', 'INR crore'}, d);
        V = addt(V, 'Totals', {'quantity', 'Towler LF', 'calibrated LF', 'unit'}, {'-', '-', '-', '-'}, ...
                 {'FCI', guictl.convert(ec.towler.FCI, 'INR', 'INR_Cr'), guictl.convert(ec.calibrated.FCI, 'INR', 'INR_Cr'), 'INR crore'; ...
                  'OPEX', ec.towler.OPEX / 1e5, ec.calibrated.OPEX / 1e5, 'INR lakh/yr'; 'LCOH', ec.towler.LCOH, ec.calibrated.LCOH, 'INR/kWh_th'; ...
                  'location factor', ec.towler.LF, ec.calibrated.LF, '1'});
        V.notes{end + 1} = 'Screening estimate — not a vendor quotation, not investment grade (A§16.16).';
    case 'automation'
        V.notes{end + 1} = 'Use guictl.automation for states, alarms, interlocks and fault replays (independent of a process run).';
    case 'sensitivity'
        V.notes{end + 1} = 'Single points: guictl.sens_point (surrogate around this run, A-183) — screening only, not validated.';
    case 'reports'
        if isfield(R, 'vr') && isstruct(R.vr) && isfield(R.vr, 'checks')
            Cc = R.vr.checks; d = cell(numel(Cc), 5);
            for i = 1:numel(Cc), d(i, :) = {Cc(i).id, Cc(i).description, txt(Cc(i).value), Cc(i).status, Cc(i).severity}; end
            V = addt(V, sprintf('validation_checks: verdict %s (%d/%d PASS) — verification checks, not validation against plant data', ...
                     R.vr.summary.verdict, R.vr.summary.n_pass, R.vr.summary.n), {'check', 'description', 'value', 'status', 'severity'}, {'-', '-', 'SI', '-', '-'}, d);
        end
        if isfield(R.meta, 'run_dir') && ~isempty(R.meta.run_dir)
            V.notes{end + 1} = ['Run folder: ' R.meta.run_dir];
        end
end
end

% =====================================================================================================
function V = addt(V, title, h, u, d)
V.tables(end + 1) = struct('title', title, 'headers', {h}, 'units', {u}, 'data', {d});
end

function d = pick(st, spec)
d = cell(0, 3);
for i = 1:size(spec, 1)
    f = spec{i, 1};
    if isfield(st, f) && isnumeric(st.(f)) && isscalar(st.(f))
        [su, u] = si_of(spec{i, 2});
        d(end + 1, :) = {spec{i, 3}, guictl.convert(st.(f), su, u), u}; %#ok<AGROW>
    end
end
end

function [su, u] = si_of(u)
switch u
    case {'bar_a', 'kPa'}, su = 'Pa';
    case 'bar_g', su = 'Pa_g';
    case 'degC', su = 'K';
    case 'mm', su = 'm';
    case 't', su = 'kg';
    case 'MWh', su = 'J';
    otherwise, su = u;
end
end

function s = txt(v)
if ischar(v), s = v;
elseif isnumeric(v) && isscalar(v), s = sprintf('%.6g', v);
elseif isnumeric(v), s = mat2str(v(:)', 5);
elseif iscell(v), s = strjoin(cellfun(@txt, v(:)', 'UniformOutput', false), ', ');
elseif islogical(v), s = mat2str(v);
elseif isstruct(v), s = '[struct]';
else, s = '?';
end
end
