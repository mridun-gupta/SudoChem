function write_sweep(file, R, keys)
%SENS.WRITE_SWEEP  Write one sweep (sens.sweep result) as CSV: header row, units row, one row per point.
%   Columns: point, case, the swept keys, status, violated, every metric, then the margin of every
%   constraint (prefix m_; ≥ 0 satisfied; blank = not applicable). Numbers with %.10g.
mf = fieldnames(R.m); n = numel(R.ovr);
hdr = [{'point', 'case'}, keys, {'status', 'violated'}, mf', strcat('m_', R.con_ids)];
un = [{'-', '-'}, cellfun(@sens.metric_units, keys, 'UniformOutput', false), {'-', '-'}, ...
      cellfun(@sens.metric_units, mf', 'UniformOutput', false), repmat({'margin'}, 1, numel(R.con_ids))];
fid = fopen(file, 'w');
fprintf(fid, '%s\n', strjoin(hdr, ',')); fprintf(fid, '%s\n', strjoin(un, ','));
for i = 1:n
    c = {sprintf('%d', i), R.case};
    for k = 1:numel(keys)
        if isfield(R.ovr{i}, keys{k}), c{end + 1} = val(R.ovr{i}.(keys{k})); else, c{end + 1} = 'base'; end %#ok<AGROW>
    end
    c{end + 1} = R.status{i}; c{end + 1} = ['"' strrep(R.violated{i}, '"', '''') '"'];
    for k = 1:numel(mf), c{end + 1} = val(R.m(i).(mf{k})); end %#ok<AGROW>
    for k = 1:numel(R.con_ids), c{end + 1} = val(R.margin(i, k)); end %#ok<AGROW>
    fprintf(fid, '%s\n', strjoin(c, ','));
end
fclose(fid);
end

function s = val(v)
if ischar(v), s = v; elseif isempty(v) || isnan(v), s = ''; else, s = sprintf('%.10g', v); end
end
