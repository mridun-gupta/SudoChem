function C = revalidate(C, ctx)
%GUICTL.REVALIDATE  Run input_validation on C.raw and refresh C.cfg, C.vrep, C.fields, C.ok, C.msg.
ws = warning('off', 'ENERGY025:input_validation:assumedData');
try
    [C.cfg, C.vrep] = input_validation(C.raw, ctx);
    C.ok = true; C.msg = sprintf('Case %s valid: %d fields, %d ASSUMED-ILLUSTRATIVE', C.case_id, C.vrep.n_fields, size(C.vrep.assumed, 1));
catch err
    C.ok = false; C.msg = sprintf('%s: %s', err.identifier, err.message);
end
warning(ws);
C.fields = guictl.fields(C.raw);
end
