function pr = fprops(props, fl, T, p)
%HX.FPROPS  Fluid properties for heat-exchanger rating (CALC-11): water IAPWS-95 tables at (T, p);
%   Therminol 66 SRC-03 rows (rho, cp, k linear in T; mu ln mu vs 1/T over all rows). T in K, p in Pa.
if strcmp(fl, 'water')
    x = props.water.state(T, p); y = props.water.transport(T, p);
    pr = struct('rho', x(1), 'cp', y(1), 'k', y(3), 'mu', y(2));
else
    S = props.t66s.rows;
    li = @(c) ptab.plin(S(:, 1), S(:, c), T, 'T66 (HX)', S(1, 1), S(end, 1), 'linear');
    pr = struct('rho', li(2), 'cp', li(3), 'k', li(4), 'mu', ptab.plin(S(:, 1), S(:, 5), T, 'T66 mu (HX)', S(1, 1), S(end, 1), 'lny_invx'));
end
end
