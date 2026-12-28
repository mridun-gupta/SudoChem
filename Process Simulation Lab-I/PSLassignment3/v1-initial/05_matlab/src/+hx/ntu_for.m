function ntu = ntu_for(eps, f)
%HX.NTU_FOR  Invert ε(NTU) by bisection on [1e-4, 60] (200 halvings). Returns NaN if ε is unattainable.
lo = 1e-4; hi = 60;
if f(hi) < eps, ntu = NaN; return; end
for k = 1:200
    mid = 0.5 * (lo + hi);
    if f(mid) < eps, lo = mid; else, hi = mid; end
end
ntu = 0.5 * (lo + hi);
end
