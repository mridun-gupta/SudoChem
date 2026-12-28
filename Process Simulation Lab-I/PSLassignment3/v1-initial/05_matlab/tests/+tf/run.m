function summary = run(tests, ctx)
%TF.RUN  Minimal test harness shared by MATLAB and GNU Octave (no matlab.unittest).
%   tests : struct array with fields name, fn (handle), category, platform ('any'|'matlab')
%   summary : struct array id, category, status, message, elapsed_s, platform
isOct = exist('OCTAVE_VERSION', 'builtin') ~= 0;
summary = struct('id', {}, 'category', {}, 'status', {}, 'message', {}, 'elapsed_s', {}, 'platform', {});
for k = 1:numel(tests)
    t = tests(k);
    s = struct('id', t.name, 'category', t.category, 'status', 'NOT RUN', ...
               'message', '', 'elapsed_s', 0, 'platform', ctx.platform);
    if strcmp(t.platform, 'matlab') && isOct
        s.message = 'MATLAB only';
    else
        t0 = tic;
        try
            t.fn();
            s.status = 'PASS';
        catch err
            s.status = 'FAIL';
            s.message = sprintf('%s: %s', err.identifier, err.message);
        end
        s.elapsed_s = toc(t0);
    end
    summary(end+1) = s; %#ok<AGROW>
    fprintf('%-8s %-24s %s\n', s.status, s.id, s.message);
end
end
