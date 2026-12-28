function e = effectiveness(kind, NTU, Cr, N)
%HX.EFFECTIVENESS  ε-NTU relations (Incropera, standard text): 'counter' (counterflow), '12' (one shell, 2N tube
%   passes), 'N' (N shells of type 1-2N in series).
switch kind
    case 'counter'
        if abs(1 - Cr) < 1e-9, e = NTU / (1 + NTU); else, x = exp(-NTU * (1 - Cr)); e = (1 - x) / (1 - Cr * x); end
    case '12'
        s = sqrt(1 + Cr ^ 2); x = exp(-NTU * s); e = 2 / (1 + Cr + s * (1 + x) / (1 - x));
    case 'N'
        e1 = hx.effectiveness('12', NTU / N, Cr);
        if abs(1 - Cr) < 1e-9, e = N * e1 / (1 + (N - 1) * e1);
        else, a = ((1 - e1 * Cr) / (1 - e1)) ^ N; e = (a - 1) / (a - Cr); end
end
end
