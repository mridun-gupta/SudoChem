function out = full_chain(anc, ovr, ctx)
%SENS.FULL_CHAIN  Tier-2 check: rerun the complete engine chain (two cycle passes, E-201 redesign, aux,
%   balances, utilities, economics) with the same overrides as sens.evaluate, to measure surrogate error.
%   out: metrics LCOH_T, LCOH_L, FCI_T, Q_loss (steady, case ambient), P_el (P-201 + P-101 input power),
%   eta_rt, E_el_yr, dp_dis, A_hx, t_ins, elapsed_s. Supported keys: Q_dis, tau_dis, f_use, T_hot, T_cold,
%   t_ins, eta_pump, cost inputs (others work through apply_overrides but are not part of the check set).
t0 = tic;
ao = sens.apply_overrides(anc, ovr); cfg = ao.cfg; props = ao.props;
sz = equipment_sizing(cfg, props, 'storage', struct('EB', ao.EB, 'HN', ao.HN, 'prov', anc.basis.prov));
if isfield(ovr, 't_ins'), sz.sens = struct('t_ins', ovr.t_ins); end
sz = equipment_sizing(cfg, props, 'heatloss', sz);
sz = equipment_sizing(cfg, props, 'hydraulics', sz);
for k = 1:2
    [eb, cyc] = energy_balance(cfg, props, sz, 'Log', @(s) []);
    sz = equipment_sizing(cfg, props, 'hx', sz, eb, cyc);
    if k < 2, sz = equipment_sizing(cfg, props, 'hydraulics', sz); end
end
sz = equipment_sizing(cfg, props, 'aux', sz, eb, cyc);
mb = material_balance(cfg, props, cyc, sz);
ut = utilities_model(cfg, sz, eb, mb, anc.ctxE);
ec = economics(cfg, sz, ut, anc.ctxE, 'eb', eb, 'props', props, 'Vals', ao.vals);
P = sz.pumps; Pel = P.P201.P_in_normal; if isfield(P, 'P101'), Pel = Pel + P.P101.P_in_normal; end
out = struct('LCOH_T', ec.towler.LCOH, 'LCOH_L', ec.calibrated.LCOH, 'FCI_T', ec.towler.FCI, ...
             'Q_loss', sz.thermal.ambient.case_ambient.Qtot, 'P_el', Pel, 'eta_rt', eb.eta_rt, ...
             'E_el_yr', ut.annual.electricity_MWh.total, 'dp_dis', P.P201.dp.normal, 'A_hx', sz.hx.A_inst, ...
             't_ins', sz.thermal.t_ins, 'elapsed_s', toc(t0));
end
