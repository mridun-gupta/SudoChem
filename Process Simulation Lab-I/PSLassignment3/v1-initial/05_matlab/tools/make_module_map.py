"""P17: build 05_matlab/docs/Module_Requirement_Map.csv and Test_Matrix.csv from the registers.

Nothing is retyped: RTM IDs come from RTM.csv 'Software module', equation IDs from
Equation_Register.csv 'MATLAB module', benchmark IDs from expected_outputs.csv (Calc_ref +
quantity rule below), limiting cases from Limiting_Cases.csv, control tests from
Control_Test_Cases.csv, sensitivity studies from Sensitivity_Plan.csv.
"""
import csv, os, re, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
rd = lambda p: list(csv.DictReader(open(P(*p.split('/')))))

MODULES = ['input_validation', 'property_models', 'material_balance', 'energy_balance', 'entropy_exergy',
           'equipment_sizing', 'utilities_model', 'control_logic', 'economics', 'sensitivity_optimisation',
           'validation_checks', 'reporting_plots', 'main']
RESP = {
 'input_validation': 'Load and validate case configuration: schema, units → SI, bounds, missing values, provenance flags; phase check EQ-V06',
 'property_models': 'Property handles from data/ tables (water IAPWS-95 tables, T66 SRC-03, N₂, air, solids, insulation k(T)); range guards',
 'material_balance': 'Stream table, mass closure ε_m (EQ-A7.12), gas-space inventory, vent/make-up/drain flows from the cycle trajectory',
 'energy_balance': 'Stored energy (EQ-S01…S07), two-zone cyclic-steady-state simulation (+cycle), losses, η_st, η_rt, energy residuals',
 'entropy_exergy': 'S_gen by source (EQ-E01…E05), exergy balance and Ex_D (EQ-E06…E09, X10), Gouy–Stodola check, Grassmann data',
 'equipment_sizing': 'Stages: storage (vessel geometry/inventory/thickness), heatloss, hx (ε-NTU design), hydraulics (lines, ΔP, pumps, NPSH), aux (E-701, PK-601, PK-704, tracing, fans)',
 'utilities_model': 'Per-scenario and annual utilities, thermal-loss totals, emissions, wastes (CALC-13)',
 'control_logic': 'State machine S0–S11, PID/split-range loops, alarms with deadband/delay, interlocks IL-01…IL-17, fault-injection scenarios CT-01…CT-25',
 'economics': 'CAPEX C1–C18, OPEX V1–V9/F1–F6, CRF, TAC, LCOH, specific CAPEX; low/base/high selectors (CALC-14)',
 'sensitivity_optimisation': 'OAT S-01…S-16, LHS M-1 + PRCC, response surfaces M-2, constrained optimisation CON-01…CON-16',
 'validation_checks': 'Closures, dimensional/unit checks, plausibility, constraint margins, benchmark comparison (rel/abs/exact rule), limiting cases',
 'reporting_plots': 'Run-folder outputs: CSV tables, datasheets, JSON summary, plot-data CSV, optional figure rendering, run manifest',
 'main': 'Orchestrates the fixed calculation sequence for one case; returns results struct; no GUI dependency',
}
PKG = {
 'input_validation': '+io, +units', 'property_models': '+ptab (+io)', 'material_balance': '— (post-processing of +cycle results)',
 'energy_balance': '+cycle, +ptab', 'entropy_exergy': '+ptab (post-processing of +cycle results)', 'equipment_sizing': '+vessel, +thermal, +hx, +hydraulics, +pump, +aux',
 'utilities_model': '—', 'control_logic': '+ctl', 'economics': '+cost', 'sensitivity_optimisation': '+sens',
 'validation_checks': '+io', 'reporting_plots': '+io, +log', 'main': '+log, +io'}
PYREF = {
 'input_validation': 'p16_audit.py (case build)', 'property_models': 'calc10_props.py, calc09_engine.props, calc08_engine.k_ins/air',
 'material_balance': 'calc10_engine.py', 'energy_balance': 'calc07_engine.py (E_nom), calc10_engine.py', 'entropy_exergy': 'calc10_engine.py, calc10_report.py',
 'equipment_sizing': 'calc07_engine.py, calc08_engine.py, calc09_engine.py, calc11_engine.py', 'utilities_model': 'calc13_engine.py',
 'control_logic': '— (specification: Control_Philosophy, State_Table, C&E; no Python engine)', 'economics': 'calc14_model.py',
 'sensitivity_optimisation': 'calc15_prelim.py', 'validation_checks': 'p16_audit.py, independent_checks/*', 'reporting_plots': 'calc*_md.py, p11_drawings.py',
 'main': 'p16_audit.py (rerun chain)'}

def norm_mods(s):
    s = s.lower()
    out = set()
    if 'all modules' in s or s.strip() == 'all': out |= set(MODULES)
    for m in MODULES:
        if re.search(r'\b' + m + r'(\.m)?\b', s): out.add(m)
    if 'gui' in s: out.add('GUI')
    if 'tests/' in s: out.add('validation_checks')
    if s.strip() == 'architecture': out.add('main')
    return out

rtm = rd('01_registers/RTM.csv')
rtm_by = collections.defaultdict(list)
for r in rtm:
    for m in norm_mods(r['Software module']): rtm_by[m].append(r['Requirement ID'])
eqr = rd('01_registers/Equation_Register.csv')
eq_by = collections.defaultdict(list)
for e in eqr: eq_by[e['MATLAB module'].replace('.m', '').strip()].append(e['Eq ID'])

def bench_module(x):
    q, ref = x['Quantity'].lower(), x['Calc_ref']
    if ref.startswith('CALC-14') or ref.startswith('EQ-C'): return 'economics'
    if ref.startswith('CALC-13'): return 'utilities_model'
    if ref.startswith('CALC-08'): return 'equipment_sizing'
    if ref.startswith('CALC-09') or ref.startswith('CALC-11'): return 'equipment_sizing'
    if ref.startswith('CALC-07'): return 'energy_balance' if 'energy' in q else 'equipment_sizing'
    if 'mass closure' in q or 'n₂' in q or 'make-up' in q or 'vent' in q: return 'material_balance'
    if 'entropy' in q or 'exergy' in q or 'gouy' in q: return 'entropy_exergy'
    if ref.startswith('KPI'):
        return 'economics' if 'cost' in q else 'energy_balance'
    return 'energy_balance'
eo = rd('06_tests/Benchmark_Cases/expected_outputs.csv')
b_by = collections.defaultdict(list)
for x in eo: b_by[bench_module(x)].append(x['ID'])
lc = rd('06_tests/Benchmark_Cases/Limiting_Cases.csv')
lc_by = collections.defaultdict(list)
for x in lc: lc_by[x['MATLAB_module'].split('.m')[0].strip()].append(x['ID'])
ct = rd('06_tests/Control_Test_Cases.csv')
sp = rd('03_calcs/Sensitivity_Plan.csv')

rows = []
for m in MODULES:
    rows.append(dict(Module=m + '.m', Helper_packages=PKG[m], Responsibility=RESP[m],
                     RTM_IDs='; '.join(sorted(set(rtm_by[m]))), N_RTM=len(set(rtm_by[m])),
                     Equation_IDs='; '.join(eq_by.get(m, [])), N_Eq=len(eq_by.get(m, [])),
                     Benchmark_output_IDs='; '.join(b_by.get(m, [])), N_Bench=len(b_by.get(m, [])),
                     Limiting_cases='; '.join(lc_by.get(m, [])),
                     Control_tests='; '.join(x['Test ID'] for x in ct) if m == 'control_logic' else '',
                     Sensitivity_studies='; '.join(x['Study ID'] for x in sp) if m == 'sensitivity_optimisation' else '',
                     Python_reference=PYREF[m]))
rows.append(dict(Module='gui/ (energy025_app.m)', Helper_packages='gui/+ui', Responsibility='Programmatic uifigure app, 13 tabs; calls main/engine only; no calculations (MATLAB only)',
                 RTM_IDs='; '.join(sorted(set(rtm_by['GUI']))), N_RTM=len(set(rtm_by['GUI'])), Equation_IDs='', N_Eq=0, Benchmark_output_IDs='', N_Bench=0,
                 Limiting_cases='', Control_tests='', Sensitivity_studies='', Python_reference='—'))
fn = list(rows[0].keys())
os.makedirs(P('05_matlab', 'docs'), exist_ok=True)
with open(P('05_matlab', 'docs', 'Module_Requirement_Map.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=fn); w.writeheader(); w.writerows(rows)

# coverage statistics
assigned_eq = sum(len(v) for k, v in eq_by.items() if k in MODULES)
unmapped_rtm = [r['Requirement ID'] for r in rtm if r['Software module'].strip() not in ('—', '') and not r['Software module'].startswith('— (') and not norm_mods(r['Software module'])]
print('equations mapped', assigned_eq, '/', len(eqr), 'unmapped eq modules:', {k: len(v) for k, v in eq_by.items() if k not in MODULES})
print('benchmark outputs mapped', sum(len(v) for v in b_by.values()), '/', len(eo), {k: len(v) for k, v in b_by.items()})
print('limiting cases mapped', sum(len(v) for v in lc_by.values()), '/', len(lc), dict(lc_by))
print('RTM rows with a software module but no mapping:', unmapped_rtm[:20], len(unmapped_rtm))
print('RTM per module', {m: len(set(rtm_by[m])) for m in MODULES + ['GUI']})

# ---------------- Test matrix
T = []
def add(tid, cat, what, ref, module, platform, expect, status='NOT RUN'):
    T.append(dict(Test_ID=tid, Category=cat, Description=what, Reference=ref, Module=module, Platform=platform, Pass_criterion=expect, Status_P17=status))
for c in ['A', 'B', 'C', 'D']:
    n = sum(1 for x in eo if x['Case'] == c)
    add(f'RG-{c}', 'regression (benchmark)', f'Case {c}: run main(\'{c}\') and compare all {n} frozen outputs', f'expected_outputs.csv Case {c}', 'main → validation_checks', 'MATLAB + Octave', 'Every row within its Tol_type/Tolerance (README rule); any FAIL = FAIL')
for x in lc:
    add('LT-' + x['ID'].split('-', 1)[1], 'limiting case', x['Test'], x['Reference'], x['MATLAB_module'], 'MATLAB + Octave', x['Tolerance'])
for x in ct:
    add(x['Test ID'], 'control logic (fault injection)', x['Scenario'], x['Traceability'], 'control_logic', 'MATLAB + Octave', x['Pass criteria'] + f" within {x['Max allowed time to safe state (s)']} s")
UNIT = [
 ('UT-IO-01', 'unit', 'CSV reader: header row, unit row, # metadata, numeric parse', '+io/read_csv_table'),
 ('UT-IO-02', 'unit', 'find_input: explicit path → exact filename in configured dirs; 0 matches → notFound; >1 → ambiguousInput', '+io/find_input'),
 ('UT-UN-01', 'unit', 'Unit conversion round trips (°C↔K, bar(a)↔Pa, bar(g)↔Pa, kWh↔J, MWh↔J, m3/h↔m3/s, mm↔m)', '+units/to_si'),
 ('UT-UN-02', 'unit', 'Unknown or mismatched unit for a quantity kind → ENERGY025:units:unknownUnit / kindMismatch', '+units/to_si'),
 ('UT-PR-01', 'unit', 'Water table interpolation vs stored check points (≤ 1e-5 rel)', '+props/water'),
 ('UT-PR-02', 'unit', 'T66 ρ, cₚ, μ, p_v at SRC-03 nodes reproduce node values exactly', '+props/t66'),
 ('UT-PR-03', 'unit', 'Out-of-range property call → ENERGY025:property_models:outOfRange (or warning where A-041 allows)', '+props/*'),
 ('UT-HY-01', 'unit', 'Colebrook vs Haaland within 2 %; laminar 64/Re; transitional flag 2300–4000', '+hydraulics/friction'),
 ('UT-HY-02', 'unit', '3-K fitting K vs SRC-48 table values', '+hydraulics/k3'),
 ('UT-TH-01', 'unit', 'Surface-temperature iteration residual ≤ 1e-8 and Q_cond = Q_surf', '+thermal/surface'),
 ('UT-HX-01', 'unit', 'ε-NTU counterflow, C_r = 1 limit, N-shell relations vs closed forms', '+hx/eps'),
 ('UT-CO-01', 'unit', 'Cost correlation and CRF vs hand values (CALC14_independent_results)', '+cost/*'),
 ('UT-SE-01', 'unit', 'rank_ties and PRCC on a synthetic linear model with known coefficients', '+sens/*'),
]
for tid, cat, what, mod in UNIT: add(tid, cat, what, 'Software_Architecture §8', mod, 'MATLAB + Octave', 'assertion in test file')
INV = [
 ('IV-01', 'Missing required config field (e.g. design_basis.T_min_deliv)', 'ENERGY025:input_validation:missingField'),
 ('IV-02', 'Wrong unit string for a field (T_hot given in "bar")', 'ENERGY025:units:kindMismatch'),
 ('IV-03', 'Value outside bounds (T_hot > T66 max bulk 345 °C)', 'ENERGY025:input_validation:outOfBounds'),
 ('IV-04', 'NaN / empty cell in a property CSV', 'ENERGY025:io:missingValue'),
 ('IV-05', 'Property CSV without source metadata line', 'ENERGY025:io:noProvenance'),
 ('IV-06', 'Two files with the requested exact name in configured dirs', 'ENERGY025:io:ambiguousInput (candidates listed)'),
 ('IV-07', 'Project marker file absent / root not resolvable', 'ENERGY025:START_HERE:rootNotFound'),
 ('IV-08', 'Base case violates EQ-V06 (T_hot ≥ T_sat(p_g) − ΔT_sub)', 'ENERGY025:input_validation:phaseViolation'),
 ('IV-09', 'Unknown case ID passed to main', 'ENERGY025:main:unknownCase'),
 ('IV-10', 'Output run folder already exists (simulated clock collision)', 'new suffixed folder created; nothing overwritten'),
]
for tid, what, exp in INV: add(tid, 'invalid input', what, 'Software_Architecture §5, Data_Schema §7', 'input_validation / +io / START_HERE', 'MATLAB + Octave', 'error identifier = ' + exp if exp.startswith('ENERGY') else exp)
SMK = [
 ('SM-01', 'START_HERE from a different working directory resolves root by marker file (pwd ignored)', 'START_HERE'),
 ('SM-02', 'START_HERE adds only src/ (and gui/ when requested) to the path; path restored by ctx.restorePath()', 'START_HERE'),
 ('SM-03', 'main(\'A\') headless run creates a new run folder with manifest, log, CSV tables', 'main'),
 ('SM-04', 'Assumed-data warnings collected once per field and written to the log and results.meta.assumed', 'main / input_validation'),
]
for tid, what, mod in SMK: add(tid, 'smoke', what, 'Software_Architecture §5', mod, 'MATLAB + Octave', 'completes without error; artefacts present')
INT = [
 ('IT-01', 'Pipeline order: storage → heatloss → hx → hydraulics → energy_balance → material_balance → entropy_exergy → aux → utilities → economics', 'main'),
 ('IT-02', 'Closures inside limits for A–D (|ε_m| ≤ 1e-4 %, energy residual ≤ 0.1 % E_ch, Ṡ_gen ≥ 0, Gouy–Stodola ≤ 1e-6)', 'validation_checks'),
 ('IT-03', 'Sensitivity reproducibility: same seed → identical samples on one platform; P50/PRCC within tolerance of CALC-15_prelim.json', 'sensitivity_optimisation'),
 ('IT-04', 'Optimiser never returns an infeasible point; active constraints reported', 'sensitivity_optimisation'),
 ('IT-05', 'reporting_plots writes plot-data CSV for every figure; rendering skipped with status NOT RUN when no graphics backend', 'reporting_plots'),
]
for tid, what, mod in INT: add(tid, 'integration', what, 'Software_Architecture §6–8', mod, 'MATLAB + Octave', 'as stated')
GUI = [
 ('GT-01', 'App constructs all 13 tabs headless (Visible off) and closes cleanly'),
 ('GT-02', 'Run button calls main with the GUI config and shows status/convergence; no engine code inside gui/'),
 ('GT-03', 'Invalid field input shows the input_validation error text and does not run'),
 ('GT-04', 'Reset restores the loaded case config'),
 ('GT-05', 'Datasheet export writes files to the current run folder'),
 ('GT-06', 'Assumed/illustrative data are flagged in the UI'),
]
for tid, what in GUI: add(tid, 'GUI', what, 'P§19, A§21', 'gui/', 'MATLAB only', 'programmatic callbacks succeed; NOT RUN in this environment')
LAY = [('L-01', 'marker file and START_HERE at root'), ('L-02', 'controlled path: src and tests only; root/gui/docs/tools not on path'),
       ('L-03', 'each of 13 modules resolves to exactly one file under src (13 sub-tests)'), ('L-04', 'each stub raises ENERGY025:<module>:notImplemented (13 sub-tests)'),
       ('L-05', 'START_HERE from an unrelated working directory resolves the same root')]
for tid, what in LAY:
    add(tid, 'layout (P17)', what, 'Software_Architecture §5, §12', 'START_HERE / src stubs', 'MATLAB + Octave',
        'assertion in tests/test_layout.m', 'PASS (Octave 8.4.0, outputs/test_runs/20261123_095241); MATLAB NOT RUN')
TM = P('05_matlab', 'docs', 'Test_Matrix.csv')
if os.path.exists(TM):   # P18+: the matrix carries run statuses; never regenerate over it
    print('Test_Matrix.csv exists — not regenerated (statuses maintained by later prompts)'); sys.exit(0)
with open(TM, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(T[0].keys())); w.writeheader(); w.writerows(T)
print('tests', len(T), collections.Counter(t['Category'] for t in T))
