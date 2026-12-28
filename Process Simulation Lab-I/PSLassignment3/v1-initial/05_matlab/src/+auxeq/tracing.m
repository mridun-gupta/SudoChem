function t = tracing(HL, props, OD, L_traced)
%AUXEQ.TRACING  Electric heat tracing of oil lines (CALC-08 §5, A-084): maintain T_maint at the design-minimum
%   ambient and wind on the reference pipe (NPS 4, insulation pipe_t_ins); q = SF × surface loss per metre.
p = struct('name', 'pipe', 'geo', 'cyl', 'kind', 'hcyl', 'Do', OD, 'L', 1, 'Ln', NaN, 'A', NaN, 'Lf', NaN);
r = thermal.surface(HL.T_maint, HL.T_amb_min, p, HL.pipe_t_ins, HL.wind, HL, props);
q = r.Q * HL.tracing_SF;
t = struct('q_W_per_m', q, 'L_m', L_traced, 'P_W', q * L_traced, 'T_maint', HL.T_maint, 'T_amb', HL.T_amb_min);
end
