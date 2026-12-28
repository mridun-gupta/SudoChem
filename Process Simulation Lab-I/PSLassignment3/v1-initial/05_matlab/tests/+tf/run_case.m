function out = run_case(caseId, ctx, logfn)
%TF.RUN_CASE  Run the P18 chain for one benchmark case: input_validation -> property_models ->
%   energy_balance -> material_balance -> entropy_exergy (equipment interface from the sz fixture).
%   Returns struct with cfg, sz, props, eb, cyc, mb, ex, vrep, elapsed_s.
if nargin < 3, logfn = @(s) []; end
t0 = tic;
ws = warning('off', 'ENERGY025:input_validation:assumedData');
[cfg, vrep] = input_validation(['case_' caseId '.json'], ctx);
[sz, vsz] = input_validation(cfg.meta.sz_fixture, ctx, 'interface', cfg);
warning(ws);
ws2 = warning('off', 'ENERGY025:property_models:extrapolated');
props = property_models(cfg, ctx);
warning(ws2);
[eb, cyc] = energy_balance(cfg, props, sz, 'Log', logfn);
mb = material_balance(cfg, props, cyc, sz);
ex = entropy_exergy(cfg, props, cyc, eb, sz);
out = struct('cfg', cfg, 'sz', sz, 'props', props, 'eb', eb, 'cyc', cyc, 'mb', mb, 'ex', ex, ...
             'vrep', vrep, 'vsz', vsz, 'elapsed_s', toc(t0));
end
