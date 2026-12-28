function tests = test_regression(ctx)
%TEST_REGRESSION  Benchmark regression for the P18 modules (energy_balance, material_balance,
%   entropy_exergy): every expected_outputs.csv row mapped to these modules in config/benchmark_map.csv,
%   for Cases A, B, C, D (70 rows). Comparison rule and tolerances as frozen in P16 (README).
%   Writes regression_<case>.csv into the test-run folder. Category 'regression'.
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
for c = 'ABCD'
    tests(end + 1) = struct('name', ['RG-' c '-P18'], 'fn', @() t_case(c, ctx), 'category', 'regression', 'platform', 'any'); %#ok<AGROW>
end
end

function t_case(c, ctx)
r = tf.get_case(c, ctx);
rows = tf.compare_benchmarks(c, r, ctx, {'energy_balance', 'material_balance', 'entropy_exergy'});
if isfield(ctx, 'testOut')
    tf.write_rows(fullfile(ctx.testOut, sprintf('regression_%s.csv', c)), rows);
end
nf = sum(strcmp({rows.status}, 'FAIL'));
tf.assert_true(~isempty(rows), sprintf('no benchmark rows for case %s', c));
if nf > 0
    bad = rows(strcmp({rows.status}, 'FAIL'));
    error('ENERGY025:tf:benchmarkFail', 'case %s: %d of %d rows FAIL (first: %s model %.8g expected %.8g)', ...
        c, nf, numel(rows), bad(1).ID, bad(1).model, bad(1).expected);
end
fprintf('    case %s: %d/%d rows PASS (cycles %d, gas-iteration non-convergences %d)\n', c, numel(rows), numel(rows), ...
    r.eb.n_cycles, r.eb.n_unconv);
end
