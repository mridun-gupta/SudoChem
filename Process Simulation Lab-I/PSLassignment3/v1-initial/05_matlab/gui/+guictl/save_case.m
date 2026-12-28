function file = save_case(C, file)
%GUICTL.SAVE_CASE  Write the (possibly edited) case as a case JSON accepted by input_validation and main.
%   The jsondecode keyword rename meta.xCase is written back as "case". Never overwrites: an existing file
%   name gets _2, _3 … appended. Test GM-05.
[d, n, e] = fileparts(file); if isempty(e), e = '.json'; end
base = fullfile(d, n); file = [base e]; k = 1;
while exist(file, 'file') == 2, k = k + 1; file = sprintf('%s_%d%s', base, k, e); end
txt = jsonencode(C.raw);
txt = strrep(txt, '"xCase":', '"case":');
fid = fopen(file, 'w');
if fid < 0, error('ENERGY025:guictl:writeFailed', 'Cannot write %s.', file); end
fprintf(fid, '%s', txt); fclose(fid);
end
