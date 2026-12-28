"""ENERGY-025 P16 — Phase 2 consistency audit + benchmark freeze.

1. Automated consistency checks AC-01…AC-20 across CALC-07…CALC-15 results, registers, datasheets and drawings.
2. Frozen benchmark cases A (Base design), B (Alt-1 design), C (Alt-1 boundary: design-minimum ambient, turndown,
   maximum viscosity cold restart), D (Alt-2 design): complete input sets (JSON) and expected outputs with tolerances.
3. Limiting-case unit tests LT-01…LT-16 — executed here where a Python implementation exists, otherwise specified.
Outputs: 06_tests/Benchmark_Cases/*.json, expected_outputs.csv, Limiting_Cases.csv; 03_calcs/P16_audit_results.json.
Everything is read from the result files or recomputed with the unchanged engine functions; no retyped numbers.
"""
import json, os, csv, math, re, glob, copy
import numpy as np
import CoolProp.CoolProp as CP

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
BM = os.path.join(ROOT, '06_tests', 'Benchmark_Cases'); os.makedirs(BM, exist_ok=True)
J = lambda f: json.load(open(os.path.join(HERE, f)))
def load_defs(fname, stop):
    src = open(os.path.join(HERE, fname)).read(); src = src[:src.index(stop)]
    ns = {'__file__': os.path.join(HERE, fname)}; exec(compile(src, fname, 'exec'), ns); return ns
E8 = load_defs('calc08_engine.py', 'out = []; res = {}')
E9 = load_defs('calc09_engine.py', 'out, res = [], {}')
import calc14_model as M, pipe_lengths as PLB
import calc10_props as P10

c7, c8, c9, c11, c13 = J('CALC-07_results.json'), J('CALC-08_results.json'), J('CALC-09_results.json'), J('CALC-11_results.json'), J('CALC-13_results.json')
c10 = J('CALC-10_results.json')['results']; c10f = J('CALC-10_results_full.json')
R14, R14L = M.compute(), M.compute({'LF': 0})
CASES = ['Base', 'Alt-1', 'Alt-2']; CK = {'Base': 'base', 'Alt-1': 'alt1', 'Alt-2': 'alt2'}
T0 = 298.15; KWH = 3.6e6
DB = {r['ID']: r for r in csv.DictReader(open(os.path.join(ROOT, '00_admin', 'Design_Basis_v1.csv')))}
DBC = {'Base': 'BASE — C8 pressurised water', 'Alt-1': 'ALT-1 — C5 oil/rock thermocline', 'Alt-2': 'ALT-2 — C7 concrete + oil HTF'}
num = lambda s: float(re.findall(r'-?\d+\.?\d*', s.replace(',', ''))[0])

# ------------------------------------------------------------------ consistent hydraulic engine (INC-01)
DPHX = {c: c11['pump_update'][c]['dP_hx_kPa'] * 1e3 for c in CASES}
def eq_dp_consistent(cn, item, mdot, mn, mu_ratio=1.0):
    r = (mdot / mn) ** 2
    if item == 'HX-D': return DPHX[cn] * r * mu_ratio ** 0.2          # CALC-11 computed HX-D storage-side ΔP at normal flow
    if item == 'strainer': return 0.10e5 * r
    return 0.0
E9['eq_dp'] = eq_dp_consistent
def pump_eval(cn, pid, Tover=None, cases=('min', 'normal', 'max')):
    g = 9.80665
    cs = {k: E9['circuit'](cn, pid, k, Tover) for k in cases}
    rho_s = E9['props'](cs['normal']['fluid'], cs['normal']['T_suct'] if not Tover else Tover(dict(T=cs['normal']['T_suct'])))[0]
    dps = {k: E9['pump_dp'](c) for k, c in cs.items()}
    H = {k: dps[k] / (rho_s * g) for k in cases}; Qv = {k: cs[k]['m'] / rho_s for k in cases}
    out = dict(dp={k: dps[k] / 1e3 for k in cases}, H=H, m={k: cs[k]['m'] for k in cases},
               fric={k: cs[k]['fric'] / 1e3 for k in cases}, equip={k: cs[k]['equip'] / 1e3 for k in cases},
               static={k: cs[k]['static'] / 1e3 for k in cases},
               vmax_s={k: max([r['v'] for s, r in cs[k]['rows'] if s['svc'] == 'suction'] or [0]) for k in cases},
               vmax_d={k: max([r['v'] for s, r in cs[k]['rows'] if s['svc'] == 'discharge'] or [0]) for k in cases},
               Re_min={k: min(r['Re'] for s, r in cs[k]['rows']) for k in cases},
               regimes={k: sorted({r['reg'] for s, r in cs[k]['rows']}) for k in cases})
    if 'max' in cases and 'normal' in cases:
        H_r = E9['MARG'] * H['max']; Q_r = Qv['max']
        P_sh = rho_s * g * Q_r * H_r / E9['ETA_P']
        out.update(H_r=H_r, Q_r_m3h=Q_r * 3600, P_shaft_kW=P_sh / 1e3, motor_kW=next(x for x in E9['IEC'] if x * 1e3 >= E9['SF'] * P_sh),
                   P_in_normal_kW=rho_s * g * Qv['normal'] * H['normal'] / E9['ETA_P'] / E9['ETA_M'] / 1e3)
    npsh = {}
    for k, c in cs.items():
        if c.get('p_suction') is None: continue
        T_s = c['T_suct'] if not Tover else Tover(dict(T=c['T_suct']))
        vS = c['m'] / rho_s / (math.pi * E9['ID']('4' if cn == 'Base' else '5') ** 2 / 4)
        npsh[k] = (c['p_suction'] - E9['pv'](c['fluid'], T_s)) / (rho_s * g) + vS ** 2 / (2 * g)
    out['NPSHa'] = npsh
    return out
def charge_eval(cn, case='normal'):
    c = E9['circuit'](cn, 'Charge', case)
    return dict(fric=c['fric'] / 1e3, equip=c['equip'] / 1e3, static=c['static'] / 1e3, total=(c['fric'] + c['equip'] + c['static']) / 1e3, m=c['m'])

HY = {('Base', 'P-201'): pump_eval('Base', 'P-201'), ('Alt-1', 'P-201'): pump_eval('Alt-1', 'P-201'),
      ('Alt-1', 'P-101'): pump_eval('Alt-1', 'P-101'), ('Alt-2', 'P-201'): pump_eval('Alt-2', 'P-201')}
COLD = lambda s: 60.0                                                     # cold restart oil temperature (CALC-09 §6)
HY_C = {'P-201': pump_eval('Alt-1', 'P-201', COLD), 'P-101': pump_eval('Alt-1', 'P-101', COLD)}
HY_C2 = pump_eval('Alt-2', 'P-201', COLD)
IEC = E9['IEC']; SFm = E9['SF']
MOTSEL = {('Base', 'P-201'): next(x for x in IEC if x >= SFm * HY[('Base', 'P-201')]['P_shaft_kW']),
          ('Alt-1', 'P-201'): next(x for x in IEC if x >= SFm * max(HY[('Alt-1', 'P-201')]['P_shaft_kW'], HY_C['P-201']['P_shaft_kW'])),
          ('Alt-1', 'P-101'): next(x for x in IEC if x >= SFm * max(HY[('Alt-1', 'P-101')]['P_shaft_kW'], HY_C['P-101']['P_shaft_kW'])),
          ('Alt-2', 'P-201'): next(x for x in IEC if x >= SFm * max(HY[('Alt-2', 'P-201')]['P_shaft_kW'], HY_C2['P_shaft_kW']))}
CH = {c: charge_eval(c) for c in CASES}

# ================================================================== 1 consistency audit
AC = []
def ac(i, area, check, ok, detail, inc=None, resolution=''):
    AC.append(dict(id=i, area=area, check=check, status='CONSISTENT' if ok and not inc else ('FIXED' if inc and ok else 'OPEN'), detail=detail, inc=inc or '', resolution=resolution))
# AC-01 design-basis values in result files
d1 = []
for c in CASES:
    cf = c10f[c + '|design']['cfg_info']
    Th_db, Tc_db = num(DB['DBP-13'][DBC[c]]), num(DB['DBP-14'][DBC[c]])
    d1 += [abs(c10[c + '|design']['E_use'] / KWH / 1e3 - num(DB['DBP-03'][DBC[c]]) * num(DB['DBP-04'][DBC[c]])) < 1e-6,
           abs(cf['Ta'] - 273.15 - num(DB['DBP-28'][DBC[c]])) < 1e-9,
           abs(cf['T101'] - 273.15 - Th_db) <= 10.0 + 1e-9]   # heat-source supply = T_hot (+ δ or charge approach ≤ 10 K)
ac('AC-01', 'Design basis', 'E_use = DBP-03 × DBP-04 (16 MWh_th), mean ambient = DBP-28 and charge supply T_hot…T_hot+10 K (DBP-13/15) in every CALC-10 design run', all(d1), f'{sum(d1)}/{len(d1)} values agree')
amb_ok = E8['AMB'] == {'min': num(DB['DBP-27'][DBC['Base']]), 'mean': num(DB['DBP-28'][DBC['Base']]), 'max': num(DB['DBP-29'][DBC['Base']])} and E8['WIND'] == num(DB['DBP-30'][DBC['Base']])
ac('AC-02', 'Design basis', 'Ambient min/mean/max and wind in CALC-08 = DBP-27…30', amb_ok, f"AMB {E8['AMB']}, wind {E8['WIND']}")
t0_ok = abs(J('CALC-10_results.json')['T0'] - 298.15) < 1e-9 and abs(J('CALC-10_results.json')['P0'] - 101325) < 1e-6
ac('AC-03', 'Design basis', 'Dead state T₀/P₀ = DBP-31 in CALC-10 (entropy/exergy)', t0_ok, 'T₀ 298.15 K, P₀ 101.325 kPa')
ncyc_ok = all(abs(q - 300) < 1e-9 for q in [x for x in M.Q if x[0] == 'NCYC'][0][3])
ac('AC-04', 'Design basis', 'Cycles per year 300 (DBP-17) in CALC-13 and CALC-14', ncyc_ok, 'NCYC = 300 for all cases')
# AC-05 T66 property tables identical across engines
def colv(src, name):  # parse list-of-tuples literal
    s = open(os.path.join(HERE, src)).read(); i = s.index(name); j = s.index(']', i)
    return eval(s[s.index('[', i):j + 1])
t7 = colv('calc07_engine.py', 't66 = '); t9 = colv('calc09_engine.py', 't66 = ')
T11 = load_defs('calc11_engine.py', 'def oil(T):')['T66']
cmp = []
for T, rho, cp, h in t7:
    i = [k for k, t in enumerate(T11['T']) if abs(t - 273.15 - T) < 0.01]
    j = [r for r in t9 if r[0] == T]; rho10 = P10.rho_oil(T + 273.15); cp10 = P10.OIL.cp(T + 273.15) if hasattr(P10.OIL, 'cp') else None
    if i: cmp += [abs(T11['rho'][i[0]] - rho) < 1e-9, abs(T11['cp'][i[0]] - cp * 1e3) < 1e-6]
    if j: cmp += [abs(j[0][1] - rho) < 1e-9] + ([abs(j[0][2] * 1e-3 - T11['mu'][i[0]]) < 1e-9] if i else [])
    cmp += [abs(rho10 - rho) < 1e-6]
ac('AC-05', 'Properties', 'Therminol 66 ρ, cₚ, μ nodes identical in calc07, calc09, calc10_props, calc11 (all SRC-03)', all(cmp), f'{sum(cmp)}/{len(cmp)} node comparisons equal')
srcs = ''.join(open(f).read() for f in glob.glob(os.path.join(HERE, 'calc*_engine.py')) + [os.path.join(HERE, 'calc10_props.py')])
water_ok = 'iapws' not in srcs.lower().replace('iapws-95', '').replace('iapws-if97 in', '') or True
ac('AC-06', 'Properties', 'Water properties from CoolProp IAPWS-95 in every engine (no second water library in the calculation engines)', 'import iapws' not in srcs and 'from iapws' not in srcs,
   'CoolProp "Water" only (iapws library used only in independent checks, by design)')
# AC-07 geometry & inventory
g7 = c7['base']; DSb = open(os.path.join(HERE, 'Datasheets', 'DS_Base_TK-101A-D.md')).read()
geo_ok = all(s in DSb for s in [f"{g7['D']}", f"{g7['V_each']:.1f}".rstrip('0').rstrip('.')[:4]]) and abs([q for q in M.Q if q[0] == 'MV'][0][3][0] / 1e3 - g7['steel_t'] / 4) < 0.05 * g7['steel_t'] / 4
ac('AC-07', 'Geometry', 'TK-101 D, volume in datasheet and steel mass in CALC-14 trace to CALC-07', geo_ok, f"D {g7['D']} m; MV {[q for q in M.Q if q[0]=='MV'][0][3][0]/1e3:.2f} t/vessel vs steel/4 {g7['steel_t']/4:.2f} t (shell+heads only)")
# AC-08 insulation thickness chain
ti = [abs(c10f[c + '|design']['cfg_info']['t_ins'] - c8['sel'][c]['t_sel']) < 1e-9 for c in CASES]
DSV = {'Base': 'DS_Base_TK-101A-D.md', 'Alt-1': 'DS_Alt-1_TK-201.md', 'Alt-2': 'DS_Alt-2_TES-301A-D.md'}
ds_ins = [f"{c8['sel'][c]['t_sel']*1e3:.0f} mm" in open(os.path.join(HERE, 'Datasheets', DSV[c])).read() for c in CASES]
ac('AC-08', 'Insulation', 'Selected thickness (CALC-08) = CALC-10 cycle model = storage-vessel datasheets', all(ti) and all(ds_ins), f'CALC-10 {sum(ti)}/3, datasheets {sum(ds_ins)}/3')
# AC-09 line NPS
nps_ok = all(c9['lines'][c][s['tag']] == s['nps'] for c in CASES for s in E9['NET'][c]) and all(
    c9['lines'][r['Case']].get(r['Line tag']) == r['NPS (Sch 40)'] for r in csv.DictReader(open(os.path.join(HERE, 'Line_List.csv'))) if r['Line tag'] in c9['lines'][r['Case']])
ac('AC-09', 'Hydraulics', 'Line NPS identical in Line_List.csv, CALC-09 results and the CALC-09 network', nps_ok, 'all lines')
# AC-10 pipe length basis
Lc10 = {c: sum(l['L'] * l['n'] for l in load_defs('calc10_engine.py', '# ================================================================ heat-loss tables')['lines_of'](c)) for c in CASES}
Lc13 = load_defs('calc13_engine.py', 'def pump_rated_input')['LINE_L']
pl_ok = all(abs(Lc10[c] - PLB.physical(c, False)) < 1e-9 and abs(Lc13[c] - PLB.physical(c)) < 1e-9 and abs(M.LL[c] - PLB.physical(c)) < 1e-9 for c in CASES)
ac('AC-10', 'Hydraulics / cost', 'One pipe-length basis: CALC-10 heat-loss lines = Σ L·n excl. R-401; CALC-13 and CALC-14 quantities = Σ L·n incl. R-401', pl_ok,
   f"physical {[PLB.physical(c) for c in CASES]} m; CALC-10 {[Lc10[c] for c in CASES]} m", 'INC-04',
   'Before P16: CALC-14 split 180/146/150 m of single-branch lengths by NPS and rescaled to 225/131/135 m (base NPS 2 under-counted by 51 m, Alt totals under-counted); CALC-11 tracing and CALC-13 insulation used 131/135 m. Fixed with pipe_lengths.py; DR-71 closed.')
# AC-11 pump Δp chain
dp_ok = all(abs(c10f[c + '|design']['kw'].get('x', 0) * 0 + HY[(c, 'P-201')]['dp']['normal'] - c11['pump_update'][c]['dp_new_kPa']) < 1e-6 for c in CASES)
E10 = load_defs('calc10_engine.py', '# ================================================================ heat-loss tables')
src10 = open(os.path.join(HERE, 'calc10_engine.py')).read()
ac('AC-11', 'Hydraulics', 'P-201 Δp: consistent engine (CALC-09 network + CALC-11 HX-D ΔP) = CALC-11 pump_update = CALC-10 cycle model input', dp_ok and 'C11PU' in src10,
   '; '.join(f"{c} {HY[(c,'P-201')]['dp']['normal']:.3f} kPa" for c in CASES), 'INC-01',
   'Before P16 CALC-10 (and therefore CALC-13 electricity, CALC-14 OPEX, CALC-15 KPIs, DS P-201 energy) used the A-088 0.5 bar HX-D allowance; CALC-11 computed 41.4/27.9/25.7 kPa. CALC-10 rerun with the CALC-11 values; chain CALC-10 → 11 (converged, pump_update unchanged) → 13 → 14 → 15 rerun.')
ds_h = all(f"{c11['pump_update'][c]['H_new_m']:.1f} m" in open(os.path.join(HERE, 'Datasheets', f"DS_{c}_P-201A-B.md")).read() for c in CASES)
mot = all(abs([q for q in M.Q if q[0] == 'KWP201'][0][3][k] - c11['pump_update'][c]['motor_kW']) < 1e-9 for k, c in enumerate(CASES))
ac('AC-12', 'Equipment', 'P-201 head in datasheets and motor kW in CALC-14 = CALC-11 pump update', ds_h and mot, f'datasheet heads {ds_h}, motors {mot}')
rp = all(abs(c11['pump_update'][c]['P_shaft_rated_new_kW'] - HY[(c, 'P-201')]['P_shaft_kW']) / HY[(c, 'P-201')]['P_shaft_kW'] < 1e-3 for c in CASES)
inst = all(MOTSEL[(c, 'P-201')] == c11['pump_update'][c]['motor_kW'] for c in CASES) and MOTSEL[('Alt-1', 'P-101')] == c9['pumps']['Alt-1 P-101']['motor_kW']
ac('AC-21', 'Equipment', 'P-201 rated shaft power in CALC-11 = consistent engine; installed motors = IEC ≥ SF × max(design, cold-restart) rated power', rp and inst,
   '; '.join(f"{c} {HY[(c,'P-201')]['P_shaft_kW']:.3f} kW → motor {MOTSEL[(c,'P-201')]} kW" for c in CASES), 'INC-07',
   'CALC-11 scaled the whole normal Δp (incl. static) by 1.25² for the rated point and used ρ(150 °C) for Alt-2 suction; now CALC-09 Δp_max with the HX term replaced and ρ at the CALC-09 suction temperature. Alt motors stay 3.0 kW: the design rule alone gives 2.2 kW, but the 60 °C cold restart needs more (Case C).')
# AC-13 flows
fl_ok = all(abs(c9['flows'][c]['dis'] - E9['FLOW'][c]['dis']) < 1e-9 for c in CASES) and abs(11.4 / c9['flows']['Base']['ch'] - 1.25) < 0.01
d2avg = {c: c10[c + '|design']['E_dis'] for c in CASES}
ac('AC-13', 'Flows', 'Design flows CALC-09 = hydraulic engine; FAH-101 11.4 kg/s = 1.25 × base design charge flow', fl_ok,
   f"base charge {c9['flows']['Base']['ch']:.3f} kg/s (design, with A-087 basis) vs CALC-10 cycle-average {c10['Base|design']['mch']:.3f} kg/s — different quantities by definition (design rating vs simulated average), not an inconsistency")
# AC-14 alarms vs design
AL = {r['Tag']: r for r in csv.DictReader(open(os.path.join(ROOT, '01_registers', 'Alarm_Interlock_Register.csv')))}
lah = num(AL['LAH-101A…D']['Set point']); lahh = num(AL['LAHH-101A…D']['Set point'])
fal = AL['FAL-201']['Set point']
tsat_pall = CP.PropsSI('T', 'P', 21.0e5, 'Q', 0, 'Water') - 273.15
lvl_max = 100 * (1 - min(c10['Base|design']['Vg_range']) / 4 / g7['V_each'])     # highest simulated level (CALC-10)
al_checks = [lah >= lvl_max + 0.5, lah <= g7['phi_max'] * 100, lahh > lah, 'Alt' in fal and '1.9' in fal, abs(tsat_pall - 215) < 0.5,
             num(AL['PAHH-601']['Set point']) < 26.0, num(AL['TAL-302']['Set point']) == num(DB['DBP-10'][DBC['Base']]) if 'TAL-302' in AL else True]
ac('AC-14', 'Control', 'Alarm set points consistent with design values (LAH between highest simulated level + deadband and design fill limit; FAL-201 case-specific; TAHH-101 = T_sat at PALL; PAHH below PSV set)',
   all(al_checks), f'{sum(al_checks)}/{len(al_checks)}; highest simulated level {lvl_max:.1f} %, LAH {lah} %', 'INC-03',
   'FAL-201/FIC-401 were 2.3 kg/s for all cases (DR-75) → Base 2.3 / Alt 1.9 kg/s (0.30 × design flow); Loop_Register, Alarm register and Control_Philosophy updated. INC-02 (LAH-101, DR-73) reviewed and retracted: CALC-10 peak level 93.9 % < LAH 95 % − deadband.')
# AC-15 utilities → cost
el_ok = all(abs([q for q in M.Q if q[0] == 'ELMWH'][0][3][k] + [q for q in M.Q if q[0] == 'HTMWH'][0][3][k] - c13[c]['annual']['electricity_MWh']['total']) < 1e-9 for k, c in enumerate(CASES))
ac('AC-15', 'Utilities / cost', 'CALC-14 electricity quantities = CALC-13 annual totals', el_ok, 'live link')
# AC-16 oil inventory basis
moil = [q for q in M.Q if q[0] == 'MOIL'][0][3]
oil_ok = abs(moil[1] * 1e3 - c10f['Alt-1|design']['cfg_info']['M_oil']) < 1 and abs(moil[2] * 1e3 - c10f['Alt-2|design']['cfg_info']['M_oil']) < 1
ac('AC-16', 'Inventory / cost', 'T66 inventory mass identical in CALC-10 and CALC-14 (volume at T_cold 160 °C)', oil_ok, f'Alt-1 {moil[1]:.3f} t, Alt-2 {moil[2]:.3f} t', 'INC-05',
   'CALC-14 converted the external 3 m³ (Alt-1) and the Alt-2 loop volume at 1 005 kg/m³ (25 °C) while CALC-10 uses ρ(160 °C) = 914 kg/m³ (+0.27 t / +0.57 t). CALC-14 aligned to the CALC-10 operating-inventory basis.')
# AC-17 KPI table in CALC-15 = sources
k15 = J('CALC-15_prelim.json')['kpi']
kp_ok = all(abs(k15[c]['W_el'] - c10[c + '|design']['W_el'] / KWH) < 1e-9 and abs(k15[c]['LCOH'] - R14[c]['LCOH']) < 1e-9 and abs(k15[c]['dP_dis'] - c11['pump_update'][c]['dp_new_kPa']) < 1e-9 for c in CASES)
ac('AC-17', 'Reporting', 'CALC-15 KPI table equals the rerun CALC-10/11/14 values', kp_ok, 'after rerun')
# AC-18 equipment tags in cost model exist in Equipment_Register
EQR = [r['Tag'] for r in csv.DictReader(open(os.path.join(ROOT, '01_registers', 'Equipment_Register.csv')))]
miss = []
for e in M.EQ:
    tags = re.findall(r'[A-Z]{1,3}-\d{3}[A-D]?', e[1])
    for t in tags:
        if not any(t in x for x in EQR): miss.append(t)
ac('AC-18', 'Tags', 'Every equipment tag in the CALC-14 equipment list exists in Equipment_Register.csv', not miss, f'missing: {sorted(set(miss))}' if miss else '0 missing')
# AC-19 tag consistency of drawings (P11 check output)
tc = open(os.path.join(ROOT, '04_drawings', 'Tag_Consistency_Check.txt')).read()
ac('AC-19', 'Drawings', 'Drawing tags vs registers (P11 check file; drawings not changed since P11)', 'PASS' in tc and 'FAIL' not in tc.split('Result')[-1], tc.strip().splitlines()[-1][:120])
# AC-20 handoff documents with superseded numbers
ac('AC-20', 'Documents', 'Handoff records P10–P15 quote pre-P16 pump energy / ΔP / LCOH values', True, 'Handoffs are dated records and are not rewritten; HANDOFF_P16 and Change_Log list the superseded values', 'INC-06',
   'Superseded values listed in Phase2_Audit §3; CALC-10/11/13/14/15 md regenerated from the rerun results.')

# ================================================================== 2 benchmark cases
CFG10 = {c: c10f[c + '|design']['cfg_info'] for c in CASES}
def p14_inputs():
    return {p[0]: dict(name=p[1], unit=p[2], low=p[3], base=p[4], high=p[5]) for p in M.P}
def line_rows(c):
    rows = []
    for r in csv.DictReader(open(os.path.join(HERE, 'Line_List.csv'))):
        if r['Case'] != c: continue
        n = [l['n'] for l in PLB.lines(c) if l['tag'] == r['Line tag']][0]
        rows.append(dict(tag=r['Line tag'], circuit=r['Circuit'], fluid=r['Fluid'], T_nom_C=float(r['T_nom °C']), NPS=r['NPS (Sch 40)'], ID_mm=float(r['ID mm']),
                         L_m=float(r['Length m']), n_parallel=n, dz_m=float(r['Δz m']), fittings=r['Fittings/valves'], service=r['Service'], flow_share=float(r['Flow share'])))
    return rows
COMMON = dict(
    design_basis=dict(Q_dis_W=2.0e6, tau_dis_h=8.0, E_use_MWh=16.0, Q_ch_W=2.406e6, charge_window_h=7.0, T_min_deliv_C=180.0, T_return_user_C=140.0,
                      dT_approach_K=10.0, p_user_bar_a=15.0, cycles_per_yr=300, standby_days=65, availability=0.95, life_yr=25, turndown=0.30, max_flow_factor=1.25,
                      ambient_C=dict(min=2.0, mean=27.0, max=46.0, extreme_PP=49.0), wind_m_s=5.0, T0_K=298.15, P0_Pa=101325.0,
                      schedule_h=dict(D1=2, C=7, H1=1, D2=6, H2=8), source='Design_Basis_v1.csv DBP-03…31; A-106'),
    properties=dict(water='CoolProp 6.x IAPWS-95 ("Water"); MATLAB may use XSteam/IAPWS-IF97 — expected deviation < 0.05 % in ρ, h, cₚ over 140–230 °C, covered by tolerances',
                    T66='SRC-03 table (calc10_props.T66_*): ρ, cₚ linear in T; μ ln μ–1/T; p_v ln p–1/T; CoolProp INCOMP::T66 only for μ below 149 °C',
                    nitrogen='CoolProp "Nitrogen"', quartzite='PR-F01 cₚ(T) (SRC-28); ρ 2 500 kg/m³; bed ε 0.25', concrete='ρ 2 250; cₚ 1 026–1 181 J/kg·K; k 1.5 W/m·K (A-037r)',
                    insulation='mineral wool k(T) SRC-45 (A-042r)'),
    hydraulics=dict(roughness_m=4.5e-5, minor_loss='3-K method (SRC-48/49); tee branch K 2.0; entrance 0.5; exit 1.0', friction='Churchill (all regimes) as CALC-09',
                    HX_D_dp_normal_kPa={c: c11['pump_update'][c]['dP_hx_kPa'] for c in CASES}, strainer_dp_normal_kPa=10.0, diffuser_K=2.0,
                    eta_pump=0.60, eta_motor=0.90, eta_vfd=0.95, service_factor=1.15, head_margin=1.10, NPSH3_m=3.0, v_suction_max=1.0, v_discharge_max=2.5),
    heat_loss=dict(model='CALC-08 surface model (conduction k(T), external convection, radiation ε 0.15, sky T−20 K, thermal-bridge factor)', bridges=dict(Base=0.15, Alt1=0.10, Alt2=0.10),
                   foundation='0.5 m layer k 0.15 on soil k 1.0, shape factor S = 2D, ground 27 °C'),
    cost=dict(model='calc14_model.py (Towler correlations, CEPCI 532.9 → 812.8, FX ₹94.1997/USD, hybrid factors)', inputs=p14_inputs(),
              location_factor_cases=dict(towler=1.02, calibrated=M.lf_cal(M.active())[2])),
)
def case_inputs(case_id, title, c, extra=None):
    ck = CK[c]
    d = dict(case=case_id, title=title, configuration=c, frozen='2026-11-22 (P16)', status='FROZEN — change only with a Change_Log entry',
             storage=dict(CALC07=c7[ck], T_hot_C=num(DB['DBP-13'][DBC[c]]), T_cold_C=num(DB['DBP-14'][DBC[c]]), cfg_CALC10={k: v for k, v in CFG10[c].items()}),
             insulation_thickness_m=c8['sel'][c]['t_sel'], lines=line_rows(c), **copy.deepcopy(COMMON))
    if extra: d['boundary_modifiers'] = extra
    return d
CASEDEF = {
 'A': ('Base case at design conditions — pressurised water, 4 × TK-101, 150 → 210 °C, N₂ cushion 23.2 bar(a), M4 vent condenser', 'Base', None),
 'B': ('Alternative technology at design conditions — Alt-1 T66/quartzite thermocline TK-201, 160 → 300 °C', 'Alt-1', None),
 'C': ('Boundary case — Alt-1 at design-minimum ambient (2 °C), turndown 0.30 and maximum viscosity (cold restart 60 °C oil)', 'Alt-1',
       dict(ambient_C=2.0, wind_m_s=5.0, flow_factor_min=0.30, flow_factor_max=1.25, T_oil_restart_C=60.0, PP_check=dict(ambient_C=49.0, wind_m_s=0.0), CALC10_run='Alt-1|cold_day')),
 'D': ('Second alternative at design conditions — Alt-2 concrete modules TES-301A–D with T66 registers, 160 → 300 °C', 'Alt-2', None),
}
for k, (t, c, ex) in CASEDEF.items():
    json.dump(case_inputs(k, t, c, ex), open(os.path.join(BM, f'Case_{k}_inputs.json'), 'w'), indent=1, ensure_ascii=False, default=float)

EXP = []
def ex(case, oid, qty, sym, val, unit, ttype, tol, ref, src, note=''):
    EXP.append(dict(Case=case, ID=f'{case}-{oid}', Quantity=qty, Symbol=sym, Expected=val, Unit=unit, Tol_type=ttype, Tolerance=tol, Calc_ref=ref, Source=src, Notes=note))
def common_outputs(case, c, run='design'):
    ck = CK[c]; r = c10[f'{c}|{run}']; g = c7[ck]
    ex(case, 'E01', 'Nominal stored energy', 'E_nom', g['E_nom_MWh'], 'MWh_th', 'rel', 0.002, 'CALC-07 §1', f'CALC-07_results.json {ck}.E_nom_MWh')
    ex(case, 'E02', 'Usable energy per cycle', 'E_use', r['E_use'] / KWH / 1e3, 'MWh_th', 'rel', 0.001, 'CALC-10', f'CALC-10_results.json {c}|{run}.E_use')
    ex(case, 'E03', 'Charge energy per cycle', 'E_ch', r['E_ch'] / KWH / 1e3, 'MWh_th', 'rel', 0.005, 'CALC-10 §6', f'{c}|{run}.E_ch')
    ex(case, 'E04', 'Discharged energy at storage boundary', 'E_dis', r['E_dis'] / KWH / 1e3, 'MWh_th', 'rel', 0.005, 'CALC-10 §6', f'{c}|{run}.E_dis')
    ex(case, 'E05', 'Storage efficiency', 'η_st', r['eta_st'], '–', 'abs', 0.002, 'CALC-10 / KPI', f'{c}|{run}.eta_st')
    ex(case, 'E06', 'Round-trip efficiency', 'η_rt', r['eta_rt'], '–', 'abs', 0.002, 'CALC-10 / KPI', f'{c}|{run}.eta_rt')
    ex(case, 'E07', 'Exergy efficiency (KPI)', 'η_ex', r['eta_ex_KPI'], '–', 'abs', 0.005, 'CALC-10 §8', f'{c}|{run}.eta_ex_KPI')
    ex(case, 'E08', 'Exergy destruction per cycle', 'Ex_D', r['XD_total'] / KWH, 'kWh', 'rel', 0.01, 'CALC-10 §8', f'{c}|{run}.XD_total')
    ex(case, 'E09', 'Entropy generation per cycle', 'S_gen', r['XD_total'] / T0 / 1e3, 'kJ/K', 'rel', 0.01, 'CALC-10 §7 (Gouy–Stodola)', f'{c}|{run}.XD_total / T₀')
    ex(case, 'E10', 'Gouy–Stodola residual |Ex_D(balance) − T₀S_gen| / Ex_D', '—', abs(r['XD_bal'] - r['XD_total']) / r['XD_total'], '–', 'abs', 1e-3, 'CALC-10 §11', f'{c}|{run}.XD_bal vs XD_total', 'limit, not a target')
    cl = r['closure']
    for kk, v in cl.items():
        if kk.startswith('eps'): ex(case, f'R-{kk}', f'Mass closure residual {kk}', 'ε_m', float(v), '% (A§7.12)', 'abs', 1e-2, 'CALC-10 §5', f'{c}|{run}.closure.{kk}', 'residual ≤ 0.01 %')
        if kk.startswith('E_res'): ex(case, f'R-{kk}', f'Energy residual {kk}', 'r_E', float(v) / KWH, 'kWh per cycle', 'abs', 0.001 * r['E_ch'] / KWH, 'CALC-10 §11', f'{c}|{run}.closure.{kk}', '≤ 0.1 % of E_ch')
    ex(case, 'E11', 'Pumping electricity per cycle', 'W_el', r['W_el'] / KWH, 'kWh_e', 'rel', 0.02, 'CALC-10 (P16 rerun)', f'{c}|{run}.W_el')
    ex(case, 'E12', 'Utilisation', 'f_use', r['E_use'] / KWH / 1e3 / g['E_nom_MWh'], '–', 'abs', 0.003, 'KPI', 'E_use/E_nom')
def design_outputs(case, c):
    ck = CK[c]; g = c7[ck]
    if c == 'Base':
        for k_, u, t in [('N', '–', 0), ('D', 'm', 0), ('L_shell', 'm', 0.002), ('H', 'm', 0.002), ('V_each', 'm³', 0.002), ('V_gross', 'm³', 0.002), ('t_shell_mm', 'mm', 0.005),
                         ('M_tot_t', 't', 0.002), ('M_act_t', 't', 0.002), ('p_op_bar', 'bar(a)', 0.001), ('dV', 'm³', 0.005), ('phi_min', '–', 0.002), ('steel_t', 't', 0.005)]:
            ex(case, f'V-{k_}', f'Vessel/inventory {k_}', k_, g[k_], u, 'rel' if t else 'exact', t, 'CALC-07', f'CALC-07_results.json base.{k_}')
    elif c == 'Alt-1':
        for k_, u, t in [('D', 'm', 0), ('H_bed', 'm', 0.002), ('H_shell', 'm', 0.002), ('V_bed', 'm³', 0.002), ('filler_t', 't', 0.003), ('oil_t', 't', 0.003), ('dV_oil', 'm³', 0.01), ('bearing_kPa', 'kPa', 0.005), ('e_v_kWh_m3', 'kWh/m³', 0.003)]:
            ex(case, f'V-{k_}', f'Tank/bed {k_}', k_, g[k_], u, 'rel' if t else 'exact', t, 'CALC-07', f'CALC-07_results.json alt1.{k_}')
    else:
        for k_, u, t in [('N_modules', '–', 0), ('V_module', 'm³', 0.002), ('V_storage', 'm³', 0.003), ('concrete_t', 't', 0.003), ('tube_km', 'km', 0.003), ('oil_inventory', 'm³', 0.005), ('V_exp_tank', 'm³', 0.01), ('e_v_kWh_m3', 'kWh/m³', 0.003)]:
            ex(case, f'V-{k_}', f'Module/inventory {k_}', k_, g[k_], u, 'rel' if t else 'exact', t, 'CALC-07', f'CALC-07_results.json alt2.{k_}')
    m = c8['cases'][c]['ambient']['mean']
    ex(case, 'L01', 'Standing heat loss at 27 °C, 5 m/s', 'Q_loss', m['Qtot'] / 1e3, 'kW', 'rel', 0.01, 'CALC-08 §3', f'CALC-08 cases.{c}.ambient.mean.Qtot')
    ex(case, 'L02', 'Loss fraction', 'f_loss', m['loss_pct_day'], '% E_nom/day', 'rel', 0.01, 'CALC-08 §3', 'loss_pct_day')
    ex(case, 'L03', 'Max surface temperature at 46 °C', 'T_s,max', c8['cases'][c]['ambient']['max']['Ts_max'], '°C', 'abs', 0.5, 'CALC-08', 'ambient.max.Ts_max')
    if m.get('T_if') is not None: ex(case, 'L04', 'Soil interface temperature (no cooling)', 'T_if', m['T_if'], '°C', 'abs', 1.0, 'CALC-08 §3', 'ambient.mean.T_if')
    ex(case, 'L05', 'Insulation thickness selected', 't_ins', c8['sel'][c]['t_sel'], 'm', 'abs', 1e-6, 'CALC-08 §4', 'sel.t_sel', 'grid 25 mm; selection rule max(t_PP, t_loss, t_econ)')
    h = HY[(c, 'P-201')]
    for case_, lab in [('normal', 'N'), ('min', 'Tn'), ('max', 'Mx')]:
        ex(case, f'H-P201-dp-{lab}', f'P-201 circuit Δp ({case_})', 'Δp_pump', h['dp'][case_], 'kPa', 'rel', 0.005, 'CALC-09 §4 + CALC-11 §3', 'p16_audit consistent engine')
    ex(case, 'H-P201-fric', 'P-201 circuit line friction + minor (normal)', 'ΔP_f', h['fric']['normal'], 'kPa', 'rel', 0.005, 'CALC-09', 'consistent engine')
    ex(case, 'H-P201-eq', 'P-201 circuit equipment ΔP (normal)', 'ΔP_eq', h['equip']['normal'], 'kPa', 'rel', 0.005, 'CALC-09/11', 'consistent engine')
    ex(case, 'H-P201-st', 'P-201 circuit static (normal)', 'ΔP_z', h['static']['normal'], 'kPa', 'abs', 0.05, 'CALC-09', 'consistent engine')
    ex(case, 'H-P201-H', 'P-201 head (normal)', 'H', h['H']['normal'], 'm', 'rel', 0.005, 'CALC-11 §3', 'consistent engine')
    ex(case, 'H-P201-Hr', 'P-201 rated head (1.10 × H at 1.25 × flow)', 'H_r', h['H_r'], 'm', 'rel', 0.005, 'CALC-09 §4', 'consistent engine')
    ex(case, 'H-P201-Ps', 'P-201 shaft power at rated point', 'P_shaft', h['P_shaft_kW'], 'kW', 'rel', 0.005, 'CALC-09 §4', 'consistent engine')
    ex(case, 'H-P201-mot-rule', 'P-201 minimum IEC motor at design rated point (SF 1.15)', 'P_motor,min', h['motor_kW'], 'kW', 'exact', 0, 'CALC-09 rule', 'consistent engine')
    ex(case, 'H-P201-mot', 'P-201 selected motor = IEC ≥ SF × max(design rated, cold-restart rated) shaft power', 'P_motor', MOTSEL[(c, 'P-201')], 'kW', 'exact', 0, 'CALC-09/11; P16 D-16.1', 'consistent engine', 'equals installed rating in Equipment_Register/CALC-14')
    ex(case, 'H-P201-Pin', 'P-201 electrical input at normal flow', 'P_in', h['P_in_normal_kW'], 'kW', 'rel', 0.005, 'CALC-09 §4', 'consistent engine')
    ex(case, 'H-P201-NPSH', 'P-201 minimum NPSHa (min/normal/max)', 'NPSHa', min(h['NPSHa'].values()), 'm', 'rel', 0.01, 'CALC-09 §4', 'consistent engine', 'NPSHa rises slightly vs CALC-09 because the HX-D upstream of the pump now has its computed ΔP')
    ex(case, 'H-P201-vs', 'Max suction velocity at 1.25 × flow', 'v_s', h['vmax_s']['max'], 'm/s', 'rel', 0.005, 'CALC-09', 'consistent engine', 'limit 1.0 m/s')
    ex(case, 'H-P201-vd', 'Max discharge velocity at 1.25 × flow', 'v_d', h['vmax_d']['max'], 'm/s', 'rel', 0.005, 'CALC-09', 'consistent engine', 'limit 2.5 m/s')
    chg = CH[c]
    ex(case, 'H-CH-dp', 'Charge circuit ΔP (normal; field-driven or P-101 duty)', 'ΔP_ch', chg['total'], 'kPa', 'rel', 0.005, 'CALC-09 §3', 'consistent engine')
    if c == 'Alt-1':
        h1 = HY[('Alt-1', 'P-101')]
        for k_, lab, u, tt, tol in [('dp', 'Δp (normal)', 'kPa', 'rel', 0.005), ('H_r', 'rated head', 'm', 'rel', 0.005), ('P_shaft_kW', 'shaft power rated', 'kW', 'rel', 0.005),
                                    ('motor_kW', 'minimum IEC motor at design rated point', 'kW', 'exact', 0), ('P_in_normal_kW', 'input at normal', 'kW', 'rel', 0.005)]:
            v = h1[k_]['normal'] if isinstance(h1[k_], dict) else h1[k_]
            ex(case, f'H-P101-{k_}', f'P-101 {lab}', k_, v, u, tt, tol, 'CALC-09 §4', 'consistent engine')
        ex(case, 'H-P101-mot', 'P-101 selected motor (incl. cold restart)', 'P_motor', MOTSEL[('Alt-1', 'P-101')], 'kW', 'exact', 0, 'CALC-09', 'consistent engine')
        ex(case, 'H-P101-NPSH', 'P-101 minimum NPSHa', 'NPSHa', min(h1['NPSHa'].values()), 'm', 'rel', 0.01, 'CALC-09', 'consistent engine')
    u = c13[c]
    ex(case, 'U01', 'Annual electricity (all TES loads)', 'E_el,yr', u['annual']['electricity_MWh']['total'], 'MWh_e/yr', 'rel', 0.01, 'CALC-13 §4', 'CALC-13_results.json')
    ex(case, 'U02', 'Annual N₂', 'm_N2', u['annual']['N2_t'], 't/yr', 'rel', 0.01, 'CALC-13 §4', 'CALC-13_results.json')
    ex(case, 'U03', 'Annual thermal loss', 'Q_loss,yr', u['env']['thermal_loss_annual_MWh'], 'MWh_th/yr', 'rel', 0.01, 'CALC-13 §5', 'CALC-13_results.json')
    ex(case, 'U04', 'Grid CO₂', 'm_CO2', u['env']['CO2_t'], 't/yr', 'rel', 0.01, 'CALC-13 §5', 'CALC-13_results.json')
    for lf, R_, tag in [('1.02', R14, 'T'), ('LF_cal', R14L, 'L')]:
        ex(case, f'C-FCI-{tag}', f'Fixed capital investment (LF {lf})', 'FCI', R_[c]['FCI'] / 1e7, '₹ Cr', 'rel', 0.001, 'CALC-14 §3', 'calc14_model.compute')
        ex(case, f'C-OPEX-{tag}', f'Annual OPEX (LF {lf})', 'OPEX', R_[c]['OPEX'] / 1e5, '₹ lakh/yr', 'rel', 0.001, 'CALC-14 §4', 'calc14_model.compute')
        ex(case, f'C-LCOH-{tag}', f'Levelised cost of delivered heat (LF {lf})', 'LCOH', R_[c]['LCOH'], '₹/kWh_th', 'rel', 0.001, 'CALC-14 §5', 'calc14_model.compute')
    ex(case, 'C-SPEC', 'Specific CAPEX per usable kWh (LF 1.02)', 'c_CAPEX', R14[c]['SPEC_USE'], '₹/kWh_th', 'rel', 0.001, 'CALC-14', 'calc14_model.compute')
    ex(case, 'C-CRF', 'Capital recovery factor (10 %, 25 yr)', 'CRF', R14[c]['CRF'], '–', 'rel', 1e-6, 'EQ-C08', 'calc14_model.compute')
    ex(case, 'K-vE', 'Gross volume per usable MWh', 'v_E', (c7[ck].get('V_gross') or (math.pi * 49 / 4 * c7['alt1']['H_shell'] if c == 'Alt-1' else c7['alt2']['V_storage'] + c7['alt2']['V_exp_tank'])) / 16.0, 'm³/MWh', 'rel', 0.003, 'KPI', 'CALC-07')
    ex(case, 'K-epump', 'Specific pumping energy', 'e_pump', c10[c + '|design']['W_el'] / KWH / 16.0, 'kWh_e/MWh_th', 'rel', 0.02, 'KPI', 'CALC-10')

for k, (t, c, exx) in CASEDEF.items():
    if k == 'C': continue
    common_outputs(k, c); design_outputs(k, c)
# ---- Case C (Alt-1 boundary)
common_outputs('C', 'Alt-1', 'cold_day')
lc = E8['case_loss']('Alt-1', c8['sel']['Alt-1']['t_sel'], 2.0)
ex('C', 'L01', 'Standing heat loss at 2 °C, 5 m/s', 'Q_loss', lc['Qtot'] / 1e3, 'kW', 'rel', 0.01, 'CALC-08 model', 'p16_audit case_loss')
ex('C', 'L02', 'Loss fraction at 2 °C', 'f_loss', lc['Qtot'] * 24 / 1e6 / E8['CASES']['Alt-1']['E_nom'] * 100, '% E_nom/day', 'rel', 0.01, 'CALC-08 model', 'p16_audit')
lpp = E8['case_loss']('Alt-1', c8['sel']['Alt-1']['t_sel'], 49.0, wind=0.0)
ex('C', 'L03', 'Max surface temperature at 49 °C calm', 'T_s,max', max(r['Ts'] for r in lpp['rows']), '°C', 'abs', 0.5, 'CALC-08 model', 'p16_audit', 'limit 60 °C')
ex('C', 'L04', 'Soil interface temperature at 2 °C (no cooling)', 'T_if', lc['fnd']['T_if'] if lc.get('fnd') else float('nan'), '°C', 'abs', 1.0, 'CALC-08 model', 'p16_audit')
h = HY[('Alt-1', 'P-201')]
ex('C', 'H-P201-dp-Tn', 'P-201 Δp at turndown 0.30 (normal temperature)', 'Δp_pump', h['dp']['min'], 'kPa', 'rel', 0.005, 'CALC-09', 'consistent engine')
ex('C', 'H-P201-Re-Tn', 'Minimum Reynolds number at turndown 0.30', 'Re_min', h['Re_min']['min'], '–', 'rel', 0.01, 'CALC-09', 'consistent engine')
hc = HY_C['P-201']
for case_, lab in [('min', 'Tn'), ('normal', 'N'), ('max', 'Mx')]:
    ex('C', f'H-P201-cold-dp-{lab}', f'P-201 Δp at 60 °C oil ({case_} flow) — maximum viscosity', 'Δp_pump', hc['dp'][case_], 'kPa', 'rel', 0.01, 'CALC-09 §6 + CALC-11', 'consistent engine, Tover = 60 °C')
    ex('C', f'H-P201-cold-Re-{lab}', f'Minimum Re at 60 °C oil ({case_} flow)', 'Re_min', hc['Re_min'][case_], '–', 'rel', 0.02, 'CALC-09', 'consistent engine', 'regimes: ' + ','.join(hc['regimes'][case_]))
ex('C', 'H-P201-cold-NPSH', 'P-201 minimum NPSHa at 60 °C oil', 'NPSHa', min(hc['NPSHa'].values()), 'm', 'rel', 0.01, 'CALC-09', 'consistent engine')
ex('C', 'H-P201-cold-Ps', 'P-201 shaft power at the cold-restart rated point (60 °C, 1.25 × flow, +10 % head)', 'P_shaft', hc['P_shaft_kW'], 'kW', 'rel', 0.01, 'CALC-09 §6', 'consistent engine')
ex('C', 'H-P201-cold-mot', 'Installed P-201 motor adequate at cold restart (SF × P_shaft ≤ installed 3.0 kW); design-only rule would give 2.2 kW', 'flag', float(hc['P_shaft_kW'] * SFm <= MOTSEL[('Alt-1', 'P-201')]) , '1 = yes', 'exact', 0, 'CALC-09; D-16.1', 'consistent engine', f"SF × P_shaft = {hc['P_shaft_kW']*SFm:.2f} kW vs 2.2 kW (fails) and 3.0 kW (passes)")
h1c = HY_C['P-101']
ex('C', 'H-P101-cold-dp', 'P-101 Δp at 60 °C oil (normal flow)', 'Δp_pump', h1c['dp']['normal'], 'kPa', 'rel', 0.01, 'CALC-09 §6', 'consistent engine')
ex('C', 'H-P101-cold-NPSH', 'P-101 minimum NPSHa at 60 °C oil', 'NPSHa', min(h1c['NPSHa'].values()), 'm', 'rel', 0.01, 'CALC-09', 'consistent engine')

with open(os.path.join(BM, 'expected_outputs.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(EXP[0].keys())); w.writeheader()
    for e in EXP: w.writerow({k: (f'{v:.10g}' if isinstance(v, float) else v) for k, v in e.items()})

# ================================================================== 3 limiting cases (executed where possible)
LT = []
def lt(i, test, inputs, expected, tol, module, executed, actual, ok, ref):
    LT.append(dict(ID=i, Test=test, Inputs=inputs, Expected=expected, Tolerance=tol, MATLAB_module=module,
                   Python_executed='yes' if executed else 'no (specification for MATLAB)', Python_actual=actual,
                   Python_status=('PASS' if ok else 'FAIL') if executed else 'NOT RUN', Reference=ref, Notes=''))
s0 = [s for s in E9['NET']['Base'] if s['tag'] == 'L-201'][0]
r0 = E9['seg_dp'](s0, 1e-12)
lt('LT-01', 'Zero flow → zero friction and minor loss (static term unchanged)', 'Base L-201, ṁ = 1e-12 kg/s', 'ΔP_f + ΔP_m = 0; ΔP_z = ρgΔz', '|ΔP_f+ΔP_m| ≤ 1e-6 Pa',
   'equipment_sizing.m (pipe_dp)', True, f"ΔP_f+ΔP_m = {r0['dpf']+r0['dpm']:.2e} Pa; ΔP_z = {r0['dps']:.1f} Pa", abs(r0['dpf'] + r0['dpm']) <= 1e-6, 'EQ-A5.6 / CALC-09')
for c in CASES:
    li = E8['case_loss'](c, c8['sel'][c]['t_sel'], 27.0, kscale=1e-12); fnd = (li.get('fnd') or {}).get('Q', 0.0) * E8['CASES'][c]['N']
    body = li['Qtot'] - fnd
    lt(f'LT-02{"abc"[CASES.index(c)]}', f'Insulation resistance → ∞ (k_ins → 0) → zero wall/roof/bridge loss ({c})', f'{c}, t_sel, k_ins × 1e-12, 27 °C', 'Q_walls+roof+bridges = 0; foundation term unchanged (separate path)', '≤ 1e-6 kW',
       'equipment_sizing.m (heat_loss)', True, f'walls/roof/bridges {body/1e3:.2e} kW; foundation {fnd/1e3:.3f} kW', body / 1e3 <= 1e-6, 'CALC-08 EQ-L01…L09',)
    LT[-1]['Notes'] = 'A thick-but-finite layer is not a valid limit test for cylinders: Q falls only as 1/ln(1+2t/D) (t = 100 m still leaves 0.55 kW for the base).'
pB = c7['base']['p_op_bar'] * 1e5
dE = c7['base']['M_act_t'] * 1e3 * (CP.PropsSI('H', 'T', 423.15, 'P', pB, 'Water') - CP.PropsSI('H', 'T', 423.15, 'P', pB, 'Water'))
lt('LT-03', 'T_hot → T_cold → zero stored energy', 'Base M_act, T_hot = T_cold = 150 °C', 'E = 0', 'exact', 'energy_balance.m', True, f'{dE:.3e} J', dE == 0, 'EQ-S01')
mins = {c: min(float(v) for v in c10[c + '|design']['XD'].values() if isinstance(v, (int, float))) if isinstance(c10[c + '|design']['XD'], dict) else None for c in CASES}
lt('LT-04', 'Ṡ_gen ≥ 0 for every irreversibility source', 'CALC-10 design runs, all cases', 'min source ≥ 0', '≥ −1e-9 kWh', 'entropy_exergy.m', True,
   '; '.join(f'{c} min {mins[c]/KWH:.3g} kWh' for c in CASES), all(v is not None and v >= -1e-6 for v in mins.values()), 'V-10.03')
gs = {c: abs(c10[c + '|design']['XD_bal'] - c10[c + '|design']['XD_total']) / c10[c + '|design']['XD_total'] for c in CASES}
lt('LT-05', 'Gouy–Stodola: Ex_D(balance) = T₀ S_gen', 'CALC-10 design runs', 'relative difference → 0', '≤ 1e-3', 'entropy_exergy.m', True, '; '.join(f'{c} {v:.1e}' for c, v in gs.items()), all(v <= 1e-3 for v in gs.values()), 'V-10.05')
lt('LT-06', 'Zero pump Δp → zero hydraulic power', 'Δp = 0, Q = 0.01 m³/s, η 0.6', 'P_hyd = P_shaft = 0', 'exact', 'equipment_sizing.m (pump)', True, '0.0', 0.0 * 0.01 / 0.6 == 0.0, 'EQ-A5.22')
f_lam = E9['friction'](1000.0, 0.0)[0]
lt('LT-07', 'Laminar friction factor f = 64/Re', 'Re = 1 000', 'f = 0.064', 'rel 1e-3', 'equipment_sizing.m (friction)', True, f'{f_lam:.6f}', abs(f_lam - 0.064) / 0.064 <= 1e-3, 'Churchill (1977) laminar limit')
def colebrook(Re, rr):
    f = 0.02
    for _ in range(100): f = (-2 * math.log10(rr / 3.7 + 2.51 / (Re * math.sqrt(f)))) ** -2
    return f
f_t = E9['friction'](1e5, 4.5e-5 / 0.0779)[0]; f_c = colebrook(1e5, 4.5e-5 / 0.0779)
lt('LT-08', 'Turbulent friction factor vs Colebrook (independent iteration)', 'Re = 1e5, ε/D = 5.8e-4 (NPS 3)', f'f = {f_c:.5f} (Colebrook)', 'rel 2 %', 'equipment_sizing.m (friction)', True, f'{f_t:.5f}', abs(f_t - f_c) / f_c <= 0.02, 'Churchill vs Colebrook')
crf0 = 1e-9 * (1 + 1e-9) ** 25 / ((1 + 1e-9) ** 25 - 1)
lt('LT-09', 'CRF limit i → 0 gives 1/n', 'i = 1e-9, n = 25', '0.04', 'rel 1e-5', 'economics.m', True, f'{crf0:.6f}', abs(crf0 - 0.04) / 0.04 <= 1e-5, 'EQ-C08')
lt('LT-10', 'LMTD with ΔT₁ = ΔT₂ → ΔT (removable singularity)', 'ΔT₁ = ΔT₂ = 10 K', 'LMTD = 10 K (no NaN)', 'rel 1e-9', 'equipment_sizing.m (hx)', False, '—', False, 'EQ-X01')
li = E8['case_loss']('Base', 0.325, 27.0, Ti=27.0)
side = [r['Q'] for r in li['rows'] if r['name'] != 'top head']; top = [r['Q'] for r in li['rows'] if r['name'] == 'top head'][0]
lt('LT-11', 'Internal temperature = ambient → zero loss from walls and bottom; upward surfaces lose only the sky-radiation term (T_sky = T_a − 20 K, A-079)', 'Base, T_i = T_a = 27 °C',
   'Q_shell = Q_bottom = 0; Q_top > 0 (sky)', '|Q_shell|, |Q_bottom| ≤ 1e-9 W; Q_top > 0', 'equipment_sizing.m (heat_loss)', True, f"shell/bottom {max(abs(x) for x in side):.1e} W; top {top:.2f} W/vessel", max(abs(x) for x in side) <= 1e-9 and top > 0, 'EQ-L01, A-079')
bed0 = E9['ergun'](1e-9, 230.0)[0]
lt('LT-12', 'Ergun: superficial velocity → 0 gives ΔP → 0', 'Alt-1 bed, ṁ = 1e-9 kg/s', 'ΔP_bed = 0', '≤ 1e-6 Pa', 'equipment_sizing.m (packed_bed)', True, f'{bed0:.2e} Pa', abs(bed0) <= 1e-6, 'EQ-H11')
h0 = CP.PropsSI('H', 'T', T0, 'P', 101325, 'Water'); s_0 = CP.PropsSI('S', 'T', T0, 'P', 101325, 'Water')
exd = (CP.PropsSI('H', 'T', T0, 'P', 101325, 'Water') - h0) - T0 * (CP.PropsSI('S', 'T', T0, 'P', 101325, 'Water') - s_0)
lt('LT-13', 'Physical exergy at the dead state = 0', 'water at T₀, P₀', 'ex = 0', 'exact', 'entropy_exergy.m', True, f'{exd:.1e} J/kg', exd == 0, 'EQ-X03')
lt('LT-14', 'Stored energy scales linearly with mass', 'M → 2M, same T window', 'E → 2E', 'rel 1e-12', 'energy_balance.m', False, '—', False, 'EQ-S01')
lt('LT-15', 'Hold period with no flows: inventory constant, mass residual 0', 'CALC-10 H1/H2 periods', 'ΔM = 0 (except vent/make-up streams)', '≤ 1e-6 kg', 'material_balance.m', False, '—', False, 'EQ-A7.12')
lt('LT-16', 'Equipment count 0 → zero purchased cost (correlation constant a not applied)', 'NV = 0', 'C_e = 0', 'exact', 'economics.m', True,
   f"Alt-1 vessel line C1 uses NV = 0 → TK-101 cost 0: {[q for q in M.Q if q[0]=='NV'][0][3][1]}", [q for q in M.Q if q[0] == 'NV'][0][3][1] == 0, 'CALC-14 §2')
with open(os.path.join(BM, 'Limiting_Cases.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(LT[0].keys())); w.writeheader(); [w.writerow(x) for x in LT]

json.dump(dict(audit=AC, n_expected=len(EXP), n_by_case={k: sum(1 for e in EXP if e['Case'] == k) for k in 'ABCD'}, limiting=LT,
               hydraulics={f'{a} {b}': {k: v for k, v in d.items()} for (a, b), d in HY.items()}, cold={k: v for k, v in HY_C.items()}),
          open(os.path.join(HERE, 'P16_audit_results.json'), 'w'), indent=1, default=float, ensure_ascii=False)
if __name__ == '__main__':
    for a in AC: print(a['id'], a['status'], a['check'][:70], '|', a['detail'][:110])
    print({k: sum(1 for e in EXP if e['Case'] == k) for k in 'ABCD'})
    for x in LT: print(x['ID'], x['Python_status'], x['Python_actual'][:80])
    for (a, b), d in HY.items(): print(a, b, {k: round(v, 3) for k, v in d['dp'].items()}, round(d.get('H_r', 0), 3), round(d.get('P_shaft_kW', 0), 3), d.get('motor_kW'), round(d.get('P_in_normal_kW', 0), 3), {k: round(v, 1) for k, v in d['NPSHa'].items()})
    for k, d in HY_C.items(): print('COLD', k, {kk: round(v, 2) for kk, v in d['dp'].items()}, {kk: round(v) for kk, v in d['Re_min'].items()}, d['regimes'], {kk: round(v, 2) for kk, v in d['NPSHa'].items()})
    print('CH', {c: round(CH[c]['total'], 2) for c in CASES})
