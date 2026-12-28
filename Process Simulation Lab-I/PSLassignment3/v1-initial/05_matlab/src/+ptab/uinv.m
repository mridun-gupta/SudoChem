function x = uinv(t, col, yv)
%PTAB.UINV  Inverse of a monotonic increasing column of a uniform table: x such that y_col(x) = yv
%   (linear between nodes; the same rule as np.interp(yv, y, x) in the Python reference).
%   Out of range -> ENERGY025:property_models:outOfRange.
y = t.y(:, col);
n = t.n;
if yv < y(1) || yv > y(n) || yv ~= yv
    error('ENERGY025:property_models:outOfRange', '%s (inverse, col %d): value %.10g outside [%.10g, %.10g].', ...
        t.name, col, yv, y(1), y(n));
end
i = floor((yv - y(1)) / (y(n) - y(1)) * (n - 1)) + 1;   % guess (1-based segment start)
if i > n - 1, i = n - 1; end
if i < 1, i = 1; end
while i > 1 && y(i) > yv
    i = i - 1;
end
while i < n - 1 && y(i + 1) < yv
    i = i + 1;
end
x = t.x0 + t.dx * ((i - 1) + (yv - y(i)) / (y(i + 1) - y(i)));
end
