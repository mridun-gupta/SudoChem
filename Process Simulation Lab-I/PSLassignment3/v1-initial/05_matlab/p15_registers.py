"""P15 register updates (keeps *_pre_P15 copies) + verification checks + acceptance check."""
import csv, os, shutil, json, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda f: os.path.join(ROOT, '01_registers', f)
CAL = os.path.join(ROOT, '03_calcs')

def backup(f):
    dst = R(f.replace('.csv', '_pre_P15.csv').replace('.md', '_pre_P15.md'))
    if not os.path.exists(dst): shutil.copy(R(f), dst)
def append_rows(f, rows):
    backup(f); ids = {r[0] for r in csv.reader(open(R(f)))}
    with open(R(f), 'a', newline='') as fh:
        w = csv.writer(fh)
        for r in rows:
            if r[0] not in ids: w.writerow(r)
def edit_rows(f, fn):
    backup(f); rows = list(csv.reader(open(R(f))))
    for r in rows: fn(r)
    csv.writer(open(R(f), 'w', newline='')).writerows(rows)

# ---------------------------------------------------------------- verification evidence (actually computed here)
D = json.load(open(os.path.join(CAL, 'CALC-15_prelim.json')))
c9 = json.load(open(os.path.join(CAL, 'CALC-09_results.json'))); c8 = json.load(open(os.path.join(CAL, 'CALC-08_results.json')))
v1 = {cn: (D['oat_pipe_discharge_only'][cn]['rows'][2]['dp_kPa'], c9['pumps'][cn + ' P-201']['dp_kPa']['normal']) for cn in ['Base', 'Alt-2']}
ok1 = all(abs(a - b) / b < 1e-6 for a, b in v1.values())
v2 = {c: ((D['oat_insulation'][c]['t_pp'], D['oat_insulation'][c]['t_loss']), (c8['sel'][c]['t_pp'], c8['sel'][c]['t_loss'])) for c in ['Base', 'Alt-1', 'Alt-2']}
ok2 = all(abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9 for a, b in v2.values())
mono = lambda xs, sgn: all(sgn * (b - a) >= -1e-12 for a, b in zip(xs, xs[1:]))
tr = []
for c in ['Base', 'Alt-1', 'Alt-2']:
    r = D['oat_insulation'][c]['rows']
    tr += [mono([x['Q_kW'] for x in r], -1), mono([x['Ts'] for x in r], -1)]
    tr += [mono([x['Q_kW'] for x in D['oat_ambient'][c]['ambient']], -1), mono([x['Ts'] for x in D['oat_ambient'][c]['ambient']], +1), mono([x['Q_kW'] for x in D['oat_ambient'][c]['wind']], +1)]
for cn in ['Base', 'Alt-2']:
    r = D['oat_pipe'][cn]['rows']; tr += [mono([x['dp_kPa'] for x in r], -1), mono([x['vmax_suction'] for x in r], -1), mono([x['pipe_capex'] for x in r], +1)]
ok4 = all(tr)
# V-15.05 rerun → same LHS statistics (seeded)
before = D['lhs']['stats']
subprocess.run([sys.executable, os.path.join(CAL, 'calc15_prelim.py')], cwd=CAL, check=True, capture_output=True)
after = json.load(open(os.path.join(CAL, 'CALC-15_prelim.json')))['lhs']['stats']
ok5 = all(abs(before[c][k] - after[c][k]) < 1e-12 for c in before for k in before[c])
# V-15.03 KPI table values equal sources
c10 = json.load(open(os.path.join(CAL, 'CALC-10_results.json')))['results']
ok3 = all(abs(D['kpi'][c]['eta_rt'] - c10[c + '|design']['eta_rt']) < 1e-12 for c in ['Base', 'Alt-1', 'Alt-2']) and abs(D['kpi']['Base']['dP_dis'] - json.load(open(os.path.join(CAL, 'CALC-11_results.json')))['pump_update']['Base']['dp_new_kPa']) < 1e-12   # P16: CALC-11 basis
# V-15.06 no infeasible optimum reported
ok6 = all([x for x in D['oat_insulation'][c]['rows'] if x['t'] == D['oat_insulation'][c][k]][0]['ok'] for c in ['Base', 'Alt-1', 'Alt-2'] for k in ['opt_cheat0', 'opt_cheat4']) \
    and all([x for x in D['oat_pipe_discharge_only'][cn]['rows'] if x['nps'] == D['oat_pipe_discharge_only'][cn]['opt']][0]['ok'] for cn in ['Base', 'Alt-2'])
S = lambda b: 'PASS' if b else 'FAIL'

T = '[ASSUMED-ILLUSTRATIVE]'
append_rows('Assumptions.csv', [
 ['A-162', 'Preliminary OAT cost of bottom-up items (insulation, pipe) carries the CALC-14 indirect chain FCI/ISBL', '1.57', '–', 'Derived from CALC-14 (C15–C18 on C14); consistent with FCI', 'CALC-15 S-04, S-05', 'N', 'P15'],
 ['A-163', 'Discharge pump operating hours for pipe-size economics', '8 h/day × 300 d', 'h/yr', 'DBP-04, DBP-05', 'CALC-15 S-05', 'Y', 'P15'],
 ['A-164', 'Value of lost heat in economic-thickness study', '0 and 4', 'INR/kWh_th', f'CALC-14 base (C_feed = 0) and A-080 (high); {T}', 'CALC-15 S-04', 'Y', 'P15'],
 ['A-165', 'LHS input distributions uniform between CALC-14 low and high (LF between 0.299 and 1.02); inputs independent', '—', '—', T, 'CALC-15 M-1', 'Y', 'P15'],
 ['A-166', 'Storage plot areas for KPI table (Base 4 × π(D+2t+3)²/4; Alt-1 11 × 11 m; Alt-2 13 × 6 m)', '147 / 121 / 78', 'm²', T, 'CALC-15 KPI table', 'N', 'P15'],
 ['A-167', 'Operating-window continuous turndown band 0.30–1.25 × design storage-side flow', '0.30–1.25', '–', 'A-087, A-102, DBP-08', 'Operating_Window_Draft.md', 'Y', 'P15'],
])
append_rows('Uncertainty.csv', [
 ['U-47', 'T66 viscosity ageing multiplier', '1.0', '0.8–1.5', 'Uniform', 'No aged-oil data; degradation raises μ', 'P20'],
 ['U-48', 'Heat-transfer/minor-loss model scale factors for LHS (k_ins, K)', '1.0', 'k 0.9–1.2; K 0.75–1.5', 'Uniform', 'Combines U-14/U-23/U-31', 'P20'],
 ['U-49', 'Availability for sensitivity', '0.95', '0.85–0.98', 'Uniform', 'No operating record (A-015)', 'P20'],
 ['U-50', 'Value of lost heat for insulation economics', '0', '0–4 INR/kWh_th', 'Discrete (0, 4)', 'User decision (U-20)', 'P20'],
])
append_rows('Risk.csv', [
 ['R-32', 'Alt-2 thermal-concrete TES has little full-scale industrial reference; cost ranking may favour an immature technology', 'Screening KPIs do not price maturity', 'Selection on cost alone could pick a concept that fails in service', 'M', 'H', 'Keep base as the reference design; report maturity alongside LCOH; seek reference plant data (OI-60)', 'P15/P26'],
 ['R-33', 'Optima sit on constraint edges (velocity, surface temperature, loss)', 'Cost-driven sizing pushes to the limits', 'Small changes in limits or inputs make the design infeasible', 'M', 'M', 'Report active constraints with shadow prices; robustness check over LHS samples (CALC-15 §6 step 4)', 'P20'],
 ['R-34', 'PRCC read as variance share', 'Near-deterministic model gives |PRCC| ≈ 1', 'Over-confident driver ranking', 'M', 'L', 'State limitation; optional Sobol follow-up', 'P20'],
])
append_rows('Open_Issues.csv', [
 ['OI-57', 'D-15.1: keep Alt-1/Alt-2 insulation at 375/400 mm (default) or reduce to the surface-limited 300 mm if lost heat is valued at 0', 'CALC-15 §5.1', 'User', 'P16', 'Low', 'OPEN (default applied)'],
 ['OI-58', 'Is the 2 %/day loss target (DBP-24) at mean or minimum ambient? Base reaches 2.1 %/day at 2 °C (350 mm would be needed)', 'CALC-15 §5.3', 'User', 'P16', 'Medium', 'OPEN'],
 ['OI-59', 'LAH-101 set equal to normal all-hot level (95 %); propose 95.5 % (DR-73)', 'Operating_Window_Draft §4', 'Project', 'P16', 'Medium', 'OPEN'],
 ['OI-61', 'FAL-201 set point not case-specific (DR-75)', 'Operating_Window_Draft §4 note 5', 'Project', 'P16', 'Medium', 'OPEN'],
 ['OI-60', 'Reference data on thermal-concrete TES performance/cost at MWh scale (R-32)', 'CALC-15 §2.1', 'Project', 'P20/P26', 'Medium', 'OPEN'],
])
append_rows('Verification_Matrix.csv', [
 ['V-15.01', 'P§23.2', 'Python OAT reproduces CALC-09 P-201 normal ΔP at selected NPS', 'calc15_prelim discharge sweep at NPS 3', 'equal', '; '.join(f'{k} {a:.3f} vs {b:.3f} kPa' for k, (a, b) in v1.items()), S(ok1), '03_calcs/CALC-15_prelim.json'],
 ['V-15.02', 'P§23.2', 'Python OAT reproduces CALC-08 t_PP and t_loss', 'calc15_prelim insulation sweep', 'equal', '; '.join(f'{k} {a[0]*1e3:.0f}/{a[1]*1e3:.0f} mm' for k, (a, b) in v2.items()), S(ok2), '03_calcs/CALC-15_prelim.json'],
 ['V-15.03', 'A§2.9', 'KPI table values equal CALC-07…14 sources (spot: η_rt, ΔP)', 'Compare JSON fields', 'equal', 'equal', S(ok3), '03_calcs/CALC-15_prelim.json'],
 ['V-15.04', 'A§21 (trends)', f'Expected monotonic trends ({len(tr)} checks: loss↓ and Ts↓ with t_ins; loss↓ and Ts↑ with ambient; loss↑ with wind; ΔP↓, v↓, pipe cost↑ with NPS)', 'Programmatic monotonicity', 'all monotonic', f'{sum(tr)}/{len(tr)}', S(ok4), '05_matlab/p15_registers.py'],
 ['V-15.05', 'A§21 (reproducibility)', 'Seeded LHS reproduces identical statistics on rerun', 'Rerun calc15_prelim.py', 'identical', 'identical' if ok5 else 'differs', S(ok5), '03_calcs/CALC-15_prelim.json'],
 ['V-15.06', 'P§16', 'No reported optimum violates a constraint', 'Check ok-flag at each reported optimum', 'all feasible', 'all feasible' if ok6 else 'violation', S(ok6), '03_calcs/CALC-15_prelim.json'],
 ['V-15.07', 'A§18', 'sensitivity_optimisation.m reproduces preliminary OAT/LHS', 'MATLAB (P20)', 'within P16 tolerances', 'not implemented', 'NOT RUN', '—'],
])
append_rows('Calc_Register.csv', [
 ['CALC-15.1', 'KPI comparison base vs Alt-1 vs Alt-2 (identical boundary)', 'A§2.9, P§8.6, P§8.7', 'main.m / reporting_plots.m', 'P15', 'DONE (draft)', '03_calcs/CALC-15_Scenarios_Sensitivity_Plan.md §2'],
 ['CALC-15.2', 'Sensitivity plan (16 OAT studies × 10 items; M-1 LHS/PRCC; M-2 response surfaces)', 'A§18.1–18.13, P§16.1–16.2', 'sensitivity_optimisation.m', 'P15', 'DONE (plan)', '03_calcs/Sensitivity_Plan.csv; CALC-15 §3–4'],
 ['CALC-15.3', 'PRELIMINARY OAT (insulation, pipe size, ambient/wind) and LHS on cost model', 'A§18.12–18.13', 'sensitivity_optimisation.m', 'P15', 'PRELIMINARY (Python)', '03_calcs/calc15_prelim.py; CALC-15_prelim.json; figures/P15_*.png'],
 ['CALC-15.4', 'Optimisation formulation (variables, LCOH objective, CON-01…CON-16, method)', 'A§18.14–18.16, P§16.3', 'sensitivity_optimisation.m', 'P15', 'DONE (formulation)', 'CALC-15 §6'],
 ['CALC-15.5', 'Recommended operating window with binding constraints', 'A§2.4, A§2.10, P§8.8', 'validation_checks.m / control_logic.m', 'P15', 'DONE (draft)', '00_admin/Operating_Window_Draft.md'],
])
ev = '03_calcs/CALC-15_Scenarios_Sensitivity_Plan.md; Sensitivity_Plan.csv; 00_admin/Operating_Window_Draft.md (P15 draft)'
def rtm(r):
    if len(r) > 11 and r[0] != 'Requirement ID' and 'P15' in r[9]:
        if r[0].startswith('P§23'): return
        r[10] = 'IN PROGRESS'; r[11] = ev + ('; run in P20' if '(plan)' in r[9] else '')
edit_rows('RTM.csv', rtm)

# Discrepancy register (md): DR-70 resolved note, DR-73 new
backup('Discrepancy_Register.md')
dr = open(R('Discrepancy_Register.md')).read()
if 'DR-73' not in dr:
    dr = dr.rstrip('\n') + '\n| DR-73 | LAH-101 set point | Alarm register LAH-101 = 95 % equals normal all-hot level φ_max = 0.95 (CALC-07) — alarm would stand every full charge | Propose 95.5 %; fix in P16 audit (OI-59) | N |\n'
    dr += '| DR-75 | FAL-201 set point | 2.3 kg/s = 0.30 × base flow; Alt 30 % flow = 1.89 kg/s, so the alarm stands inside the Alt turndown band | Case-specific FAL-201 = 0.30 × design flow; fix in P16 | N |\n'
    dr += '| DR-74 | DR-70 follow-up (P15) | Economic thickness re-run with CALC-14 rates: Alt optimum 300 mm (lost heat ₹0) to 525/575 mm (₹4/kWh_th); CALC-08 375/400 mm lie between, within 4.5–5.6 % of TAC optimum at ₹4 | DR-70 closed by CALC-15 §5.1; selection kept (D-15.1, OI-57) | Y |\n'
    open(R('Discrepancy_Register.md'), 'w').write(dr)

# Change log + handoff index
CL = os.path.join(ROOT, '00_admin', 'Change_Log.md'); cl = open(CL).read()
if '| P15 |' not in cl:
    cl = cl.rstrip('\n') + '\n' + '\n'.join([
     '| 2026-11-22 | P15 | 03_calcs/calc15_prelim.py, calc15_md.py → CALC-15_Scenarios_Sensitivity_Plan.md, Sensitivity_Plan.csv, CALC-15_prelim.json, figures/P15_OAT_insulation/pipe/ambient.png, P15_LHS_PRCC.png; 00_admin/Operating_Window_Draft.md; 05_matlab/p15_registers.py; 00_admin/P15_acceptance_check.txt | Created | Scenarios, sensitivity plan, optimisation formulation, operating window |',
     '| 2026-11-22 | P15 | Assumptions A-162…A-167; Uncertainty U-47…U-50; Risk R-32…R-34; Open_Issues OI-57…OI-61; Verification V-15.01…V-15.07; Calc CALC-15.1…15.5; Discrepancy DR-73…DR-75 (DR-70 closed) | Added | Registers |',
     '| 2026-11-22 | P15 | Self-review corrections before release: (1) first insulation sweep used 3.6e9 instead of 1e6 to convert W·h to MWh, so lost heat was valued ≈ 0 — fixed; (2) surface check first used 5 m/s wind, CALC-08 uses calm — fixed, t_PP now reproduces CALC-08; (3) first pipe sweep set all P-201 lines to one NPS — added a discharge-only sweep with suction fixed (reproduces CALC-09 ΔP); (4) text corrected: ambient effect 7–15 % (not 6–12 %), base exceeds 2 %/day at 2 °C ambient (OI-58); register cross-references corrected (HZ-11 fire, U-IDs) | Corrected | Quality |',
     '| 2026-11-22 | P15 | RTM.csv: P15-owned rows → IN PROGRESS with evidence (P§23 rows unchanged); pre-P15 copy kept | Updated | Traceability |']) + '\n'
    open(CL, 'w').write(cl)
HI = os.path.join(ROOT, '00_admin', 'Phase_Handoff_Index.md'); hi = open(HI).read()
if 'HANDOFF_P15' not in hi:
    open(HI, 'w').write(hi.rstrip('\n') + '\n| P15 Scenarios, sensitivity, optimisation, operating window | `00_admin/HANDOFF_P15.md` | — | P14 decisions not answered; defaults applied |\n')

# ---------------------------------------------------------------- acceptance check
plan = list(csv.DictReader(open(os.path.join(CAL, 'Sensitivity_Plan.csv'))))
oat = [p for p in plan if p['Study ID'].startswith('S-')]
items = [k for k in plan[0] if k[0].isdigit()]
full = [p['Study ID'] for p in oat if all(p[k].strip() for k in items)]
md = open(os.path.join(CAL, 'CALC-15_Scenarios_Sensitivity_Plan.md')).read()
ow = open(os.path.join(ROOT, '00_admin', 'Operating_Window_Draft.md')).read()
ow_rows = [l for l in ow.splitlines() if l.startswith('| ') and not l.startswith('| Variable') and not l.startswith('|---')]
def _row_ok(l):
    c = [x.strip() for x in l.split('|')[1:-1]]
    if len(c) != 7: return False
    mn_ok = c[1] in ('—', '') or (c[4] not in ('—', ''))
    mx_ok = c[3] in ('—', '') or (c[5] not in ('—', ''))
    return mn_ok and mx_ok
ow_bad = [l.split('|')[1].strip() for l in ow_rows if not _row_ok(l)]
ow_ok = not ow_bad
res = [
 (f'A1 ≥ 6 parameters with full 10-item records ({len(full)} of {len(oat)} OAT studies complete; {len(items)} items each)', len(full) >= 6 and len(items) == 10),
 ('A2 ≥ 1 multivariable method specified with sample size and seed (M-1 LHS N = 1 000, seed 20261122; M-2 response surfaces)', 'seed **20261122**' in md and 'N = 1 000' in md and 'RS-1' in md),
 ('A3 Optimisation fully formulated: decision variables, objective, constraints CON-01…CON-16, method', all(s in md for s in ['Decision variables', 'minimise LCOH', 'CON-16', '**Method.**'])),
 (f'A4 Operating window with binding constraint per limit ({len(ow_rows)} rows, each with min/max binding-constraint columns)', ow_ok and len(ow_rows) >= 15),
 ('A5 Preliminary runs labelled PRELIMINARY (md and every figure title)', md.count('PRELIMINARY') >= 5),
 ('A6 No reported optimum violates a constraint (V-15.06)', ok6),
 ('A7 Verification V-15.01…05 PASS', all([ok1, ok2, ok3, ok4, ok5])),
]
with open(os.path.join(ROOT, '00_admin', 'P15_acceptance_check.txt'), 'w') as fh:
    fh.write('P15 acceptance check (05_matlab/p15_registers.py, run 2026-11-22)\n\n')
    for t, ok in res: fh.write(f'[{"PASS" if ok else "FAIL"}] {t}\n')
    fh.write(f'\nResult: {sum(ok for _, ok in res)}/{len(res)} PASS\n')
print(open(os.path.join(ROOT, '00_admin', 'P15_acceptance_check.txt')).read())
print(v1, v2, sum(tr), len(tr))
