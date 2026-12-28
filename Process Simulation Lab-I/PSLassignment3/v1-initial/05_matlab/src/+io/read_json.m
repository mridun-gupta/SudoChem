function s = read_json(path)
%IO.READ_JSON  Read a JSON file into a struct (jsondecode; MATLAB R2016b+, Octave 7+).
% ERRORS  ENERGY025:io:notFound (file missing), ENERGY025:io:badJson (decode failure)
if exist(path, 'file') ~= 2
    error('ENERGY025:io:notFound', 'JSON file not found: %s', path);
end
try
    s = jsondecode(fileread(path));
catch err
    error('ENERGY025:io:badJson', 'Cannot decode %s: %s', path, err.message);
end
end
