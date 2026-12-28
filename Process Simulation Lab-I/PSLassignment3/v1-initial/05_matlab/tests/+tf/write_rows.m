function write_rows(path, rows)
%TF.WRITE_ROWS  Write a benchmark comparison struct array to CSV.
fid = fopen(path, 'w');
fprintf(fid, 'ID,Quantity,Expected,Model,Unit,Tol_type,Tolerance,Abs_err,Rel_err,Status,Owner\n');
for r = rows
    fprintf(fid, '%s,"%s",%.12g,%.12g,%s,%s,%g,%.6g,%.6g,%s,%s\n', r.ID, r.quantity, r.expected, r.model, r.unit, ...
        r.tol_type, r.tol, r.abs_err, r.rel_err, r.status, r.owner);
end
fclose(fid);
end
