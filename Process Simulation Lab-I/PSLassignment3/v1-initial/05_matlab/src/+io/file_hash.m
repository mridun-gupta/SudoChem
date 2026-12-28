function h = file_hash(path)
%IO.FILE_HASH  SHA-256 of a file as lowercase hex (Octave: hash(); MATLAB: Java MessageDigest).
% ERRORS  ENERGY025:io:notFound
fid = fopen(path, 'r');
if fid < 0
    error('ENERGY025:io:notFound', 'Cannot open %s for hashing.', path);
end
bytes = fread(fid, Inf, '*uint8');
fclose(fid);
if exist('OCTAVE_VERSION', 'builtin') ~= 0
    h = hash('sha256', char(bytes(:).'));
else
    md = java.security.MessageDigest.getInstance('SHA-256');
    md.update(bytes);
    d = typecast(md.digest(), 'uint8');
    h = lower(reshape(dec2hex(d, 2).', 1, []));
end
end
