function tests = test_p19_limiting(ctx)
%TEST_P19_LIMITING  Limiting-case tests owned by equipment_sizing / economics (Limiting_Cases.csv):
%   LT-01 zero flow → zero friction/minor loss, static term unchanged
%   LT-02a/b/c k_ins → 0 → zero wall/roof/bridge loss, foundation unchanged (Base / Alt-1 / Alt-2)
%   LT-06 zero Δp → zero hydraulic and shaft power
%   LT-07 laminar f = 64/Re;  LT-08 turbulent f vs Colebrook within 2 %
%   LT-09 CRF(i → 0) = 1/n;   LT-10 LMTD(ΔT1 = ΔT2) = ΔT
%   LT-11 T_i = T_a → zero shell/bottom loss, top loses the sky term only
%   LT-12 Ergun ΔP → 0 as the superficial velocity → 0;  LT-16 equipment count 0 → zero cost (in UT-CO-02)
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
add = @(n, f) struct('name', n, 'fn', f, 'category', 'limiting', 'platform', 'any');
tests(end + 1) = add('LT-01', @() lt01(ctx));
tests(end + 1) = add('LT-02a', @() lt02(ctx, 'A'));
tests(end + 1) = add('LT-02b', @() lt02(ctx, 'B'));
tests(end + 1) = add('LT-02c', @() lt02(ctx, 'D'));
tests(end + 1) = add('LT-06', @() lt06());
tests(end + 1) = add('LT-07', @() tf.assert_close(hydraulics.friction(1000, 5.8e-4), 0.064, 1e-3, 'rel', 'LT-07'));
tests(end + 1) = add('LT-08', @() lt08());
tests(end + 1) = add('LT-09', @() tf.assert_close(cost.crf(1e-9, 25), 0.04, 1e-5, 'rel', 'LT-09'));
tests(end + 1) = add('LT-10', @() tf.assert_close(hx.lmtd(10, 10), 10, 1e-9, 'rel', 'LT-10'));
tests(end + 1) = add('LT-11', @() lt11(ctx));
tests(end + 1) = add('LT-12', @() lt12(ctx));
tests(end + 1) = add('LT-16', @() lt16(ctx));
end

function [cfg, props, EB, HN, st] = setup(c, ctx)
ws = warning('off', 'all');
cfg = input_validation(['case_' c '.json'], ctx); props = property_models(cfg, ctx);
warning(ws);
EB = io.read_model('equipment_basis.json', ctx);
HN = io.read_json(io.find_input('hydraulic_network.json', 'config', ctx));
eb = energy_balance(cfg, props, [], 'Mode', 'capacity');
st = vessel.size_storage(cfg, props, EB, eb.capacity.E_nom);
end

function H = hyd(c, ctx)
[cfg, props, EB, HN, st] = setup(c, ctx); conf = cfg.configuration;
if strcmp(conf, 'Base'), dh = st.dh; else, dh = st.dh_oil; end
H = struct('conf', conf, 'props', props, 'EB', EB, 'hy', EB.hydraulics, 'HN', HN, 'st', st, 'z', hydraulics.elevations(conf, st, EB), ...
           'flow', struct('ch', EB.hydraulics.Q_charge / dh, 'dis', cfg.design_basis.Q_dis / EB.hydraulics.eta_dis / dh), 'dp_hx_n', 50e3);
H = hydraulics.build_network(H);
end

function lt01(ctx)
H = hyd('A', ctx); s = H.segs(strcmp({H.segs.tag}, 'L-201'));
r = hydraulics.seg_dp(H, s, 1e-12);
tf.assert_true(abs(r.dpf + r.dpm) <= 1e-6, sprintf('friction+minor %.3g Pa', r.dpf + r.dpm));
tf.assert_close(r.dps, r.rho * 9.80665 * s.dz, 1e-12, 'rel', 'static term');
end

function lt02(ctx, c)
[cfg, props, EB, ~, st] = setup(c, ctx); HL = EB.heat_loss;
G = thermal.geometry(cfg.configuration, st, EB); t = thermal.select_insulation(G, HL, props);
r = thermal.case_loss(G, t.t_sel, HL.T_amb_mean, HL.wind, HL, props, [], 1e-12);
r0 = thermal.case_loss(G, t.t_sel, HL.T_amb_mean, HL.wind, HL, props);
tf.assert_true(abs(r.body + r.tb) <= 1e-3, sprintf('walls/roof/bridges %.3g W', r.body + r.tb));
if ~isempty(r.fnd), tf.assert_close(r.fnd.Q, r0.fnd.Q, 1e-12, 'rel', 'foundation unchanged'); end
end

function lt06()
[Ph, Ps] = hydraulics.pump_power(0, 0.01, 0.6);
tf.assert_true(Ph == 0 && Ps == 0, 'zero dp gives zero power');
end

function lt08()
f = hydraulics.friction(1e5, 5.8e-4);
tf.assert_close(f, 0.02064, 0.02, 'rel', 'LT-08 Colebrook');
end

function lt11(ctx)
[cfg, props, EB, ~, st] = setup('A', ctx); HL = EB.heat_loss;
G = thermal.geometry(cfg.configuration, st, EB);
r = thermal.case_loss(G, 0.325, HL.T_amb_mean, HL.wind, HL, props, HL.T_amb_mean);
q = [r.rows.Q];
tf.assert_true(abs(q(1)) <= 1e-9 && abs(q(3)) <= 1e-9, sprintf('shell %.3g W, bottom %.3g W', q(1), q(3)));
tf.assert_true(q(2) > 0, 'top head loses the sky-radiation term');
end

function lt12(ctx)
H = hyd('B', ctx);
c = hydraulics.circuit(H, 'P-201', 1e-9 / H.flow.dis);
tf.assert_true(c.bed.dp <= 1e-6, sprintf('bed dp %.3g Pa', c.bed.dp));
end

function lt16(ctx)
CM = io.read_model('cost_model.json', ctx); v = cost.active(CM, struct()); v.LF = 1.02;
q = cost.quantities(CM, 'Base', 'reference'); q.NV = 0;
r = cost.compute(CM, v, q, 'Base');
tf.assert_true(r.items(1).cost == 0, 'count 0 gives zero purchased cost');
end
