function results = main(caseOrCfg, varargin)
%MAIN  Orchestrate the full ENERGY-025 calculation sequence for one case (Software_Architecture §6, §7.1); headless.
%
% PURPOSE
%   One call runs the as-built engine chain for one case, logs convergence and warnings, writes a new run
%   folder (never overwriting an earlier one) and returns every intermediate result:
%     validate → properties → balances (capacity) → hydraulics/sizing → losses → cycle (energy/material
%     balances, two passes with the E-201 ΔP fixed point) → entropy/exergy → auxiliaries → utilities/economics
%     → scenarios/sensitivity (optional studies) → validation checks → outputs (reporting_plots).
%
% USAGE
%   results = main('A');                                  % Case A (Base), write outputs/<stamp>_A_<hash>/
%   results = main('B', 'Write', false);                  % no files
%   results = main('A', 'Studies', {'S-04','S-05'});      % also run listed sensitivity studies on this anchor
%   results = main('case_B.json', 'Ctx', ctx, 'LogLevel', 'WARN');
%
% INPUTS
%   caseOrCfg  char  case letter 'A'|'B'|'C'|'D', or a case JSON name/path resolvable by io.find_input, or a
%              decoded case struct (P21 GUI edits): written to a temporary JSON, validated like a file, copied to
%              <run>/case_input.json; case id '<letter>-edit'; no benchmark comparison (Refs empty)
%   Name-value:
%     'Ctx'      struct   START_HERE context (default: START_HERE() is called)
%     'Stages'   cellstr  optional stages to run (default all): 'economics','validation','outputs'
%     'Write'    logical  write the run folder (default true)
%     'Render'   logical  ask reporting_plots to render figures (default false; plot data always written)
%     'LogLevel' char     console level 'DEBUG'|'INFO'|'WARN'|'ERROR' (default 'INFO'); run.log keeps everything
%     'Strict'   logical  rethrow validation-check FAIL as an error (default false)
%     'Refs'     char     benchmark case id for validation_checks (default: the case letter, if one of A–D)
%     'Studies'  cellstr  sensitivity studies to run on this anchor (default {} — run sensitivity_optimisation
%                         separately for the plan, it takes minutes per study)
%     'Passes'   double   MINIMUM cycle passes for the E-201 ΔP fixed point (default 2, as P19)
%     'MaxPasses' double  maximum passes (default 6); iteration stops when |ΔP_E201(k) − ΔP_E201(k−1)| < HxTol (P23, D22-04)
%     'HxTol'    double   fixed-point tolerance on the E-201 storage-side ΔP [Pa] (default 100)
%     'OutRoot'  char     parent folder for run folders (default ctx.dirs.outputs)
%     'Stamp'    char     run-folder time stamp (default now; tests use it to prove no-overwrite)
%
% OUTPUTS
%   results.meta      run id, case, status COMPLETE | COMPLETE_WITH_WARNINGS | FAILED:<id>, timings, run_dir,
%                     convergence summary, warnings (cell), platform, config hash
%   results.cfg, .props_info, .sz, .eb, .cyc_summary, .mb, .ex, .ut, .ec, .vr, .so (studies), .rep (files)
%   results.props     property handles (not written to disk)
%
% UNITS
%   SI throughout (K, Pa abs, kg, m, s, J, W); report tables in reporting_plots state their own units.
%
% ASSUMPTIONS
%   As in each module; main adds none. The cycle is run twice (A-088 HX allowance, then the computed E-201 ΔP)
%   as in the P16/P19 chain (DR-90).
%
% DEPENDENCIES
%   input_validation, property_models, equipment_sizing, energy_balance, material_balance, entropy_exergy,
%   utilities_model, economics, validation_checks, sensitivity_optimisation (optional), reporting_plots; +io
%
% ERROR HANDLING
%   ENERGY025:main:unknownCase   caseOrCfg is not a case letter or a resolvable case file
%   ENERGY025:main:unknownStage  'Stages' lists an unknown stage
%   ENERGY025:main:runDirExists  (internal) a unique run folder could not be created
%   ENERGY025:main:notConverged  (Strict only) E-201 ΔP fixed point not within HxTol after MaxPasses (P23)
%   Any module error is caught, logged with its identifier, written to manifest.json (status FAILED:<id>)
%   and rethrown.
%
% TEST CASES
%   test_p20_main (MA-01…MA-06): smoke run Case A, run folder never overwritten, manifest/log format,
%   unknown case/stage errors, results equal the P19 chain (tf.run_chain) to machine precision.
%
% TRACEABILITY
%   RTM A§17.1–17.13, A§20.12, P§17; Software_Architecture §6, §7.1; Data_Schema §6.
%
% STATUS
%   P20 implemented and run under GNU Octave 8.4.0 (MATLAB NOT RUN).

op = struct('Ctx', [], 'Stages', {{'economics', 'validation', 'outputs'}}, 'Write', true, 'Render', false, ...
            'LogLevel', 'INFO', 'Strict', false, 'Refs', '', 'Studies', {{}}, 'Passes', 2, 'MaxPasses', 6, ...
            'HxTol', 100, 'OutRoot', '', 'Stamp', '');
for k = 1:2:numel(varargin)
    if ~isfield(op, varargin{k}), error('ENERGY025:main:badOption', 'Unknown option %s.', varargin{k}); end
    op.(varargin{k}) = varargin{k + 1};
end
known = {'economics', 'validation', 'outputs'};
for k = 1:numel(op.Stages)
    if ~any(strcmp(op.Stages{k}, known))
        error('ENERGY025:main:unknownStage', 'Unknown stage "%s" (optional stages: %s).', op.Stages{k}, strjoin(known, ', '));
    end
end
ctx = op.Ctx; if isempty(ctx), ctx = START_HERE(); end
[cfgFile, caseId, edited] = resolve_case(caseOrCfg, ctx);
if isempty(op.Refs) && any(strcmp(caseId, {'A', 'B', 'C', 'D'})), op.Refs = caseId; end

% ---- run folder (unique, never overwritten) and log -----------------------------------------------------
stamp = op.Stamp; if isempty(stamp), stamp = datestr(now, 'yyyymmdd_HHMMSS'); end
h = io.file_hash(cfgFile); runDir = '';
outRoot = op.OutRoot; if isempty(outRoot), outRoot = ctx.dirs.outputs; end
if op.Write
    base = fullfile(outRoot, sprintf('%s_%s_%s', stamp, caseId, h(1:8)));
    runDir = base; n = 1;
    while exist(runDir, 'dir') == 7
        n = n + 1; runDir = sprintf('%s_%d', base, n);
        if n > 99, error('ENERGY025:main:runDirExists', 'Cannot create a unique run folder under %s.', outRoot); end
    end
    mkdir(runDir);
    if edited, copyfile(cfgFile, fullfile(runDir, 'case_input.json')); end
end
L = struct('fid', -1, 'level', lvl(op.LogLevel), 'warn', {{}});
if op.Write, L.fid = fopen(fullfile(runDir, 'run.log'), 'w'); end
meta = struct('run_id', sprintf('%s_%s_%s', stamp, caseId, h(1:8)), 'case', caseId, 'config_file', cfgFile, ...
              'config_sha256', h, 'platform', ctx.platform, 'started', datestr(now, 'yyyy-mm-ddTHH:MM:SS'), ...
              'run_dir', runDir, 'status', 'RUNNING', 'stage_s', struct(), 'convergence', struct(), 'warnings', {{}});
results = struct('meta', meta);
L = logm(L, 'INFO', 'main', sprintf('ENERGY-025 main: case %s, config %s (sha256 %s), %s', caseId, cfgFile, h(1:12), ctx.platform));
if op.Write, L = logm(L, 'INFO', 'main', ['run folder ' runDir]); end
lastwarn('');
stage = 'validate';
try
    t = tic;
    ws = warning('off', 'ENERGY025:input_validation:assumedData');      % counted and logged below, not repeated
    [cfg, vrep] = input_validation(cfgFile, ctx);
    warning(ws);
    meta.stage_s.validate = toc(t); L = flush_warn(L, 'input_validation');
    L = logm(L, 'INFO', 'input_validation', sprintf('%s: %d assumed-data items, %d warnings', cfg.configuration, ...
             numel_safe(vrep, 'assumed'), numel_safe(vrep, 'warnings')));
    stage = 'properties'; t = tic;
    props = property_models(cfg, ctx);
    meta.stage_s.properties = toc(t); L = flush_warn(L, 'property_models');
    stage = 'sizing'; t = tic;
    sz = equipment_sizing(cfg, props, 'storage', ctx);
    L = logm(L, 'INFO', 'equipment_sizing', sprintf('storage: E_nom %.3f MWh, V_gross %.1f m3', sz.vessel.E_nom / 3.6e9, sz.storage.V_gross));
    sz = equipment_sizing(cfg, props, 'heatloss', sz);
    L = logm(L, 'INFO', 'equipment_sizing', sprintf('heat loss: t_ins %.3f m (%s), Q %.2f kW at case ambient', sz.thermal.t_ins, ...
             sz.thermal.selection.governing, sz.thermal.ambient.case_ambient.Qtot / 1e3));
    sz = equipment_sizing(cfg, props, 'hydraulics', sz);
    meta.stage_s.sizing = toc(t); L = flush_warn(L, 'equipment_sizing');
    hxh = struct('pass', {}, 'dP_storage', {}, 'dp_pump_n', {}, 'cycle_s', {}, 'converged', {}, 'n_unconv', {});
    k = 0; hx_conv = false;
    while true                                     % P23 (D22-04): iterate the E-201 ΔP fixed point to HxTol
        k = k + 1;
        stage = 'cycle'; t = tic;
        [eb, cyc] = energy_balance(cfg, props, sz, 'Log', @(s) []);
        tc = toc(t); L = flush_warn(L, 'energy_balance');
        stage = 'hx';
        sz = equipment_sizing(cfg, props, 'hx', sz, eb, cyc);
        hxh(end + 1) = struct('pass', k, 'dP_storage', sz.hx.dP_storage, 'dp_pump_n', sz.hydraulics.pump_dis.dp_n, ...
                              'cycle_s', tc, 'converged', getf(eb, 'conv', NaN), 'n_unconv', getf(eb, 'n_unconv', NaN)); %#ok<AGROW>
        L = logm(L, 'INFO', 'energy_balance', sprintf('cycle pass %d: %.0f s, converged %s, steps not converged %g, E_use %.3f MWh, closure %.2e', ...
                 k, tc, yn(getf(eb, 'conv', NaN)), getf(eb, 'n_unconv', NaN), eb.E_use / 3.6e9, closure_val(eb)));
        L = logm(L, 'INFO', 'equipment_sizing', sprintf('E-201 pass %d: A %.2f m2, storage-side ΔP %.3f kPa', k, sz.hx.A_inst, sz.hx.dP_storage / 1e3));
        nu = getf(eb, 'n_unconv', 0);                 % P23 (P22b-07): surface non-converged inner gas iterations
        if ~isnan(nu) && nu > 0
            L = logm(L, 'WARN', 'energy_balance', sprintf('cycle pass %d: %d time steps reached the gas-iteration limit (summed |dT| %.3g K)', ...
                     k, nu, getf(eb, 'unconv_dT', NaN)));
        end
        meta.stage_s.(sprintf('cycle_%d', k)) = tc;
        if k >= 2, hx_conv = abs(hxh(end).dP_storage - hxh(end - 1).dP_storage) < op.HxTol; end
        if (k >= op.Passes && hx_conv) || k >= op.MaxPasses, break; end
        sz = equipment_sizing(cfg, props, 'hydraulics', sz);
    end
    % On exit sz.hydraulics was computed with the previous pass's E-201 ΔP; |ΔΔP| < HxTol bounds that inconsistency.
    meta.convergence.hx_passes = k; meta.convergence.hx_converged = hx_conv; meta.convergence.hx_tol_Pa = op.HxTol;
    if numel(hxh) > 1
        d = abs(hxh(end).dP_storage - hxh(end - 1).dP_storage);
        meta.convergence.hx_dP_change_Pa = d;
        L = logm(L, ternary(hx_conv, 'INFO', 'WARN'), 'main', sprintf('E-201 ΔP fixed point: |Δ| %.3g Pa after %d passes (tolerance %g Pa) — %s', ...
                 d, k, op.HxTol, ternary(hx_conv, 'converged', 'NOT CONVERGED')));
    else
        L = logm(L, 'WARN', 'main', 'E-201 ΔP fixed point: a single pass cannot show convergence (MaxPasses = 1)');
    end
    if op.Strict && ~hx_conv
        error('ENERGY025:main:notConverged', 'E-201 ΔP fixed point not converged after %d passes.', k);
    end
    meta.convergence.cycle = hxh;
    stage = 'aux'; t = tic;
    sz = equipment_sizing(cfg, props, 'aux', sz, eb, cyc);
    sz = equipment_sizing(cfg, props, 'datasheets', sz);
    for i = 1:numel(sz.flags), L = logm(L, 'WARN', 'equipment_sizing', sz.flags{i}); end
    stage = 'balances';
    mb = material_balance(cfg, props, cyc, sz); L = flush_warn(L, 'material_balance');
    stage = 'exergy';
    ex = entropy_exergy(cfg, props, cyc, eb, sz); L = flush_warn(L, 'entropy_exergy');
    meta.stage_s.aux_balances = toc(t);
    stage = 'utilities'; t = tic;
    ut = utilities_model(cfg, sz, eb, mb, ctx); L = flush_warn(L, 'utilities_model');
    ec = [];
    if any(strcmp(op.Stages, 'economics'))
        stage = 'economics';
        ec = economics(cfg, sz, ut, ctx, 'eb', eb, 'props', props); L = flush_warn(L, 'economics');
        L = logm(L, 'INFO', 'economics', sprintf('FCI %.2f INR crore, OPEX %.2f INR lakh/yr, LCOH %.3f INR/kWh_th (Towler LF), %.3f (LF_cal)', ...
                 ec.FCI / 1e7, ec.OPEX / 1e5, ec.towler.LCOH, ec.calibrated.LCOH));
    end
    meta.stage_s.utilities_economics = toc(t);
    results.cfg = cfg; results.props = props; results.sz = sz; results.eb = eb; results.mb = mb; results.ex = ex;
    results.ut = ut; results.ec = ec; results.vrep = vrep;
    results.cyc_summary = struct('R_acc', cyc.R.acc, 'periods', {{cyc.R.per.name}}, 'M', cyc.M);
    results.props_info = props_info(props);
    stage = 'scenarios'; so = struct();
    if ~isempty(op.Studies)
        t = tic; anc = sens.anchor(results, ctx);
        for k = 1:numel(op.Studies)
            f = matlab_name(op.Studies{k});
            so.(f) = sensitivity_optimisation(op.Studies{k}, anc, 'Ctx', ctx, 'OutDir', runDir);
            L = logm(L, 'INFO', 'sensitivity_optimisation', sprintf('%s: %d points, %d infeasible', op.Studies{k}, ...
                     numel(so.(f).feasible), sum(~so.(f).feasible)));
        end
        meta.stage_s.scenarios = toc(t);
    else
        L = logm(L, 'INFO', 'main', 'scenarios/sensitivity: no studies requested (run sensitivity_optimisation(''all'', ...) for the plan)');
    end
    results.so = so;
    vr = [];
    if any(strcmp(op.Stages, 'validation'))
        stage = 'validation'; t = tic;
        res = struct('cfg', cfg, 'sz', sz, 'eb', eb, 'mb', mb, 'ex', ex, 'ut', ut, 'ec', ec);
        if isempty(op.Refs), vr = validation_checks(res, cfg, ctx);
        else, vr = validation_checks(res, cfg, ctx, 'Benchmarks', op.Refs); end
        meta.stage_s.validation = toc(t);
        L = logm(L, ternary(strcmp(vr.summary.verdict, 'PASS'), 'INFO', 'WARN'), 'validation_checks', vr_line(vr));
        if op.Strict && ~strcmp(vr.summary.verdict, 'PASS')
            error('ENERGY025:main:validationFailed', 'Validation verdict %s (Strict).', vr.summary.verdict);
        end
    end
    results.vr = vr;
    meta.warnings = L.warn;
    if ~meta.convergence.hx_converged, meta.status = 'COMPLETE_NOT_CONVERGED';
    elseif isempty(L.warn), meta.status = 'COMPLETE'; else, meta.status = 'COMPLETE_WITH_WARNINGS'; end
    meta.finished = datestr(now, 'yyyy-mm-ddTHH:MM:SS');
    results.meta = meta;
    results.rep = struct('files', {{}}, 'figures', struct());
    if op.Write
        stage = 'outputs'; t = tic;
        write_text(fullfile(runDir, 'config_used.json'), jsonencode(cfg));
        if any(strcmp(op.Stages, 'outputs'))
            results.rep = reporting_plots(results, runDir, 'Render', op.Render);
            L = logm(L, 'INFO', 'reporting_plots', sprintf('%d files written; figures: %s', numel(results.rep.files), results.rep.render_status));
        end
        save_anchor(results, runDir);
        results.meta.stage_s.outputs = toc(t);
        write_manifest(results, runDir);
        L = logm(L, 'INFO', 'main', sprintf('status %s; outputs in %s', results.meta.status, runDir));
    end
catch err
    id = err.identifier; if isempty(id), id = 'ENERGY025:main:unidentified'; end
    meta.status = ['FAILED:' id]; meta.failed_stage = stage; meta.error = err.message; meta.warnings = L.warn;
    results.meta = meta;
    L = logm(L, 'ERROR', stage, sprintf('%s — %s', id, err.message));
    if op.Write
        try, write_manifest(results, runDir); catch, end %#ok<NOCOM>
    end
    if L.fid > 0, fclose(L.fid); end
    rethrow(err);
end
if L.fid > 0, fclose(L.fid); end
end

% =====================================================================================================
function [f, id, edited] = resolve_case(c, ctx)
edited = false;
if isstruct(c)                                   % P21: a decoded (e.g. GUI-edited) case struct
    if ~isfield(c, 'meta') || ~isfield(c.meta, 'xCase')
        error('ENERGY025:main:unknownCase', 'A case struct needs meta.case (decoded as meta.xCase).');
    end
    f = [tempname() '.json']; fid = fopen(f, 'w');
    fprintf(fid, '%s', strrep(jsonencode(c), '"xCase":', '"case":')); fclose(fid);
    id = [c.meta.xCase '-edit']; edited = true; return;
end
if ~ischar(c), error('ENERGY025:main:unknownCase', 'caseOrCfg must be a case letter, a case JSON name or a case struct.'); end
if any(strcmp(c, {'A', 'B', 'C', 'D'}))
    f = io.find_input(['case_' c '.json'], 'config', ctx); id = c; return;
end
try
    f = io.find_input(c, 'config', ctx);
catch
    error('ENERGY025:main:unknownCase', 'Unknown case "%s" (use A, B, C, D or a case JSON file).', c);
end
[~, nm] = fileparts(f); id = regexprep(nm, '^case_', '');
end

function L = logm(L, level, module, msg)
line = sprintf('%s | %-5s | %s | %s', datestr(now, 'yyyy-mm-ddTHH:MM:SS'), level, module, msg);
if L.fid > 0, fprintf(L.fid, '%s\n', line); end
if lvl(level) >= L.level, fprintf('%s\n', line); end
if strcmp(level, 'WARN'), L.warn{end + 1} = sprintf('%s: %s', module, msg); end
end

function L = flush_warn(L, module)
[m, id] = lastwarn();
if ~isempty(m)
    L = logm(L, 'WARN', module, sprintf('%s (%s)', m, id)); lastwarn('');
end
end

function n = lvl(s)
n = find(strcmpi(s, {'DEBUG', 'INFO', 'WARN', 'ERROR'}), 1); if isempty(n), n = 2; end
end

function v = getf(s, f, d)
if isfield(s, f), v = s.(f); if ~isscalar(v), v = all(v(:)); end, else, v = d; end
end

function s = yn(v)
if isnan(v), s = 'n/a'; elseif v, s = 'yes'; else, s = 'NO'; end
end

function v = closure_val(eb)
v = NaN;
if isfield(eb, 'closure') && isstruct(eb.closure) && isfield(eb.closure, 'max_rel'), v = eb.closure.max_rel; return; end
if isfield(eb, 'closure')
    c = eb.closure;
    if isstruct(c)
        f = fieldnames(c);
        for i = 1:numel(f), if isnumeric(c.(f{i})) && isscalar(c.(f{i})), v = max([v abs(c.(f{i}))]); end, end
    elseif isnumeric(c), v = max(abs(c(:)));
    end
end
end

function n = numel_safe(s, f)
n = 0; if isstruct(s) && isfield(s, f), n = size(s.(f), 1); end
end

function s = ternary(c, a, b)
if c, s = a; else, s = b; end
end

function f = matlab_name(s)
f = strrep(strrep(s, '-', '_'), ' ', '_'); if ~isletter(f(1)), f = ['x' f]; end
end

function s = vr_line(vr)
sm = vr.summary; f = fieldnames(sm); parts = {};
for i = 1:numel(f)
    v = sm.(f{i});
    if ischar(v), parts{end + 1} = sprintf('%s=%s', f{i}, v); %#ok<AGROW>
    elseif isnumeric(v) && isscalar(v), parts{end + 1} = sprintf('%s=%g', f{i}, v); end %#ok<AGROW>
end
s = ['validation: ' strjoin(parts, ', ')];
end

function p = props_info(props)
p = struct('fields', {fieldnames(props)'});
if isfield(props, 'provenance'), p.provenance = props.provenance; end
end

function write_text(f, s)
fid = fopen(f, 'w'); fprintf(fid, '%s', s); fclose(fid);
end

function save_anchor(r, d)
% compact anchor for sensitivity_optimisation / GUI (no function handles, no cycle trajectories)
cfg = r.cfg; sz = r.sz; eb = r.eb; mb = r.mb; ex = r.ex; ut = r.ut; ec = r.ec; vr = r.vr; meta = r.meta; %#ok<NASGU>
cyc_summary = r.cyc_summary; %#ok<NASGU>
if exist('OCTAVE_VERSION', 'builtin') ~= 0
    save('-mat7-binary', fullfile(d, 'anchor.mat'), 'cfg', 'sz', 'eb', 'mb', 'ex', 'ut', 'ec', 'vr', 'meta', 'cyc_summary');
else
    save(fullfile(d, 'anchor.mat'), 'cfg', 'sz', 'eb', 'mb', 'ex', 'ut', 'ec', 'vr', 'meta', 'cyc_summary', '-v7');
end
end

function write_manifest(r, d)
m = r.meta;
if isfield(m, 'convergence') && isfield(m.convergence, 'cycle')
    m.convergence.cycle = arrayfun(@(x) x, m.convergence.cycle);
end
files = {};
if isfield(r, 'rep') && isfield(r.rep, 'files'), files = r.rep.files; end
man = struct('meta', m, 'files', {files}, 'note', ['Preliminary academic model (SR-6). Generated by main.m; ' ...
             'figures are rendered off-engine from plotdata/*.csv when the engine cannot render (see run.log).']);
write_text(fullfile(d, 'manifest.json'), jsonencode(man));
end
