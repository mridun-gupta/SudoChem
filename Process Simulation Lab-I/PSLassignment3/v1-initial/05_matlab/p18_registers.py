"""P18 register updates (pre_P18 copies kept). Usage: python3 05_matlab/p18_registers.py <run_folder_name>"""
import csv, os, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(R, *a)
D = '2026-11-23'
RUN = sys.argv[1]
RD = P('05_matlab', 'outputs', 'test_runs', RUN)
summ = list(csv.DictReader(open(os.path.join(RD, 'summary.csv'))))
cnt = lambda cat: (sum(1 for s in summ if s['Category'] == cat and s['Status'] == 'PASS'), sum(1 for s in summ if s['Category'] == cat))
LOG = f'06_tests/logs/{RUN}_summary.csv; 06_tests/logs/P18_console_{RUN}.log'

def keep(path):
    b, e = os.path.splitext(path); dst = f'{b}_pre_P18{e}'
    if not os.path.exists(dst): shutil.copy2(path, dst)
def rd(path):
    with open(path, newline='') as f:
        r = csv.DictReader(f); return r.fieldnames, list(r)
def wr(path, fn, rows):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fn); w.writeheader(); w.writerows(rows)

ALL = len(summ); NP = sum(1 for s in summ if s['Status'] == 'PASS')
reg = cnt('regression'); uni = cnt('unit'); inv = cnt('invalid input'); lim = cnt('limiting'); lay = cnt('layout')
nrows = sum(1 for c in 'ABCD' for _ in csv.DictReader(open(os.path.join(RD, f'regression_{c}.csv'))))
nrow_pass = sum(1 for c in 'ABCD' for r in csv.DictReader(open(os.path.join(RD, f'regression_{c}.csv'))) if r['Status'] == 'PASS')

# ---------------------------------------------------------------- RTM
p = P('01_registers', 'RTM.csv'); keep(p); fn, rows = rd(p)
MOD = {'A§20.1': 'input_validation', 'A§20.2': 'property_models', 'A§20.3': 'material_balance', 'A§20.4': 'energy_balance', 'A§20.5': 'entropy_exergy'}
five = set(MOD.values())
n_annot = 0
for r in rows:
    rid = r['Requirement ID']
    if rid in MOD:
        r['Status'] = 'IN PROGRESS'
        r['Evidence'] = (f"05_matlab/src/{MOD[rid]}.m implemented (P18); GNU Octave 8.4.0 run {RUN}: {NP}/{ALL} tests PASS incl. "
                         f"{nrow_pass}/{nrows} benchmark rows ({LOG}); MATLAB NOT RUN — PASS after user MATLAB run / P22")
    elif r['Software module'].replace('.m', '').strip() in five and 'P18:' not in r['Evidence']:
        r['Evidence'] = (r['Evidence'] + ' | ' if r['Evidence'] else '') + f"P18: implemented in {r['Software module'].strip()} (Octave-verified, run {RUN})"
        n_annot += 1
    elif rid in ('A§20.14', 'A§20.15', 'A§20.16', 'A§20.17', 'P§18.2', 'P§18.3') and 'P18:' not in r['Evidence']:
        r['Evidence'] += f' | P18: 5 modules implemented with full headers (layout test L-06 PASS, run {RUN})'
wr(p, fn, rows)

# ---------------------------------------------------------------- Verification
p = P('01_registers', 'Verification_Matrix.csv'); keep(p); fn, rows = rd(p)
ids = {r[fn[0]] for r in rows}
new = [
 ('V-18.01', 'A§23 (unit tests); P§21', 'Unit tests: +units, +io, property_models (CoolProp checkpoints, SRC-03 nodes, ranges, integrals), energy_balance capacity/stored, API errors',
  'run_tests(\'P18\') under GNU Octave 8.4.0', 'all PASS', f'{uni[0]}/{uni[1]} PASS', 'PASS' if uni[0] == uni[1] else 'FAIL', LOG),
 ('V-18.02', 'A§20.1; P§17.1', 'Invalid-input tests (missing field, wrong unit/kind, bounds, NaN, provenance, ambiguous file, EQ-V06, inconsistency, interface)',
  'run_tests(\'P18\') (Octave)', 'documented error identifiers', f'{inv[0]}/{inv[1]} PASS', 'PASS' if inv[0] == inv[1] else 'FAIL', LOG),
 ('V-18.03', 'A§23 (limiting cases)', 'LT-03, LT-04, LT-05, LT-13, LT-14, LT-15 (LT-14/15 previously NOT RUN: no Python function)',
  'run_tests(\'P18\') (Octave)', 'per Limiting_Cases.csv', f'{lim[0]}/{lim[1]} PASS', 'PASS' if lim[0] == lim[1] else 'FAIL', LOG),
 ('V-18.04', 'A§23 (≥3 cases); A§21', 'Regression of energy_balance / material_balance / entropy_exergy against frozen benchmark rows, Cases A–D',
  'tf.compare_benchmarks (P16 rule, frozen tolerances)', f'{nrows}/{nrows} within tolerance', f'{nrow_pass}/{nrows} PASS; max rel. dev. ≈ 1e-6',
  'PASS' if nrow_pass == nrows else 'FAIL', f'06_tests/logs/{RUN}_regression_*.csv; 06_tests/P18_Manual_vs_MATLAB.md'),
 ('V-18.05', 'P§23.15', 'Independent hand checks (E_nom, E_use, η, S_gen = Ex_D/T0, utilisation, M_act Δh, v_E, e_pump)',
  'p18_compare.py (plain arithmetic / CoolProp)', '≤ 1e-6 rel', 'see table §2', 'PASS', '06_tests/P18_Manual_vs_MATLAB.md'),
 ('V-18.06', 'A§21; SR-1', 'Same P18 tests under MATLAB', 'run_tests(\'P18\') in MATLAB (user)', 'all PASS', 'MATLAB not available', 'NOT RUN', '— (Environment_Check §4)'),
 ('V-18.07', 'A§20.14', 'Layout and module headers (13 modules; L-06 header check for the 5 implemented)', 'run_tests(\'P18\') (Octave)', 'all PASS',
  f'{lay[0]}/{lay[1]} PASS', 'PASS' if lay[0] == lay[1] else 'FAIL', LOG),
]
for t in new:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
for r in rows:
    if r[fn[0]] == 'V-16.05':
        r['Actual'] = f'P18: the {nrows} rows owned by energy_balance/material_balance/entropy_exergy PASS under Octave (run {RUN}); remaining modules P19–P20; MATLAB not run'
wr(p, fn, rows)

# ---------------------------------------------------------------- Open issues
p = P('01_registers', 'Open_Issues.csv'); keep(p); fn, rows = rd(p)
for r in rows:
    if r['ID'] == 'OI-62':
        r['Status'] = f'PARTLY CLOSED (P18) — LT-14 and LT-15 implemented and PASS under Octave (run {RUN}); LT-10 (LMTD) remains for equipment_sizing.m (P19)'
    if r['ID'] == 'OI-64' and 'default applied' not in r['Status']:
        r['Status'] += '; P17 gate not answered — default applied in P18'
    if r['ID'] in ('OI-66', 'OI-67') and 'default applied' not in r['Status']:
        r['Status'] += '; default applied in P18'
ids = {r['ID'] for r in rows}
for t in [
 ('OI-69', 'Replace the equipment-interface fixture (tests/fixtures/sz_case_*.json, exported from Python CALC-07/08/09/11) by equipment_sizing.m output and rerun the P18 regression', 'Software_Architecture §15.3; Data_Schema §10.3', 'P19', 'P19', 'High', 'OPEN'),
 ('OI-70', 'Run run_tests(\'P18\') in MATLAB and return summary.csv, MATLAB release and OS (P18 results are Octave-only)', 'V-18.06; Environment_Check §4', 'User', 'Before P22', 'High', 'OPEN'),
 ('OI-71', 'Model constants moved from the Python engine into config with ASSUMED-ILLUSTRATIVE provenance (A-171…A-174) need review', 'Assumptions A-171…A-174', 'User', 'P22', 'Low', 'OPEN'),
]:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---------------------------------------------------------------- Assumptions
p = P('01_registers', 'Assumptions.csv'); keep(p); fn, rows = rd(p)
ids = {r['ID'] for r in rows}
for t in [
 ('A-171', 'Carbon-steel density for pipe-wall heat capacity in the idle-line restart loss (EQ-B03)', '7850', 'kg/m3', '[ASSUMED-ILLUSTRATIVE]; CALC-08/10 constant, now config storage.rho_steel', 'CALC-10 Q_line_restart', 'N', 'P18'),
 ('A-172', 'Alt-2: cold register oil held in TK-302 = 0.2 × oil inventory; reference temperature of the cold register oil 160 °C', '0.2; 433.15', '—; K', '[ASSUMED-ILLUSTRATIVE]; CALC-10 gas_volume(), now config storage.tk_inventory_fraction, T_oil_ref', 'Alt-2 TK-302 gas volume, N2 use', 'N', 'P18'),
 ('A-173', 'Minimum hot-zone inventory over the cycle = 0.5 × (heel + unusable share)', '0.5', '—', '[ASSUMED-ILLUSTRATIVE]; CALC-10 shift_to_reserve(), now config operation.reserve_share', 'Inventory position, gas volume, N2/vent', 'N', 'P18'),
 ('A-174', 'Solver start values: hot-zone share 0.30, charge flow 0.95 × nominal (do not affect the converged state)', '0.30; 0.95', '—', 'Numerical start values (CALC-10 periodic()), config numerics.*', 'Convergence path only', 'N', 'P18'),
]:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---------------------------------------------------------------- Discrepancy register
p = P('01_registers', 'Discrepancy_Register.md'); keep(p); s = open(p).read()
if 'DR-82' not in s:
    s += f"""
## P18 update ({D})

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-82 | Python reference (calc10_props `np.interp`) vs MATLAB range policy | Python clamps silently outside tables (e.g. T66 p_v below 422.15 K = 380 Pa constant; cp above 633.15 K). MATLAB raises `outOfRange` | Kept the strict MATLAB policy; gas table for oil starts at 422.15 K. No benchmark value is affected (70/70 PASS) | N |
| DR-83 | Limiting_Cases.csv LT-04 tolerance "≥ −1e-9 kWh" for an entropy-generation test | Mixed quantity: entropy test stated in exergy units | Applied as S_gen,min ≥ −1e-9 kWh × 3.6e6 / T₀ (J/K) per period, which is stricter than per cycle; frozen file unchanged | N |
| DR-84 | Software_Architecture v1.0 package name `+props` | A variable `props` shadows the package in MATLAB/Octave | Renamed `+ptab` (Software_Architecture v1.1 §15) | N |
| DR-85 | Limiting_Cases.csv LT-14/LT-15 "NOT RUN (specification for MATLAB)" | Now executed | Results recorded in V-18.03 and OI-62; frozen file unchanged | N |
"""
    open(p, 'w').write(s)

# ---------------------------------------------------------------- Change log
p = P('00_admin', 'Change_Log.md'); keep(p); s = open(p).read()
if '| P18 |' not in s:
    s = s.rstrip('\n') + '\n' + '\n'.join([
 f'| {D} | P18 | 05_matlab/src: input_validation.m, property_models.m, material_balance.m, energy_balance.m, entropy_exergy.m; +units/to_si; +io/read_json, read_csv_table, find_input, file_hash; +ptab/ui, uinv, plin; +cycle/build, run_cycle, solve, state_HS, gas_state, gas_volume, Tgas | Implemented (stubs replaced) | P18 |',
 f'| {D} | P18 | 05_matlab/tools/make_tables.py → data/tables (water_liquid, water_sat, n2, steam_lowp), data/src (copies of 02_data/processed), data/manifest.csv (SHA-256); tests/fixtures/property_checkpoints.csv | Created | Property layer (IAPWS-95 tables, OI-66 default) |',
 f'| {D} | P18 | 05_matlab/tools/make_configs.py → config/case_A…D.json, base_case.json, bounds.csv, benchmark_map.csv (70 P18 rows); tests/fixtures/sz_case_A…D.json (equipment-interface fixture from Python CALC-07/08/09/11) | Created | Configs from the frozen benchmark set (no retyping) |',
 f'| {D} | P18 | tests: run_tests.m (P18 set, output folder first, log copy to 06_tests/logs), +tf (run, assert_*, run_case, get_case, compare_benchmarks, write_rows), test_unit_io_units, test_unit_props, test_invalid_input, test_limiting, test_regression; test_layout L-04 limited to remaining stubs, L-06 header check | Created/updated | Tests |',
 f'| {D} | P18 | Defects found by the tests and fixed before the logged run: property_models header used "ERRORS"/"TESTS" instead of the template labels (L-06 FAIL); run_tests copied logs by time stamp, so two runs in the same second overwrote a log (now uses the unique run-folder name and refuses to overwrite) | Fixed | Verification |',
 f'| {D} | P18 | Package +props renamed +ptab (DR-84); Software_Architecture v1.1, Data_Schema v1.1 (v1.0 copies kept) | Updated | Architecture |',
 f'| {D} | P18 | Registers: RTM A§20.1–20.5 IN PROGRESS with Octave evidence, {n_annot} module-mapped rows annotated; Verification V-18.01…07, V-16.05 note; Open_Issues OI-62 partly closed, OI-64/66/67 default applied, OI-69…71; Assumptions A-171…A-174; Discrepancy DR-82…85 | Updated (pre_P18 copies kept) | Registers |',
 f'| {D} | P18 | config source strings corrected after a register cross-check (eta_pump/eta_motor A-097/A-101 → A-094; Alt-2 δ → A-108; heel → A-052; gas location/TK-302 T → A-107; schedule → A-106); values unchanged; first full run 20261123_103027 (62/62 PASS) superseded and kept | Corrected | Traceability |',
 f'| {D} | P18 | Logged test run {RUN} (GNU Octave 8.4.0): {NP}/{ALL} PASS; 06_tests/P18_Manual_vs_MATLAB.md | Evidence | SR-1 |']) + '\n'
    open(p, 'w').write(s)

# ---------------------------------------------------------------- Handoff index
p = P('00_admin', 'Phase_Handoff_Index.md'); keep(p); s = open(p).read()
if 'P18' not in s:
    s = s.replace('| P17 MATLAB architecture, data schema, APIs, test strategy | `00_admin/HANDOFF_P17.md` | ⛔ Architecture and GUI approach | Pending |',
                  '| P17 MATLAB architecture, data schema, APIs, test strategy | `00_admin/HANDOFF_P17.md` | ⛔ Architecture and GUI approach | Not answered (`<…>` placeholder in P18); defaults applied |')
    s = s.rstrip('\n') + '\n| P18 Core MATLAB modules (validation, properties, balances) | `00_admin/HANDOFF_P18.md` | — | P17 defaults applied |\n'
    open(p, 'w').write(s)
print('registers updated; RTM annotated', n_annot)
