function anc = anchor(src, ctx)
%SENS.ANCHOR  Build the sensitivity anchor (one full-chain main() result) for sens.evaluate.
%   anc = sens.anchor(results, ctx)      results struct returned by main()
%   anc = sens.anchor(runDir, ctx)       a main() run folder holding anchor.mat (props are rebuilt)
%   The anchor keeps the full-chain cfg, sz, eb (with periods), mb, ex, ut, ec and the pre-loaded bases
%   (equipment, network, utilities, cost) so that each evaluation reads no file. anc.ref holds the
%   reference values of the surrogate's scaling quantities, obtained by evaluating the anchor itself with no
%   override; every scaling factor is therefore exactly 1 at the anchor and the anchor's economics are
%   reproduced (test TS-EV-01).
if ischar(src)
    f = src; if exist(f, 'dir') == 7, f = fullfile(f, 'anchor.mat'); end
    S = load(f);
    ws = warning('off', 'all');
    props = property_models(S.cfg, ctx);
    warning(ws);
    S.props = props;
    src = S;
end
anc = struct('cfg', src.cfg, 'props', src.props, 'sz', src.sz, 'eb', src.eb, 'mb', src.mb, 'ex', src.ex, ...
             'ut', src.ut, 'ec', src.ec, 'case', src.cfg.meta.xCase, 'configuration', src.cfg.configuration);
[UB, uprov] = io.read_model('utilities_basis.json', ctx);
CM = io.read_model('cost_model.json', ctx);
anc.ctxE = struct('UB', UB, 'prov', uprov, 'CM', CM);
anc.basis = src.sz.basis;
anc.ref = [];
[m, raw, ~, info] = sens.evaluate(anc, struct());
if strncmp(info.status, 'ERROR', 5)
    error('ENERGY025:sens:anchorFailed', 'Anchor self-evaluation failed (%s): %s', info.status, info.msg);
end
anc.ref = raw;
anc.base_metrics = m;
end
