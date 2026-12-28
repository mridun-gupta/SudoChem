function [rho, mu, src] = fluid(H, name, T)
%HYDRAULICS.FLUID  Density and viscosity for the hydraulic calculations (CALC-09 props()). T in K.
%   water: IAPWS-95 tables at p_ref_water (23.2 bar a) — rho from props.water.state, mu from props.water.transport.
%   oil  : SRC-03 rows — rho linear in T (incl. the 27 °C row); mu ln mu–1/T between rows for T ≥ T_mu_switch
%          (149 °C); below it CoolProp INCOMP::T66 table (props.t66s.mu_low, ±6 %, flagged in CALC-09).
p = H.hy.p_ref_water; P = H.props;
switch name
    case 'water'
        x = P.water.state(T, p); y = P.water.transport(T, p);
        rho = x(1); mu = y(2); src = 'IAPWS-95 (table)';
    case 'oil'
        S = P.t66s.rows;
        rho = ptab.plin(S(:, 1), S(:, 2), T, 'T66 rho', S(1, 1), S(end, 1), 'linear');
        if T >= H.hy.T_mu_switch
            mu = ptab.plin(S(:, 1), S(:, 5), T, 'T66 mu', S(1, 1), S(end, 1), 'lny_invx'); src = 'SRC-03 table';
        else
            mu = P.t66s.mu_low(T); src = 'CoolProp INCOMP::T66 (T < 149 °C, ±6 %)';
        end
    otherwise
        error('ENERGY025:equipment_sizing:badFluid', 'Unknown fluid %s.', name);
end
if isfield(H, 'scale')                                   % P20 sensitivity (S-06/M-1): property multipliers
    mu = mu * H.scale.mu;
    if strcmp(name, 'oil'), rho = rho * H.scale.rho; end
end
end
