function r = rank_ties(x)
%SENS.RANK_TIES  Ranks 1..n of the column vector(s) x with ties given their average rank.
%   Used for PRCC (rank transform) and for the scenario ranking tables. NaN values get rank NaN.
%   Test TS-RK-01: rank_ties([10 20 20 5]') = [2 3.5 3.5 1]'.
if isrow(x), x = x(:); end
r = NaN(size(x));
for j = 1:size(x, 2)
    v = x(:, j); ok = ~isnan(v); vv = v(ok); n = numel(vv);
    [s, idx] = sort(vv); rr = zeros(n, 1); i = 1;
    while i <= n
        k = i;
        while k < n && s(k + 1) == s(i), k = k + 1; end
        rr(idx(i:k)) = (i + k) / 2; i = k + 1;
    end
    col = NaN(size(v)); col(ok) = rr; r(:, j) = col;
end
end
