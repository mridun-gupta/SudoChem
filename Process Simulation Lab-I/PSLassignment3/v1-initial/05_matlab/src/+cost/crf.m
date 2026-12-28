function c = crf(i, n)
%COST.CRF  Capital recovery factor i(1+i)^n/((1+i)^n − 1) (EQ-C08); limit i → 0 gives 1/n.
if abs(i) < 1e-12, c = 1 / n; else, c = i * (1 + i) ^ n / ((1 + i) ^ n - 1); end
end
