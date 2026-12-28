function [p, t] = prcc(X, y)
%SENS.PRCC  Partial rank correlation coefficients of output y on each column of X (Saltelli et al. 2004).
%   Ranks of X and y (sens.rank_ties); for input i the ranks of x_i and y are regressed (least squares, with
%   intercept) on the ranks of all other inputs and p(i) is the Pearson correlation of the two residuals.
%   t(i) = p sqrt((N − 2 − m)/(1 − p²)) with m = k − 1 (significance statistic). Rows with NaN y are dropped;
%   a constant column gives p = NaN. Test TS-PRCC-01: y = 2 x1 − x2 + 0·x3 → p1 ≈ 1, p2 ≈ −1, |p3| small.
ok = ~isnan(y) & all(~isnan(X), 2);
X = X(ok, :); y = y(ok); [N, k] = size(X);
R = sens.rank_ties(X); ry = sens.rank_ties(y(:));
p = NaN(1, k); t = NaN(1, k);
for i = 1:k
    if numel(unique(X(:, i))) < 2 || numel(unique(y)) < 2, continue; end
    Z = [ones(N, 1) R(:, [1:i - 1, i + 1:k])];
    ex = R(:, i) - Z * (Z \ R(:, i)); ey = ry - Z * (Z \ ry);
    d = sqrt(sum(ex .^ 2) * sum(ey .^ 2));
    if d > 0
        p(i) = sum(ex .* ey) / d;
        t(i) = p(i) * sqrt((N - 2 - (k - 1)) / max(1 - p(i) ^ 2, eps));
    end
end
end
