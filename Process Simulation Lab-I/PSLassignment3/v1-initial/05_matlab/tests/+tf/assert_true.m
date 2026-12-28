function assert_true(cond, msg)
%TF.ASSERT_TRUE  Pass if cond is true; otherwise raise ENERGY025:tf:assertFailed with msg.
if nargin < 2, msg = 'condition false'; end
if ~(islogical(cond) || isnumeric(cond)) || ~all(cond(:))
    error('ENERGY025:tf:assertFailed', '%s', msg);
end
end
