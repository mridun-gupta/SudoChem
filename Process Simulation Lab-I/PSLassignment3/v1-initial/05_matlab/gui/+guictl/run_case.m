function [R, msg] = run_case(C, ctx, varargin)
%GUICTL.RUN_CASE  Run the engine for the GUI: main() on the case file (unedited) or on the edited struct.
%   [R, msg] = guictl.run_case(C, ctx, 'Write', true, 'LogLevel', 'WARN')  → R = main results, msg = status line.
%   The GUI never calls an engine module other than through main (and input_validation via load/set_field).
%   Errors are caught and returned in R.meta.status = 'FAILED:<id>' with msg (the run folder manifest keeps
%   them too). Test GM-07 (unedited Case A reproduces the official run).
op = struct('Write', true, 'LogLevel', 'WARN', 'Render', false, 'OutRoot', '');
for k = 1:2:numel(varargin), op.(varargin{k}) = varargin{k + 1}; end
if ~C.ok
    R = struct('meta', struct('status', 'FAILED:ENERGY025:guictl:invalidCase')); msg = ['Not run: case invalid — ' C.msg]; return;
end
if C.dirty || isempty(C.file), src = C.raw; else, src = C.file; end
try
    R = main(src, 'Ctx', ctx, 'Write', op.Write, 'LogLevel', op.LogLevel, 'Render', op.Render, 'OutRoot', op.OutRoot);
    msg = guictl.status_lines(R); msg = msg{1};
catch err
    R = struct('meta', struct('status', ['FAILED:' err.identifier], 'error', err.message)); msg = sprintf('FAILED %s: %s', err.identifier, err.message);
end
end
