function y = ui(t, x)
%PTAB.UI  Linear interpolation in a uniform-grid table (scalar x, all columns at once).
%   t.x0, t.dx, t.n (grid), t.y (n x k), t.name.  Out of [x0, x0+(n-1)dx] ->
%   ENERGY025:property_models:outOfRange (no silent clamping; P17 §1.6).
u = (x - t.x0) / t.dx;
i = floor(u);
if i < 0 || u > t.n - 1 || x ~= x
    error('ENERGY025:property_models:outOfRange', '%s: x = %.6g outside table range [%.6g, %.6g].', ...
        t.name, x, t.x0, t.x0 + (t.n - 1) * t.dx);
end
if i >= t.n - 1, i = t.n - 2; end
f = u - i;
y = t.y(i + 1, :) * (1 - f) + t.y(i + 2, :) * f;
end
