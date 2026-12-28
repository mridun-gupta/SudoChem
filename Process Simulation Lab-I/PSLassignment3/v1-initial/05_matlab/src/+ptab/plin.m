function y = plin(X, Y, x, name, xlo, xhi, mode)
%PTAB.PLIN  Piecewise-linear interpolation through data nodes (X ascending), vectorised in x.
%   mode 'linear'  : y linear in x between nodes
%   mode 'lny_invx': ln(y) linear in 1/x  (viscosity, vapour pressure; PR-T05)
%   Range rule: nodes span [X(1), X(end)]. Calls within [xlo, xhi] but outside the nodes are
%   extrapolated with the end segment (only where the property register allows it, e.g. T66 cp/rho
%   from 300.15 K down to T0); anything outside [xlo, xhi] -> ENERGY025:property_models:outOfRange.
if nargin < 7, mode = 'linear'; end
if any(x(:) < xlo | x(:) > xhi | x(:) ~= x(:))
    bad = x(x < xlo | x > xhi | x ~= x);
    error('ENERGY025:property_models:outOfRange', '%s: x = %.6g outside allowed range [%.6g, %.6g].', name, bad(1), xlo, xhi);
end
X = X(:); Y = Y(:);
switch mode
    case 'linear'
        xs = X; ys = Y; xq = x;
    case 'lny_invx'
        xs = flipud(1 ./ X); ys = flipud(log(Y)); xq = 1 ./ x;
end
n = numel(xs);
y = zeros(size(x));
for k = 1:numel(xq)
    i = find(xs <= xq(k), 1, 'last');
    if isempty(i), i = 1; end
    if i >= n, i = n - 1; end
    y(k) = ys(i) + (ys(i + 1) - ys(i)) / (xs(i + 1) - xs(i)) * (xq(k) - xs(i));
end
if strcmp(mode, 'lny_invx'), y = exp(y); end
end
