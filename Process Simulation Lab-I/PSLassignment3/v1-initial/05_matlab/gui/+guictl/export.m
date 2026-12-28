function out = export(R, what, dest)
%GUICTL.EXPORT  Reports tab / Equipment tab exports (engine reporting only).
%   out = guictl.export(R, 'report', dir)      reporting_plots(R, dir) into a NEW folder (never overwritten)
%   out = guictl.export(R, 'datasheets', dir)  datasheets only (reporting_plots writes datasheets/<tag>.md|csv)
%   out.dir, out.files, out.render_status. Figures: engine render is attempted only in MATLAB; under Octave the
%   plot data are written and tools/render_plotdata.py draws them (DR-101). Test GM-10.
d = dest; k = 1;
while exist(d, 'dir') == 7, k = k + 1; d = sprintf('%s_%d', dest, k); end
mkdir(d);
ren = exist('OCTAVE_VERSION', 'builtin') == 0;
rep = reporting_plots(R, d, 'Kind', 'run', 'Render', ren);
files = rep.files;
if strcmp(what, 'datasheets'), files = files(strncmp(files, 'datasheets/', 11)); end
out = struct('dir', d, 'files', {files}, 'render_status', rep.render_status);
end
