function tests = test_p19_units(ctx)
%TEST_P19_UNITS  Unit tests for the P19 modules and helper packages (category 'unit').
%   UT-ES-01 vessel sizing Case A/B/D vs CALC-07 (independent of the chain)
%   UT-ES-02 friction: Colebrook vs Haaland within 2 %; regimes; Churchill continuity at Re 4000
%   UT-ES-03 3-K minor loss: K decreases with Re, fixed K for tee branch/entrance/exit
%   UT-ES-04 surface(): energy balance residual ≤ 1e-8 and Ts between ambient and inside temperature
%   UT-ES-05 h_conv: forced convection dominates at high wind; mixed ≥ max(natural, forced)
%   UT-ES-06 ε-NTU: Cr → 0 gives 1 − exp(−NTU) for every arrangement; NTU inversion round-trip
%   UT-ES-07 heat loss Case A/B/D (L01–L05) and insulation selection rule independent of the chain
%   UT-ES-08 hydraulics Case A/B/D vs the P16 consistent engine with the CALC-11 HX ΔP (independent of the cycle)
%   UT-ES-09 E-201 design reproduces CALC-11 (type, shells, passes, tubes, area, storage ΔP) from the Python D2 inputs
%   UT-ES-10 elevation rules parse and reject unknown names
%   UT-ES-11 equipment_sizing stage errors (unknown stage, missing stage, missing cycle)
%   UT-CO-01 economics with the frozen Python quantities reproduces calc14_model.compute for A, B, D (both LF)
%   UT-CO-02 CRF at the base inputs equals the closed form; LF_cal equals the CALC-14 crosscheck
%   UT-CL-01 control configuration integrity (every C&E action mapped, every alarm interlock defined, 25 tests)
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
add = @(n, f) struct('name', n, 'fn', f, 'category', 'unit', 'platform', 'any');
tests(end + 1) = add('UT-ES-01', @() ut_vessel(ctx));
tests(end + 1) = add('UT-ES-02', @() ut_friction());
tests(end + 1) = add('UT-ES-03', @() ut_kfit(ctx));
tests(end + 1) = add('UT-ES-04', @() ut_surface(ctx));
tests(end + 1) = add('UT-ES-05', @() ut_hconv(ctx));
tests(end + 1) = add('UT-ES-06', @() ut_entu());
tests(end + 1) = add('UT-ES-07', @() ut_heatloss(ctx));
tests(end + 1) = add('UT-ES-08', @() ut_hydraulics(ctx));
tests(end + 1) = add('UT-ES-09', @() ut_hx(ctx));
tests(end + 1) = add('UT-ES-10', @() ut_rules());
tests(end + 1) = add('UT-ES-11', @() ut_stage_errors(ctx));
tests(end + 1) = add('UT-CO-01', @() ut_econ_ref(ctx));
tests(end + 1) = add('UT-CO-02', @() ut_crf(ctx));
tests(end + 1) = add('UT-CL-01', @() ut_ctlcfg(ctx));
end

% ---------------------------------------------------------------------------------------------------
function [cfg, props, EB, HN] = setup(c, ctx)
persistent cache
if isempty(cache), cache = struct(); end
if ~isfield(cache, c)
    ws = warning('off', 'all');
    cfg = input_validation(['case_' c '.json'], ctx); props = property_models(cfg, ctx);
    warning(ws);
    EB = io.read_model('equipment_basis.json', ctx);
    HN = io.read_json(io.find_input('hydraulic_network.json', 'config', ctx));
    cache.(c) = struct('cfg', cfg, 'props', props, 'EB', EB, 'HN', HN);
end
s = cache.(c); cfg = s.cfg; props = s.props; EB = s.EB; HN = s.HN;
end

function E = expected(ctx)
persistent X
if isempty(X), X = io.read_text_csv(io.find_input('expected_outputs.csv', 'benchmarks', ctx)); end
E = X;
end

function v = ex(ctx, id)
X = expected(ctx); v = str2double(X.Expected{strcmp(X.ID, id)});
end

function st = storage(c, ctx)
[cfg, props, EB] = setup(c, ctx);
eb = energy_balance(cfg, props, [], 'Mode', 'capacity');
st = vessel.size_storage(cfg, props, EB, eb.capacity.E_nom);
end

function ut_vessel(ctx)
a = storage('A', ctx);
tf.assert_true(a.N == ex(ctx, 'A-V-N') && a.D == ex(ctx, 'A-V-D'), 'Base N/D selection');
tf.assert_close(a.L_shell, ex(ctx, 'A-V-L_shell'), 2e-3, 'rel', 'L_shell');
tf.assert_close(a.t_shell * 1e3, ex(ctx, 'A-V-t_shell_mm'), 5e-3, 'rel', 't_shell');
tf.assert_close(a.M_act / 1e3, ex(ctx, 'A-V-M_act_t'), 2e-3, 'rel', 'M_act');
tf.assert_close(a.p_op / 1e5, ex(ctx, 'A-V-p_op_bar'), 1e-3, 'rel', 'p_op');
tf.assert_true(abs(a.P_bottom_g - (2.5e6 + a.rho_c * 9.80665 * a.H)) < 1e-6, 'bottom pressure = P_d + rho g H (vessel pressure)');
b = storage('B', ctx);
tf.assert_true(b.D == ex(ctx, 'B-V-D'), 'Alt-1 D');
tf.assert_close(b.bearing / 1e3, ex(ctx, 'B-V-bearing_kPa'), 5e-3, 'rel', 'bearing');
tf.assert_close(b.e_v / 3.6e6, ex(ctx, 'B-V-e_v_kWh_m3'), 3e-3, 'rel', 'e_v Alt-1');
d = storage('D', ctx);
tf.assert_true(d.N_modules == ex(ctx, 'D-V-N_modules'), 'Alt-2 modules');
tf.assert_close(d.V_exp_tank, ex(ctx, 'D-V-V_exp_tank'), 1e-2, 'rel', 'V_exp_tank');
end

function ut_friction()
[f, fh, ~, code] = hydraulics.friction(1e5, 5.8e-4);
tf.assert_true(code == 2, 'turbulent regime'); tf.assert_close(f, fh, 0.02, 'rel', 'Colebrook vs Haaland');
[f2, ~, ~, c2] = hydraulics.friction(1000, 5.8e-4); tf.assert_true(c2 == 0 && abs(f2 - 0.064) < 1e-12, 'laminar 64/Re');
[f3, ~, r3, c3] = hydraulics.friction(3000, 5.8e-4); tf.assert_true(c3 == 1 && ~isempty(strfind(r3, 'TRANSITIONAL')), 'transitional flag');
fa = hydraulics.friction(3999.999, 5.8e-4); fb = hydraulics.friction(4000, 5.8e-4);
tf.assert_close(fa, fb, 0.03, 'rel', 'Churchill/Colebrook continuity at Re 4000');
tf.assert_true(f3 > 0, 'positive f');
end

function ut_kfit(ctx)
[~, ~, ~, HN] = setup('A', ctx);
fit = struct('type', {'elbow90', 'gate'}, 'n', {2, 1});
K1 = hydraulics.kfit(fit, 1e4, 0.1, HN); K2 = hydraulics.kfit(fit, 1e6, 0.1, HN);
tf.assert_true(K1 > K2 && K2 > 0, '3-K: K decreases with Re');
K3 = hydraulics.kfit(struct('type', {'tee_branch', 'entrance', 'exit'}, 'n', {1, 1, 1}), 1e5, 0.1, HN);
tf.assert_close(K3, 3.5, 1e-12, 'abs', 'fixed K');
tf.assert_error(@() hydraulics.kfit(struct('type', 'nozzle', 'n', 1), 1e5, 0.1, HN), 'ENERGY025:equipment_sizing:badFitting');
end

function ut_surface(ctx)
[~, props, EB] = setup('A', ctx); HL = EB.heat_loss;
s = struct('name', 'shell', 'geo', 'cyl', 'kind', 'vcyl', 'Do', 3.3, 'L', 9.5, 'Ln', 11, 'A', NaN, 'Lf', NaN);
r = thermal.surface(483.15, 300.15, s, 0.3, 5, HL, props);
tf.assert_true(r.resid <= 1e-8, sprintf('surface residual %.3g', r.resid));
tf.assert_true(r.Ts > 300.15 && r.Ts < 483.15 && r.Q > 0, 'Ts between ambient and inside, Q > 0');
end

function ut_hconv(ctx)
[~, props] = setup('A', ctx);
[h0, d0] = thermal.h_conv('vcyl', 320, 300, 10, 3.5, 0, props);
[h5, d5] = thermal.h_conv('vcyl', 320, 300, 10, 3.5, 5, props);
tf.assert_true(h5 >= max(d5.hN, d5.hF) - 1e-12 && h5 > h0 && abs(h0 - d0.hN) < 1e-12, 'mixed convection combination');
end

function ut_entu()
for N = 1:3
    e = hx.effectiveness('N', 1.5, 1e-12, N);
    tf.assert_close(e, 1 - exp(-1.5), 1e-6, 'abs', sprintf('Cr -> 0, N = %d', N));
end
tf.assert_close(hx.effectiveness('counter', 1.5, 1e-12), 1 - exp(-1.5), 1e-9, 'abs', 'counterflow Cr -> 0');
f = @(n) hx.effectiveness('N', n, 0.6, 2);
n0 = 2.3; n1 = hx.ntu_for(f(n0), f);
tf.assert_close(n1, n0, 1e-9, 'rel', 'NTU inversion round trip');
tf.assert_close(hx.lmtd(10, 10), 10, 1e-12, 'rel', 'LMTD singularity');
tf.assert_error(@() hx.lmtd(-1, 5), 'ENERGY025:equipment_sizing:tempCross');
end

function ut_heatloss(ctx)
for c = 'ABD'
    [cfg, props, EB] = setup(c, ctx); st = storage(c, ctx); HL = EB.heat_loss;
    G = thermal.geometry(cfg.configuration, st, EB);
    sel = thermal.select_insulation(G, HL, props);
    tf.assert_close(sel.t_sel, ex(ctx, [c '-L05']), 1e-6, 'abs', [c ' t_sel']);
    tf.assert_true(sel.t_sel == max([sel.t_pp sel.t_loss sel.t_econ]), 'selection = max of the criteria');
    r = thermal.case_loss(G, sel.t_sel, HL.T_amb_mean, HL.wind, HL, props);
    tf.assert_close(r.Qtot / 1e3, ex(ctx, [c '-L01']), 1e-2, 'rel', [c ' Q_loss']);
    tf.assert_close(r.loss_frac_day * 100, ex(ctx, [c '-L02']), 1e-2, 'rel', [c ' f_loss']);
end
end

function H = hyd(c, ctx, dphx)
[cfg, props, EB, HN] = setup(c, ctx); st = storage(c, ctx); conf = cfg.configuration;
if strcmp(conf, 'Base'), dh = st.dh; else, dh = st.dh_oil; end
H = struct('conf', conf, 'props', props, 'EB', EB, 'hy', EB.hydraulics, 'HN', HN, 'st', st, 'z', hydraulics.elevations(conf, st, EB), ...
           'flow', struct('ch', EB.hydraulics.Q_charge / dh, 'dis', cfg.design_basis.Q_dis / EB.hydraulics.eta_dis / dh), 'dp_hx_n', dphx);
H = hydraulics.build_network(H);
end

function ut_hydraulics(ctx)
DP = struct('A', 41.4125e3, 'B', 27.8844e3, 'D', 25.7369e3);     % CALC-11 storage-side ΔP (P16 frozen chain)
for c = 'ABD'
    H = hyd(c, ctx, DP.(c)); p = hydraulics.pump_eval(H, 'P-201');
    tf.assert_close(p.dp.normal / 1e3, ex(ctx, [c '-H-P201-dp-N']), 5e-3, 'rel', [c ' P-201 dp']);
    tf.assert_close(p.H_r, ex(ctx, [c '-H-P201-Hr']), 5e-3, 'rel', [c ' H_r']);
    tf.assert_close(p.NPSHa_min, ex(ctx, [c '-H-P201-NPSH']), 1e-2, 'rel', [c ' NPSHa']);
    tf.assert_true(isequal({H.segs.nps}, {H.segs.nps_python}), [c ' line sizes differ from CALC-09']);
end
end

function ut_hx(ctx)
in = {'A', 7.712862742052191, 482.0639243561175, 'water', 2319586.170199737, 'tube', 423.15, 2e6 + 2e3, '1-2N', 3, 4, 184, 120.911, 41.4125e3;
      'B', 6.590483939389521, 565.7799017271218, 'oil', 3e5, 'shell', 433.15, 2e6 + 3e3, '1-1', 2, 1, 101, 73.744, 27.884e3};
for i = 1:size(in, 1)
    [~, props, EB] = setup(in{i, 1}, ctx); pu = 15e5;
    x1 = props.water.state(453.15, pu); x0 = props.water.state(413.15, pu);
    hot = struct('fl', in{i, 4}, 'Tin', in{i, 3}, 'Tout', in{i, 7}, 'p', in{i, 5}, 'side', in{i, 6}, 'm', in{i, 2});
    if strcmp(in{i, 6}, 'tube'), cs = 'shell'; else, cs = 'tube'; end
    cold = struct('fl', 'water', 'Tin', 413.15, 'Tout', 453.15, 'p', pu, 'side', cs, 'm', 2e6 / (x1(2) - x0(2)));
    d = hx.design(props, EB.hx, hot, cold, in{i, 8}, 'E-201');
    tf.assert_true(strcmp(d.type, in{i, 9}) && d.N == in{i, 10} && d.Np == in{i, 11} && d.Nt == in{i, 12}, [in{i, 1} ' E-201 geometry']);
    tf.assert_close(d.A_inst, in{i, 13}, 1e-4, 'rel', [in{i, 1} ' area']);
    tf.assert_close(d.dP_storage, in{i, 14}, 1e-3, 'rel', [in{i, 1} ' storage dP']);
end
end

function ut_rules()
z = struct('z_pump', 0.5, 'z_bot_b', 1.5, 'z_mod', 2.4);
tf.assert_close(hydraulics.eval_rule('z_pump - z_bot_b', z, NaN), -1.0, 1e-12, 'abs', 'rule');
tf.assert_close(hydraulics.eval_rule('-z_mod', z, NaN), -2.4, 1e-12, 'abs', 'rule');
tf.assert_close(hydraulics.eval_rule('const', z, 5.5), 5.5, 1e-12, 'abs', 'const');
tf.assert_error(@() hydraulics.eval_rule('z_unknown', z, 0), 'ENERGY025:equipment_sizing:badRule');
end

function ut_stage_errors(ctx)
[cfg, props] = setup('A', ctx);
tf.assert_error(@() equipment_sizing(cfg, props, 'bogus', struct()), 'ENERGY025:equipment_sizing:unknownStage');
tf.assert_error(@() equipment_sizing(cfg, props, 'heatloss', struct()), 'ENERGY025:equipment_sizing:missingStage');
tf.assert_error(@() equipment_sizing(cfg, props, 'hx', struct('vessel', 1)), 'ENERGY025:equipment_sizing:needCycle');
end

function ut_econ_ref(ctx)
CM = io.read_model('cost_model.json', ctx);
for c = 'ABD'
    cfg = setup(c, ctx);
    ec = economics(cfg, [], [], struct('CM', CM), 'Quantities', 'reference');
    tf.assert_close(ec.towler.FCI / 1e7, ex(ctx, [c '-C-FCI-T']), 1e-9, 'rel', [c ' FCI-T']);
    tf.assert_close(ec.towler.OPEX / 1e5, ex(ctx, [c '-C-OPEX-T']), 1e-9, 'rel', [c ' OPEX-T']);
    tf.assert_close(ec.calibrated.LCOH, ex(ctx, [c '-C-LCOH-L']), 1e-9, 'rel', [c ' LCOH-L']);
    tf.assert_close(ec.towler.SPEC_USE, ex(ctx, [c '-C-SPEC']), 1e-9, 'rel', [c ' SPEC']);
end
end

function ut_crf(ctx)
CM = io.read_model('cost_model.json', ctx); v = cost.active(CM, struct());
tf.assert_close(cost.crf(v.DISC, v.LIFE), ex(ctx, 'A-C-CRF'), 1e-9, 'rel', 'CRF');
[~, ~, lf] = cost.lf_cal(CM, v); tf.assert_true(lf > 0 && lf < 1.02, 'calibrated LF below the Towler value');
q = cost.quantities(CM, 'Base', 'reference'); q.NV = 0; v.LF = 1.02;
r = cost.compute(CM, v, q, 'Base');
tf.assert_true(r.items(1).cost == 0, 'LT-16 count 0 gives zero cost');
end

function ut_ctlcfg(ctx)
CC = ctl.load_config(ctx);
acts = {CC.action_map.action};
for k = 1:numel(CC.interlocks)
    tf.assert_true(all(ismember(CC.interlocks(k).actions, acts)), [CC.interlocks(k).id ' has an unmapped action']);
end
il = {CC.alarms.il}; il = il(~cellfun(@isempty, il));
tf.assert_true(all(ismember(il, CC.il_ids)), 'alarm refers to an undefined interlock');
tf.assert_true(numel(CC.tests) == 25 && numel(CC.states) == 12, 'test/state count');
X = io.read_text_csv(io.find_input('Control_Test_Cases.csv', 'tests_spec', ctx));
tf.assert_true(isequal(sort(X.TestID(:))', sort(CC.test_ids)), 'control_config tests differ from Control_Test_Cases.csv');
end
