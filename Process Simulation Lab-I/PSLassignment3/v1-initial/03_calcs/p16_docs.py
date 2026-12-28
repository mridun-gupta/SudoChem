"""ENERGY-025 P16 — writes Phase2_Audit.md, Benchmark README, HANDOFF_P16.md; updates registers; acceptance check.
Reads P16_audit_results.json (p16_audit.py), current result files and the pre-P16 copies kept in 03_calcs/pre_P16/."""
import json, os, csv, shutil, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PRE = os.path.join(HERE, 'pre_P16')
J = lambda f: json.load(open(f))
A = J(os.path.join(HERE, 'P16_audit_results.json'))
k_old = J(os.path.join(PRE, 'CALC-15_prelim.json'))['kpi']; k_new = J(os.path.join(HERE, 'CALC-15_prelim.json'))['kpi']
u_old = J(os.path.join(PRE, 'CALC-11_results.json'))['pump_update']; u_new = J(os.path.join(HERE, 'CALC-11_results.json'))['pump_update']
EXP = list(csv.DictReader(open(os.path.join(ROOT, '06_tests', 'Benchmark_Cases', 'expected_outputs.csv'))))
LT = A['limiting']; AC = A['audit']
C = ['Base', 'Alt-1', 'Alt-2']
f = lambda x, n=2: f'{x:,.{n}f}'
import sys; sys.path.insert(0, HERE); import calc14_model as M

# ---------------------------------------------------------------- superseded values
SUP = []
for lab, key, n, unit in [('Pumping energy per cycle W_el', 'W_el', 2, 'kWh_e'), ('Exergy destruction per cycle', 'XD', 1, 'kWh'), ('Round-trip efficiency η_rt', 'eta_rt', 4, '–'),
                          ('Discharge-circuit Δp (KPI)', 'dP_dis', 1, 'kPa'), ('Minimum NPSH margin', 'NPSH_margin', 1, 'm'), ('Annual electricity', 'elec_MWh', 2, 'MWh/yr'), ('Grid CO₂', 'CO2', 2, 't/yr'),
                          ('FCI (LF 1.02)', 'FCI', 3, '₹ Cr'), ('FCI (LF_cal)', 'FCI_L', 3, '₹ Cr'), ('OPEX (LF 1.02)', 'OPEX', 2, '₹ lakh/yr'), ('LCOH (LF 1.02)', 'LCOH', 3, '₹/kWh_th'), ('LCOH (LF_cal)', 'LCOH_L', 3, '₹/kWh_th')]:
    SUP.append((lab, unit, [(k_old[c][key], k_new[c][key]) for c in C], n))
SUP.append(('P-201 rated shaft power (CALC-11)', 'kW', [(u_old[c]['P_shaft_rated_new_kW'], u_new[c]['P_shaft_rated_new_kW']) for c in C], 3))
SUP.append(('Pipe length used for cost/insulation/tracing', 'm', [(225.0, M.LL['Base']), (131.0, M.LL['Alt-1']), (135.0, M.LL['Alt-2'])], 0))
moil = [q for q in M.Q if q[0] == 'MOIL'][0][3]
SUP.append(('T66 inventory in CALC-14', 't', [(0.0, 0.0), (99.278 + 3.0 * 1.005, moil[1]), (6.3108 * 1.005, moil[2])], 3))
json.dump([dict(item=s[0], unit=s[1], values={c: dict(old=v[0], new=v[1]) for c, v in zip(C, s[2])}) for s in SUP], open(os.path.join(HERE, 'P16_superseded_values.json'), 'w'), indent=1, default=float)

# ================================================================ Phase2_Audit.md
L = []; P = L.append
P('# Phase 2 Audit — consistency, freeze and acceptance (ENERGY-025, P16)\n')
P('| Item | Value |\n|---|---|\n| Prompt | P16 |\n| Date | 2026-11-22 |\n| Scripts | `03_calcs/p16_audit.py` (checks, benchmark freeze, limiting cases) → `P16_audit_results.json`; `03_calcs/p16_docs.py` (this document, registers) |')
P('| Scope | All `03_calcs` outputs (CALC-07…CALC-15), registers, datasheets, drawings, handoffs P05–P15 |\n| Status | Phase 2 calculation set **frozen** at the values in `06_tests/Benchmark_Cases/expected_outputs.csv`. ⛔ Gate: Phase 2 review before coding. |\n')
P('## 1. Method\n')
P('The audit is automated so it can be rerun after any change:')
P('1. Each check reads the values from the result files, registers, datasheets and engine sources directly. No values are typed in by hand.')
P('2. Every inconsistency found was traced to its origin, fixed at the source, and the affected calculation chain was rerun.')
P('3. The independent checks of the affected calculations were rerun.')
P('4. The audit was repeated until every check reports CONSISTENT or FIXED.\n')
P('Status meanings:')
P('- **CONSISTENT** — no issue found.')
P('- **FIXED** — an inconsistency was found and corrected in P16.')
P('- **OPEN** — not resolved, and listed as an open issue.\n')
P('## 2. Consistency checks\n')
P('| ID | Area | Check | Status | Evidence | INC |\n|---|---|---|---|---|---|')
for a in AC: P(f"| {a['id']} | {a['area']} | {a['check']} | **{a['status']}** | {a['detail']} | {a['inc']} |")
n_open = sum(1 for a in AC if a['status'] == 'OPEN')
P(f"\n**Result: {sum(1 for a in AC if a['status']=='CONSISTENT')} CONSISTENT, {sum(1 for a in AC if a['status']=='FIXED')} FIXED, {n_open} OPEN.**\n")
P('## 3. Inconsistencies found and how they were resolved\n')
P('| INC | Finding | Resolution | Files changed | Register |\n|---|---|---|---|---|')
INC = [
 ('INC-01', 'Pump Δp basis. CALC-11 computed the HX-D storage-side ΔP (41.4 / 27.9 / 25.7 kPa) and updated the P-201 heads, but CALC-10 still used the A-088 allowance of 50 kPa. As a result, CALC-10 pumping energy, CALC-13 electricity, CALC-14 OPEX, the CALC-15 KPI table and the DS P-201 energy line were all on the old basis.',
  'CALC-10 now reads the CALC-11 pump Δp. The chain was rerun: CALC-10 → CALC-11 (converged; Δp unchanged, E-701 changed in the 4th significant figure) → CALC-13 → CALC-14 → CALC-15. Independent checks were rerun (CALC-13 hand literal updated 13.28 → 12.14 kWh/day).',
  'calc10_engine.py; CALC-10/11/13/14/15 results and md; DS_Base_P-201A-B; CALC13_independent.py', 'DR-76'),
 ('INC-02', 'LAH-101 = 95 % was flagged in P15 (DR-73) as equal to the normal maximum level.',
  '**Retracted.** The 95 % figure is the CALC-07 design fill limit. The CALC-10 cycle simulation peaks at 93.9 %, so LAH sits 1.1 % above the highest normal level. No change.', 'Operating_Window_Draft.md note 1', 'DR-73 (retracted), OI-59 closed'),
 ('INC-03', 'FAL-201 and the FIC-401 minimum-flow set point were 2.3 kg/s for every case. That is 0.30 × the base flow; for the Alt cases the alarm would stand inside the turndown band.',
  'Set points made case-specific: Base 2.3 kg/s, Alt 1.9 kg/s (0.30 × design flow).', 'Alarm_Interlock_Register.csv, Loop_Register.csv, Control_Philosophy.md', 'DR-75 closed, OI-61 closed'),
 ('INC-04', 'Pipe lengths. Line_List gives one branch per line, and the base L-102/L-103 have n = 4 parallel branches. CALC-14 split the single-branch sums by NPS and rescaled them to 225/131/135 m, which under-counted base NPS 2 by 51 m and left R-401 out of the Alt totals. CALC-11 tracing and CALC-13 insulation also used 131/135 m.',
  'New `pipe_lengths.py` gives one basis: physical length = Σ L·n. R-401 has n = 1, because its "flow share" is a flow fraction, not a branch count. CALC-10 heat loss excludes R-401 (no flow; A-168). CALC-11, CALC-13 and CALC-14 use physical lengths incl. R-401 (240/146/150 m).',
  'pipe_lengths.py; calc11_engine.py; calc13_engine.py; calc14_model.py', 'DR-71 closed'),
 ('INC-05', 'T66 inventory mass. CALC-14 converted the Alt-1 external 3 m³ and the Alt-2 loop volume at 1 005 kg/m³ (25 °C). CALC-10 uses ρ(160 °C) = 914 kg/m³.',
  'CALC-14 aligned to the CALC-10 operating-inventory basis (volumes at T_cold). Independent cost check literal updated.', 'calc14_model.py; CALC14_workbook_vs_model.py', 'DR-77'),
 ('INC-06', 'Handoffs P10–P15 quote values that P16 superseded.', 'Handoffs are dated records and are not rewritten. Superseded values are listed in §4 and in Change_Log.', '—', '—'),
 ('INC-07', 'Pump rated point. CALC-11 scaled the whole normal Δp, including the static head, by 1.25² for the rated point, and used ρ(150 °C) for the Alt-2 suction. The hydraulic basis is 160 °C (Line_List).',
  'Rated point now uses the CALC-09 Δp at 1.25 × flow with the HX term replaced, and ρ at the CALC-09 suction temperature. It matches the consistent engine to < 0.1 %. Alt motors stay at 3.0 kW: the design rule alone gives 2.2 kW, but the 60 °C cold restart needs SF × 2.02 = 2.33 kW (Case C). Default D-16.1.',
  'calc11_engine.py; DS P-201 (3); CALC-11 md', 'DR-78'),
]
for i in INC: P('| ' + ' | '.join(i) + ' |')
P('\nAfter the fixes the independent checks were rerun:')
P('- CALC-10: unchanged pass pattern (2 first-pass items FAIL by design, as recorded in P10).')
P('- CALC-13: 7/7 PASS.')
P('- CALC-14: workbook = model, 144/144 lines; hand checks PASS; 0 formula errors in 559 formulas.')
P('- P15 acceptance: 7/7 PASS.\n')
P('## 4. Values superseded by P16 (pre-P16 → frozen)\n')
P('| Quantity | Unit | Base | Alt-1 | Alt-2 |\n|---|---|---|---|---|')
for lab, unit, vals, n in SUP:
    P(f'| {lab} | {unit} | ' + ' | '.join(f'{f(o,n)} → **{f(nw,n)}**' if abs(o - nw) > 10 ** (-n) / 2 else f'{f(nw,n)} (unchanged)' for o, nw in vals) + ' |')
_lc = [(abs(n_ / o - 1) * 100, s_[0], c_) for s_ in SUP if s_[0].startswith('LCOH') for c_, (o, n_) in zip(C, s_[2])]
_mx = max(_lc)
P(f'\nThe changes are small: LCOH moves by at most {_mx[0]:.2f} % ({_mx[2]}, {_mx[1]}). The case ranking and every P15 conclusion are unchanged.')
P('\nTwo P15 statements are corrected:')
P('- DR-73 is retracted.')
P('- The Alt-1 NPSH margin is 7.3 m, not 3.5 m. The earlier figure carried the 50 kPa HX allowance upstream of the pump.\n')
P('## 5. Benchmark cases (frozen)\n')
P('Files are in `06_tests/Benchmark_Cases/`:')
P('- `Case_A|B|C|D_inputs.json` — complete input sets: design basis, property sources, CALC-07 geometry, insulation, line list with parallel branches, hydraulic parameters, all 67 cost inputs with low/base/high, and boundary modifiers.')
P('- `expected_outputs.csv` — frozen outputs with tolerance type, tolerance, calculation reference and source field.')
P('- `Limiting_Cases.csv` — limiting-case unit tests.')
P('- `README.md`\n')
P('| Case | Definition | Expected outputs |\n|---|---|---|')
for k, d in [('A', 'Base at design conditions'), ('B', 'Alt-1 (alternative technology) at design conditions'), ('C', 'Boundary: Alt-1 at design-minimum ambient 2 °C (CALC-10 cold-day cycle), turndown 0.30 and maximum viscosity (60 °C cold restart), personnel check at 49 °C calm'), ('D', 'Alt-2 at design conditions (second alternative)')]:
    P(f"| {k} | {d} | {A['n_by_case'][k]} |")
P(f"\nTotal: **{A['n_expected']}** frozen outputs.")
P('\nOutputs per case:')
P('- Stored energy, mass, tank volumes and dimensions.')
P('- Heat loss.')
P('- ΔP per circuit (charge and discharge).')
P('- Pump head, power, motor and NPSHa.')
P('- Mass and energy balance residuals.')
P('- S_gen, Ex_D and the Gouy–Stodola residual.')
P('- Utilities.')
P('- CAPEX, OPEX and LCOH at both location factors.')
P('- KPIs.\n')
P('**Tolerance policy:**')
P('- Direct algebraic and property quantities: rel 0.1–0.2 %.')
P('- Iterative heat-loss and hydraulic quantities: rel 0.5–1 %.')
P('- Cycle-model energy and exergy quantities: rel 0.5–2 % (time stepping).')
P('- Efficiencies: abs 0.002–0.005.')
P('- Residuals: absolute limits (ε_m ≤ 0.01 %; energy residual ≤ 0.1 % of E_ch; Gouy–Stodola ≤ 1e-3).')
P('- Discrete selections (counts, IEC motor, NPS): exact.')
P('- Cost: rel 0.1 % (deterministic).\n')
P('If MATLAB uses XSteam (IAPWS-IF97) instead of CoolProp (IAPWS-95), the property differences stay below 0.05 % over 140–230 °C, inside these tolerances (R-35).\n')
P('### 5.1 Limiting-case unit tests\n')
P('| ID | Test | Expected | Python | Result |\n|---|---|---|---|---|')
for x in LT: P(f"| {x['ID']} | {x['Test']} | {x['Expected']} | {x['Python_actual']} | {x['Python_status']} |")
npass = sum(1 for x in LT if x['Python_status'] == 'PASS'); nrun = sum(1 for x in LT if x['Python_status'] != 'NOT RUN')
P(f'\n{npass}/{nrun} executed limiting cases PASS. {len(LT)-nrun} are specified for MATLAB only (no Python implementation of that function exists): NOT RUN.\n')
P('Two limits were reformulated after the first run:')
P('- **LT-02.** A 100 m layer does not drive a cylinder\'s loss to zero, because Q ∝ 1/ln(1 + 2t/D). The test now uses k_ins → 0.')
P('- **LT-11.** At T_i = T_a the roof still radiates to a sky 20 K colder (A-079). The test now expects zero loss on the walls and bottom and a positive sky term on the top.\n')
P('Neither change is a code defect. Both tests were mis-specified.\n')
P('## 6. Phase 2 acceptance summary (Project Instructions, Phase 2 list)\n')
P('| # | Phase 2 activity | Evidence | Status |\n|---|---|---|---|')
PH = [
 ('Conduct technical literature and standards research', 'Source_Register (SRC-01…75), Standards_Register, Regulatory_Checklist (VERIFY items)', 'Complete (draft); regulatory determinations open (OI-46)'),
 ('Establish property data and data provenance', 'Property_Register, 02_data, Provenance_Manifest; AC-05/AC-06 consistent', 'Complete'),
 ('Complete technology comparison', 'P03 selection matrix; CALC-15 §2 KPI comparison (identical boundary)', 'Complete'),
 ('Develop manual calculations', 'CALC-07…CALC-14 with independent checks (CALC07/08/09/10/13/14 PASS)', 'Complete'),
 ('Calculate thermal capacity and storage requirements', 'CALC-07; Case A/B/D E01–E04', 'Complete'),
 ('Size storage vessels', 'CALC-07, CALC-11 datasheets; preliminary thickness only (no code compliance claimed)', 'Complete (preliminary)'),
 ('Calculate pressure drop and pumping requirements', 'CALC-09, CALC-11 §3, P16 consistent engine; Case C extremes', 'Complete'),
 ('Complete material, energy, entropy and exergy balances', 'CALC-10 (rerun P16); closures V-10.01…05', 'Complete'),
 ('Select preliminary equipment', 'CALC-11, 28 datasheets, Equipment_Register', 'Complete (relief sizing NOT RUN, OI-41)'),
 ('Prepare PFD and P&ID-level definition', '04_drawings PFD ×3, P&ID sketch, Tag_Consistency_Check PASS; control registers P12', 'Complete'),
 ('Quantify utilities and waste', 'CALC-13 (rerun P16)', 'Complete'),
 ('Develop CAPEX/OPEX screening', 'CALC-14 xlsx/md (rerun P16)', 'Complete (Class 4; LF unresolved, OI-54)'),
 ('Perform sensitivity and scenario analysis', 'CALC-15: plan of 16 studies + M-1/M-2, preliminary OAT/LHS; final runs in MATLAB P20 by design', 'Plan complete; runs in P20'),
]
for i, (a_, e_, s_) in enumerate(PH, 1): P(f'| {i} | {a_} | {e_} | {s_} |')
P('\n**Phase 2 conclusion.** Every Phase 2 activity has a deliverable with verification evidence, except the final sensitivity runs, which are a MATLAB deliverable by design (P20). The calculation set is internally consistent (§2) and frozen (§5).\n')
P('**Carried into Phase 3:**')
P('- Relief sizing (OI-41).')
P('- Regulatory determinations (OI-46).')
P('- 1-D thermocline/stratification model (OI-36).')
P('- Location factor (OI-54).')
P('- MATLAB environment (OI-17).')
P('- Distributor design (OI-35).')
P('- Phase 1/2 user decisions still unanswered (OI-01…OI-05, OI-29, OI-26).\n')
P('## 7. Calc register and RTM\n')
P('- `Calc_Register.csv` is complete. Every planned calculation has a status and evidence.')
P('- CALC-06 was still marked NOT STARTED although P06 delivered it. It is now DONE (draft).')
P('- CALC-16.1 and CALC-16.2 were added.')
P('- RTM: the Phase 2 rows (P05–P15 owners) stay **IN PROGRESS**. Their verification method names a later phase, mostly P22 recompute and P26 audit, so they are not marked PASS yet. Each row\'s evidence now ends with "P16: Phase 2 deliverable frozen; verification pending (…)".\n')
P('## 8. Rule on frozen values\n')
P('A frozen expected value changes only with a Change_Log entry that gives the reason, the old value, the new value and the affected cases. `p16_audit.py` must then be rerun and its output attached.')
open(os.path.join(ROOT, '00_admin', 'Phase2_Audit.md'), 'w').write('\n'.join(L) + '\n')

# ================================================================ Benchmark README
R = ['# Benchmark cases — ENERGY-025 (frozen P16, 2026-11-22)\n',
     'These files are the reference that `validation_checks.m` and the MATLAB test suite must reproduce (P19–P22). They were produced by `03_calcs/p16_audit.py` from the Phase 2 calculation set after the P16 consistency audit.\n',
     '| File | Content |\n|---|---|',
     '| `Case_A_inputs.json` | Base case at design conditions |', '| `Case_B_inputs.json` | Alt-1 (T66 thermocline) at design conditions — alternative technology |',
     '| `Case_C_inputs.json` | Boundary case: Alt-1, design-minimum ambient 2 °C, turndown 0.30, maximum viscosity (60 °C cold restart), personnel check 49 °C calm |',
     '| `Case_D_inputs.json` | Alt-2 (concrete modules) at design conditions |',
     f"| `expected_outputs.csv` | {A['n_expected']} frozen outputs: Case, ID, Quantity, Symbol, Expected, Unit, Tol_type (rel/abs/exact), Tolerance, Calc_ref, Source, Notes |",
     f'| `Limiting_Cases.csv` | {len(LT)} limiting-case unit tests (inputs, expected, tolerance, MATLAB module, Python result) |\n',
     '**Comparison rule:**',
     '- **rel:** |MATLAB − Expected| ≤ Tolerance × |Expected|.',
     '- **abs:** |MATLAB − Expected| ≤ Tolerance.',
     '- **exact:** equal.\n',
     'Any FAIL is reported as FAIL. Do not change tolerances to obtain a PASS; a change needs a Change_Log entry.\n',
     '**What these cases verify.** They check that the MATLAB code solves the same equations as the Phase 2 calculations, which is verification. They do not show that the model represents a real plant, which would be validation; see Validation_Plan.md.\n']
open(os.path.join(ROOT, '06_tests', 'Benchmark_Cases', 'README.md'), 'w').write('\n'.join(R) + '\n')

# ================================================================ registers
REG = lambda x: os.path.join(ROOT, '01_registers', x)
def backup(fn):
    dst = REG(fn.replace('.csv', '_pre_P16.csv').replace('.md', '_pre_P16.md'))
    if not os.path.exists(dst): shutil.copy(REG(fn), dst)
def append_rows(fn, rows):
    backup(fn); ids = {r[0] for r in csv.reader(open(REG(fn)))}
    with open(REG(fn), 'a', newline='') as fh:
        w = csv.writer(fh); [w.writerow(r) for r in rows if r[0] not in ids]
def edit_rows(fn, fun):
    backup(fn); rows = list(csv.reader(open(REG(fn)))); [fun(r) for r in rows]
    csv.writer(open(REG(fn), 'w', newline='')).writerows(rows)
T = '[ASSUMED-ILLUSTRATIVE]'
append_rows('Assumptions.csv', [
 ['A-168', 'R-401 min-flow line excluded from the CALC-10 line heat-loss model (no flow in normal operation; included in cost, insulation and tracing quantities)', '15 m per case', 'm', f'{T}; P16 INC-04', 'CALC-10 Q_line', 'N', 'P16'],
 ['A-169', 'Benchmark tolerance policy (rel 0.1–2 % by quantity type; abs limits for residuals; exact for discrete selections)', 'see expected_outputs.csv', '—', 'Engineering judgement for code-to-code verification', 'P19–P22 tests', 'N', 'P16'],
 ['A-170', 'Pump motor selection: IEC rating ≥ SF 1.15 × max(design rated, cold-restart rated) shaft power; installed motors retained (4.0/3.0/3.0 kW P-201; 11 kW P-101)', '—', 'kW', 'D-16.1 default; Case C', 'Equipment, CAPEX', 'N', 'P16'],
])
append_rows('Risk.csv', [
 ['R-35', 'MATLAB property library differs from CoolProp (e.g., XSteam IF97, own T66 tables)', 'Toolbox/library availability (OI-17)', 'Benchmark FAILs not caused by code errors', 'M', 'L', 'Use the same SRC-03 tables; IF97 vs IAPWS-95 < 0.05 % in range; tolerances set accordingly; optional MATLAB–Python CoolProp bridge', 'P17/P19'],
])
def oi(r):
    if r[0] == 'OI-59': r[6] = 'CLOSED (P16) — retracted: CALC-10 peak level 93.9 % < LAH 95 % (INC-02)'
    if r[0] == 'OI-61': r[6] = 'CLOSED (P16) — FAL-201/FIC-401 case-specific (INC-03)'
    if r[0] == 'OI-34' and 'INC-01' not in r[6]: r[6] = r[6] + '; P16: CALC-10/13/14/15 now on the computed HX ΔP (INC-01)'
    if r[0] == 'OI-57': r[6] = 'OPEN — default D-15.1 kept in frozen benchmark (375/400 mm)'
edit_rows('Open_Issues.csv', oi)
append_rows('Open_Issues.csv', [
 ['OI-62', 'Implement LT-10, LT-14, LT-15 limiting cases in MATLAB (no Python function exists for them)', 'Limiting_Cases.csv', 'P19/P22', 'P22', 'Medium', 'OPEN'],
 ['OI-63', 'D-16.1: keep installed Alt P-201 motors at 3.0 kW (cold restart governs) — confirm', 'Phase2_Audit INC-07', 'User', 'Phase 2 gate', 'Low', 'OPEN (default applied)'],
])
append_rows('Verification_Matrix.csv', [
 ['V-16.01', 'P16 instr. 1', 'Phase 2 consistency audit (21 automated checks)', 'p16_audit.py', '0 OPEN', f"{sum(1 for a in AC if a['status']=='CONSISTENT')} CONSISTENT / {sum(1 for a in AC if a['status']=='FIXED')} FIXED / {n_open} OPEN", 'PASS' if n_open == 0 else 'FAIL', '00_admin/Phase2_Audit.md; 03_calcs/P16_audit_results.json'],
 ['V-16.02', 'A§23 (unit tests)', 'Limiting-case unit tests executed in Python', 'p16_audit.py', 'all executed PASS', f'{npass}/{nrun} PASS; {len(LT)-nrun} NOT RUN (MATLAB only)', 'PASS' if npass == nrun else 'FAIL', '06_tests/Benchmark_Cases/Limiting_Cases.csv'],
 ['V-16.03', 'A§23 (≥3 cases)', 'Benchmark cases frozen with tolerances and references', 'p16_audit.py', '≥ 3 cases', f"4 cases, {A['n_expected']} outputs", 'PASS', '06_tests/Benchmark_Cases/'],
 ['V-16.04', 'P§21', 'Independent checks rerun after P16 fixes (CALC-10, 13, 14; P15 acceptance)', 'Rerun scripts', 'unchanged/PASS', 'CALC-13 7/7; CALC-14 PASS; P15 7/7; CALC-10 pattern unchanged', 'PASS', '03_calcs/independent_checks/*_results.md'],
 ['V-16.05', 'A§23', 'MATLAB reproduces benchmark Cases A–D and limiting cases', 'MATLAB (P19–P22)', 'within tolerances', 'not implemented', 'NOT RUN', '—'],
])
def cr(r):
    if r[0] == 'CALC-06': r[5] = 'DONE (draft)'; r[6] = '03_calcs/Model_Formulation.md; Dimensional_Checks.md; 01_registers/Equation_Register.csv (P06); status corrected in P16'
    if r[0] == 'CALC-16.1': r[1] = 'Benchmark cases A–D frozen with tolerances'; r[5] = 'DONE (frozen)'; r[6] = '06_tests/Benchmark_Cases/*.json, expected_outputs.csv; 03_calcs/p16_audit.py'
edit_rows('Calc_Register.csv', cr)
append_rows('Calc_Register.csv', [['CALC-16.2', 'Phase 2 consistency audit and limiting-case unit tests', 'A§23, P§21, P16', 'validation_checks.m', 'P16', 'DONE', '00_admin/Phase2_Audit.md; Limiting_Cases.csv']])
def rtm(r):
    if r[0] == 'Requirement ID' or len(r) < 12: return
    ps = [int(x) for x in re.findall(r'P(\d\d)', r[9])]
    if ps and min(ps) >= 5 and max(ps) <= 16 and 'P16: Phase 2' not in r[11]:
        r[11] = (r[11] + ' | ' if r[11] else '') + f'P16: Phase 2 deliverable frozen; verification pending ({r[8]})'
    if 'benchmark' in r[8].lower() and 'P16 benchmark' not in r[11] and 'P16' in r[8]:
        r[11] += ' | P16 benchmark: 06_tests/Benchmark_Cases/'
edit_rows('RTM.csv', rtm)
backup('Discrepancy_Register.md')
dr = open(REG('Discrepancy_Register.md')).read()
if '## P16 update' not in dr:
    dr = dr.rstrip('\n') + '\n\n## P16 update (2026-11-22)\n\n| ID | Location | Issue | Proposed resolution | User decision? |\n|---|---|---|---|---|\n' + '\n'.join([
     '| DR-71 | Pipe lengths | Resolved by INC-04 (single basis, pipe_lengths.py) | CLOSED | N |',
     '| DR-73 | LAH-101 | Retracted (INC-02): CALC-10 peak level 93.9 % | CLOSED — no change | N |',
     '| DR-75 | FAL-201 | Fixed (INC-03): case-specific set points | CLOSED | N |',
     '| DR-65 | Alt-2 line temperatures | Hydraulic basis fixed at CALC-09 160 °C in CALC-11 rated point (INC-07); CALC-10 keeps 150 °C discharge inlet (< 1 % effect) | Accepted, documented | N |',
     '| DR-76 | Pump Δp basis (INC-01) | CALC-10…15 used the A-088 HX allowance after CALC-11 computed the HX ΔP | Fixed; chain rerun | N |',
     '| DR-77 | T66 inventory basis (INC-05) | CALC-14 at 25 °C density vs CALC-10 at 160 °C | Fixed (CALC-10 basis) | N |',
     '| DR-78 | Pump rated point (INC-07) | CALC-11 rated-point approximation and Alt-2 suction density | Fixed; motors retained (D-16.1) | N (confirm D-16.1) |']) + '\n'
    open(REG('Discrepancy_Register.md'), 'w').write(dr)
CL = os.path.join(ROOT, '00_admin', 'Change_Log.md'); cl = open(CL).read()
if '| P16 |' not in cl:
    sup_txt = '; '.join(f"{s[0]}: " + ', '.join(f"{c} {f(o, s[3])}→{f(n_, s[3])}" for c, (o, n_) in zip(C, s[2]) if abs(o - n_) > 10 ** (-s[3]) / 2) for s in SUP if any(abs(o - n_) > 10 ** (-s[3]) / 2 for o, n_ in s[2]))
    cl = cl.rstrip('\n') + '\n' + '\n'.join([
     '| 2026-11-22 | P16 | INC-01: calc10_engine.py reads CALC-11 pump Δp (computed HX-D ΔP); reran CALC-10 (run/report/md), CALC-11 (converged), CALC-13, CALC-14 (xlsx rebuilt, 0 errors), CALC-15; CALC13_independent.py literal 13.28 → 12.14 kWh/day | Fixed | Consistency audit |',
     '| 2026-11-22 | P16 | INC-03: FAL-201 / FIC-401 case-specific (Base 2.3, Alt 1.9 kg/s) in Alarm_Interlock_Register, Loop_Register, Control_Philosophy | Fixed | Consistency audit |',
     '| 2026-11-22 | P16 | INC-04: new 03_calcs/pipe_lengths.py; calc11 tracing, calc13 insulation, calc14 pipe quantities use physical lengths 240/146/150 m (CALC-10 heat loss excl. R-401, A-168); DR-71 closed | Fixed | Consistency audit |',
     '| 2026-11-22 | P16 | INC-05: calc14_model MOIL at ρ(160 °C) as CALC-10; CALC14_workbook_vs_model.py literal updated | Fixed | Consistency audit |',
     '| 2026-11-22 | P16 | INC-07: calc11_engine rated point from CALC-09 Δp_max with HX term replaced; Alt-2 suction density at 160 °C; DS P-201 (3) and combined datasheets regenerated; motors retained (D-16.1) | Fixed | Consistency audit |',
     '| 2026-11-22 | P16 | INC-02 / DR-73 (raised in P15) retracted after checking CALC-10 levels; Operating_Window_Draft notes 1 and 5 and the level row revised; calc15_md/prelim: NPSH margin from P16 consistent hydraulics, Δp from CALC-11 | Corrected | Quality |',
     f'| 2026-11-22 | P16 | Superseded values: {sup_txt} | Recorded | Traceability |',
     '| 2026-11-22 | P16 | Frozen: 06_tests/Benchmark_Cases/Case_A…D_inputs.json, expected_outputs.csv, Limiting_Cases.csv, README.md; 00_admin/Phase2_Audit.md; 03_calcs/p16_audit.py, p16_docs.py, P16_audit_results.json, P16_superseded_values.json; pre-P16 result copies in 03_calcs/pre_P16/ | Created | Benchmark freeze |',
     '| 2026-11-22 | P16 | Registers: Assumptions A-168…A-170; Risk R-35; Open_Issues OI-59/61 closed, OI-34/57 notes, OI-62/63; Verification V-16.01…05; Calc CALC-06 status corrected, CALC-16.1 DONE, CALC-16.2; Discrepancy DR-71/73/75 closed, DR-65 note, DR-76…78; RTM Phase 2 rows evidence annotated (status unchanged: verification phases P22/P26 pending) | Updated | Registers |',
     '| 2026-11-22 | P16 | Limiting cases LT-02 and LT-11 reformulated after the first run (finite thickness is not a valid limit for cylinders; sky radiation at T_i = T_a) — test specification errors, not code defects | Corrected | Verification |']) + '\n'
    open(CL, 'w').write(cl)
HI = os.path.join(ROOT, '00_admin', 'Phase_Handoff_Index.md'); hi = open(HI).read()
if 'HANDOFF_P16' not in hi:
    open(HI, 'w').write(hi.rstrip('\n') + '\n| P16 Phase 2 audit & benchmark freeze | `00_admin/HANDOFF_P16.md`, `00_admin/Phase2_Audit.md` | ⛔ Phase 2 review before coding | Pending |\n')

# ================================================================ acceptance check
res = [
 (f'B1 Zero unresolved inconsistencies or each listed as an open issue ({n_open} OPEN of {len(AC)} checks; 7 INC resolved/retracted)', n_open == 0),
 (f"B2 Three or more benchmark cases frozen with tolerances (4 cases, {A['n_expected']} outputs, every row has tolerance and calc reference)", all(e['Tol_type'] in ('rel', 'abs', 'exact') and e['Tolerance'] != '' and e['Calc_ref'] for e in EXP) and len({e['Case'] for e in EXP}) >= 3),
 ('B3 Inputs JSON complete for each case (design basis, properties, geometry, insulation, lines, hydraulics, heat loss, cost inputs)', all(set(['design_basis', 'properties', 'storage', 'lines', 'hydraulics', 'heat_loss', 'cost', 'insulation_thickness_m']) <= set(J(os.path.join(ROOT, '06_tests', 'Benchmark_Cases', f'Case_{k}_inputs.json'))) for k in 'ABCD')),
 ('B4 Required output types present per design case (stored energy, mass, volumes/dimensions, heat loss, ΔP per circuit, pump head/power, residuals, S_gen, Ex_D, CAPEX, OPEX, KPIs)', all(all(any(e['Case'] == k and e['ID'].startswith(f'{k}-{p}') for e in EXP) for p in ['E01', 'V-', 'L01', 'H-P201-dp', 'H-CH', 'H-P201-H', 'H-P201-Ps', 'R-', 'E09', 'E08', 'C-FCI', 'C-OPEX', 'C-LCOH', 'K-']) for k in 'ABD')),
 (f'B5 Limiting cases: zero flow, infinite insulation, T_hot → T_cold, S_gen ≥ 0 included and executed PASS ({npass}/{nrun})', all(any(x['ID'].startswith(i) and x['Python_status'] == 'PASS' for x in LT) for i in ['LT-01', 'LT-02', 'LT-03', 'LT-04'])),
 ('B6 Calc_Register complete (no NOT STARTED rows for Phase 2 calculations)', not any(r['Status'] == 'NOT STARTED' and r['Owning prompt'] in [f'P{i:02d}' for i in range(5, 17)] for r in csv.DictReader(open(REG('Calc_Register.csv'))))),
 ('B7 Phase 2 acceptance summary against the Project Instructions Phase 2 list (13 activities)', len(PH) == 13),
]
with open(os.path.join(ROOT, '00_admin', 'P16_acceptance_check.txt'), 'w') as fh:
    fh.write('P16 acceptance check (03_calcs/p16_docs.py, run 2026-11-22)\n\n')
    for t, ok in res: fh.write(f'[{"PASS" if ok else "FAIL"}] {t}\n')
    fh.write(f'\nResult: {sum(ok for _, ok in res)}/{len(res)} PASS\n')
print(open(os.path.join(ROOT, '00_admin', 'P16_acceptance_check.txt')).read())
for s in SUP: print(s[0], [(round(o, 4), round(n_, 4)) for o, n_ in s[2]])
