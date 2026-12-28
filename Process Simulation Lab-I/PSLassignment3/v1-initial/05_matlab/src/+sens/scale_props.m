function props = scale_props(props, cp_s, rho_s, kins_s, conf)
%SENS.SCALE_PROPS  Apply S-06 / M-1 property multipliers to the property handles (sensitivity only).
%   T66 (Alt configurations): SRC-03 table columns ρ (col 2), cp (col 3) and h (col 7, scaled with cp so that
%   Δh = ∫cp dT stays consistent) are multiplied and the table handles rebuilt; props.t66.rho is wrapped.
%   Insulation conductivity props.ins.k is multiplied by kins_s (U-48). Viscosity is scaled in the hydraulic
%   layer (hydraulics.fluid via H.scale). Water (Base) is never perturbed (IAPWS-95, S-06 NOT APPLICABLE).
if kins_s ~= 1
    k0 = props.ins.k; props.ins.k = @(T) kins_s * k0(T);
end
if strcmp(conf, 'Base') || (cp_s == 1 && rho_s == 1), return; end
S3 = props.t66s.rows;
S3(:, 2) = S3(:, 2) * rho_s; S3(:, 3) = S3(:, 3) * cp_s; S3(:, 7) = S3(:, 7) * cp_s;
props.t66s.rows = S3;
props.t66s.h = @(T) ptab.plin(S3(:, 1), S3(:, 7), T, 'T66 h (SRC-03 rows, scaled)', S3(1, 1), S3(end, 1), 'linear');
props.t66s.rho = @(T) ptab.plin(S3(:, 1), S3(:, 2), T, 'T66 rho (SRC-03 rows, scaled)', S3(1, 1), S3(end, 1), 'linear');
props.t66s.cp = @(T) ptab.plin(S3(:, 1), S3(:, 3), T, 'T66 cp (SRC-03 rows, scaled)', S3(1, 1), S3(end, 1), 'linear');
if rho_s ~= 1
    r0 = props.t66.rho; props.t66.rho = @(T) rho_s * r0(T);
end
end
