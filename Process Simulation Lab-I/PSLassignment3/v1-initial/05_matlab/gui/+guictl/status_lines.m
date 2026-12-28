function L = status_lines(R)
%GUICTL.STATUS_LINES  Status-bar text from a main() result: status, convergence, warnings, validation verdict.
%   L{1} one-line summary; L{2..} details. Always ends with the PRELIMINARY / not-validated notice (SR-6).
m = R.meta; L = {};
s = sprintf('Run %s: %s', getf(m, 'run_id', '(loaded)'), m.status);
if isfield(R, 'vr') && ~isempty(R.vr) && isstruct(R.vr), s = sprintf('%s | validation_checks %s (%d/%d)', s, R.vr.summary.verdict, R.vr.summary.n_pass, R.vr.summary.n); end
L{1} = s;
if isfield(m, 'convergence') && isfield(m.convergence, 'cycle')
    c = m.convergence.cycle;
    for k = 1:numel(c)
        L{end + 1} = sprintf('cycle pass %d: converged %d, steps at it_max %g, E-201 dP %.3f kPa', c(k).pass, c(k).converged, c(k).n_unconv, c(k).dP_storage / 1e3); %#ok<AGROW>
    end
end
if isfield(m, 'convergence') && isfield(m.convergence, 'hx_dP_change_Pa')
    L{end + 1} = sprintf('E-201 fixed point |change| %.1f Pa (tolerance 100 Pa)', m.convergence.hx_dP_change_Pa);
end
if isfield(m, 'warnings'), w = m.warnings; if ischar(w), w = {w}; end, for k = 1:numel(w), L{end + 1} = ['WARNING ' w{k}]; end, end %#ok<AGROW>
if isfield(m, 'error'), L{end + 1} = ['ERROR ' m.error]; end
L{end + 1} = 'PRELIMINARY ACADEMIC MODEL — results are verified against the stated equations only, NOT validated against plant data (SR-6).';
end

function v = getf(s, f, d)
if isfield(s, f), v = s.(f); else, v = d; end
end
