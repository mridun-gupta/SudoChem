function res = get_chain(c, ctx)
%TF.GET_CHAIN  Run (once per session) and cache the full P19 engine chain (tf.run_chain) for case c.
%   A compact copy (no cycle trajectories) is saved to <testOut>/chain_<c>.mat for the comparison tables.
persistent cache
if isempty(cache), cache = struct(); end
if ~isfield(cache, c)
    fprintf('  [run_chain %s] ', c);
    cache.(c) = tf.run_chain(c, ctx, @(s) fprintf('.'));
    r = cache.(c);
    fprintf(' %.0f s (cycle passes %s s)\n', r.elapsed_s, mat2str(round([r.hx_history.cycle_s])));
    if isfield(ctx, 'testOut')
        sz = r.sz; eb = rmfield(r.eb, {'periods'}); ut = r.ut; ec = r.ec; vr = r.vr; hxh = r.hx_history; %#ok<NASGU>
        save('-mat7-binary', fullfile(ctx.testOut, ['chain_' c '.mat']), 'sz', 'eb', 'ut', 'ec', 'vr', 'hxh');
    end
end
res = cache.(c);
end
