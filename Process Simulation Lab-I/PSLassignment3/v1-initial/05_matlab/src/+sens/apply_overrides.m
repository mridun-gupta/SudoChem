function ao = apply_overrides(anc, ovr)
%SENS.APPLY_OVERRIDES  Map sensitivity override keys onto the case/basis structures (shared by sens.evaluate
%   and sens.full_chain so that the surrogate and the full-chain check perturb exactly the same inputs).
%   Returns ao.cfg, ao.EB, ao.HN, ao.props (scaled), ao.sc (hydraulic multipliers mu/rho/K), ao.vals (cost
%   inputs), ao.LFv (location factor override or []), ao.V (vessel basis), ao.vkey, ao.dTh, ao.dTc, ao.flags.
%   Error: ENERGY025:sens:badOverride for an unknown key.
cfg = anc.cfg; props = anc.props; EB = anc.basis.EB; HN = anc.basis.HN; conf = cfg.configuration;
info = struct('flags', {{}});
cost_ids = {anc.ctxE.CM.inputs.id};
tech = {'Q_dis', 'tau_dis', 'f_use', 'T_hot', 'T_cold', 'T_ret', 'T_cut', 't_ins', 'T_amb', 'wind', 'nps_dis', 'nps_suc', ...
        'mu_scale', 'cp_scale', 'rho_scale', 'k_ins_scale', 'K_scale', 'eps', 'k_conc', 'eta_pump', 'r_flow', 'N_ves', ...
        'D_ves', 'HD_bed', 'p_cushion', 'dp_hx'};
f = fieldnames(ovr); vals = struct(); LFv = [];
for i = 1:numel(f)
    if any(strcmp(f{i}, tech)), continue; end
    if any(strcmp(f{i}, cost_ids))
        if strcmp(f{i}, 'LF'), LFv = ovr.LF; else, vals.(f{i}) = ovr.(f{i}); end
    else
        error('ENERGY025:sens:badOverride', 'Unknown override key "%s".', f{i});
    end
end
g = @(k, d) getov(ovr, k, d);
% ---- design basis / case -----------------------------------------------------------------------------
db = cfg.design_basis;
cfg.design_basis.Q_dis = g('Q_dis', db.Q_dis);
cfg.user.Q_user = cfg.user.Q_user * cfg.design_basis.Q_dis / db.Q_dis;
cfg.design_basis.tau_dis = g('tau_dis', db.tau_dis);
cfg.design_basis.f_use = g('f_use', db.f_use);
vkey = struct('Base', 'vessel_base', 'Alt_1', 'vessel_alt1', 'Alt_2', 'vessel_alt2').(strrep(conf, '-', '_'));
V = EB.(vkey); Th0 = V.T_hot; Tc0 = V.T_cold;
V.T_hot = g('T_hot', Th0); V.T_cold = g('T_cold', Tc0);
dTh = V.T_hot - Th0; dTc = V.T_cold - Tc0;
cfg.storage.T_charge_in = cfg.storage.T_charge_in + dTh;
cfg.storage.T_return_hx = cfg.storage.T_return_hx + dTc;
cfg.user.T_supply_in = g('T_ret', cfg.user.T_supply_in);
if isfield(ovr, 'eps'), V.eps = ovr.eps; end
if isfield(ovr, 'k_conc'), info.flags{end + 1} = 'k_conc: concrete conductivity not represented in the steady surrogate (f_use fixed, A-068) — NOT APPLICABLE'; end
if isfield(ovr, 'N_ves'), V.N_candidates = ovr.N_ves; end
if isfield(ovr, 'D_ves'), V.D_candidates = ovr.D_ves; V.force_geometry = true; end
if isfield(ovr, 'HD_bed'), V.HD_force = ovr.HD_bed; end
EB.(vkey) = V;
if isfield(ovr, 'eta_pump'), EB.hydraulics.eta_pump = ovr.eta_pump; end
% network temperatures follow the storage window (hot lines ↔ T_hot, cold lines ↔ T_cold)
key = strrep(conf, '-', '_'); NW = HN.network.(key);
for i = 1:numel(NW)
    if abs(NW(i).T_C + 273.15 - Th0) < 0.6, NW(i).T_C = NW(i).T_C + dTh;
    elseif abs(NW(i).T_C + 273.15 - Tc0) < 0.6, NW(i).T_C = NW(i).T_C + dTc; end
end
HN.network.(key) = NW;
% ---- property multipliers ----------------------------------------------------------------------------
sc = struct('mu', g('mu_scale', 1), 'rho', g('rho_scale', 1), 'K', g('K_scale', 1));
if strcmp(conf, 'Base') && (g('cp_scale', 1) ~= 1 || g('rho_scale', 1) ~= 1 || g('mu_scale', 1) ~= 1)
    info.flags{end + 1} = 'Base: property multipliers apply to T66 only; water (IAPWS-95) is not perturbed (S-06 NOT APPLICABLE)';
    sc.mu = 1; sc.rho = 1;
end
props = sens.scale_props(props, g('cp_scale', 1), sc.rho, g('k_ins_scale', 1), conf);
ao = struct('cfg', cfg, 'EB', EB, 'HN', HN, 'props', props, 'sc', sc, 'vals', vals, 'LFv', LFv, 'V', V, 'vkey', vkey, ...
            'dTh', dTh, 'dTc', dTc, 'flags', {info.flags});
end

function v = getov(s, k, d)
if isfield(s, k), v = s.(k); else, v = d; end
end
