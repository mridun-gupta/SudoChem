function [india, towler, lf] = lf_cal(CM, v)
%COST.LF_CAL  Market-calibrated location factor (CALC-14 Crosscheck): Indian bottom-up cost of the reference
%   TK-101 vessel (plate + wastage, dished ends, fabrication × PV multiplier, × overhead) divided by the Towler
%   PV-vertical correlation cost of the same shell+heads mass converted at CEPCI26/CEPCI10 and FX.
%   The reference vessel is the CALC-07 Base TK-101 for every case (as CALC-14).
K = CM.constants; x = struct();
for i = 1:numel(CM.crosscheck), x.(CM.crosscheck(i).id) = CM.crosscheck(i).value; end
shell = pi * K.ref_vessel_D * K.ref_vessel_L * K.ref_vessel_t_shell * K.rho_steel;
heads = 2 * K.head_area_factor * K.ref_vessel_D ^ 2 * K.ref_vessel_t_head * K.rho_steel;
india = (shell * x.PLATE * x.WAST + heads * x.ENDS + (shell + heads) * x.FAB * x.PVF) * x.OH;
c = corr(CM, 'PV vertical CS');
towler = (c.a + c.b * (shell + heads) ^ c.n) * v.CEPCI26 / v.CEPCI10 * v.FX;
lf = india / towler;
end

function c = corr(CM, name)
c = CM.correlations(strcmp({CM.correlations.name}, name));
end
