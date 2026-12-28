function out = pump_eval(H, which, Tover)
%HYDRAULICS.PUMP_EVAL  Pump duty at min/normal/max flow (P16 consistent engine pump_eval):
%   H_k = Δp_k/(ρ_s g) with ρ_s at the suction temperature (or Tover); rated head H_r = head_margin·H_max at
%   Q_r = Q_max; shaft power P_sh = ρ g Q_r H_r/η_p; minimum IEC motor ≥ SF·P_sh; electrical input at normal
%   flow P_in = ρ g Q_n H_n/(η_p η_m); NPSHa = (p_suction − p_v)/(ρ g) + v_s²/(2g) with v_s in the pump suction
%   nozzle (NPS 4 Base, 5 Alt). Velocities, minimum Re and regimes are reported per flow case.
if nargin < 3, Tover = []; end
g = 9.80665; hy = H.hy; cs = {'min', 'normal', 'max'};
C = struct();
for k = 1:3, C.(cs{k}) = hydraulics.circuit(H, which, cs{k}, Tover); end
Ts = C.normal.T_suct; if ~isempty(Tover), Ts = Tover; end
rho_s = hydraulics.fluid(H, C.normal.fluid, Ts);
out = struct('which', which, 'rho_s', rho_s, 'T_suct', Ts, 'Tover', Tover);
for k = 1:3
    c = C.(cs{k});
    out.dp.(cs{k}) = c.dp_pump; out.H.(cs{k}) = c.dp_pump / (rho_s * g); out.m.(cs{k}) = c.m;
    out.Qv.(cs{k}) = c.m / rho_s;
    out.fric.(cs{k}) = c.fric; out.equip.(cs{k}) = c.equip; out.static.(cs{k}) = c.static;
    out.vmax_s.(cs{k}) = c.vmax_s; out.vmax_d.(cs{k}) = c.vmax_d; out.Re_min.(cs{k}) = c.Re_min;
    out.regimes.(cs{k}) = c.regimes;
    if strcmp(H.conf, 'Base'), nps = hy.npsh_nps_base; else, nps = hy.npsh_nps_alt; end
    IDs = hydraulics.pipe_dims(H.HN, nps);
    vS = c.m / rho_s / (pi * IDs ^ 2 / 4);
    out.NPSHa.(cs{k}) = (c.p_suction - hydraulics.pv(H, c.fluid, Ts)) / (rho_s * g) + vS ^ 2 / (2 * g);
end
out.circuits = C;
out.H_r = hy.head_margin * out.H.max; out.Q_r = out.Qv.max;
[~, out.P_shaft] = hydraulics.pump_power(rho_s * g * out.H_r, out.Q_r, hy.eta_pump);
out.motor_min = iec_select(hy.IEC, hy.SF * out.P_shaft);
[~, Psn] = hydraulics.pump_power(rho_s * g * out.H.normal, out.Qv.normal, hy.eta_pump); out.P_in_normal = Psn / hy.eta_motor;
out.NPSHa_min = min([out.NPSHa.min out.NPSHa.normal out.NPSHa.max]);
out.NPSH_margin = out.NPSHa_min - hy.NPSH3;
out.npsh_ok = out.NPSHa_min >= hy.NPSH3;
out.v_ok = out.vmax_s.max <= hy.v_suction_max + 1e-12 && out.vmax_d.max <= hy.v_discharge_max + 1e-12;
end

function P = iec_select(IEC, P_req)
i = find(IEC >= P_req * (1 - 1e-12), 1);
if isempty(i)
    error('ENERGY025:equipment_sizing:motorRange', 'Required motor %.3g W exceeds the IEC list.', P_req);
end
P = IEC(i);
end
