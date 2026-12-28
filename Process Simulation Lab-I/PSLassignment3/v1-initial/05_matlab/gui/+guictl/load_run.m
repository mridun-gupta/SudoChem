function R = load_run(runDir, ctx)
%GUICTL.LOAD_RUN  Load a finished main() run folder into the GUI (no recalculation): anchor.mat (cfg, sz, eb,
%   mb, ex, ut, ec, vr, meta) plus manifest; property handles are rebuilt with property_models so that the
%   Sensitivity tab can build an anchor. R.meta.run_dir = runDir. Test GM-06.
f = fullfile(runDir, 'anchor.mat');
if exist(f, 'file') ~= 2, error('ENERGY025:guictl:notARun', '%s has no anchor.mat (not a main() run folder).', runDir); end
R = load(f);
R.meta.run_dir = runDir;
ws = warning('off', 'all'); R.props = property_models(R.cfg, ctx); warning(ws);
if ~isfield(R, 'vrep'), R.vrep = struct('assumed', {cell(0, 4)}); end
end
