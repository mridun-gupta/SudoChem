function assert_error(fn, expectedId)
%TF.ASSERT_ERROR  Pass if fn() throws an error whose identifier equals expectedId.
try
    fn();
catch err
    if ~strcmp(err.identifier, expectedId)
        error('ENERGY025:tf:wrongError', 'Expected %s, got %s (%s)', ...
            expectedId, err.identifier, err.message);
    end
    return;
end
error('ENERGY025:tf:noError', 'Expected error %s, but no error was thrown.', expectedId);
end
