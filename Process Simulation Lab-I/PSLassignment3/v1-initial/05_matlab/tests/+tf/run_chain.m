function out = run_chain(caseId, ctx, logfn, opts)
%TF.RUN_CHAIN  Full P19 engine chain for one benchmark case, with the HX-D fixed point of the Python chain
%   (CALC-09 → CALC-10 → CALC-11 → P16 rerun):
%     storage → heatloss → hydraulics (A-088 HX allowance) → cycle#1 → hx#1 → hydraulics (computed HX ΔP)
%     → cycle#2 → hx#2 (convergence check: |ΔP_hx#2 − ΔP_hx#1|) → aux → datasheets
%     → material_balance → entropy_exergy → utilities_model → economics → validation_checks
%   opts.passes (default 2) — number of cycle runs; opts.econ (default true).
%   Returns struct with cfg, props, sz, eb, cyc, mb, ex, ut, ec, vr, hx_history, elapsed_s, stage_s.
if nargin < 3 || isempty(logfn), logfn = @(s) []; end
if nargin < 4, opts = struct(); end
if ~isfield(opts, 'passes'), opts.passes = 2; end
if ~isfield(opts, 'econ'), opts.econ = true; end
t0 = tic; ts = struct();
ws = warning('off', 'ENERGY025:input_validation:assumedData');
[cfg, vrep] = input_validation(['case_' caseId '.json'], ctx);
warning(ws);
ws2 = warning('off', 'ENERGY025:property_models:extrapolated');
props = property_models(cfg, ctx);
warning(ws2);
t1 = tic;
sz = equipment_sizing(cfg, props, 'storage', ctx);
sz = equipment_sizing(cfg, props, 'heatloss', sz);
sz = equipment_sizing(cfg, props, 'hydraulics', sz);
ts.sizing_pre = toc(t1);
hxh = struct('pass', {}, 'dP_storage', {}, 'dp_pump_n', {}, 'cycle_s', {});
for k = 1:opts.passes
    t2 = tic;
    [eb, cyc] = energy_balance(cfg, props, sz, 'Log', logfn);
    tc = toc(t2);
    sz = equipment_sizing(cfg, props, 'hx', sz, eb, cyc);
    hxh(end + 1) = struct('pass', k, 'dP_storage', sz.hx.dP_storage, 'dp_pump_n', sz.hydraulics.pump_dis.dp_n, 'cycle_s', tc); %#ok<AGROW>
    if k < opts.passes
        sz = equipment_sizing(cfg, props, 'hydraulics', sz);
    end
    logfn(sprintf('%s pass %d: cycle %.0f s, HX-D storage ΔP %.4f kPa, P-201 Δp %.4f kPa', caseId, k, tc, ...
        sz.hx.dP_storage / 1e3, sz.hydraulics.pump_dis.dp_n / 1e3));
end
sz = equipment_sizing(cfg, props, 'aux', sz, eb, cyc);
sz = equipment_sizing(cfg, props, 'datasheets', sz);
mb = material_balance(cfg, props, cyc, sz);
ex = entropy_exergy(cfg, props, cyc, eb, sz);
ut = utilities_model(cfg, sz, eb, mb, ctx);
ec = []; if opts.econ, ec = economics(cfg, sz, ut, ctx, 'eb', eb, 'props', props); end
res = struct('cfg', cfg, 'sz', sz, 'eb', eb, 'mb', mb, 'ex', ex, 'ut', ut, 'ec', ec);
vr = validation_checks(res, cfg, ctx);
out = struct('cfg', cfg, 'props', props, 'sz', sz, 'eb', eb, 'cyc', cyc, 'mb', mb, 'ex', ex, 'ut', ut, 'ec', ec, 'vr', vr, ...
             'vrep', vrep, 'hx_history', hxh, 'elapsed_s', toc(t0), 'stage_s', ts);
end
