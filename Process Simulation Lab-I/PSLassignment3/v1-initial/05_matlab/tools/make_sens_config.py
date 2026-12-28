"""ENERGY-025 P20 — machine-readable sensitivity / optimisation configuration for sensitivity_optimisation.m.

Source of every range and step: 03_calcs/Sensitivity_Plan.csv (studies S-01…S-16, M-1, M-2), CALC-15 §4 (LHS inputs,
seed, N), CALC-15 §6 (decision variables, constraints CON-01…CON-16), 01_registers/Uncertainty.csv and the CALC-14
low/high input values (config/cost_model.json). The plan text of each study is copied into 'plan' for traceability.
Case letters: A = Base, B = Alt-1, D = Alt-2 (C is the Alt-1 cold-day boundary case, run in main but not a sensitivity
anchor). Output: config/sensitivity_config.json
"""
import csv, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.dirname(HERE); ROOT = os.path.dirname(M)
C = lambda t: round(t + 273.15, 6)
PLAN = {r['Study ID']: r for r in csv.DictReader(open(os.path.join(ROOT, '03_calcs', 'Sensitivity_Plan.csv')))}
CM = json.load(open(os.path.join(M, 'config', 'cost_model.json')))
CIN = {i['id']: i for i in CM['inputs']}
rng = lambda a, b, s: [round(float(x), 10) for x in np.arange(a, b + s / 2, s)]
ALL = ['A', 'B', 'D']

def S(id_, params, cases=ALL, flags=None, metrics=None, note=''):
    p = PLAN[id_]
    return dict(id=id_, title=p['Parameter'], cases=cases, params=params, flags=flags or {}, metrics=metrics or [], note=note,
                plan={k: p[k] for k in p if k not in ('Study ID',)})
P = lambda key, unit, vals, label=None: dict(key=key, unit=unit, values=vals, label=label or key)

studies = [
 S('S-01', [P('Q_dis', 'W', {c: [v * 1e6 for v in rng(1.0, 4.0, 0.25)] for c in ALL}, 'Rated thermal power')],
   flags=dict(reselect_ins=True, resize_lines=True, hx_redesign=True), metrics=['E_nom', 'V_gross', 'N_ves', 'FCI_T', 'FCI_L', 'LCOH_T', 'LCOH_L', 'SPEC_T', 'f_loss', 'P_el']),
 S('S-02', [P('T_hot', 'K', {'A': [C(t) for t in rng(190, 215, 5)], 'B': [C(t) for t in rng(260, 320, 5)], 'D': [C(t) for t in rng(260, 320, 5)]}, 'T_hot'),
            P('T_cold', 'K', {'A': [C(t) for t in rng(145, 160, 5)], 'B': [C(t) for t in rng(150, 180, 5)], 'D': [C(t) for t in rng(150, 180, 5)]}, 'T_cold')],
   flags=dict(grid2d=True, reselect_ins=True, hx_redesign=True), metrics=['E_nom', 'M_store', 'V_gross', 'eta_ex', 'ExD', 'p_op', 't_shell', 'FCI_T', 'LCOH_T', 'LCOH_L']),
 S('S-03', [P('tau_dis', 's', {c: [h * 3600.0 for h in rng(4, 12, 1)] for c in ALL}, 'Storage duration')],
   flags=dict(reselect_ins=True, hx_redesign=False), metrics=['E_use', 'V_gross', 'f_loss', 'eta_st', 'FCI_T', 'LCOH_T', 'LCOH_L']),
 S('S-04', [P('t_ins', 'm', {c: rng(0.10, 0.60, 0.025) for c in ALL}, 'Insulation thickness')],
   metrics=['Q_loss', 'f_loss', 'Ts_pp', 'Ts_max', 'C_ins_ann', 'E_loss_yr', 'TAC_T', 'LCOH_T']),
 S('S-05', [P('nps_dis', 'NPS', {c: ['2', '2.5', '3', '4', '5', '6'] for c in ALL}, 'Discharge-line NPS (P-201 discharge service)')],
   metrics=['dp_dis', 'P_el', 'v_dis_max', 'NPSH_margin_cold', 'C_pipe_ann', 'E_el_yr', 'TAC_T', 'LCOH_T']),
 S('S-06', [P('mu_scale', '1', {c: [0.8, 1.0, 1.5] for c in ALL}), P('cp_scale', '1', {c: [0.97, 1.0, 1.03] for c in ALL}),
            P('rho_scale', '1', {c: [0.98, 1.0, 1.02] for c in ALL}), P('eps', '1', {'B': [0.20, 0.25, 0.30]}),
            P('k_conc', 'W/(m*K)', {'D': [1.0, 1.6]})],
   metrics=['dp_dis', 'P_el', 'NPSH_margin', 'NPSH_margin_cold', 'E_nom', 'V_gross', 'eta_rt'],
   note='T66 properties only (Base water: IAPWS uncertainty negligible, NOT APPLICABLE). Concrete k: not represented in the steady surrogate (f_use fixed, A-068) — reported NOT APPLICABLE.'),
 S('S-07', [P('T_amb', 'K', {c: [C(t) for t in rng(2, 46, 4)] for c in ALL}, 'Ambient'), P('wind', 'm/s', {c: rng(0, 10, 2) for c in ALL}, 'Wind')],
   flags=dict(grid2d=True), metrics=['Q_loss', 'Ts_max', 'f_loss', 'P_tracing']),
 S('S-08', [P('eta_pump', '1', {c: rng(0.45, 0.75, 0.05) for c in ALL}, 'Pump efficiency')], metrics=['P_shaft', 'P_el', 'motor_kW', 'E_el_yr', 'OPEX_T', 'LCOH_T']),
 S('S-09', [P('ELEC', 'INR/kWh', {c: rng(5.20, 7.80, 0.65) + [10.0] for c in ALL}, 'Electricity tariff')], metrics=['OPEX_T', 'LCOH_T', 'LCOH_L']),
 S('S-10', [P('T66L', 'INR/L', {'B': [650, 716.67, 783.33, 850, 916.67, 983.33, 1050], 'D': [650, 716.67, 783.33, 850, 916.67, 983.33, 1050]}, 'T66 price'),
            P('CONCHT', '1', {'D': [1.2, 1.4, 1.5, 1.6, 1.8, 2.0]}, 'Concrete premium'),
            P('DMW', 'INR/t', {'A': [150, 180, 210, 240, 270, 300]}, 'DM water price')],
   cases=ALL, metrics=['FCI_T', 'FCI_L', 'LCOH_T', 'LCOH_L']),
 S('S-11', [P('N_ves', '1', {'A': [2, 3, 4, 5, 6]}), P('D_ves', 'm', {'A': rng(2.5, 4.0, 0.1)}), P('HD_bed', '1', {'B': rng(0.8, 1.6, 0.1)})],
   cases=['A', 'B'], flags=dict(grid2d_A=True, reselect_ins=True), metrics=['H', 'HD', 'steel_t', 'A_surf', 'Q_loss', 'bearing', 'FCI_T', 'LCOH_T', 'LCOH_L']),
 S('S-12', [P('AVAIL', '1', {c: rng(0.85, 0.98, 0.01) for c in ALL}, 'Availability')], metrics=['DELIV', 'LCOH_T', 'LCOH_L']),
 S('S-13', [P('r_flow', '1', {c: rng(0.30, 1.25, 0.05) for c in ALL}, 'Storage-side flow ratio')],
   metrics=['dp_dis', 'P_el', 'v_dis_max', 'v_suc_max', 'NPSH_margin', 'Q_hx', 'T_deliv']),
 S('S-14', [P('LF', '1', {c: rng(0.30, 1.0, 0.05) + [1.02] for c in ALL}, 'Location factor')], metrics=['FCI_T', 'LCOH_T']),
 S('S-15', [P('p_cushion', 'Pa', {'A': [p * 1e5 for p in rng(21.5, 24.0, 0.25)]}, 'N2 cushion set point')], cases=['A'],
   metrics=['subcool', 'subcool_PALL', 'margin_PAHH', 'N2_t', 'LCOH_T']),
 S('S-16', [P('T_ret', 'K', {c: [C(t) for t in rng(130, 150, 5)] for c in ALL}, 'User return temperature'),
            P('T_cut', 'K', {c: [C(t) for t in rng(175, 185, 5)] for c in ALL}, 'Discharge cut-off'),
            P('f_use', '1', {'A': [0.80, 0.85, 0.90, 0.95], 'B': [0.60, 0.65, 0.69, 0.75, 0.80], 'D': [0.60, 0.70, 0.75, 0.80, 0.85]}, 'Usable fraction (A-051/A-061/A-068 ranges)')],
   flags=dict(reselect_ins=True, hx_redesign=True), metrics=['T_cold', 'T_cut', 'E_nom', 'f_use', 'V_gross', 'FCI_T', 'LCOH_T'],
   note='The thermocline/concrete usable fraction is an assumption (A-051/A-061/A-068), not a function of the cut-off in CALC-07; the cut-off is checked through CON-11 and the usable fraction is varied over its register range as the recovery/yield proxy.'),
]
# M-1 Latin hypercube inputs (CALC-15 §4): cost drivers at CALC-14 low/high, technical inputs at Uncertainty.csv ranges
cost_ids = ['LF', 'T66L', 'CEPCI26', 'OS', 'DE', 'X', 'MAINT', 'DISC', 'AVAIL', 'ELEC', 'PK601', 'CONCHT', 'INSMAT', 'PIPEM']
lhs = []
for k in cost_ids:
    i = CIN[k]; lo, hi = (0.299, 1.02) if k == 'LF' else (min(i['low'], i['high']), max(i['low'], i['high']))
    lhs.append(dict(key=k, kind='cost', lo=lo, hi=hi, dist='uniform', source=('CALC-14 low/high' if k != 'LF' else 'LF_cal ≈ 0.299 to Towler 1.02 (D-14.1)')))
for key, lo, hi, src in [('mu_scale', 0.8, 1.5, 'U-47'), ('cp_scale', 0.97, 1.03, 'S-06'), ('k_ins_scale', 0.9, 1.2, 'U-48'), ('K_scale', 0.75, 1.5, 'U-48 / U-14'),
                         ('T_amb', C(2.0), C(46.0), 'DBP-27…29'), ('wind', 0.0, 10.0, 'U-26'), ('eta_pump', 0.45, 0.75, 'U-33'),
                         ('dp_hx', 0.3e5, 0.8e5, 'CALC-15 §4 (U-32)'), ('eps', 0.20, 0.30, 'S-06 (Alt-1 only)')]:
    lhs.append(dict(key=key, kind='tech', lo=lo, hi=hi, dist='uniform', source=src))
M1 = dict(id='M-1', N=1000, N_check=500, seed=20261122, inputs=lhs, cases=ALL,
          outputs=['LCOH_T', 'FCI_T', 'OPEX_T', 'eta_rt', 'eta_ex', 'Q_loss', 'dp_dis', 'dp_ch', 'P_el', 'NPSH_margin'],
          generator='Park–Miller minimal standard (multiplier 48271, modulus 2^31 − 1), seeded from 20261122 — identical streams in MATLAB and Octave',
          plan={k: PLAN['M-1'][k] for k in PLAN['M-1'] if k != 'Study ID'})
M2 = dict(id='M-2', surfaces=[
    dict(id='RS-1', x=dict(key='t_ins', values=rng(0.10, 0.60, 0.025)), y=dict(key='T_amb', values=[C(t) for t in rng(2, 46, 4)]), outputs=['Q_loss', 'f_loss', 'Ts_max'], cons=['CON-09', 'CON-10'], cases=ALL,
         note='Q_loss at the given ambient and 5 m/s; Ts_max at the given ambient, calm (CON-09 is defined at 49 °C calm)'),
    dict(id='RS-2', x=dict(key='nps_dis', values=['2', '2.5', '3', '4', '5', '6']), y=dict(key='r_flow', values=rng(0.30, 1.25, 0.05)), outputs=['dp_dis', 'v_dis_max', 'NPSH_margin', 'P_el'], cons=['CON-06', 'CON-07', 'CON-08'], cases=ALL),
    dict(id='RS-3', x=dict(key='T_hot', values={'A': [C(t) for t in rng(190, 215, 5)], 'B': [C(t) for t in rng(260, 320, 5)], 'D': [C(t) for t in rng(260, 320, 5)]}),
         y=dict(key='T_cold', values={'A': [C(t) for t in rng(145, 160, 5)], 'B': [C(t) for t in rng(150, 180, 5)], 'D': [C(t) for t in rng(150, 180, 5)]}),
         outputs=['LCOH_T', 'V_gross', 'eta_ex'], cons=['CON-04', 'CON-05', 'CON-11', 'CON-12', 'CON-16'], cases=ALL)],
    plan={k: PLAN['M-2'][k] for k in PLAN['M-2'] if k != 'Study ID'})
OPT = dict(id='OPT', objective='LCOH_T (Towler LF; ranking also reported at LF_cal)', method='block-coordinate grid search over the plan grids, then a compass (pattern) search on the continuous variables with a feasibility filter; infeasible candidates are rejected, never penalised or clipped',
           tol=dict(step_min={'t_ins': 0.025, 'T': 1.0, 'p': 0.05e5, 'D': 0.05, 'HD': 0.05}, max_sweeps=6),
           variables={'A': [dict(key='t_ins', lo=0.10, hi=0.60, step=0.025), dict(key='nps_dis', values=['3', '4', '5']), dict(key='nps_suc', values=['4', '5', '6']),
                            dict(key='N_ves', values=[3, 4, 5, 6]), dict(key='D_ves', lo=2.5, hi=4.0, step=0.1), dict(key='T_hot', lo=C(190), hi=C(215), step=5.0),
                            dict(key='T_cold', lo=C(145), hi=C(160), step=5.0), dict(key='p_cushion', lo=21.5e5, hi=24.0e5, step=0.25e5)],
                      'B': [dict(key='t_ins', lo=0.10, hi=0.60, step=0.025), dict(key='nps_dis', values=['3', '4', '5']), dict(key='nps_suc', values=['4', '5', '6']),
                            dict(key='HD_bed', lo=0.8, hi=1.6, step=0.1), dict(key='T_hot', lo=C(260), hi=C(320), step=5.0), dict(key='T_cold', lo=C(150), hi=C(180), step=5.0)],
                      'D': [dict(key='t_ins', lo=0.10, hi=0.60, step=0.025), dict(key='nps_dis', values=['3', '4', '5']), dict(key='nps_suc', values=['4', '5', '6']),
                            dict(key='T_hot', lo=C(260), hi=C(320), step=5.0), dict(key='T_cold', lo=C(150), hi=C(180), step=5.0)]},
           robustness=dict(N=200, note='re-evaluate x* over M-1-type samples of the technical inputs; report P(constraint violation)'))
CONS = [
 dict(id='CON-01', text='Usable energy E_use ≥ 16.0 MWh_th per cycle (scaled with power × duration in S-01/S-03)'),
 dict(id='CON-02', text='Base fill: φ_max ≤ 0.95 and φ_min ≥ 0.85 + 0.03 (LAL margin)'),
 dict(id='CON-03', text='Alt fill: Alt-1 ullage ≥ 0.5 m; Alt-2 TK-302 swing within 10–90 % (by sizing rule)'),
 dict(id='CON-04', text='Base subcooling T_sat(p) − T_hot ≥ 10 K at normal pressure and ≥ 0 K at PALL 21.0 bar(a)'),
 dict(id='CON-05', text='Alt T_hot ≤ 330 °C design (bulk limit 345 °C)'),
 dict(id='CON-06', text='Suction velocity ≤ 1.0 m/s at 1.25 × flow'),
 dict(id='CON-07', text='Discharge velocity ≤ 2.5 m/s at 1.25 × flow'),
 dict(id='CON-08', text='NPSHa − NPSH3 ≥ 1.0 m incl. cold restart (60 °C oil)'),
 dict(id='CON-09', text='Surface ≤ 60 °C at 49 °C calm'),
 dict(id='CON-10', text='Standing loss ≤ 2 % E_nom per day at 27 °C'),
 dict(id='CON-11', text='Delivered temperature ≥ 180 °C: E-201 hot-end approach > 0 with T_hot − cut-off ≥ HX approach'),
 dict(id='CON-12', text='T_cold ≥ T_return + 10 K'),
 dict(id='CON-13', text='Oil ≥ 20 °C everywhere: tracing installed (Alt) — design check, always met by the tracing rule'),
 dict(id='CON-14', text='Foundation ≤ 75 °C with cooling: active cooling required whenever the no-cooling interface exceeds 90 °C (reported)'),
 dict(id='CON-15', text='Equipment limits: Base D ≤ 4.0 m, H ≤ 18 m, 2.5 ≤ H/D ≤ 4.5; Alt-1 bearing ≤ 200 kPa; motor ≥ SF × shaft; HX-D ΔP ≤ 0.5 bar storage side'),
 dict(id='CON-16', text='Base: PAHH = p_cushion + 1.3 bar ≤ PSV set (26.0 bar(a)) − 1.5 bar; design pressure 25 bar(g) ≥ p_bottom operating'),
]
out = dict(meta=dict(title='Sensitivity and optimisation configuration (P20)', generated_by='tools/make_sens_config.py',
                     sources=['03_calcs/Sensitivity_Plan.csv', '03_calcs/CALC-15_Scenarios_Sensitivity_Plan.md §4, §6', '01_registers/Uncertainty.csv', 'config/cost_model.json'],
                     anchors=dict(A='Base', B='Alt-1', D='Alt-2'), seed=20261122,
                     evaluator=('Steady-state surrogate around the full-chain anchor (main): vessel sizing, heat loss, hydraulics, pumps, utilities and '
                                'economics are recomputed; cycle-dependent quantities (charge energy, pump energy, N2, vent) are scaled from the anchor '
                                'cycle; validated against full-chain reruns at selected points (tier-2 check).')),
           studies=studies, M1=M1, M2=M2, OPT=OPT, constraints=CONS,
           tier2=dict(points=[dict(case='A', ovr={'t_ins': 0.2}), dict(case='A', ovr={'t_ins': 0.45}), dict(case='A', ovr={'T_hot': C(200.0)}),
                              dict(case='A', ovr={'eta_pump': 0.45}), dict(case='B', ovr={'t_ins': 0.2}), dict(case='D', ovr={'T_hot': C(290.0)})],
                      note=('Full-chain reruns are limited to overrides that keep the daily schedule and the heat-source charge rate '
                            'consistent with the cycle model (insulation, storage window, pump efficiency). Q_dis and tau_dis are not '
                            'checkable this way: the cycle keeps the 8 h discharge schedule and design charge rate, the store is '
                            'over-discharged and the water enthalpy inversion leaves its table (observed P20, OI-77).'),
                      tol_rel=dict(LCOH_T=0.02, FCI_T=0.01, Q_loss=0.01, P_el=0.05, eta_rt=0.01)))
json.dump(out, open(os.path.join(M, 'config', 'sensitivity_config.json'), 'w'), indent=1, ensure_ascii=False)
print(len(studies), 'OAT studies;', len(lhs), 'LHS inputs;', len(M2['surfaces']), 'surfaces')
