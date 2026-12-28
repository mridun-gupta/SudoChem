"""P18: generate MATLAB configuration and interface files from the frozen P16 benchmark set.

Outputs
  config/case_A.json … case_D.json, config/base_case.json  — case configuration (Data_Schema §2: parameter objects)
  tests/fixtures/sz_case_A.json … sz_case_D.json           — EQUIPMENT-INTERFACE FIXTURES: the storage geometry,
        heat-loss tables, line list and hydraulic data that equipment_sizing.m will compute in P19. Here they are
        exported from the Python CALC-07/08/09/11 chain (frozen P16) so that the P18 balance modules can be verified
        in isolation. P19 replaces them with MATLAB-computed values and the regression is rerun.
  config/benchmark_map.csv                                  — expected_outputs ID -> results field (P18 rows)
  config/bounds.csv                                          — field bounds used by input_validation.m

Nothing is retyped: values come from 06_tests/Benchmark_Cases/Case_*_inputs.json (frozen) and from the Python
modules' own constants (calc10_engine.A, F_USE, SCHED, IDLE, CIRC; calc07_engine), so the source is single.
"""
import os, sys, json, csv, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # 05_matlab
PRJ = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(PRJ, '03_calcs'))
os.chdir(os.path.join(PRJ, '03_calcs'))
import calc10_engine as E
import calc07_engine as C7E
from calc10_props import rho_oil
BM = os.path.join(PRJ, '06_tests', 'Benchmark_Cases')
CASE_CN = {'A': ('Base', 300.15), 'B': ('Alt-1', 300.15), 'C': ('Alt-1', 275.15), 'D': ('Alt-2', 300.15)}

def P(v, unit, source, prov='SOURCED'):
    return dict(value=v, unit=unit, source=source, provenance=prov)
AS = 'ASSUMED-ILLUSTRATIVE'

def config(case):
    cn, Ta = CASE_CN[case]
    fz = json.load(open(os.path.join(BM, f'Case_{case}_inputs.json')))
    db, c10 = fz['design_basis'], fz['storage']['cfg_CALC10']
    A = E.A
    medium = {'Base': 'water', 'Alt-1': 'T66+quartzite', 'Alt-2': 'concrete+T66'}[cn]
    cfg = dict(
        meta=dict(case=case, title=fz['title'], configuration=cn, frozen_ref=f'06_tests/Benchmark_Cases/Case_{case}_inputs.json (P16)',
                  created_by='tools/make_configs.py', sz_fixture=f'tests/fixtures/sz_case_{case}.json',
                  note='Equipment quantities come from the sz fixture until equipment_sizing.m exists (P19).'),
        design_basis=dict(
            Q_dis=P(db['Q_dis_W'], 'W', 'DBP-03'),
            tau_dis=P(db['tau_dis_h'], 'h', 'DBP-04'),
            E_use_target=P(db['E_use_MWh'], 'MWh', 'DBP-05'),
            eta_dis=P(C7E.eta_dis, '1', 'A-049', AS),
            f_use=P(E.F_USE[cn], '1', {'Base': 'A-051', 'Alt-1': 'SRC-06 (A-061)', 'Alt-2': 'A-068'}[cn], AS),
            f_loss_day=P(C7E.f_loss_day, '1', 'DBP-24'),
            t_hold=P(C7E.t_hold, 'h', 'DBP-18'),
            T0=P(db['T0_K'], 'K', 'DBP-31'),
            P0=P(db['P0_Pa'], 'Pa', 'DBP-31'),
            T_amb=P(round(Ta - 273.15, 2), 'degC', 'DBP-28 annual mean 27 °C' if Ta > 290 else 'DBP-27 design minimum 2 °C (Case C boundary)'),
            cycles_per_yr=P(db['cycles_per_yr'], '1', 'DBP-17')),
        storage=dict(
            medium=P(medium, '1', 'Selection_Rationale / OI-02'),
            T_charge_in=P(c10['T101'], 'K', 'CALC-10 S-101 (DBP-15)'),
            T_return_hx=P(c10['Tret_hx'], 'K', 'CALC-10 HX-D return (DBP-14)'),
            dT_internal=P(c10['dint'], 'delta_degC', {'Base': 'two-zone water (no internal approach)', 'Alt-1': 'A-108', 'Alt-2': 'A-108 (δ = 10 K)'}[cn],
                          'CALCULATED' if cn == 'Base' else AS),
            gas_location=P(c10['gas'], '1', 'A-107 (hot zone / TK-302)', AS),
            T_gas_tank=P(423.15 if cn == 'Alt-2' else 0.0, 'K', 'A-107 (TK-302 at 150 °C, Alt-2 only)', AS),
            p_gas=P(c10['p'], 'Pa', 'CALC-07 CB.6 p_op (base) / blanket P0 + 5 kPa (Alt)', 'CALCULATED' if cn == 'Base' else AS),
            p_return=P(c10['p102'], 'Pa', 'CALC-10 S-102 return pressure', 'CALCULATED' if cn == 'Base' else AS),
            dead_fraction=P(0.05 if cn == 'Base' else 0.0, '1', 'A-052 (diffuser dead zone 5 % of vessel water)', AS),
            cp_steel=P(500.0, 'J/(kg*K)', 'A-070', AS),
            rho_steel=P(7850.0, 'kg/m3', 'CALC-08/10 carbon-steel density (pipe wall heat capacity)', AS),
            tk_inventory_fraction=P(0.2 if cn == 'Alt-2' else 0.0, '1', 'CALC-10 gas_volume(): cold oil held in TK-302 = 0.2 x oil inventory (Alt-2)', AS),
            T_oil_ref=P(433.15, 'K', 'CALC-10 gas_volume(): reference temperature of the cold register oil (Alt-2)', AS),
            trouton_J_molK=P(88.0, 'J/(mol*K)', 'A-112 (Trouton rule for T66 vapour enthalpy)', AS)),
        user=dict(
            Q_user=P(A['Q_user'], 'W', 'DBP-03'),
            T_supply_in=P(A['T301'], 'K', 'DBP-11 (S-301, 140 °C)'),
            T_supply_out=P(A['T302'], 'K', 'CALC-07 common basis (S-302, 180 °C)'),
            p_user=P(A['p_u'] / 1e5, 'bar_a', 'A-103', AS),
            dp_user=P(A['dp_u'] / 1e5, 'bar', 'A-103', AS),
            Q_hx_shell=P(A['Q_shell'][cn] / 1e3, 'kW', 'A-104', AS)),
        operation=dict(
            schedule_names=P([s[0] for s in E.SCHED], '1', 'DBP-16/DBP-19; A-106 daily cycle D1/C/H1/D2/H2'),
            schedule_start=P([s[1] for s in E.SCHED], 'h', 'DBP-16/DBP-19'),
            schedule_end=P([s[2] for s in E.SCHED], 'h', 'DBP-16/DBP-19'),
            schedule_mode=P([s[3] for s in E.SCHED], '1', 'DBP-16/DBP-19'),
            idle_before_D1=P(E.IDLE['dis']['D1'], 'h', 'CALC-10 §2'), idle_before_D2=P(E.IDLE['dis']['D2'], 'h', 'CALC-10 §2'),
            idle_before_C=P(E.IDLE['ch']['C'], 'h', 'CALC-10 §2'),
            T_makeup=P(A['T_mu'], 'K', 'A-110', AS),
            water_sample=P(A['water_sample_kg'], 'kg', 'A-111', AS),
            oil_degr_frac_yr=P(A['oil_degr_frac_yr'], '1', 'A-111', AS),
            f_mix=P(A['f_mix'], '1', 'A-113', AS),
            reserve_share=P(0.5, '1', 'CALC-10 shift_to_reserve(): minimum hot inventory = 0.5 x (heel + unusable share)', AS),
            vfd=P(True, '1', 'CALC-09 recommendation (VFD)'),
            dp_cv_throttle=P(50.0, 'kPa', 'A-089 (throttling variant only; not used with VFD)', AS)),
        drives=dict(eta_pump=P(A['eta_p'], '1', 'A-094', AS), eta_motor=P(A['eta_m'], '1', 'A-094', AS), eta_vfd=P(A['eta_vfd'], '1', 'A-101', AS)),
        circuits={k: P(v, '1', 'PFD / Line_List (P11)') for k, v in E.CIRC[cn].items()},
        numerics=dict(dt=P(60.0, 's', 'CALC-10 §2'), max_cycles=P(60, '1', 'CALC-10'), max_cycles_refine=P(40, '1', 'CALC-10'),
                      tol_dM_rel=P(1e-7, '1', 'CALC-10'), tol_dT=P(1e-4, 'K', 'CALC-10'), tol_dM_rel_refine=P(1e-8, '1', 'CALC-10'),
                      tol_dT_refine=P(1e-5, 'K', 'CALC-10'), tol_makeup_rel=P(1e-6, '1', 'CALC-10'),
                      gas_iter_max=P(30, '1', 'CALC-10'), tol_gas_M=P(1e-8, 'kg', 'CALC-10'), tol_gas_T=P(1e-9, 'K', 'CALC-10'),
                      eps_floor=P(1.0, 'kg', 'A-114 / DR-10'), shift_tol=P(1.0, 'kg', 'CALC-10 shift_to_reserve'),
                      record_every=P(10, '1', 'CALC-10 (log every 10 steps)'),
                      shift_iter=P(3, '1', 'CALC-10 shift_to_reserve'), disch_flow_iter=P(4, '1', 'CALC-10 discharge flow fixed point'),
                      init_hot_fraction=P(0.30, '1', 'CALC-10 periodic(): initial hot-zone share (start value only)'),
                      init_charge_factor=P(0.95, '1', 'CALC-10 periodic(): initial charge flow / nominal (start value only)'),
                      T_gas_table_lo=P(400.0 if cn == 'Base' else 422.15, 'K', 'gas-space table lower bound (Alt: lowest SRC-03 p_v row)'),
                      T_gas_table_hi=P(492.0 if cn == 'Base' else 590.0, 'K', 'CALC-10 GasTab upper bound'),
                      dT_gas_table=P(0.05, 'K', 'CALC-10 GasTab step')))
    return cfg

def fixture(case):
    cn, Ta = CASE_CN[case]
    c = E.build(cn); LM = E.LossModel(cn, Ta, c['t_ins'])
    c8 = E.CASES8[cn]
    roles = {'Base': {'shell': 'split', 'top head': 'hot', 'bottom head': 'cold'},
             'Alt-1': {'shell': 'split', 'roof': 'hot'},
             'Alt-2': {'long sides (2)': 'split', 'top': 'split', 'ends (2)': 'half'}}[cn]
    loss = dict(Ta_K=Ta, N=LM.N, ftb=LM.ftb, t_ins_m=c['t_ins'], grid_C=list(LM.grid),
                surfaces=[dict(name=s, role=roles[s], Q_W=list(LM.rows[s])) for s in LM.rows],
                foundation=dict(role={'Base': 'none', 'Alt-1': 'cold', 'Alt-2': 'split'}[cn], Q_W=list(LM.fnd) if LM.fnd is not None else []),
                pipe_nps=list(E.OD.keys()), pipe_W_per_m=[list(LM.qp[k]) for k in E.OD],
                source='calc08_engine.surface()/foundation() via calc10_engine.LossModel (CALC-08 model, P16 frozen)')
    lines = [dict(tag=l['tag'], nps=l['nps'], ID_m=l['ID'], OD_m=E.OD[l['nps']], L_m=l['L'], n=l['n'], T_nom_K=l['T']) for l in c['lines']]
    st = dict(kind=c['kind'])
    if cn == 'Base':
        b = E.C7['base']
        st.update(V_total=c['Vtot'], M_water=c['Mw'], M_act=c['M_act'], V_gross=b['V_gross'], p_op=c['p'])
    elif cn == 'Alt-1':
        a = E.C7['alt1']
        st.update(parts=[dict(material='quartzite', mass_kg=a['filler_t'] * 1e3), dict(material='T66', mass_kg=a['oil_t'] * 1e3)],
                  V_shell=c['V_shell'], V_solid=c['V_solid'], M_oil=c['M_oil'], V_gross=math.pi * 49 / 4 * a['H_shell'])
    else:
        a = E.C7['alt2']; V = a['V_storage']; tpm = 132 * 9 / 20
        Vst = math.pi / 4 * (0.018 ** 2 - 0.014 ** 2) * tpm; Vo = math.pi / 4 * 0.014 ** 2 * tpm
        st.update(parts=[dict(material='concrete', mass_kg=a['concrete_t'] * 1e3), dict(material='steel', mass_kg=Vst * V * 7850),
                         dict(material='T66', mass_kg=Vo * V * rho_oil(433.15))],
                  V_tk=c['V_tk'], V_inv=c['V_inv'], V_reg_oil_cold=c['V_reg_oil_cold'], M_oil=c['M_oil'], V_gross=a['V_storage'] + a['V_exp_tank'])
    hyd = dict(dp_field_a=c['dp_field'][0], dp_field_b=c['dp_field'][1], mdot_field_n=c['mdot_field_n'],
               pump_dis=dict(tag='P-201', dp_n=c['pump']['dp'], mdot_n=c['pump']['mn']),
               source='CALC-09 field-loop Δp; CALC-11 pump_update (P16 INC-01); CALC-09 flows')
    if 'pump_ch' in c:
        hyd['pump_ch'] = dict(tag='P-101', dp_fixed=c['pump_ch']['fixed'], dp_dyn=c['pump_ch']['dyn'], mdot_n=c['pump_ch']['mn'])
    return dict(meta=dict(case=case, configuration=cn, kind='EQUIPMENT-INTERFACE FIXTURE',
                          produced_by='tools/make_configs.py from Python CALC-07/08/09/11 results (frozen P16)',
                          replaced_by='equipment_sizing.m stages storage/heatloss/hydraulics (P19)'),
                storage=st, loss=loss, lines=lines, hydraulics=hyd)

os.makedirs(os.path.join(ROOT, 'config'), exist_ok=True)
for case in 'ABCD':
    json.dump(config(case), open(os.path.join(ROOT, 'config', f'case_{case}.json'), 'w'), indent=1, ensure_ascii=False)
    json.dump(fixture(case), open(os.path.join(ROOT, 'tests', 'fixtures', f'sz_case_{case}.json'), 'w'), indent=None, ensure_ascii=False)
open(os.path.join(ROOT, 'config', 'base_case.json'), 'w').write(open(os.path.join(ROOT, 'config', 'case_A.json')).read())

# ---------------------------------------------------------------- benchmark map (P18-owned rows)
MAP = {'E01': ('eb.capacity.E_nom', 'J', 'MWh_th', 1 / 3.6e9), 'E02': ('eb.E_use', 'J', 'MWh_th', 1 / 3.6e9),
       'E03': ('eb.E_ch', 'J', 'MWh_th', 1 / 3.6e9), 'E04': ('eb.E_dis', 'J', 'MWh_th', 1 / 3.6e9),
       'E05': ('eb.eta_st', '1', '–', 1), 'E06': ('eb.eta_rt', '1', '–', 1), 'E07': ('ex.eta_ex_KPI', '1', '–', 1),
       'E08': ('ex.XD_total', 'J', 'kWh', 1 / 3.6e6), 'E09': ('ex.Sgen_total', 'J/K', 'kJ/K', 1e-3), 'E10': ('ex.gs_residual', '1', '–', 1),
       'R-eps_t': ('mb.cycle.eps_t', '%', '%', 1), 'R-eps_o': ('mb.cycle.eps_o', '%', '%', 1), 'R-eps_N2': ('mb.cycle.eps_N2', '%', '%', 1),
       'R-E_res_o': ('eb.closure.res_o', 'J', 'kWh', 1 / 3.6e6), 'E11': ('eb.W_el', 'J', 'kWh_e', 1 / 3.6e6),
       'E12': ('eb.f_util', '1', '–', 1), 'K-vE': ('eb.kpi.v_E', 'm3/J', 'm³/MWh', 3.6e9), 'K-epump': ('eb.kpi.e_pump', '1', 'kWh_e/MWh_th', 1e3)}
exp = list(csv.DictReader(open(os.path.join(BM, 'expected_outputs.csv'))))
with open(os.path.join(ROOT, 'config', 'benchmark_map.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['ID', 'results_path', 'unit_SI', 'unit_expected', 'conversion', 'owner_module', 'note'])
    n = 0
    for r in exp:
        key = r['ID'].split('-', 1)[1]
        if key in MAP:
            pth, u, ue, cf = MAP[key]
            mod = pth.split('.')[0]; mod = {'eb': 'energy_balance', 'mb': 'material_balance', 'ex': 'entropy_exergy'}[mod]
            assert ue.replace('_th', '').replace('_e', '') in r['Unit'].replace('_th', '').replace('_e', '') or ue == '–' or ue == '%', (r['ID'], ue, r['Unit'])
            w.writerow([r['ID'], pth, u, r['Unit'], repr(cf), mod, 'P18']); n += 1
print('benchmark rows mapped for P18:', n)

# ---------------------------------------------------------------- bounds (input_validation)
B = [
 ('design_basis.Q_dis', 'power', 'W', 1, 1e5, 1e8, 'all', 'plausibility (0.1–100 MW)', ''),
 ('design_basis.tau_dis', 'time', 's', 1, 3600, 7 * 86400, 'all', 'plausibility', ''),
 ('design_basis.E_use_target', 'energy', 'J', 1, 3.6e9, 3.6e13, 'all', 'plausibility', ''),
 ('design_basis.eta_dis', 'dimensionless', '1', 1, 0.5, 1.0, 'all', 'physical (≤ 1)', ''),
 ('design_basis.f_use', 'dimensionless', '1', 1, 0.3, 1.0, 'all', 'physical (≤ 1)', ''),
 ('design_basis.f_loss_day', 'dimensionless', '1', 1, 0.0, 0.2, 'all', 'plausibility', ''),
 ('design_basis.t_hold', 'time', 's', 1, 0, 7 * 86400, 'all', 'plausibility', ''),
 ('design_basis.T0', 'temperature', 'K', 1, 273.15, 323.15, 'all', 'dead state', ''),
 ('design_basis.P0', 'pressure', 'Pa', 1, 8.0e4, 1.1e5, 'all', 'dead state', ''),
 ('design_basis.T_amb', 'temperature', 'K', 1, 263.15, 323.15, 'all', 'site range incl. 49 °C extreme', ''),
 ('design_basis.cycles_per_yr', 'dimensionless', '1', 1, 1, 366, 'all', 'calendar', ''),
 ('storage.T_charge_in', 'temperature', 'K', 1, 373.15, 492.15, 'Base', 'water table range; subcooling checked separately (EQ-V06)', ''),
 ('storage.T_charge_in', 'temperature', 'K', 1, 373.15, 618.15, 'Alt-1;Alt-2', 'SRC-03 T66 max bulk 345 °C', ''),
 ('storage.T_return_hx', 'temperature', 'K', 1, 373.15, 492.15, 'all', 'liquid range', ''),
 ('storage.dT_internal', 'temperature difference', 'K', 1, 0, 30, 'all', 'approach', ''),
 ('storage.p_gas', 'pressure', 'Pa', 1, 9.0e4, 3.5e6, 'all', 'design 25 bar(g) base', ''),
 ('storage.p_return', 'pressure', 'Pa', 1, 9.0e4, 3.5e6, 'all', '', ''),
 ('storage.dead_fraction', 'dimensionless', '1', 1, 0, 0.3, 'all', '', ''),
 ('storage.cp_steel', 'specific heat', 'J/(kg*K)', 1, 400, 700, 'all', 'carbon steel range', ''),
 ('user.Q_user', 'power', 'W', 1, 1e5, 1e8, 'all', '', ''),
 ('user.T_supply_in', 'temperature', 'K', 1, 300, 470, 'all', 'user liquid range at p_user', ''),
 ('user.T_supply_out', 'temperature', 'K', 1, 300, 470, 'all', '', ''),
 ('user.p_user', 'pressure', 'Pa', 1, 2e5, 3.0e6, 'all', '', ''),
 ('user.dp_user', 'pressure difference', 'Pa', 1, 0, 5e5, 'all', '', ''),
 ('user.Q_hx_shell', 'power', 'W', 1, 0, 1e5, 'all', '', ''),
 ('operation.T_makeup', 'temperature', 'K', 1, 275, 330, 'all', '', ''),
 ('operation.water_sample', 'mass', 'kg', 1, 0, 1000, 'all', '', ''),
 ('operation.oil_degr_frac_yr', 'dimensionless', '1', 1, 0, 0.2, 'all', '', ''),
 ('drives.eta_pump', 'dimensionless', '1', 1, 0.2, 0.92, 'all', 'pump efficiency range', ''),
 ('drives.eta_motor', 'dimensionless', '1', 1, 0.6, 0.99, 'all', '', ''),
 ('drives.eta_vfd', 'dimensionless', '1', 1, 0.8, 1.0, 'all', '', ''),
 ('numerics.dt', 'time', 's', 1, 1, 600, 'all', 'explicit step (60 s verified)', ''),
 ('storage.rho_steel', 'density', 'kg/m3', 1, 7000, 8100, 'all', 'steels', ''),
 ('storage.tk_inventory_fraction', 'dimensionless', '1', 1, 0, 1, 'all', '', ''),
 ('operation.reserve_share', 'dimensionless', '1', 1, 0, 1, 'all', '', ''),
 ('numerics.init_hot_fraction', 'dimensionless', '1', 1, 0.05, 0.95, 'all', '', ''),
]
with open(os.path.join(ROOT, 'config', 'bounds.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['path', 'kind', 'unit_SI', 'required', 'min', 'max', 'applies_to', 'source', 'note'])
    for b in B: w.writerow(b)
print('configs, fixtures, bounds written')
