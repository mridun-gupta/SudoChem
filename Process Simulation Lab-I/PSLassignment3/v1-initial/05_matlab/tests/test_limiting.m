function tests = test_limiting(ctx)
%TEST_LIMITING  Limiting cases owned by the P18 modules (Limiting_Cases.csv) plus module unit checks.
%   LT-03, LT-13, LT-14: closed-form; LT-04, LT-05, LT-15: evaluated on the cyclic-steady-state runs of all
%   benchmark cases (shared with test_regression through tf.get_case). Category 'limiting'.
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
tests(end + 1) = mk('LT-03', @() t_lt03(ctx));
tests(end + 1) = mk('LT-13', @() t_lt13(ctx));
tests(end + 1) = mk('LT-14', @() t_lt14(ctx));
tests(end + 1) = mk('LT-04', @() t_lt04(ctx));
tests(end + 1) = mk('LT-05', @() t_lt05(ctx));
tests(end + 1) = mk('LT-15', @() t_lt15(ctx));
tests(end + 1) = mk('UT-EB-01', @() t_capacity(ctx), 'unit');
tests(end + 1) = mk('UT-EB-02', @() t_stored_vs_calc07(ctx), 'unit');
tests(end + 1) = mk('UT-MB-01', @() t_mb_input(ctx), 'unit');
end

function t = mk(n, f, c)
if nargin < 3, c = 'limiting'; end
t = struct('name', n, 'fn', f, 'category', c, 'platform', 'any');
end

function [cfg, p] = base(ctx)
persistent cc pp
if isempty(cc)
    ws = warning('off', 'all');
    cc = input_validation('case_A.json', ctx);
    pp = property_models(cc, ctx);
    warning(ws);
end
cfg = cc; p = pp;
end

function t_lt03(ctx)
[cfg, p] = base(ctx);
s = struct('medium', 'water', 'm', 250661.23, 'T_hot', 423.15, 'T_cold', 423.15, 'p', cfg.storage.p_gas);
eb = energy_balance(cfg, p, [], 'Mode', 'stored', 'Stored', s);
tf.assert_true(eb.E_stored == 0, 'E must be exactly 0 for T_hot = T_cold');
s.medium = 'T66'; eb = energy_balance(cfg, p, [], 'Mode', 'stored', 'Stored', s);
tf.assert_true(eb.E_stored == 0, 'T66: E = 0');
end

function t_lt13(ctx)
[cfg, p] = base(ctx);
x = p.water.state(cfg.design_basis.T0, cfg.design_basis.P0);
ex0 = (x(2) - p.water.h0) - cfg.design_basis.T0 * (x(3) - p.water.s0);
tf.assert_true(ex0 == 0, sprintf('physical exergy at dead state = %g J/kg', ex0));
m = ptab.ui(p.mat.T66, cfg.design_basis.T0);
tf.assert_close(m(1) - cfg.design_basis.T0 * m(2), 0, 1e-9, 'abs', 'oil dead state');
end

function t_lt14(ctx)
[cfg, p] = base(ctx);
for med = {'water', 'T66', 'quartzite', 'concrete'}
    s = struct('medium', med{1}, 'm', 1.234e5, 'T_hot', 480, 'T_cold', 420, 'p', cfg.storage.p_gas);
    a = energy_balance(cfg, p, [], 'Mode', 'stored', 'Stored', s);
    s.m = 2 * s.m;
    b = energy_balance(cfg, p, [], 'Mode', 'stored', 'Stored', s);
    tf.assert_close(b.E_stored, 2 * a.E_stored, 1e-12, 'rel', ['LT-14 ' med{1}]);
end
end

function t_lt04(ctx)
for c = 'ABCD'
    r = tf.get_case(c, ctx);
    tf.assert_true(r.ex.min_src >= -1e-9 * 3.6e6 / r.cfg.design_basis.T0, sprintf('case %s min source %g J/K', c, r.ex.min_src));
end
end

function t_lt05(ctx)
for c = 'ABCD'
    r = tf.get_case(c, ctx);
    tf.assert_true(r.ex.gs_residual <= 1e-3, sprintf('case %s Gouy-Stodola residual %g', c, r.ex.gs_residual));
end
end

function t_lt15(ctx)
for c = 'ABCD'
    r = tf.get_case(c, ctx);
    P = r.mb.periods(strcmp({r.mb.periods.mode}, 'hold'));
    for k = 1:numel(P)
        % tank CV: inventory change equals vent/make-up/drain streams only (no process flow in hold)
        res = P(k).m_in_t - P(k).m_out_t - P(k).dM_t;
        tf.assert_true(abs(res) <= 1e-6, sprintf('case %s %s: residual %g kg', c, P(k).name, res));
        a = r.cyc.R.per(strcmp({r.cyc.R.per.name}, P(k).name)).acc;
        tf.assert_true(a.m_S101 == 0 && a.m_S201 == 0, 'no process flow in hold');
    end
end
end

function t_capacity(ctx)
[cfg, p] = base(ctx);
eb = energy_balance(cfg, p, [], 'Mode', 'capacity');
% hand calculation (CALC-07 §1): E_dis = 2 MW x 8 h = 57.6 GJ; f_hold = 0.02 x 16/24 = 0.0133333;
% E_nom = 57.6e9 / (0.98 x (0.90 - 0.0133333)) = 66.288169 GJ = 18.413380 MWh
tf.assert_close(eb.capacity.E_dis_req, 57.6e9, 1e-12, 'rel', 'E_dis');
tf.assert_close(eb.capacity.f_hold, 0.02 * 16 / 24, 1e-12, 'rel', 'f_hold');
tf.assert_close(eb.capacity.E_nom / 3.6e9, 57.6e9 / (0.98 * (0.90 - 0.02 * 16 / 24)) / 3.6e9, 1e-12, 'rel', 'E_nom');
tf.assert_error(@() energy_balance(cfg, p, [], 'Mode', 'nope'), 'ENERGY025:energy_balance:badMode');
tf.assert_error(@() energy_balance(cfg, p, []), 'ENERGY025:energy_balance:badInput');
end

function t_stored_vs_calc07(ctx)
% CALC-07 CB: M_act = E_nom / [h(210 °C) - h(150 °C)] at p_op with dh = 264 453.2196 J/kg (IAPWS-95)
[cfg, p] = base(ctx);
s = struct('medium', 'water', 'm', 1.0, 'T_hot', 483.15, 'T_cold', 423.15, 'p', cfg.storage.p_gas);
eb = energy_balance(cfg, p, [], 'Mode', 'stored', 'Stored', s);
tf.assert_close(eb.E_stored, 264453.21956807363, 2e-6, 'rel', 'Δh water 150→210 °C at p_op vs CALC-07');
end

function t_mb_input(ctx)
[cfg, p] = base(ctx);
tf.assert_error(@() material_balance(cfg, p, struct(), []), 'ENERGY025:material_balance:badInput');
tf.assert_error(@() entropy_exergy(cfg, p, struct(), struct(), []), 'ENERGY025:entropy_exergy:badInput');
end
