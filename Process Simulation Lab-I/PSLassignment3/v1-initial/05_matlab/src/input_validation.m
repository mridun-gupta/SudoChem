function [cfg, vrep] = input_validation(source, ctx, mode, cfgCase)
%INPUT_VALIDATION  Load and validate a case configuration (or an equipment-interface file); convert to SI.
%
% PURPOSE
%   Step 1 of the main sequence (Software_Architecture §6). Checks schema, units, required fields,
%   bounds, physical consistency and provenance, converts every value to SI once, and flags every
%   ASSUMED-ILLUSTRATIVE input (SR-2). In 'interface' mode it validates the equipment-interface struct
%   (sz) that equipment_sizing.m produces in P19 (P18: fixture exported from the Python CALC-07/08/09/11).
%
% INPUTS
%   source   char path (absolute, root-relative, or file name found in ctx.dirs.config / fixtures) or struct
%   ctx      START_HERE context
%   mode     'case' (default) | 'interface'
%   cfgCase  (interface mode) validated case cfg, used for cross-checks (circuits -> line tags)
%
% OUTPUTS
%   cfg   'case': struct with SI values  cfg.<block>.<field>, cfg.meta, cfg.prov.<block>__<field>
%         = {source, provenance, unit_in, value_in}, cfg.configuration
%         'interface': the validated sz struct (SI as exported; arrays as column vectors)
%   vrep  struct: n_fields, assumed (cell {path, value_SI, unit_SI, source}), checks (struct array
%         id/description/status/detail), file, sha256
%
% UNITS       Files may use the units of Data_Schema §2.3; output is SI (K, Pa, J, W, kg, m, s).
% ASSUMPTIONS Check margins: water cold side >= 273.15 K + 5 K; oil cold side >= T66 pumpability
%             limit (SRC-03, data/src/therminol66_fixed_properties.csv).
% EQUATIONS   EQ-V06 (base: p_gas > p_sat(T_hot)); f_use > f_hold (EQ-S06 capacity formula)
% DEPENDENCIES +io (read_json, read_csv_table, find_input, file_hash), +units/to_si
% ERROR HANDLING
%   ENERGY025:input_validation:missingField   required field absent
%   ENERGY025:input_validation:badParameter   parameter object lacks value/unit/source/provenance
%   ENERGY025:input_validation:outOfBounds    value outside config/bounds.csv
%   ENERGY025:input_validation:inconsistent   physical inconsistency (temperatures, schedule, fractions)
%   ENERGY025:input_validation:phaseViolation EQ-V06 fails (base case would boil)
%   ENERGY025:input_validation:badInterface   equipment-interface struct invalid
%   ENERGY025:units:*  ENERGY025:io:*           propagated
%   warning ENERGY025:input_validation:assumedData  one per ASSUMED-ILLUSTRATIVE field
% TEST CASES  IV-01…IV-06, IV-08, IV-11…IV-13 (tests/test_invalid_input.m); UT-UN-*, UT-IO-* (tests/test_unit_io_units.m)
% TRACEABILITY RTM A§20.1, A§6.1, P§17.1; Python reference: none (new in MATLAB)
% STATUS      P18 implemented; tested under GNU Octave 8.4.0 (06_tests/logs). MATLAB NOT RUN.

if nargin < 3 || isempty(mode), mode = 'case'; end
switch mode
    case 'case'
        [cfg, vrep] = validate_case(source, ctx);
    case 'interface'
        [cfg, vrep] = validate_interface(source, ctx, cfgCase);
    otherwise
        error('ENERGY025:input_validation:badParameter', 'Unknown mode "%s".', mode);
end
end

% =====================================================================================================
function [cfg, vrep] = validate_case(source, ctx)
vrep = struct('n_fields', 0, 'assumed', {{}}, 'checks', struct('id', {}, 'description', {}, 'status', {}, 'detail', {}), ...
              'file', '', 'sha256', '');
if ischar(source)
    p = io.find_input(source, 'config', ctx);
    raw = io.read_json(p);
    vrep.file = p; vrep.sha256 = io.file_hash(p);
else
    raw = source;
end
if ~isfield(raw, 'meta') || ~isfield(raw.meta, 'configuration')
    error('ENERGY025:input_validation:missingField', 'Config has no meta.configuration.');
end
conf = raw.meta.configuration;
if ~any(strcmp(conf, {'Base', 'Alt-1', 'Alt-2'}))
    error('ENERGY025:input_validation:inconsistent', 'meta.configuration "%s" is not Base, Alt-1 or Alt-2.', conf);
end
B = read_bounds(ctx, conf);
cfg = struct('meta', raw.meta, 'configuration', conf, 'prov', struct());
blocks = {'design_basis', 'storage', 'user', 'operation', 'drives', 'circuits', 'numerics'};
for b = 1:numel(blocks)
    bn = blocks{b};
    if ~isfield(raw, bn)
        error('ENERGY025:input_validation:missingField', 'Config block "%s" missing.', bn);
    end
    fl = fieldnames(raw.(bn));
    cfg.(bn) = struct();
    for i = 1:numel(fl)
        path = [bn '.' fl{i}];
        P = raw.(bn).(fl{i});
        need = {'value', 'unit', 'source', 'provenance'};
        for k = 1:numel(need)
            if ~isstruct(P) || ~isfield(P, need{k})
                error('ENERGY025:input_validation:badParameter', '%s: parameter object needs value, unit, source, provenance.', path);
            end
        end
        if isempty(P.source)
            error('ENERGY025:input_validation:badParameter', '%s: empty source.', path);
        end
        if ~any(strcmp(P.provenance, {'SOURCED', 'CALCULATED', 'ASSUMED-ILLUSTRATIVE', 'USER'}))
            error('ENERGY025:input_validation:badParameter', '%s: provenance "%s" not allowed.', path, P.provenance);
        end
        kind = '';
        kb = find(strcmp({B.path}, path), 1);
        if ~isempty(kb), kind = B(kb).kind; end
        [v, ~, uSI] = units.to_si(P.value, P.unit, kind);
        if (isnumeric(v) && any(isnan(v(:)))) || (isnumeric(v) && isempty(v))
            error('ENERGY025:input_validation:badParameter', '%s: missing or NaN value.', path);
        end
        cfg.(bn).(fl{i}) = v;
        cfg.prov.([bn '__' fl{i}]) = struct('source', P.source, 'provenance', P.provenance, 'unit_in', P.unit, 'value_in', P.value);
        vrep.n_fields = vrep.n_fields + 1;
        if strcmp(P.provenance, 'ASSUMED-ILLUSTRATIVE')
            vrep.assumed(end + 1, :) = {path, v, uSI, P.source};
            if isnumeric(v), vs = mat2str(v, 6); else, vs = '(non-numeric)'; end
            warning('ENERGY025:input_validation:assumedData', '%s = %s %s is ASSUMED-ILLUSTRATIVE (%s).', path, vs, uSI, P.source);
        end
    end
end
% ---------------------------------------------------------------- required fields and bounds
for k = 1:numel(B)
    parts = strsplit(B(k).path, '.');
    present = isfield(cfg, parts{1}) && isfield(cfg.(parts{1}), parts{2});
    if ~present
        if B(k).required
            error('ENERGY025:input_validation:missingField', 'Required field %s missing (config/bounds.csv).', B(k).path);
        end
        continue;
    end
    v = cfg.(parts{1}).(parts{2});
    if any(v(:) < B(k).min) || any(v(:) > B(k).max)
        error('ENERGY025:input_validation:outOfBounds', '%s = %s %s outside [%g, %g] (%s).', B(k).path, mat2str(v, 6), ...
            B(k).unit_SI, B(k).min, B(k).max, B(k).source);
    end
end
vrep.checks(end + 1) = chk('bounds', 'all bounded fields within config/bounds.csv', 'PASS', sprintf('%d rows applied', numel(B)));
% ---------------------------------------------------------------- consistency
s = cfg.storage; u = cfg.user; d = cfg.design_basis; o = cfg.operation;
if ~(s.T_charge_in - s.dT_internal > s.T_return_hx + s.dT_internal)
    error('ENERGY025:input_validation:inconsistent', 'T_charge_in (%.2f K) must exceed T_return_hx (%.2f K) by more than 2·dT_internal (%.2f K).', ...
        s.T_charge_in, s.T_return_hx, 2 * s.dT_internal);
end
if ~(u.T_supply_out > u.T_supply_in)
    error('ENERGY025:input_validation:inconsistent', 'User outlet %.2f K must exceed user inlet %.2f K.', u.T_supply_out, u.T_supply_in);
end
if ~(s.T_charge_in - s.dT_internal > u.T_supply_out && s.T_return_hx > u.T_supply_in)
    error('ENERGY025:input_validation:inconsistent', 'Discharge HX temperatures infeasible: storage %.2f→%.2f K vs user %.2f→%.2f K.', ...
        s.T_charge_in - s.dT_internal, s.T_return_hx, u.T_supply_in, u.T_supply_out);
end
if strcmp(conf, 'Base')
    Tfz = 273.15 + 5.0;
    if s.T_return_hx < Tfz
        error('ENERGY025:input_validation:inconsistent', 'Water cold side %.2f K below freeze margin %.2f K.', s.T_return_hx, Tfz);
    end
    % EQ-V06: no boiling at the hot temperature
    ps = psat_check(ctx, s.T_charge_in);
    if ~(s.p_gas > ps)
        error('ENERGY025:input_validation:phaseViolation', 'EQ-V06: p_gas = %.4g Pa ≤ p_sat(%.2f K) = %.4g Pa; the hot zone would boil.', s.p_gas, s.T_charge_in, ps);
    end
    vrep.checks(end + 1) = chk('EQ-V06', 'p_gas > p_sat(T_hot)', 'PASS', sprintf('p_gas %.4g Pa, p_sat %.4g Pa', s.p_gas, ps));
else
    Tp = t66_pump_limit(ctx);
    if s.T_return_hx < Tp
        error('ENERGY025:input_validation:inconsistent', 'Oil cold side %.2f K below the T66 pumpability limit %.2f K (SRC-03).', s.T_return_hx, Tp);
    end
end
f_hold = d.f_loss_day * d.t_hold / 86400;
if ~(d.f_use > f_hold)
    error('ENERGY025:input_validation:inconsistent', 'f_use (%.3f) must exceed the hold-loss fraction (%.4f).', d.f_use, f_hold);
end
if ~(d.Q_dis > 0 && u.Q_user > 0)
    error('ENERGY025:input_validation:inconsistent', 'Thermal powers must be positive.');
end
ts = o.schedule_start(:); te = o.schedule_end(:); md = o.schedule_mode;
if ~iscell(md), md = cellstr(md); end
if numel(ts) ~= numel(te) || numel(ts) ~= numel(md) || ts(1) ~= 0 || abs(te(end) - 86400) > 1e-9 || any(te <= ts) || any(abs(ts(2:end) - te(1:end - 1)) > 1e-9)
    error('ENERGY025:input_validation:inconsistent', 'Schedule must be contiguous from 0 to 24 h with positive periods.');
end
if ~all(ismember(md, {'dis', 'ch', 'hold'}))
    error('ENERGY025:input_validation:inconsistent', 'Schedule modes must be dis, ch or hold.');
end
cfg.operation.schedule_mode = md(:);
nm = o.schedule_names; if ~iscell(nm), nm = cellstr(nm); end
cfg.operation.schedule_names = nm(:);
if any([o.idle_before_D1, o.idle_before_D2, o.idle_before_C] < 0)
    error('ENERGY025:input_validation:inconsistent', 'Idle times must be ≥ 0.');
end
cfg.design_basis.f_hold = f_hold;
vrep.checks(end + 1) = chk('consistency', 'temperatures, fractions, schedule, flows', 'PASS', '');
cfg.circuits = structfun(@(c) cellstr_col(c), cfg.circuits, 'UniformOutput', false);
cfg.numerics.max_cycles = round(cfg.numerics.max_cycles);
cfg.numerics.max_cycles_refine = round(cfg.numerics.max_cycles_refine);
cfg.numerics.gas_iter_max = round(cfg.numerics.gas_iter_max);
cfg.numerics.record_every = round(cfg.numerics.record_every);
end

% =====================================================================================================
function [sz, vrep] = validate_interface(source, ctx, cfg)
vrep = struct('n_fields', 0, 'assumed', {{}}, 'checks', struct('id', {}, 'description', {}, 'status', {}, 'detail', {}), ...
              'file', '', 'sha256', '');
if ischar(source)
    p = io.find_input(source, 'fixtures', ctx);
    sz = io.read_json(p); vrep.file = p; vrep.sha256 = io.file_hash(p);
else
    sz = source;
end
need = {'storage', 'loss', 'lines', 'hydraulics'};
for k = 1:numel(need)
    if ~isfield(sz, need{k})
        error('ENERGY025:input_validation:badInterface', 'Equipment interface lacks "%s".', need{k});
    end
end
conf = cfg.configuration;
st = sz.storage;
switch conf
    case 'Base'
        req = {'V_total', 'M_water', 'M_act', 'V_gross', 'p_op'};
    case 'Alt-1'
        req = {'parts', 'V_shell', 'V_solid', 'M_oil', 'V_gross'};
    otherwise
        req = {'parts', 'V_tk', 'V_inv', 'V_reg_oil_cold', 'M_oil', 'V_gross'};
end
for k = 1:numel(req)
    if ~isfield(st, req{k})
        error('ENERGY025:input_validation:badInterface', 'storage.%s missing for %s.', req{k}, conf);
    end
    if isnumeric(st.(req{k})) && ~(all(st.(req{k})(:) > 0))
        error('ENERGY025:input_validation:badInterface', 'storage.%s must be positive.', req{k});
    end
end
if strcmp(conf, 'Base') && abs(st.p_op - cfg.storage.p_gas) > 1e-6 * st.p_op
    error('ENERGY025:input_validation:badInterface', 'storage.p_op (%.6g Pa) differs from cfg.storage.p_gas (%.6g Pa).', st.p_op, cfg.storage.p_gas);
end
L = sz.loss;
g = L.grid_C(:);
if numel(g) < 3 || any(abs(diff(diff(g))) > 1e-9)
    error('ENERGY025:input_validation:badInterface', 'loss.grid_C must be uniform.');
end
for k = 1:numel(L.surfaces)
    q = L.surfaces(k).Q_W(:);
    if numel(q) ~= numel(g) || any(isnan(q))
        error('ENERGY025:input_validation:badInterface', 'loss surface %s: length/NaN.', L.surfaces(k).name);
    end
    if ~any(strcmp(L.surfaces(k).role, {'split', 'hot', 'cold', 'half'}))
        error('ENERGY025:input_validation:badInterface', 'loss surface %s: unknown role %s.', L.surfaces(k).name, L.surfaces(k).role);
    end
end
if ~any(strcmp(L.foundation.role, {'none', 'cold', 'split'}))
    error('ENERGY025:input_validation:badInterface', 'loss.foundation.role %s unknown.', L.foundation.role);
end
if abs(L.Ta_K - cfg.design_basis.T_amb) > 1e-6
    error('ENERGY025:input_validation:badInterface', 'loss tables at Ta = %.2f K but config T_amb = %.2f K.', L.Ta_K, cfg.design_basis.T_amb);
end
nps = cellstr_col(L.pipe_nps);
Q = L.pipe_W_per_m;
if iscell(Q), Q = cell2mat(cellfun(@(x) x(:).', Q(:), 'UniformOutput', false)); end
if size(Q, 2) ~= numel(g), Q = Q.'; end
sz.loss.pipe_nps = nps; sz.loss.pipe_W_per_m = Q;
tags = {sz.lines.tag};
for k = 1:numel(sz.lines)
    l = sz.lines(k);
    if ~(l.ID_m > 0 && l.OD_m > l.ID_m && l.L_m > 0 && l.n >= 1) || ~any(strcmp(nps, l.nps))
        error('ENERGY025:input_validation:badInterface', 'line %s: invalid geometry or NPS %s without loss table.', l.tag, l.nps);
    end
end
cn = fieldnames(cfg.circuits);
for k = 1:numel(cn)
    t = cfg.circuits.(cn{k});
    miss = t(~ismember(t, tags));
    if ~isempty(miss)
        error('ENERGY025:input_validation:badInterface', 'circuit %s refers to line(s) %s not in the line list.', cn{k}, strjoin(miss, ', '));
    end
end
h = sz.hydraulics;
if ~(h.mdot_field_n > 0 && h.pump_dis.dp_n > 0 && h.pump_dis.mdot_n > 0)
    error('ENERGY025:input_validation:badInterface', 'hydraulics: nominal flows and pump Δp must be positive.');
end
vrep.checks(end + 1) = chk('interface', 'equipment interface struct complete and consistent', 'PASS', sz.meta.produced_by);
vrep.n_fields = numel(fieldnames(st)) + numel(sz.lines) + numel(L.surfaces);
end

% =====================================================================================================
function B = read_bounds(ctx, conf)
p = io.find_input('bounds.csv', 'config', ctx);
txt = fileread(p); L = regexp(txt, '\r?\n', 'split'); L = L(~cellfun(@isempty, L));
B = struct('path', {}, 'kind', {}, 'unit_SI', {}, 'required', {}, 'min', {}, 'max', {}, 'source', {});
for i = 2:numel(L)
    f = regexp(L{i}, ',(?=(?:[^"]*"[^"]*")*[^"]*$)', 'split');
    ap = f{7};
    if ~(strcmp(ap, 'all') || any(strcmp(strsplit(ap, ';'), conf)))
        continue;
    end
    B(end + 1) = struct('path', f{1}, 'kind', f{2}, 'unit_SI', f{3}, 'required', str2double(f{4}) == 1, ...
        'min', str2double(f{5}), 'max', str2double(f{6}), 'source', f{8}); %#ok<AGROW>
end
end

function r = chk(id, d, s, det)
r = struct('id', id, 'description', d, 'status', s, 'detail', det);
end

function c = cellstr_col(x)
if ischar(x), c = {x}; else, c = x(:); end
end

function ps = psat_check(ctx, T)
p = io.find_input('water_sat.csv', 'tables', ctx);
f = io.read_csv_table(p, struct('format', 'wide', 'required', {{'T_K', 'Psat'}}));
x = f.data(:, 1); y = f.data(:, 2);
if T < x(1) || T > x(end)
    error('ENERGY025:property_models:outOfRange', 'EQ-V06 check: T = %.2f K outside saturation table [%.2f, %.2f] K.', T, x(1), x(end));
end
ps = interp1(x, y, T, 'linear');
end

function Tp = t66_pump_limit(ctx)
p = io.find_input('therminol66_fixed_properties.csv', 'data_src', ctx);
f = io.read_csv_table(p, struct('format', 'long', 'required', {{'quantity', 'value', 'unit'}}));
r = f.rows(strcmp({f.rows.quantity}, 'T66_pumpability_300cSt'));
Tp = units.to_si(str2double(r.value), r.unit);
end
