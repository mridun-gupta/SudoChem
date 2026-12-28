function out = p20_run_plan(runA, runB, runD, what, outDir)
%P20_RUN_PLAN  Run the P20 sensitivity plan on three main() run folders (anchors A = Base, B = Alt-1, D = Alt-2),
%   in resumable blocks (each block saves its own so_<block>.mat, so an interrupted session loses one block only).
%
%   out = p20_run_plan(runA, runB, runD, 'OAT')                 % new folder; S-01…S-16
%   out = p20_run_plan(runA, runB, runD, 'M-2',  out.dir)       % same folder; next block
%   ...   'M-1', 'OPT', 'TIER2', 'FIX'                            % further blocks (FIX: S-13 + M-2 with CON-15c at design flow)
%   out = p20_run_plan(runA, runB, runD, 'FINAL', out.dir)      % merge blocks → WINDOW, reporting_plots, so.mat
%   A block whose so_<block>.mat exists is not recomputed (resume); folders are never overwritten — a new
%   plan folder is outputs/<stamp>_sensitivity[_n]/. run_<block>.log holds the console of each block.
if nargin < 5, outDir = ''; end
here = fileparts(mfilename('fullpath')); root = fileparts(here);
addpath(root); ctx = START_HERE(); rmpath(root);
if isempty(outDir)
    stamp = datestr(now, 'yyyymmdd_HHMMSS'); d = fullfile(ctx.dirs.outputs, sprintf('%s_sensitivity', stamp)); n = 1; base = d;
    while exist(d, 'dir') == 7, n = n + 1; d = sprintf('%s_%d', base, n); end
    mkdir(d);
else
    d = outDir;
end
blk = strrep(what, '-', '_');
diary(fullfile(d, sprintf('run_%s.log', blk))); diary on;
fprintf('P20 sensitivity plan block %s on %s, %s\nanchors:\n  A %s\n  B %s\n  D %s\n', what, ctx.platform, datestr(now, 31), runA, runB, runD);
ws = warning('off', 'all'); t0 = tic;
ancs = struct('A', sens.anchor(runA, ctx), 'B', sens.anchor(runB, ctx), 'D', sens.anchor(runD, ctx));
fprintf('anchor LCOH (Towler) A %.4f, B %.4f, D %.4f INR/kWh_th\n', ancs.A.base_metrics.LCOH_T, ancs.B.base_metrics.LCOH_T, ancs.D.base_metrics.LCOH_T);
sw = fullfile(d, 'sweeps'); rep = [];
switch what
    case 'OAT'
        f = fullfile(d, 'so_OAT.mat');
        if exist(f, 'file') ~= 2
            ids = arrayfun(@(k) sprintf('S-%02d', k), 1:16, 'UniformOutput', false);
            so = sensitivity_optimisation(ids, ancs, 'Ctx', ctx, 'OutDir', sw); save('-mat7-binary', f, 'so');
        end
    case {'M-1', 'M-2', 'OPT', 'OPT2', 'TIER2'}
        f = fullfile(d, ['so_' blk '.mat']);
        if exist(f, 'file') ~= 2
            wt = what; if strcmp(what, 'OPT2'), wt = 'OPT'; end       % OPT2: rerun after the t_ins grid rule (A-185)
            r = sensitivity_optimisation(wt, ancs, 'Ctx', ctx, 'OutDir', sw);
            so = struct(); so.meta = r.meta;
            if strcmp(what, 'TIER2'), so.TIER2 = r.TIER2;
            elseif any(strcmp(what, {'OPT', 'OPT2'}))
                so.OPT = struct(); for c = {'A', 'B', 'D'}, if isfield(r, c{1}), so.OPT.(c{1}) = r.(c{1}); end, end
            else, so.(blk) = r; end
            save('-mat7-binary', f, 'so');
        end
    case 'FIX'
        % P20 revision: CON-15c evaluated at design flow (E-201 ΔP / r²). Recompute the studies that vary the
        % flow ratio (S-13, M-2 RS-2) and keep the superseded sweep files in sweeps/superseded_CON15c/.
        f = fullfile(d, 'so_ZFIX.mat');
        if exist(f, 'file') ~= 2
            old = fullfile(sw, 'superseded_CON15c'); if exist(old, 'dir') ~= 7, mkdir(old); end
            L = [dir(fullfile(sw, 'S-13_*.csv')); dir(fullfile(sw, 'RS-*.csv'))];
            for i = 1:numel(L), movefile(fullfile(sw, L(i).name), fullfile(old, L(i).name)); end
            so = sensitivity_optimisation({'S-13', 'M-2'}, ancs, 'Ctx', ctx, 'OutDir', sw);
            so.meta.note = 'S-13 and M-2 recomputed with CON-15c at design flow (supersedes so_OAT.S_13 and so_M_2)';
            save('-mat7-binary', f, 'so');
        end
    case 'FIX2'
        % P20 revision 2 (DR-98): for operation at r × design flow, CON-06/07/08 are evaluated at the actual flow
        % (not with the 1.25 design margin on top). Recompute S-13 and M-2 again; keep the FIX sweeps in
        % sweeps/superseded_FIX1/. so_ZZFIX2.mat sorts after so_ZFIX.mat and supersedes it in FINAL.
        f = fullfile(d, 'so_ZZFIX2.mat');
        if exist(f, 'file') ~= 2
            old = fullfile(sw, 'superseded_FIX1'); if exist(old, 'dir') ~= 7, mkdir(old); end
            L = [dir(fullfile(sw, 'S-13_*.csv')); dir(fullfile(sw, 'RS-*.csv'))];
            for i = 1:numel(L), movefile(fullfile(sw, L(i).name), fullfile(old, L(i).name)); end
            so = sensitivity_optimisation({'S-13', 'M-2'}, ancs, 'Ctx', ctx, 'OutDir', sw);
            so.meta.note = 'S-13 and M-2 recomputed with CON-15c at design flow and CON-06/07/08 at the operating flow (supersedes so_ZFIX)';
            save('-mat7-binary', f, 'so');
        end
    case 'FIX3'
        % P20 revision 3: delivered temperature at r rated with storage AND user flow at r (turndown as TIC-302
        % operates, CALC-11 turndown check), replacing the fixed-user-flow rating. Recompute S-13 and M-2;
        % keep the FIX2 sweeps in sweeps/superseded_FIX2/. so_ZZZFIX3.mat supersedes so_ZZFIX2.mat in FINAL.
        f = fullfile(d, 'so_ZZZFIX3.mat');
        if exist(f, 'file') ~= 2
            old = fullfile(sw, 'superseded_FIX2'); if exist(old, 'dir') ~= 7, mkdir(old); end
            L = [dir(fullfile(sw, 'S-13_*.csv')); dir(fullfile(sw, 'RS-*.csv'))];
            for i = 1:numel(L), movefile(fullfile(sw, L(i).name), fullfile(old, L(i).name)); end
            so = sensitivity_optimisation({'S-13', 'M-2'}, ancs, 'Ctx', ctx, 'OutDir', sw);
            so.meta.note = 'S-13 and M-2 final: CON-15c at design flow, CON-06/07/08 at the operating flow, delivered T with both flows at r';
            save('-mat7-binary', f, 'so');
        end
    case 'FIX4'
        % P20 revision 4 (supersedes FIX3, which was stopped): (a) Alt-2 register count linked to N_modules
        % (cost_model NMOD, DR-102), (b) delivered temperature at r with both flows at r. Recompute every study in
        % which the sizing or the flow ratio changes — S-01, S-02, S-03, S-13, S-16, M-2, OPT — for all cases; the
        % previous sweep files of these studies move to sweeps/superseded_FIX3/. so_ZZZZFIX4.mat sorts last.
        f = fullfile(d, 'so_ZZZZFIX4.mat');
        if exist(f, 'file') ~= 2
            old = fullfile(sw, 'superseded_FIX3'); if exist(old, 'dir') ~= 7, mkdir(old); end
            pat = {'S-01_*.csv', 'S-02_*.csv', 'S-03_*.csv', 'S-13_*.csv', 'S-16_*.csv', 'RS-*.csv'};
            for k = 1:numel(pat)
                L = dir(fullfile(sw, pat{k}));
                for i = 1:numel(L), movefile(fullfile(sw, L(i).name), fullfile(old, L(i).name)); end
            end
            r = sensitivity_optimisation({'S-01', 'S-02', 'S-03', 'S-13', 'S-16', 'M-2', 'OPT'}, ancs, 'Ctx', ctx, 'OutDir', sw);
            so = r; so.meta.note = ['S-01/02/03/13/16, M-2 and OPT final: Alt-2 register count = N_modules (DR-102), CON-15c at design ' ...
                                    'flow, CON-06/07/08 at the operating flow, delivered T with both flows at r; supersedes OPT2/ZFIX/ZZFIX2'];
            save('-mat7-binary', f, 'so');
        end
    case 'FIX5'
        % P20 revision 5: FIX4 repeated after the NMOD link was found inactive (the anchor quantities predate NMOD; the
        % link now keys on cost_model.json). Supersedes FIX4. (a) Alt-2 register count linked to N_modules
        % (cost_model NMOD, DR-102), (b) delivered temperature at r with both flows at r. Recompute every study in
        % which the sizing or the flow ratio changes — S-01, S-02, S-03, S-13, S-16, M-2, OPT — for all cases; the
        % previous sweep files of these studies move to sweeps/superseded_FIX4/. so_ZZZZZFIX5.mat sorts last.
        f = fullfile(d, 'so_ZZZZZFIX5.mat');
        if exist(f, 'file') ~= 2
            old = fullfile(sw, 'superseded_FIX4'); if exist(old, 'dir') ~= 7, mkdir(old); end
            pat = {'S-01_*.csv', 'S-02_*.csv', 'S-03_*.csv', 'S-13_*.csv', 'S-16_*.csv', 'RS-*.csv'};
            for k = 1:numel(pat)
                L = dir(fullfile(sw, pat{k}));
                for i = 1:numel(L), movefile(fullfile(sw, L(i).name), fullfile(old, L(i).name)); end
            end
            r = sensitivity_optimisation({'S-01', 'S-02', 'S-03', 'S-13', 'S-16', 'M-2', 'OPT'}, ancs, 'Ctx', ctx, 'OutDir', sw);
            so = r; so.meta.note = ['S-01/02/03/13/16, M-2 and OPT final: Alt-2 register count = N_modules (DR-102), CON-15c at design ' ...
                                    'flow, CON-06/07/08 at the operating flow, delivered T with both flows at r; supersedes OPT2/ZFIX/ZZFIX2'];
            save('-mat7-binary', f, 'so');
        end
    case 'FINAL'
        so = struct(); L = dir(fullfile(d, 'so_*.mat')); tm = struct();   % alphabetical: so_ZFIX last (supersedes)
        for i = 1:numel(L)
            if strcmp(L(i).name, 'so_FINAL.mat'), continue; end
            S = load(fullfile(d, L(i).name)); fn = fieldnames(S.so);
            for k = 1:numel(fn)
                if strcmp(fn{k}, 'meta'), tm.(strrep(L(i).name(4:end - 4), '-', '_')) = S.so.meta; continue; end
                so.(fn{k}) = S.so.(fn{k});
            end
        end
        w = sensitivity_optimisation('WINDOW', ancs, 'Ctx', ctx, 'Prior', so);
        so.WINDOW = w.WINDOW;
        so.meta = struct('blocks', tm, 'anchors', struct('A', runA, 'B', runB, 'D', runD), 'platform', ctx.platform, ...
                         'evaluator', w.meta.evaluator, 'seed', w.meta.seed, 'optimiser', w.meta.optimiser);
        rep = reporting_plots(so, d, 'Kind', 'sensitivity');
        save('-mat7-binary', fullfile(d, 'so_FINAL.mat'), 'so');
        fprintf('%d report files written\n', numel(rep.files));
    otherwise
        error('ENERGY025:p20_run_plan:badBlock', 'Unknown block %s (OAT, M-1, M-2, OPT, TIER2, FINAL).', what);
end
warning(ws);
fprintf('block %s done in %.0f s; folder %s\n', what, toc(t0), d);
diary off;
out = struct('dir', d, 'rep', rep);
end
