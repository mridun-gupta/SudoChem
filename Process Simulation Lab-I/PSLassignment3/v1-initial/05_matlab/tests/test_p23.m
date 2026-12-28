function tests = test_p23(ctx)
%TEST_P23  P23 (Rev B) defect-fix tests: E-201 fixed point, motor range, T_sat, vacuum check, warnings, regime flag.
%
%   TS-P23-01  main('A', 'MaxPasses', 1): status COMPLETE_NOT_CONVERGED, hx_converged false; with 'Strict' the run
%              throws ENERGY025:main:notConverged (D22-04 / P22b-04)
%   TS-P23-01b main('A') default: hx_converged true within MaxPasses, |ΔΔP| < HxTol, passes = 2 (frozen chain unchanged)
%   TS-P23-02  hydraulics stage with an IEC list that is too short -> ENERGY025:equipment_sizing:motorRange,
%              not an index error (D22-06 / P22b-05)
%   TS-P23-03  Case A: T_sat_op = T_sat(p_op) from the saturation table, subcooling 10 K ± 0.01 (D22-08 / P22b-06)
%   TS-P23-04  EQ-V09 vacuum screening: Case A evaluated, p_end < P_atm and flag raised; hand formula reproduced;
%              Case D reported as not evaluated (P22b-09)
%   TS-P23-05  property_models raises the concrete-cp extrapolation warning only for Alt-2 (P22b-11)
%   TS-P23-06  Alt-2 tube register regime string present in the P-201 circuit regimes (P22b-10)
%   TS-P23-07  energy_balance exposes E_del equal to E_use (delivered heat) (P22b-12)
%
% DEPENDENCIES  main, input_validation, property_models, equipment_sizing, energy_balance, tests/+tf
% STATUS  P23 Rev B (2026-11-25)
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
u = @(n, f) struct('name', n, 'fn', f, 'category', 'p23-unit', 'platform', 'any');
g = @(n, f) struct('name', n, 'fn', f, 'category', 'p23-integration', 'platform', 'any');
tests(end + 1) = u('TS-P23-02', @() p23_02(ctx));
tests(end + 1) = u('TS-P23-03', @() p23_03(ctx));
tests(end + 1) = u('TS-P23-04', @() p23_04(ctx));
tests(end + 1) = u('TS-P23-05', @() p23_05(ctx));
tests(end + 1) = u('TS-P23-06', @() p23_06(ctx));
tests(end + 1) = g('TS-P23-01', @() p23_01(ctx));
tests(end + 1) = g('TS-P23-01b', @() p23_01b(ctx));
tests(end + 1) = g('TS-P23-07', @() p23_07(ctx));
end

function [cfg, props] = setup(c, ctx)
ws = warning('off', 'all');
cfg = input_validation(sprintf('case_%s.json', c), ctx);
props = property_models(cfg, ctx);
warning(ws);
end

function p23_01(ctx)
r = main('A', 'Ctx', ctx, 'OutRoot', ctx.testOut, 'LogLevel', 'ERROR', 'Stamp', 'p23nc', 'MaxPasses', 1, 'Stages', {});
tf.assert_true(strcmp(r.meta.status, 'COMPLETE_NOT_CONVERGED'), ['TS-P23-01 status ' r.meta.status]);
tf.assert_true(~r.meta.convergence.hx_converged && r.meta.convergence.hx_passes == 1, 'TS-P23-01 convergence record');
tf.assert_error(@() main('A', 'Ctx', ctx, 'Write', false, 'LogLevel', 'ERROR', 'MaxPasses', 1, 'Strict', true, 'Stages', {}), ...
                'ENERGY025:main:notConverged');
end

function p23_01b(ctx)
r = main('A', 'Ctx', ctx, 'Write', false, 'LogLevel', 'ERROR', 'Stages', {});
c = r.meta.convergence;
tf.assert_true(c.hx_converged && c.hx_passes == 2 && c.hx_dP_change_Pa < c.hx_tol_Pa, ...
               sprintf('TS-P23-01b passes %d, |dP| %.3g Pa', c.hx_passes, c.hx_dP_change_Pa));
end

function p23_02(ctx)
[cfg, props] = setup('B', ctx);
sz = equipment_sizing(cfg, props, 'storage', ctx);
sz = equipment_sizing(cfg, props, 'heatloss', sz);
sz.basis.EB.hydraulics.IEC = [0.37 0.55];
tf.assert_error(@() equipment_sizing(cfg, props, 'hydraulics', sz), 'ENERGY025:equipment_sizing:motorRange');
end

function p23_03(ctx)
[cfg, props] = setup('A', ctx);
sz = equipment_sizing(cfg, props, 'storage', ctx);
tf.assert_close(sz.vessel.T_sat_op, ptab.uinv(props.sat, 1, sz.vessel.p_op), 1e-9, 'abs', 'TS-P23-03 T_sat_op');
tf.assert_close(sz.vessel.subcooling_K, 10.0, 0.01, 'abs', 'TS-P23-03 subcooling');
end

function p23_04(ctx)
[cfg, props] = setup('A', ctx);
sz = equipment_sizing(cfg, props, 'storage', ctx);
v = sz.vessel.vacuum;
tf.assert_true(v.evaluated && v.vacuum && v.p_end < v.P_atm, 'TS-P23-04 Case A vacuum not flagged');
hand = v.p_inert0 * (v.T_end / v.T0) * (v.Vg0 / v.Vg_end) + 706;
tf.assert_close(v.p_end, hand, 1e-12, 'rel', 'TS-P23-04 EQ-V09 formula');
tf.assert_true(any(~cellfun(@isempty, strfind(sz.flags, 'EQ-V09'))), 'TS-P23-04 flag missing');
[cfgD, propsD] = setup('D', ctx);
szD = equipment_sizing(cfgD, propsD, 'storage', ctx);
tf.assert_true(~szD.vessel.vacuum.evaluated, 'TS-P23-04 Case D should be reported as not evaluated');
end

function p23_05(ctx)
ws = warning('off', 'all'); cfgA = input_validation('case_A.json', ctx); cfgD = input_validation('case_D.json', ctx); warning(ws);
w0 = warning('on', 'ENERGY025:property_models:extrapolated');   % lastwarn is not updated for disabled warnings (Octave)
lastwarn(''); property_models(cfgA, ctx); mA = lastwarn();       % concrete is loaded after T66, so it would be the last
lastwarn(''); property_models(cfgD, ctx); mD = lastwarn();
warning(w0);
tf.assert_true(isempty(strfind(mA, 'Concrete')), 'TS-P23-05 concrete warning raised for Base');
tf.assert_true(~isempty(strfind(mD, 'Concrete')), 'TS-P23-05 concrete warning missing for Alt-2');
end

function p23_06(ctx)
[cfg, props] = setup('D', ctx);
sz = equipment_sizing(cfg, props, 'storage', ctx);
sz = equipment_sizing(cfg, props, 'heatloss', sz);
sz = equipment_sizing(cfg, props, 'hydraulics', sz);
R = sz.pumps.P201.circuits.normal.regimes;
tf.assert_true(any(~cellfun(@isempty, strfind(R, 'tube register:'))), 'TS-P23-06 register regime not reported');
end

function p23_07(ctx)
c = tf.get_case('A', ctx);
tf.assert_true(isfield(c.eb, 'E_del') && c.eb.E_del == c.eb.E_use, 'TS-P23-07 E_del missing or different');
end
