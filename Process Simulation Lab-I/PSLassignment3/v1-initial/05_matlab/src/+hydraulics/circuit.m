function c = circuit(H, which, flowcase, Tover)
%HYDRAULICS.CIRCUIT  Hydraulic evaluation of one circuit (CALC-09 circuit(), P16 consistent engine).
%   which: 'P-201' (discharge), 'P-101' (Alt-1 charge pump) or 'Charge'. flowcase: 'min'|'normal'|'max' or a number
%   (case_min / 1 / case_max × design flow). Tover: [] or a temperature [K] applied to every line, the bed/register
%   and the HX viscosity correction (cold-restart cases, CALC-09 §6).
%   Equipment ΔP: HX-D storage side = H.dp_hx_n·(ṁ/ṁ_n)²·(μ/μ_ref)^0.2 (H.dp_hx_n from the HX design, or the A-088
%   allowance on the first pass); strainer dp_strainer·(ṁ/ṁ_n)²; diffusers K ρv²/2 on the nozzle; packed bed by
%   Ergun; Alt-2 tube register f L/D + K. Static = line Δz terms + vessel-internal column.
%   p_suction: absolute pressure at the pump suction (for NPSHa) — referenced to the vessel ullage pressure
%   (Base p_op) or the N2 blanket (Alt), i.e. VESSEL pressure; everything else here is LINE ΔP (SR-4).
% OUTPUT c: rows (struct array seg/r), m, fric, static_lines, eq (names/values), equip, static_vessel,
%   static, p_end_minus_start, p_suction, T_suct, fluid, bed/register diagnostics
if nargin < 4, Tover = []; end
g = 9.80665; hy = H.hy;
if strcmp(which, 'P-201'), mn = H.flow.dis; else, mn = H.flow.ch; end
if isnumeric(flowcase), fc = flowcase; flowcase = sprintf('%.3g', fc); else
switch flowcase
    case 'min', fc = hy.case_min;
    case 'normal', fc = 1;
    case 'max', fc = hy.case_max;
    otherwise, error('ENERGY025:equipment_sizing:badCase', 'flow case %s', flowcase);
end
end
m = mn * fc; r2 = (m / mn) ^ 2;
idx = find(cellfun(@(x) ~isempty(strfind(x, which)), {H.segs.circuit}));
rows = struct('tag', {}, 'service', {}, 'r', {});
fr = 0; st = 0;
for i = idx
    s = H.segs(i);
    if isempty(Tover), T = s.T; else, T = Tover; end
    r = hydraulics.seg_dp(H, s, m, T);
    rows(end + 1) = struct('tag', s.tag, 'service', s.service, 'r', r); %#ok<AGROW>
    fr = fr + r.dpf + r.dpm; st = st + r.dps;
end
c = struct('which', which, 'case', flowcase, 'rows', rows, 'm', m, 'mn', mn, 'fric', fr, 'static_lines', st, ...
           'p_end_minus_start', 0, 'p_suction', NaN, 'T_suct', NaN, 'fluid', '', 'static_vessel', 0);
eqn = {}; eqv = [];
sel = @(tags) rows(ismember({rows.tag}, tags));
sumf = @(R) sum(arrayfun(@(x) x.r.dpf + x.r.dpm, R));
sums = @(R) sum(arrayfun(@(x) x.r.dps, R));
P_blk = hy.p_atm + H.EB.vessel_alt1.p_blanket_g;
Tp = @(T) pick(Tover, T);
switch [H.conf '|' which]
    case 'Base|P-201'
        B = H.EB.vessel_base;
        rh = hydraulics.fluid(H, 'water', B.T_hot); rc = hydraulics.fluid(H, 'water', B.T_cold); rv = 0.5 * (rh + rc);
        d1 = diffuser(H, rh, m / H.st.N, hy.diffuser_nps_base); d2 = diffuser(H, rc, m / H.st.N, hy.diffuser_nps_base);
        hx = H.dp_hx_n * r2; stn = hy.dp_strainer * r2;
        eqn = {'Top diffuser (exit to line), K on nozzle', 'Bottom diffuser (entry to vessel)', 'HX-D storage side', 'Suction strainer'};
        eqv = [d1 d2 hx stn];
        c.static_vessel = rv * g * (H.z.z_top_b - H.z.z_bot_b);
        su = sel({'L-201', 'L-202'});
        c.p_suction = H.st.p_op - sums(su) - sumf(su) - d1 - hx - stn;
        c.T_suct = B.T_cold; c.fluid = 'water';
    case 'Base|Charge'
        B = H.EB.vessel_base;
        rh = hydraulics.fluid(H, 'water', B.T_hot); rc = hydraulics.fluid(H, 'water', B.T_cold); rv = 0.5 * (rh + rc);
        d1 = diffuser(H, rh, m / H.st.N, hy.diffuser_nps_base); d2 = diffuser(H, rc, m / H.st.N, hy.diffuser_nps_base);
        eqn = {'Top diffuser (entry)', 'Bottom diffuser (exit)'}; eqv = [d1 d2];
        c.static_vessel = rv * g * (H.z.z_bot_b - H.z.z_top_b); c.fluid = 'water';
    case 'Alt-1|P-201'
        A = H.EB.vessel_alt1;
        rh = hydraulics.fluid(H, 'oil', A.T_hot); rc = hydraulics.fluid(H, 'oil', A.T_cold); rv = 0.5 * (rh + rc);
        [bed, u, Rep] = ergun(H, m, Tp(hy.bed_T));
        dtop = diffuser(H, rh, m, hy.diffuser_nps_alt1); dbot = diffuser(H, rc, m, hy.diffuser_nps_alt1);
        mu_r = mu_ratio(H, Tp(hy.T_hot_ref));
        hx = H.dp_hx_n * r2 * mu_r ^ 0.2; stn = hy.dp_strainer * r2;
        eqn = {'Bottom distributor', 'Packed bed (Ergun)', 'Top distributor', 'HX-D oil side', 'Suction strainer'};
        eqv = [dbot bed dtop hx stn];
        c.static_vessel = rv * g * (H.z.z_surf1 - H.z.z_botd1) + rh * g * (H.z.z_topd1 - H.z.z_surf1);
        su = sel({'L-201', 'L-202'});
        c.p_suction = P_blk + rh * g * (H.z.z_surf1 - H.z.z_topd1) - sums(su) - sumf(su) - dtop - hx - stn;
        c.T_suct = A.T_cold; c.fluid = 'oil'; c.bed = struct('dp', bed, 'u', u, 'Re_p', Rep);
    case 'Alt-1|P-101'
        A = H.EB.vessel_alt1;
        rh = hydraulics.fluid(H, 'oil', A.T_hot); rc = hydraulics.fluid(H, 'oil', A.T_cold); rv = 0.5 * (rh + rc);
        [bed, u, Rep] = ergun(H, m, hy.bed_T);          % CALC-09 keeps the bed at its mean temperature here
        dbot = diffuser(H, rc, m, hy.diffuser_nps_alt1); stn = hy.dp_strainer * r2;
        eqn = {'Packed bed (downflow, Ergun)', 'Bottom distributor', 'Suction strainer'}; eqv = [bed dbot stn];
        c.static_vessel = rv * g * (H.z.z_botd1 - H.z.z_surf1);
        su = sel({'L-102'});
        c.p_suction = P_blk + rv * g * (H.z.z_surf1 - H.z.z_botd1) - bed - dbot - stn - sums(su) - sumf(su);
        c.p_end_minus_start = (hy.p_S102_g + hy.p_atm) - P_blk;
        c.T_suct = A.T_cold; c.fluid = 'oil'; c.bed = struct('dp', bed, 'u', u, 'Re_p', Rep);
    case 'Alt-1|Charge'
        A = H.EB.vessel_alt1;
        rh = hydraulics.fluid(H, 'oil', A.T_hot);
        eqn = {'Top distributor (entry)'}; eqv = diffuser(H, rh, m, hy.diffuser_nps_alt1); c.fluid = 'oil';
    case 'Alt-2|P-201'
        A = H.EB.vessel_alt2;
        [reg, v, Re, rgm] = register(H, m, Tp(hy.bed_T));
        mu_r = mu_ratio(H, Tp(hy.T_hot_ref));
        hx = H.dp_hx_n * r2 * mu_r ^ 0.2; stn = hy.dp_strainer * r2;
        eqn = {'Tube register', 'Module headers', 'HX-D oil side', 'Suction strainer'};
        eqv = [reg hy.dp_headers_alt2 * r2 hx stn];
        rc = hydraulics.fluid(H, 'oil', A.T_cold);
        c.p_suction = P_blk + rc * g * (hy.z_tk302 - hy.z_pump) - stn - hy.dp_tk302_conn;
        c.T_suct = A.T_cold; c.fluid = 'oil'; c.register = struct('dp', reg, 'v', v, 'Re', Re, 'regime', rgm);
    case 'Alt-2|Charge'
        [reg, v, Re, rgm] = register(H, m, hy.bed_T);
        eqn = {'Tube register', 'Module headers'}; eqv = [reg hy.dp_headers_alt2 * r2]; c.fluid = 'oil';
        c.register = struct('dp', reg, 'v', v, 'Re', Re, 'regime', rgm);
    otherwise
        error('ENERGY025:equipment_sizing:badCircuit', 'No circuit %s for %s.', which, H.conf);
end
c.eq_names = eqn; c.eq = eqv; c.equip = sum(eqv);
c.static = c.static_lines + c.static_vessel;
c.dp_pump = c.p_end_minus_start + c.fric + c.equip + c.static;
c.vmax_s = max([0, arrayfun(@(x) x.r.v, rows(strcmp({rows.service}, 'suction')))]);
c.vmax_d = max([0, arrayfun(@(x) x.r.v, rows(strcmp({rows.service}, 'discharge')))]);
c.Re_min = min(arrayfun(@(x) x.r.Re, rows));
c.regimes = unique(arrayfun(@(x) x.r.regime, rows, 'UniformOutput', false));
if isfield(c, 'register'), c.regimes = unique([reshape(c.regimes, 1, []), {['tube register: ' c.register.regime]}]); end   % P23 (P22b-10)
end

function v = pick(Tover, T)
if isempty(Tover), v = T; else, v = Tover; end
end

function d = diffuser(H, rho, mdot, nps)
ID = hydraulics.pipe_dims(H.HN, nps);
v = mdot / (rho * pi * ID ^ 2 / 4); d = H.hy.K_diffuser * rho * v ^ 2 / 2;
end

function r = mu_ratio(H, T)
[~, m1] = hydraulics.fluid(H, 'oil', T); [~, m0] = hydraulics.fluid(H, 'oil', H.hy.T_hot_ref); r = m1 / m0;
end

function [dp, u, Rep] = ergun(H, mdot, T)
% Ergun (1952) packed-bed ΔP; valid for Re_p up to ~1e3–1e4 in the original data — Re_p reported (SR-5)
A = H.EB.vessel_alt1; [rho, mu] = hydraulics.fluid(H, 'oil', T);
At = pi * H.st.D ^ 2 / 4; u = mdot / (rho * At); e = A.eps; dp_ = H.hy.dp_ergun;
Rep = rho * u * dp_ / (mu * (1 - e));
dPL = 150 * mu * (1 - e) ^ 2 * u / (e ^ 3 * dp_ ^ 2) + 1.75 * rho * (1 - e) * u ^ 2 / (e ^ 3 * dp_);
dp = dPL * H.st.H_bed;
end

function [dp, v, Re, rgm] = register(H, mdot, T)
hy = H.hy; [rho, mu] = hydraulics.fluid(H, 'oil', T);
m = mdot / hy.reg_Ntube; v = m / (rho * pi * hy.reg_D ^ 2 / 4); Re = rho * v * hy.reg_D / mu;
if Re < 2300, f = 64 / Re; rgm = 'laminar 64/Re';
else, f = colebrook_at(Re, hy.roughness / hy.reg_D); rgm = 'turbulent Colebrook'; end   % as CALC-09 (value unchanged)
if Re >= 2300 && Re < 4000, rgm = 'TRANSITIONAL - Colebrook as CALC-09 (flag)'; end    % P23 (P22b-10): flag now raised
dp = (f * hy.reg_L / hy.reg_D + hy.reg_K) * rho * v ^ 2 / 2;
end

function f = colebrook_at(Re, rr)
% Colebrook evaluated as in CALC-09 (transitional Re — flagged by the register diagnostics)
x = 1 / sqrt(0.25 / log10(rr / 3.7 + 5.74 / Re ^ 0.9) ^ 2);
for k = 1:50
    F = x + 2 * log10(rr / 3.7 + 2.51 * x / Re);
    dF = 1 + 2 / log(10) * (2.51 / Re) / (rr / 3.7 + 2.51 * x / Re);
    xn = x - F / dF; if abs(xn - x) < 1e-12, x = xn; break; end; x = xn;
end
f = 1 / x ^ 2;
end
