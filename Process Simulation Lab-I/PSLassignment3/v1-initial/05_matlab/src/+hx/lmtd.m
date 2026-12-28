function L = lmtd(dT1, dT2)
%HX.LMTD  Log-mean temperature difference with the removable singularity ΔT1 = ΔT2 handled (LT-10).
%   Requires ΔT1, ΔT2 > 0 (no temperature cross).
if ~(dT1 > 0 && dT2 > 0)
    error('ENERGY025:equipment_sizing:tempCross', 'LMTD: temperature cross (ΔT1 = %.4g K, ΔT2 = %.4g K).', dT1, dT2);
end
if abs(dT1 - dT2) <= 1e-9 * max(dT1, dT2), L = 0.5 * (dT1 + dT2); else, L = (dT1 - dT2) / log(dT1 / dT2); end
end
