function k = pk601(cy, AX, RU, T0)
%AUXEQ.PK601  N2 package (Base): admission rate per period from the cycle (kg/h), design rate
%   max(PK601_min, factor·peak); isothermal booster work W_iso = ṅ R T0 ln(p_out/p_in) (screening).
names = {cy.per.name}; rates = struct();
for i = 1:numel(cy.per)
    rates.(names{i}) = cy.per(i).acc.m_U601 / (diff(cy.per(i).t) / 3600);
end
pk = max(cellfun(@(n) rates.(n), names));
des = max(AX.PK601_min * 3600, AX.PK601_factor * pk);            % kg/h (PK601_min is SI kg/s)
n = des / 3600 / (AX.M_N2 / 1000);
W = n * RU * T0 * log(AX.PK601_p_out / AX.PK601_p_in);
k = struct('rates_kg_h', rates, 'peak_kg_h', pk, 'design_kg_h', des, 'day_kg', cy.acc.m_U601, 'W_iso', W, 'W_est', W / AX.PK601_eta);
end
