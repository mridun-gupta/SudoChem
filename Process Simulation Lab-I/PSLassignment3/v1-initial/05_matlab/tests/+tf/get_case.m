function res = get_case(c, ctx)
%TF.GET_CASE  Run (once per session) and cache the P18 chain for benchmark case c.
persistent cache
if isempty(cache), cache = struct(); end
if ~isfield(cache, c)
    fprintf('  [run_case %s] ', c);
    cache.(c) = tf.run_case(c, ctx, @(s) fprintf('.'));
    fprintf(' %.0f s, %d cycles\n', cache.(c).elapsed_s, cache.(c).eb.n_cycles);
end
res = cache.(c);
end
