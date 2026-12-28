function [m, raw, con, info] = evaluate(anc, ovr, opt)
%SENS.EVALUATE  Steady-state surrogate evaluation of one design/operating point around a full-chain anchor.
%
%   [m, raw, con, info] = sens.evaluate(anc, ovr)          anchor from sens.anchor, overrides struct
%   [...] = sens.evaluate(anc, ovr, opt)                    opt.reselect_ins (false), opt.econ (true)
%
% WHAT IS RECOMPUTED (engine functions, no shortcut):
%   storage sizing (equipment_sizing 'storage' → energy_balance capacity → vessel.size_storage), vessel heat
%   loss (thermal.geometry / thermal.case_loss; insulation re-selected by thermal.select_insulation when
%   opt.reselect_ins), line hydraulics and pumps incl. cold restart and motor selection (equipment_sizing
%   'hydraulics'), utilities (utilities_model) and economics (economics, quantities from the new sizing).
% WHAT IS SCALED FROM THE ANCHOR CYCLE (documented surrogate, A-183):
%   energy-balance terms (E_use ∝ Q_dis·τ; vessel loss ∝ steady loss at the evaluated ambient; line loss ∝
%   mean line-to-ambient ΔT; pump energy ∝ pump input power × discharge duration; E_ch = E_use + losses +
%   anchor residual × E-scale), N2 / vent / make-up flows ∝ gross volume (× cushion pressure, Base),
%   E-201 area ∝ duty/LMTD; storage-side ΔP ∝ r_flow² μ-ratio^0.2 (P16 rule) — a design-flow change (power,
%   window) is taken as re-rated at constant tube velocity (parallel tubes ∝ flow), so its ΔP is unchanged,
%   exergy efficiency X_use/(X_ch + W_el) with X_ch ∝ E_ch × Carnot factor of the storage window.
%   Static cost quantities (vessel count, pump flow and motor size, TK-201/TK-302 size) follow the new sizing
%   through economics 'QOverride'. The surrogate error is measured against full-chain reruns (tier-2 check).
%
% r_flow is operation at r × design flow on the as-built lines (line sizes frozen at the anchor; pumps re-rated).
% OVERRIDE KEYS (SI): Q_dis [W], tau_dis [s], f_use, T_hot, T_cold [K], T_ret [K] (user return = HX cold
%   inlet), T_cut [K] (Alt discharge cut-off), t_ins [m], T_amb [K], wind [m/s], nps_dis, nps_suc (char NPS),
%   mu_scale, cp_scale, rho_scale, k_ins_scale, K_scale, eps (Alt-1), k_conc (Alt-2, NOT APPLICABLE),
%   eta_pump, r_flow, N_ves, D_ves (Base), HD_bed (Alt-1), p_cushion [Pa] (Base), dp_hx [Pa],
%   and any cost-model input id (ELEC, T66L, CONCHT, DMW, AVAIL, LF, CEPCI26, OS, DE, X, MAINT, DISC, PK601,
%   INSMAT, PIPEM, ...). Unknown keys raise ENERGY025:sens:badOverride.
%
% OUTPUTS
%   m    struct of scalar metrics (SI unless the name says otherwise; costs in INR, LCOH in INR/kWh_th)
%   raw  reference quantities for scaling (stored in anc.ref by sens.anchor)
%   con  struct array of constraints CON-01…CON-16 (id, value, limit, margin, ok, applicable, note)
%   info .flags (cellstr), .status ('OK' | 'INFEASIBLE' | 'ERROR:<id>'), .msg
%
% ERRORS  ENERGY025:sens:badOverride. Engine errors (e.g. equipment_sizing:infeasible) are caught and
%         returned as info.status 'ERROR:<id>' with NaN metrics, so a sweep never stops on one point.
if nargin < 3, opt = struct(); end
if ~isfield(opt, 'reselect_ins'), opt.reselect_ins = false; end
if ~isfield(opt, 'econ'), opt.econ = true; end
info = struct('flags', {{}}, 'status', 'OK', 'msg', '');
m = struct(); raw = struct(); con = struct('id', {}, 'value', {}, 'limit', {}, 'margin', {}, 'ok', {}, 'applicable', {}, 'note', {});
try
    [m, raw, con, info] = run_point(anc, ovr, opt, info);
catch err
    if strcmp(err.identifier, 'ENERGY025:sens:badOverride'), rethrow(err); end
    info.status = ['ERROR:' err.identifier]; info.msg = err.message;
    m = nan_metrics();
end
end

% =====================================================================================================
function [m, raw, con, info] = run_point(anc, ovr, opt, info)
cfg = anc.cfg; props = anc.props; EB = anc.basis.EB; HN = anc.basis.HN; conf = cfg.configuration;
ref = anc.ref; isref = isempty(ref);
ao = sens.apply_overrides(anc, ovr);
cfg = ao.cfg; EB = ao.EB; HN = ao.HN; props = ao.props; sc = ao.sc; vals = ao.vals; LFv = ao.LFv; V = ao.V;
dTh = ao.dTh; info.flags = [info.flags ao.flags];
g = @(k, d) getov(ovr, k, d);
% ---- storage sizing ------------------------------------------------------------------------------------
sz = equipment_sizing(cfg, props, 'storage', struct('EB', EB, 'HN', HN, 'prov', anc.basis.prov));
st = sz.vessel;
if strcmp(conf, 'Base')
    p_c = g('p_cushion', st.p_op);
else
    p_c = NaN;
end
% ---- heat loss -------------------------------------------------------------------------------------------
HL = EB.heat_loss;
G = thermal.geometry(conf, st, EB);
if isfield(ovr, 't_ins'), t = ovr.t_ins; selnote = 'override';
elseif opt.reselect_ins, sel = thermal.select_insulation(G, HL, props); t = sel.t_sel; selnote = sel.governing;
else, t = anc.sz.thermal.t_ins; selnote = 'anchor';
end
Ta_d = cfg.design_basis.T_amb; Ta = g('T_amb', Ta_d); w = g('wind', HL.wind);
rdes = thermal.case_loss(G, t, Ta_d, HL.wind, HL, props);
if Ta ~= Ta_d || w ~= HL.wind, rev = thermal.case_loss(G, t, Ta, w, HL, props); else, rev = rdes; end
rpp = thermal.case_loss(G, t, HL.T_PP, 0, HL, props);
rhot = thermal.case_loss(G, t, Ta, 0, HL, props);             % calm at the evaluated ambient (RS-1 surface T)
T_if = NaN; if ~isempty(rdes.fnd), T_if = rdes.fnd.T_if; end
sz.thermal = struct('geometry', G, 't_ins', t, 'selection', struct('t_sel', t, 'governing', selnote), ...
                    'ambient', struct('case_ambient', struct('Ta', Ta, 'Qtot', rev.Qtot, 'loss_frac_day', rev.loss_frac_day, 'Ts_max', rev.Ts_max)));
% ---- E-201 (scaled, not redesigned) and hydraulics ---------------------------------------------------------
hx0 = anc.sz.hx; sz.hx = hx0;
if strcmp(conf, 'Base'), dh = st.dh; else, dh = st.dh_oil; end
m_dis = cfg.design_basis.Q_dis / EB.hydraulics.eta_dis / dh * g('r_flow', 1);
Tin = hx0.design_inputs.T_storage_in + dTh;
lm = lmtd(Tin, cfg.storage.T_return_hx, cfg.user.T_supply_in, cfg.user.T_supply_out);
Qhx = cfg.user.Q_user + cfg.user.Q_hx_shell;
if isref, rr = struct('m_dis', m_dis, 'lmtd', lm, 'Qhx', Qhx); else, rr = ref; end
if isfield(ovr, 'dp_hx'), dphx = ovr.dp_hx; src = 'sensitivity override (M-1 / U-32)';
else, dphx = hx0.dP_storage * g('r_flow', 1) ^ 2 * sc.mu ^ 0.2; src = 'E-201 anchor ΔP scaled (P16 rule r² μ^0.2; re-rated at constant velocity for design-flow changes)'; end
if isfinite(lm) && lm > 0, sz.hx.A_inst = hx0.A_inst * (Qhx / rr.Qhx) * (rr.lmtd / lm); else, sz.hx.A_inst = NaN; end
sz.sens = struct('scale', sc, 'dp_hx_n', dphx, 'dp_hx_source', src);
if isfield(ovr, 'r_flow'), sz.sens.r_flow = ovr.r_flow; end
nf = struct();
if isfield(ovr, 'nps_dis'), nf.L_201 = ovr.nps_dis; nf.L_203 = ovr.nps_dis; end
if isfield(ovr, 'nps_suc'), nf.L_202 = ovr.nps_suc; if strcmp(conf, 'Alt-1'), nf.L_102 = ovr.nps_suc; end, end
if isfield(ovr, 'r_flow') && ~isfield(ovr, 'nps_dis') && ~isfield(ovr, 'nps_suc')
    for s_ = anc.sz.net.segs, nf.(strrep(s_.tag, '-', '_')) = s_.nps; end   % operation at r × design flow: lines as built
end
if ~isempty(fieldnames(nf)), sz.sens.nps_force = nf; end
sz = equipment_sizing(cfg, props, 'hydraulics', sz);
P = sz.pumps; Pc = sz.pumps_cold;
Pin = struct('P201', P.P201.P_in_normal, 'P101', 0, 'Qv201', P.P201.Q_r, 'Qv101', 0);
if isfield(P, 'P101'), Pin.P101 = P.P101.P_in_normal; Pin.Qv101 = P.P101.Q_r; end
% ---- reference quantities ---------------------------------------------------------------------------------
Tl = mean_line_dT(sz.net.segs, Ta);
raw = struct('m_dis', rr.m_dis, 'lmtd', rr.lmtd, 'Qhx', rr.Qhx, 'Q_tank', rev.Qtot, 'dT_line', Tl, 'Pin201', Pin.P201, ...
             'Pin101', Pin.P101, 'Qv201', Pin.Qv201, 'Qv101', Pin.Qv101, 'V_gross', sz.storage.V_gross, 'p_c', p_c, ...
             'QE', cfg.design_basis.Q_dis * cfg.design_basis.tau_dis, 'tau', cfg.design_basis.tau_dis, ...
             'CF', carnot(V.T_hot, V.T_cold, cfg.design_basis.T0), 'V_tk', vtk(st, conf));
if isref, ref = raw; ref.m_dis = rr.m_dis; end
kE = raw.QE / ref.QE; kT = raw.tau / ref.tau; kQ = raw.Q_tank / ref.Q_tank; kL = raw.dT_line / ref.dT_line;
k2 = raw.Pin201 / ref.Pin201; k1 = 1; if ref.Pin101 > 0, k1 = raw.Pin101 / ref.Pin101; end
kV = raw.V_gross / ref.V_gross; kN = kV; if strcmp(conf, 'Base'), kN = kV * raw.p_c / ref.p_c; end
% ---- auxiliaries (scaled) ---------------------------------------------------------------------------------
A = anc.sz.aux; cs = A.cycle_summary;
cs.m_U601 = cs.m_U601 * kN; cs.m_V702N = cs.m_V702N * kN; cs.m_V702v = cs.m_V702v * kV;
cs.m_M704 = cs.m_M704 * kV; cs.m_W703 = cs.m_W703 * kV; A.cycle_summary = cs;
if isfield(A, 'PK601')
    fr = fieldnames(A.PK601.rates_kg_h);
    for i = 1:numel(fr), A.PK601.rates_kg_h.(fr{i}) = A.PK601.rates_kg_h.(fr{i}) * kN; end
    for ff = {'peak_kg_h', 'design_kg_h', 'day_kg', 'W_iso', 'W_est'}
        if isfield(A.PK601, ff{1}), A.PK601.(ff{1}) = A.PK601.(ff{1}) * kN; end
    end
end
if isfield(A, 'PK704'), A.PK704.with_M4 = A.PK704.with_M4 * kV; A.PK704.without_M4 = A.PK704.without_M4 * kV; end
sz.aux = A;
% ---- energy balance (scaled) ------------------------------------------------------------------------------
eb = anc.eb; e0 = eb;
for i = 1:numel(eb.periods)
    switch eb.periods(i).mode
        case 'dis', eb.periods(i).E_el = e0.periods(i).E_el * k2 * kT;
        case 'ch', eb.periods(i).E_el = e0.periods(i).E_el * k1;
    end
    eb.periods(i).Q_all = e0.periods(i).Q_all * kQ;
end
s0 = sum([e0.periods.E_el]); kW = 1; if s0 > 0, kW = sum([eb.periods.E_el]) / s0; end
eb.W_el = e0.W_el * kW; eb.Q_drive = e0.Q_drive * kW;
eb.E_use = e0.E_use * kE; eb.E_dis = e0.E_dis * kE;
eb.Q_tank = e0.Q_tank * kQ; eb.Q_line = e0.Q_line * kL; eb.Q_hx = e0.Q_hx;
res0 = e0.E_ch - e0.E_use - (e0.Q_tank + e0.Q_line + e0.Q_hx);
eb.E_ch = eb.E_use + eb.Q_tank + eb.Q_line + eb.Q_hx + res0 * kE;
eb.eta_rt = eb.E_use / eb.E_ch;
eb.eta_st = 1 - (1 - e0.eta_st) * (eb.Q_tank / e0.Q_tank) * (anc.sz.vessel.E_nom / st.E_nom);
% exergy (surrogate)
ex0 = anc.ex; X_use = ex0.X_use * kE; X_ch = ex0.X_ch * (eb.E_ch / e0.E_ch) * (raw.CF / ref.CF);
eta_ex = X_use / (X_ch + eb.W_el);
ExD = ex0.XD_total + (X_ch + eb.W_el - X_use) - (ex0.X_ch + e0.W_el - ex0.X_use);
% ---- utilities and economics --------------------------------------------------------------------------------
ut = utilities_model(cfg, sz, eb, anc.mb, anc.ctxE);
ec = []; ecT = []; ecL = [];
if ~isfinite(sz.hx.A_inst)
    info.flags{end + 1} = 'E-201: temperature cross (LMTD not positive) — economics NOT AVAILABLE; point infeasible by CON-11';
end
if opt.econ && isfinite(sz.hx.A_inst)
    q0 = anc.ec.quantities; Q = struct();
    if strcmp(conf, 'Base'), Q.NV = st.N; end
    Q.QP201 = q0.QP201 * raw.Qv201 / ref.Qv201; Q.KWP201 = P.P201.motor_installed / 1e3;
    if strcmp(conf, 'Alt-1')
        Q.QP101 = q0.QP101 * raw.Qv101 / ref.Qv101; Q.KWP101 = P.P101.motor_installed / 1e3;
        Q.VTK201 = q0.VTK201 * raw.V_tk / ref.V_tk;
    elseif strcmp(conf, 'Alt-2')
        Q.MTK302 = q0.MTK302 * raw.V_tk / ref.V_tk;
        if any(strcmp({anc.ctxE.CM.quantities_static.id}, 'NMOD')), Q.NMOD = st.N_modules; end   % register count = sizing (DR-102)
    end
    try
        if isempty(LFv)
            ec = economics(cfg, sz, ut, anc.ctxE, 'eb', eb, 'props', props, 'QOverride', Q, 'Vals', vals, 'LF', 'both');
            ecT = ec.towler; ecL = ec.calibrated;
        else
            ec = economics(cfg, sz, ut, anc.ctxE, 'eb', eb, 'props', props, 'QOverride', Q, 'Vals', vals, 'LF', LFv);
            ecT = ec.custom;
        end
    catch err
        if strcmp(err.identifier, 'ENERGY025:economics:badQuantity')
            info.flags{end + 1} = ['cost: ' err.message ' (CALC-14 pipe cost rows W2–W5 only) — economics NOT AVAILABLE for this point'];
        else
            rethrow(err);
        end
    end
end
% ---- metrics ------------------------------------------------------------------------------------------------
m = nan_metrics();
m.E_nom = st.E_nom; m.E_use = eb.E_use; m.V_gross = sz.storage.V_gross; m.f_use = cfg.design_basis.f_use;
m.T_hot = V.T_hot; m.T_cold = V.T_cold; m.t_ins = t;
switch conf
    case 'Base'
        m.M_store = st.M_tot; m.N_ves = st.N; m.D = st.D; m.H = st.H; m.HD = st.H / st.D; m.steel_t = st.steel / 1e3;
        m.t_shell = st.t_shell; m.p_op = st.p_op; m.p_cushion = p_c;
    case 'Alt-1'
        m.M_store = st.filler + st.oil; m.N_ves = 1; m.D = st.D; m.H = st.H_shell; m.HD = st.H_bed / st.D; m.bearing = st.bearing;
        m.t_shell = st.t_one_foot; m.steel_t = NaN;
    otherwise
        m.M_store = st.concrete + st.oil_inventory * props.t66.rho(cfg.storage.T_oil_ref); m.N_ves = st.N_modules;
end
m.A_surf = G.N * sum([rdes.rows.Aout]);
m.Q_loss = rev.Qtot; m.f_loss = rdes.loss_frac_day; m.f_loss_eval = rev.loss_frac_day; m.Ts_max = rhot.Ts_max; m.Ts_pp = rpp.Ts_max;
m.T_if = T_if; m.E_loss_yr = ut.env.thermal_loss_annual_MWh;
if isfield(sz.aux, 'tracing') && sz.aux.tracing.applicable, m.P_tracing = sz.aux.tracing.P_W; else, m.P_tracing = 0; end
m.dp_dis = P.P201.dp.normal; m.dp_ch = sz.charge.total;
if isfield(P, 'P101'), m.dp_ch = P.P101.dp.normal; end
m.P_el = Pin.P201 + Pin.P101; m.P_shaft = P.P201.P_shaft; m.motor_kW = P.P201.motor_installed / 1e3;
m.E_el_yr = ut.annual.electricity_MWh.total; m.E_pump_yr = ut.annual.electricity_MWh.pumps;
[m.v_dis_max, m.v_suc_max] = vmax(sz.net.segs);
m.NPSH_margin = P.P201.NPSH_margin;
if isfield(P, 'P101'), m.NPSH_margin = min(m.NPSH_margin, P.P101.NPSH_margin); end
m.NPSH_margin_cold = m.NPSH_margin;
if ~isempty(Pc)
    fc = fieldnames(Pc);
    for i = 1:numel(fc), m.NPSH_margin_cold = min(m.NPSH_margin_cold, Pc.(fc{i}).NPSH_margin); end
end
if isfield(ovr, 'r_flow')
    % operation at r × design flow on the as-built lines: the design checks CON-06/07 (velocity at 1.25 × flow)
    % and CON-08 (NPSH over min/normal/max) are evaluated at the actual operating flow r, not again with the
    % 1.25 design margin on top (DR-98): velocity at r = v(1.25 r)/1.25; NPSH margin at the normal case (= r).
    cm = EB.hydraulics.case_max; m.v_dis_max = m.v_dis_max / cm; m.v_suc_max = m.v_suc_max / cm;
    nm = P.P201.NPSHa.normal - EB.hydraulics.NPSH3;
    if isfield(P, 'P101'), nm = min(nm, P.P101.NPSHa.normal - EB.hydraulics.NPSH3); end
    m.NPSH_margin = nm; m.NPSH_margin_cold = nm;
    if ~isempty(Pc)
        fc = fieldnames(Pc);
        for i = 1:numel(fc), m.NPSH_margin_cold = min(m.NPSH_margin_cold, Pc.(fc{i}).NPSHa.normal - EB.hydraulics.NPSH3); end
    end
end
m.dp_hx = dphx; m.A_hx = sz.hx.A_inst; m.m_dis = m_dis;
m.eta_rt = eb.eta_rt; m.eta_st = eb.eta_st; m.eta_ex = eta_ex; m.ExD = ExD;
m.N2_t = ut.annual.N2_t;
if strcmp(conf, 'Base')
    m.subcool = Tsat(props, p_c) - V.T_hot; m.subcool_PALL = Tsat(props, p_c - 2.2e5) - V.T_hot;
    m.margin_PAHH = (26.0e5 - 1.5e5) - (p_c + 1.3e5);
    m.p_bottom_g = p_c - cfg.design_basis.P0 + st.rho_c * 9.80665 * st.H;
end
% delivered temperature / duty at the (possibly reduced) storage flow — E-201 rating at anchor geometry
try
    if isfield(ovr, 'r_flow')
        u = cfg.user; d = hx0;
        rt = hx.rate(props, d, d.hot.m * ovr.r_flow, Tin, d.cold.m * ovr.r_flow, u.T_supply_in, u.p_user);   % turndown: both flows at r
        m.Q_hx = rt.Q; m.T_deliv = rt.Tc_out;
    end
catch
end
if ~isempty(ecT)
    m.FCI_T = ecT.FCI; m.OPEX_T = ecT.OPEX; m.LCOH_T = ecT.LCOH; m.TAC_T = ecT.TAC; m.SPEC_T = ecT.SPEC_USE; m.DELIV = ecT.DELIV;
    m.C_ins_ann = ecT.CRF * ecT.C(11); m.C_pipe_ann = ecT.CRF * ecT.C(8); m.C_pump_el = ecT.V(1);
    m.FCI = ecT.FCI; m.LCOH = ecT.LCOH;
end
if ~isempty(ecL), m.FCI_L = ecL.FCI; m.LCOH_L = ecL.LCOH; m.OPEX_L = ecL.OPEX; end
% ---- constraints ------------------------------------------------------------------------------------------------
T_src = V.T_hot; if ~strcmp(conf, 'Base'), T_src = g('T_cut', cfg.user.T_supply_out); end
m.T_cut = T_src;
con = sens.constraints(conf, m, st, EB, cfg, sz, struct('kE', kE, 'T_src', T_src, 'lmtd', lm, 'r', g('r_flow', 1)));
if any(~[con([con.applicable]).ok]), info.status = 'INFEASIBLE'; end
for i = 1:numel(sz.flags), info.flags{end + 1} = sz.flags{i}; end
end

% =====================================================================================================
function v = getov(s, k, d)
if isfield(s, k), v = s.(k); else, v = d; end
end

function L = lmtd(Thi, Tho, Tci, Tco)
d1 = Thi - Tco; d2 = Tho - Tci;
if d1 <= 0 || d2 <= 0, L = NaN; return; end
if abs(d1 - d2) < 1e-9, L = d1; else, L = (d1 - d2) / log(d1 / d2); end
end

function c = carnot(Th, Tc, T0)
c = 1 - T0 * log(Th / Tc) / (Th - Tc);
end

function T = Tsat(props, p)
T = fzero(@(x) props.water.psat(x) - p, [373.15 499.9]);
end

function d = mean_line_dT(segs, Ta)
L = [segs.L]; T = [segs.T]; d = sum(L .* (T - Ta)) / sum(L);
end

function v = vtk(st, conf)
switch conf
    case 'Alt-1', v = st.V_shell;
    case 'Alt-2', v = st.V_exp_tank;
    otherwise, v = st.V_gross;
end
end

function [vd, vs] = vmax(segs)
vd = 0; vs = 0;
for s = segs
    if strcmp(s.tag, 'R-401'), continue; end
    if strcmp(s.service, 'suction'), vs = max(vs, s.v_size); else, vd = max(vd, s.v_size); end
end
end

function m = nan_metrics()
n = {'E_nom', 'E_use', 'V_gross', 'f_use', 'T_hot', 'T_cold', 't_ins', 'M_store', 'N_ves', 'D', 'H', 'HD', 'steel_t', 't_shell', ...
     'bearing', 'p_op', 'p_cushion', 'A_surf', 'Q_loss', 'f_loss', 'f_loss_eval', 'Ts_max', 'Ts_pp', 'T_if', 'E_loss_yr', 'P_tracing', ...
     'dp_dis', 'dp_ch', 'P_el', 'P_shaft', 'motor_kW', 'E_el_yr', 'E_pump_yr', 'v_dis_max', 'v_suc_max', 'NPSH_margin', ...
     'NPSH_margin_cold', 'dp_hx', 'A_hx', 'm_dis', 'eta_rt', 'eta_st', 'eta_ex', 'ExD', 'N2_t', 'subcool', 'subcool_PALL', ...
     'margin_PAHH', 'p_bottom_g', 'Q_hx', 'T_deliv', 'FCI_T', 'OPEX_T', 'LCOH_T', 'TAC_T', 'SPEC_T', 'DELIV', 'C_ins_ann', ...
     'C_pipe_ann', 'C_pump_el', 'FCI', 'LCOH', 'FCI_L', 'LCOH_L', 'OPEX_L', 'T_cut'};
m = struct();
for i = 1:numel(n), m.(n{i}) = NaN; end
end
