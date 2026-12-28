function C = load_case(src, ctx)
%GUICTL.LOAD_CASE  Load a case for the GUI: decoded file + engine validation (input_validation) + field list.
%   C = guictl.load_case('A' | 'case_B.json' | path | raw struct, ctx)
%   C.raw (decoded case JSON), C.file ('' for an edited struct), C.case_id, C.cfg/C.vrep (input_validation),
%   C.fields (guictl.fields), C.dirty (false), C.ok, C.msg. Validation errors are returned in C.ok/C.msg (the
%   GUI shows them), not thrown. Engine: input_validation only. Test GM-02.
C = struct('raw', [], 'file', '', 'case_id', '', 'cfg', [], 'vrep', [], 'fields', [], 'dirty', false, 'ok', false, 'msg', '');
if ischar(src)
    if any(strcmp(src, {'A', 'B', 'C', 'D'})), src = ['case_' src '.json']; end
    C.file = io.find_input(src, 'config', ctx);
    C.raw = io.read_json(C.file);
else
    C.raw = src;
end
C.case_id = C.raw.meta.xCase;
C = guictl.revalidate(C, ctx);
end
