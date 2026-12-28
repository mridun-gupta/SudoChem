function vr = validation_checks(res, cfg, ctx, varargin)
%VALIDATION_CHECKS  Structured PASS/FAIL verification report for one engine run (read-only on the results).
%
% PURPOSE
%   Step 13 of the main sequence (A§21). Checks the solved results for closure, thermodynamic consistency,
%   dimensional sanity, engineering limits, correlation ranges and numerical convergence, and (optionally)
%   compares them with the frozen P16 benchmarks. Verification evidence only: passing these checks does not
%   validate the model against a real plant (P§21).
%
% INPUTS
%   res  struct with fields cfg, sz, eb, mb, ex, ut, ec (any missing part makes its checks NOT RUN)
%   cfg  case configuration
%   ctx  START_HERE context (reads config/result_bounds.csv; benchmark files when requested)
%   Name-value: 'Benchmarks' case letter ('A'…'D') to compare with expected_outputs.csv via benchmark_map.csv
%               'Owners' cellstr of owner modules to compare (default all present)
%
% OUTPUTS
%   vr.checks: struct array id, group, description, value, limit, status (PASS|FAIL|NOT RUN|NOT APPLICABLE),
%              severity ('error'|'warning'), note
%   vr.summary: n_pass, n_fail_error, n_fail_warning, n_not_run, verdict ('PASS' if no error-severity FAIL)
%   vr.benchmarks: rows ID, expected, model, deviation, rule, status (when requested)
%
% UNITS
%   SI; limits as stated per check.
%
% ASSUMPTIONS
%   Limits: |ε_m| ≤ 0.01 % (A§7.12), energy residual ≤ 0.1 % of E_ch per period, Ṡ_gen ≥ −1e-9 W/K per
%   source, Gouy–Stodola residual ≤ 1e-3, line velocity ≤ 1.0 m/s suction / 2.5 m/s discharge at 1.25 × flow
%   (DBP-25), NPSHa ≥ NPSH3 + 1 m (A-097 margin), touch temperature ≤ 60 °C at 49 °C calm, fill fraction
%   ≤ 0.95 (A-053), subcooling ≥ 10 K (A-053), bed bearing ≤ 200 kPa (A-064), T66 bulk ≤ 345 °C (SRC-03).
%   Correlation range violations are reported as FAIL with severity 'warning' when the result is documented
%   as qualified (SR-5) and as 'error' otherwise.
%
% DEPENDENCIES
%   io.read_text_csv, io.find_input (benchmarks); no engine calls (read-only)
%
% ERROR HANDLING
%   ENERGY025:validation_checks:badInput (res not a struct)
%
% TEST CASES
%   UT-VC-01 (report produced for A–D with no error-severity FAIL); UT-VC-02 (a corrupted result flips the
%   affected check to FAIL) (tests/test_p19_validation.m)
%
% TRACEABILITY
%   RTM A§21, A§20.11, P§21; Verification_Matrix V-19.x
%
% STATUS
%   P19 implemented; tested under GNU Octave 8.4.0. MATLAB NOT RUN.

if ~isstruct(res), error('ENERGY025:validation_checks:badInput', 'res must be a struct of results.'); end
op = struct('Benchmarks', '', 'Owners', {{}});
for k = 1:2:numel(varargin), op.(varargin{k}) = varargin{k + 1}; end
C = struct('id', {}, 'group', {}, 'description', {}, 'value', {}, 'limit', {}, 'status', {}, 'severity', {}, 'note', {});
has = @(f) isfield(res, f) && ~isempty(res.(f));
conf = cfg.configuration;

% ---------------------------------------------------------------- 1 closures and thermodynamics
if has('mb')
    c = res.mb.cycle;
    for f = {'eps_t', 'eps_o', 'eps_N2'}
        v = c.(f{1}); C = addc(C, ['VC-M-' f{1}], 'closure', ['mass closure ' f{1} ' (A§7.12, %)'], v, '|eps| <= 0.01 %', abs(v) <= 0.01, 'error', '');
    end
else, C = notrun(C, 'VC-M', 'closure', 'mass closure'); end
if has('eb')
    v = res.eb.closure.max_rel;
    C = addc(C, 'VC-E-01', 'closure', 'energy residual, max over periods / E_ch', v, '<= 1e-3', v <= 1e-3, 'error', '');
    C = addc(C, 'VC-E-02', 'closure', 'storage efficiency eta_st in (0, 1]', res.eb.eta_st, '(0, 1]', res.eb.eta_st > 0 && res.eb.eta_st <= 1, 'error', '');
    C = addc(C, 'VC-N-01', 'convergence', 'cycle cyclic-steady-state convergence', double(res.eb.conv), 'true', logical(res.eb.conv), 'error', ...
             sprintf('%d cycles; gas-space iterations not converged in %d steps (reported, as Python)', res.eb.n_cycles, res.eb.n_unconv));
else, C = notrun(C, 'VC-E', 'closure', 'energy closure'); end
if has('ex')
    s = res.ex.Sgen_src; f = fieldnames(s); mn = inf; wh = '';
    for k = 1:numel(f), if s.(f{k}) < mn, mn = s.(f{k}); wh = f{k}; end, end
    C = addc(C, 'VC-S-01', 'thermodynamics', 'entropy generation >= 0 for every source (J/K per cycle)', mn, '>= -1e-9', mn >= -1e-9, 'error', ['minimum: ' wh]);
    C = addc(C, 'VC-S-02', 'thermodynamics', 'Gouy–Stodola residual |XD_bal − T0 S_gen| / XD', res.ex.gs_residual, '<= 1e-3', res.ex.gs_residual <= 1e-3, 'error', '');
    C = addc(C, 'VC-S-03', 'thermodynamics', 'exergy efficiency in (0, 1)', res.ex.eta_ex_KPI, '(0, 1)', res.ex.eta_ex_KPI > 0 && res.ex.eta_ex_KPI < 1, 'error', '');
else, C = notrun(C, 'VC-S', 'thermodynamics', 'entropy/exergy'); end

% ---------------------------------------------------------------- 2 dimensional / plausibility bounds
try
    B = io.read_text_csv(io.find_input('result_bounds.csv', 'config', ctx));
    for k = 1:numel(B.path)
        if ~(strcmp(B.applies_to{k}, 'all') || ~isempty(strfind(B.applies_to{k}, conf))), continue; end
        [ok, v] = getpath(res, B.path{k});
        lo = num(B.min{k}); hi = num(B.max{k});
        if ~ok
            C = addc(C, ['VC-B-' num2str(k, '%02d')], 'bounds', [B.path{k} ' [' B.unit_SI{k} ']'], NaN, sprintf('[%g, %g]', lo, hi), NaN, 'error', 'NOT RUN: field absent');
        else
            C = addc(C, ['VC-B-' num2str(k, '%02d')], 'bounds', [B.path{k} ' [' B.unit_SI{k} ']'], v, sprintf('[%g, %g]', lo, hi), ...
                     isreal(v) && isfinite(v) && v >= lo && v <= hi, 'error', B.basis{k});
        end
    end
catch err
    C = addc(C, 'VC-B', 'bounds', 'result bounds file', NaN, '', NaN, 'error', ['NOT RUN: ' err.message]);
end

% ---------------------------------------------------------------- 3 engineering limits (sizing)
if has('sz')
    sz = res.sz; EB = sz.basis.EB; hy = EB.hydraulics;
    if isfield(sz, 'pumps')
        pn = fieldnames(sz.pumps);
        for k = 1:numel(pn)
            p = sz.pumps.(pn{k});
            C = addc(C, ['VC-H-vs-' pn{k}], 'limits', [pn{k} ' max suction velocity at 1.25 × flow (m/s)'], p.vmax_s.max, sprintf('<= %g', hy.v_suction_max), p.vmax_s.max <= hy.v_suction_max + 1e-9, 'error', 'DBP-25');
            C = addc(C, ['VC-H-vd-' pn{k}], 'limits', [pn{k} ' max discharge velocity at 1.25 × flow (m/s)'], p.vmax_d.max, sprintf('<= %g', hy.v_discharge_max), p.vmax_d.max <= hy.v_discharge_max + 1e-9, 'error', 'DBP-25');
            C = addc(C, ['VC-H-npsh-' pn{k}], 'limits', [pn{k} ' NPSHa − NPSH3 (m)'], p.NPSH_margin, '>= 1 m', p.NPSH_margin >= 1.0, 'error', 'A-097 NPSH3 3 m assumed (no vendor curve)');
            C = addc(C, ['VC-H-dp-' pn{k}], 'limits', [pn{k} ' Δp(min) ≤ Δp(normal) ≤ Δp(max)'], p.dp.normal, 'monotone', ...
                     p.dp.min <= p.dp.normal && p.dp.normal <= p.dp.max, 'error', 'system curve monotone in flow');
            C = addc(C, ['VC-H-mot-' pn{k}], 'limits', [pn{k} ' installed motor ≥ SF × governing shaft power (W)'], p.motor_installed, ...
                     sprintf('>= %.4g', hy.SF * p.P_shaft_governing), p.motor_installed >= hy.SF * p.P_shaft_governing - 1e-6, 'error', 'A-094');
        end
        for s = sz.net.segs
            C = addc(C, ['VC-H-size-' s.tag], 'limits', [s.tag ' velocity at the sizing flow ≤ service limit (m/s)'], s.v_size, s.service, s.size_ok, 'error', ['NPS ' s.nps]);
        end
    else
        C = notrun(C, 'VC-H', 'limits', 'hydraulics');
    end
    st = sz.vessel;
    switch conf
        case 'Base'
            C = addc(C, 'VC-V-fill', 'limits', 'maximum fill fraction (all hot)', st.phi_max, '<= 0.95', st.phi_max <= 0.95 + 1e-9, 'error', 'A-053');
            sub = sz.vessel.T_sat_op - EB.vessel_base.T_hot;
            C = addc(C, 'VC-V-sub', 'limits', 'subcooling of the hot zone at p_op (K)', sub, '>= 10 K', sub >= 10 - 1e-9, 'error', 'A-053; vessel pressure, not line ΔP (SR-4)');
            C = addc(C, 'VC-V-hd', 'limits', 'vessel H/D', st.H / st.D, '[2.5, 4.5]', st.H / st.D >= 2.5 && st.H / st.D <= 4.5, 'error', 'A-057');
            C = addc(C, 'VC-V-pd', 'limits', 'design pressure margin over p_op (Pa)', EB.vessel_base.P_design_g + hy.p_atm - st.p_op, '> 0', ...
                     EB.vessel_base.P_design_g + hy.p_atm > st.p_op, 'error', 'DBP-38');
        case 'Alt-1'
            C = addc(C, 'VC-V-bear', 'limits', 'floor bearing pressure (Pa)', st.bearing, '<= 200 kPa', st.bearing <= EB.vessel_alt1.q_bearing_max, 'error', 'A-064 (no geotechnical data)');
            Tb = sz.basis.EB.vessel_alt1.T_hot;
            C = addc(C, 'VC-V-T66', 'limits', 'T66 bulk temperature ≤ maximum bulk (K)', Tb, '<= 618.15', Tb <= 618.15, 'error', 'SRC-03 345 °C');
        case 'Alt-2'
            C = addc(C, 'VC-V-mod', 'limits', 'module count integer and volume sufficient', st.N_modules * st.V_module - st.V_storage, '>= 0', ...
                     st.N_modules * st.V_module >= st.V_storage, 'error', 'ceil rule');
    end
    if isfield(sz, 'thermal')
        th = sz.thermal;
        C = addc(C, 'VC-T-pp', 'limits', 'max surface temperature at 49 °C calm (K)', th.ambient.pp.Ts_max, '<= 333.15', th.ambient.pp.ok, 'error', 'personnel protection');
        C = addc(C, 'VC-T-loss', 'limits', 'standing loss fraction per day at mean ambient', th.ambient.mean.loss_frac_day, '<= 0.02', ...
                 th.ambient.mean.loss_frac_day <= EB.heat_loss.loss_limit + 1e-12, 'error', 'DBP-24');
        C = addc(C, 'VC-T-resid', 'convergence', 'surface-temperature solution residual (max)', th.ambient.mean.resid_max, '<= 1e-6', th.ambient.mean.resid_max <= 1e-6, 'error', 'fzero, TolX 1e-10');
        oor = any([th.ambient.min.out_of_range, th.ambient.mean.out_of_range, th.ambient.max.out_of_range]);
        C = addc(C, 'VC-R-conv', 'correlation range', 'external convection correlations within Ra/Re range', double(~oor), 'all in range', ~oor, 'warning', 'Churchill–Chu / flat plate / Churchill–Bernstein');
    end
    if isfield(sz, 'hx')
        d = sz.hx;
        C = addc(C, 'VC-X-ok', 'limits', 'E-201 meets ΔP, velocity and Re criteria', double(d.ok), 'true', d.ok, 'error', 'A-119');
        C = addc(C, 'VC-R-gn', 'correlation range', 'Gnielinski range (3e3 ≤ Re ≤ 5e6, 0.5 ≤ Pr ≤ 2000)', d.tube.Re, 'in range', d.tube.valid, 'error', '');
        C = addc(C, 'VC-R-kern', 'correlation range', 'Kern shell-side range (2e3 ≤ Re ≤ 1e6)', d.shell.Re, 'in range', d.shell.valid, 'error', 'Kern ±25 % (U-37)');
        C = addc(C, 'VC-X-margin', 'limits', 'E-201 area margin', d.margin, '>= 0.15 − 1e-6', d.margin >= EB.hx.area_margin - 1e-6, 'error', 'A-115');
        C = addc(C, 'VC-N-hx', 'convergence', 'E-201 U iteration converged', d.it, sprintf('< %d', EB.hx.it_max - 1), d.it < EB.hx.it_max - 1, 'error', '');
        if isfield(d, 'dP_change')
            r = abs(d.dP_change) / max(d.dP_storage, 1);
            C = addc(C, 'VC-N-fp', 'convergence', 'HX-D ΔP fixed point (pass-to-pass relative change)', r, '<= 5e-3', r <= 5e-3, 'error', 'CALC-10 ↔ CALC-11 coupling');
        else
            C = addc(C, 'VC-N-fp', 'convergence', 'HX-D ΔP fixed point', NaN, '', NaN, 'error', 'NOT RUN: single pass');
        end
    end
    if isfield(sz, 'pumps')
        rg = {};
        for k = 1:numel(pn)
            p = sz.pumps.(pn{k}); rg = [rg, p.regimes.min, p.regimes.normal, p.regimes.max]; %#ok<AGROW>
        end
        tr = any(~cellfun(@isempty, strfind(rg, 'TRANSITIONAL')));
        C = addc(C, 'VC-R-fric', 'correlation range', 'pipe friction: no segment in the transitional regime at design flows', double(~tr), 'none', ~tr, 'warning', ...
                 'Churchill used and flagged in 2300 ≤ Re < 4000; Colebrook only for Re ≥ 4000 (SR-5)');
        if strcmp(conf, 'Alt-1')
            b = sz.pumps.P201.circuits.normal.bed;
            C = addc(C, 'VC-R-ergun', 'correlation range', 'Ergun particle Reynolds number', b.Re_p, '< 1e3', b.Re_p < 1e3, 'warning', 'Ergun data range');
        end
        if isfield(res, 'sz') && isfield(sz, 'pumps_cold') && ~isempty(sz.pumps_cold)
            pc = sz.pumps_cold.P201;
            lam = any(~cellfun(@isempty, strfind([pc.regimes.min pc.regimes.normal pc.regimes.max], 'TRANSITIONAL')));
            C = addc(C, 'VC-R-fric-cold', 'correlation range', 'cold restart (60 °C): transitional segments present', double(lam), 'reported', true, 'warning', ...
                     'expected at maximum viscosity; Churchill all-regime used (flag only)');
        end
    end
else
    C = notrun(C, 'VC-SZ', 'limits', 'equipment sizing');
end
if has('ec')
    o = res.ec.towler.out_of_range;
    C = addc(C, 'VC-R-cost', 'correlation range', 'Towler Table 7.2 sizes within range', numel(o), '0 items outside', isempty(o), 'warning', strjoin(o, '; '));
end

% ---------------------------------------------------------------- 4 benchmarks
vr = struct('case', cfg.meta.xCase, 'configuration', conf, 'checks', C);
if ~isempty(op.Benchmarks), vr.benchmarks = bench(res, op.Benchmarks, op.Owners, ctx); end
st = {C.status}; sv = {C.severity};
vr.summary = struct('n', numel(C), 'n_pass', sum(strcmp(st, 'PASS')), 'n_fail_error', sum(strcmp(st, 'FAIL') & strcmp(sv, 'error')), ...
                    'n_fail_warning', sum(strcmp(st, 'FAIL') & strcmp(sv, 'warning')), 'n_not_run', sum(strcmp(st, 'NOT RUN')));
if vr.summary.n_fail_error == 0, vr.summary.verdict = 'PASS'; else, vr.summary.verdict = 'FAIL'; end
vr.note = 'Verification checks only; physical validation against plant data is NOT RUN (no plant data, P§21).';
end

% =====================================================================================================
function C = addc(C, id, grp, desc, v, lim, ok, sev, note)
if isnan(ok), s = 'NOT RUN'; elseif ok, s = 'PASS'; else, s = 'FAIL'; end
C(end + 1) = struct('id', id, 'group', grp, 'description', desc, 'value', v, 'limit', lim, 'status', s, 'severity', sev, 'note', note);
end

function C = notrun(C, id, grp, what)
C = addc(C, id, grp, what, NaN, '', NaN, 'error', 'NOT RUN: result part absent');
end

function v = num(x)
if ischar(x), v = str2double(x); else, v = x; end
end

function [ok, v] = getpath(s, p)
parts = strsplit(p, '.'); v = s; ok = true;
for k = 1:numel(parts)
    if isstruct(v) && isfield(v, parts{k}), v = v.(parts{k}); else, ok = false; v = NaN; return; end
end
if ~isnumeric(v) && ~islogical(v), ok = false; v = NaN; elseif numel(v) ~= 1, v = v(1); end
end

function rows = bench(res, caseId, owners, ctx)
X = io.read_text_csv(io.find_input('expected_outputs.csv', 'benchmarks', ctx));
Mp = io.read_text_csv(io.find_input('benchmark_map.csv', 'config', ctx));
rows = struct('ID', {}, 'expected', {}, 'model', {}, 'deviation', {}, 'rule', {}, 'status', {});
for k = 1:numel(X.ID)
    if ~strcmp(X.Case{k}, caseId), continue; end
    j = find(strcmp(Mp.ID, X.ID{k}), 1); if isempty(j), continue; end
    if ~isempty(owners) && ~any(strcmp(owners, Mp.owner_module{j})), continue; end
    [ok, v] = getpath(res, Mp.results_path{j});
    E = num(X.Expected{k}); tol = num(X.Tolerance{k});
    if ok, M = v * num(Mp.conversion{j}); else, M = NaN; end
    switch X.Tol_type{k}
        case 'rel', pass = abs(M - E) <= tol * abs(E); dv = (M - E) / E;
        case 'abs', pass = abs(M - E) <= tol; dv = M - E;
        otherwise, pass = M == E; dv = M - E;
    end
    if ~ok, s = 'NOT RUN'; elseif pass, s = 'PASS'; else, s = 'FAIL'; end
    rows(end + 1) = struct('ID', X.ID{k}, 'expected', E, 'model', M, 'deviation', dv, 'rule', sprintf('%s %g', X.Tol_type{k}, tol), 'status', s); %#ok<AGROW>
end
end
