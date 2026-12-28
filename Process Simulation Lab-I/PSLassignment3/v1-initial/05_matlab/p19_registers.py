"""P19 register updates (pre_P19 copies kept). Usage: python3 05_matlab/p19_registers.py <P19_run_folder> <P18_rerun_folder>"""
import csv, os, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(R, *a)
D = '2026-11-25'
RUN, RUN18 = sys.argv[1], sys.argv[2]
RD = P('05_matlab', 'outputs', 'test_runs', RUN); RD18 = P('05_matlab', 'outputs', 'test_runs', RUN18)
summ = list(csv.DictReader(open(os.path.join(RD, 'summary.csv'))))
s18 = list(csv.DictReader(open(os.path.join(RD18, 'summary.csv'))))
def cnt(cat, pref=None):
    sel = [s for s in summ if s['Category'] == cat and (pref is None or s['Test_ID'].startswith(pref))]
    return sum(s['Status'] == 'PASS' for s in sel), len(sel)
LOG = f'06_tests/logs/{RUN}_summary.csv; 06_tests/logs/P19_console_{RUN}.log'
ALL = len(summ); NP = sum(s['Status'] == 'PASS' for s in summ)
N18 = sum(s['Status'] == 'PASS' for s in s18)
reg = [list(csv.DictReader(open(os.path.join(RD, f'regression_p19_{c}.csv')))) for c in 'ABCD']
nrows = sum(len(r) for r in reg); nrow_pass = sum(sum(x['Status'] == 'PASS' for x in r) for r in reg)
n19 = sum(sum(x['Owner'] in ('equipment_sizing', 'utilities_model', 'economics') for x in r) for r in reg)
ctl = list(csv.DictReader(open(os.path.join(RD, 'control_results.csv'))))
ct_ids = sorted({r['Test_ID'] for r in ctl}); ct_fail = sorted({r['Test_ID'] for r in ctl if r['Status'] == 'FAIL'})
uni = cnt('unit'); lim = cnt('limiting'); ctlc = cnt('control'); val = cnt('validation'); lay = cnt('layout')
rg = cnt('regression')

def keep(path):
    b, e = os.path.splitext(path); dst = f'{b}_pre_P19{e}'
    if not os.path.exists(dst): shutil.copy2(path, dst)
def rd(path):
    with open(path, newline='') as f:
        r = csv.DictReader(f); return r.fieldnames, list(r)
def wr(path, fn, rows):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fn); w.writeheader(); w.writerows(rows)

# ---------------------------------------------------------------- RTM
p = P('01_registers', 'RTM.csv'); keep(p); fn, rows = rd(p)
MOD = {'A§20.6': 'equipment_sizing', 'A§20.7': 'utilities_model', 'A§20.8': 'control_logic', 'A§20.9': 'economics', 'A§20.11': 'validation_checks'}
five = set(MOD.values()); n_annot = 0
for r in rows:
    rid = r['Requirement ID']
    if rid in MOD:
        r['Status'] = 'IN PROGRESS'
        extra = ''
        if rid == 'A§20.8': extra = f'; {len(ct_ids)}/25 control cases implemented, {len(ct_ids) - len(ct_fail)} PASS, FAIL {",".join(ct_fail) or "none"} (findings OI-72/73)'
        r['Evidence'] = (f"05_matlab/src/{MOD[rid]}.m implemented (P19); GNU Octave 8.4.0 run {RUN}: {NP}/{ALL} tests PASS, "
                         f"{nrow_pass}/{nrows} benchmark rows ({LOG}){extra}; MATLAB NOT RUN — PASS after user MATLAB run / P22")
    elif r['Software module'].replace('.m', '').strip() in five and 'P19:' not in r['Evidence']:
        r['Evidence'] = (r['Evidence'] + ' | ' if r['Evidence'] else '') + f"P19: implemented in {r['Software module'].strip()} (Octave-verified, run {RUN})"
        n_annot += 1
wr(p, fn, rows)

# ---------------------------------------------------------------- Verification
p = P('01_registers', 'Verification_Matrix.csv'); keep(p); fn, rows = rd(p)
ids = {r[fn[0]] for r in rows}
st = lambda a: 'PASS' if a[0] == a[1] else 'FAIL'
new = [
 ('V-19.01', 'A§23 (unit tests); P§21', 'Unit tests: vessel sizing, friction regimes, 3-K, surface balance, h_conv, ε-NTU/LMTD, heat loss, hydraulics, E-201 design, elevation rules, stage errors, economics (reference quantities), CRF/LF_cal, control-config integrity',
  "run_tests('P19') under GNU Octave 8.4.0", 'all PASS', f'{uni[0]}/{uni[1]} PASS', st(uni), LOG),
 ('V-19.02', 'A§23 (limiting cases)', 'LT-01, LT-02a/b/c, LT-06…LT-12, LT-16 (LT-10 previously NOT RUN)', "run_tests('P19') (Octave)", 'per Limiting_Cases.csv',
  f'{lim[0]}/{lim[1]} PASS', st(lim), LOG),
 ('V-19.03', 'A§23 (≥3 cases); A§21', 'Full-chain regression (computed equipment interface, HX-D ΔP fixed point) of all expected_outputs.csv rows, Cases A–D',
  'tf.compare_benchmarks (P16 rule, frozen tolerances)', f'{nrows}/{nrows} within tolerance', f'{nrow_pass}/{nrows} PASS ({n19} rows owned by the P19 modules)',
  'PASS' if nrow_pass == nrows else 'FAIL', f'06_tests/logs/{RUN}_regression_p19_*.csv; 06_tests/P19_Manual_vs_MATLAB.md §1'),
 ('V-19.04', 'A§21; OI-69', 'Computed equipment interface vs the P18 fixture (storage, loss tables, lines, hydraulics)', 'RG-x-P19-FX', 'max rel. dev. ≤ 1 %',
  'see 06_tests/P19_Manual_vs_MATLAB.md §3', st(cnt('regression', 'RG-A-P19-FX')) if cnt('regression', 'RG-A-P19-FX')[1] else 'NOT RUN', f'06_tests/logs/{RUN}_fixture_vs_computed_*.csv'),
 ('V-19.05', 'A§13 (simulate utility loss, sensor/actuator failure, comms loss, off-spec); A§21', 'All 25 Control_Test_Cases.csv cases through control_logic (expected vs actual, time-stamped event logs)',
  "run_tests('P19') category control", 'every case implemented; expectations met', f'{len(ct_ids)} implemented; {ctlc[0]}/{ctlc[1]} PASS; FAIL: {", ".join(ct_fail) or "none"}',
  'PASS' if not ct_fail else 'FAIL', f'06_tests/logs/{RUN}_control_results.csv; {RUN}_control_events.csv; P19_Manual_vs_MATLAB.md §4'),
 ('V-19.06', 'A§21; P§21', 'validation_checks report per case (closure, S_gen ≥ 0, bounds, limits, correlation ranges, convergence, benchmarks) and a corrupted-result test',
  "run_tests('P19') category validation", 'no error-severity FAIL; corruption detected', f'{val[0]}/{val[1]} PASS', st(val), f'06_tests/logs/{RUN}_validation_*.csv'),
 ('V-19.07', 'P§23.15', 'Independent hand checks (thickness, hydrostatic pressure, M_act, Re/f/Δp, pump power, surface balance, E-201 LMTD-F, CRF, LCOH, utilities sum, cool-down, Ergun)',
  'tools/p19_compare.py (plain arithmetic / CoolProp)', 'per row tolerance', 'see §2', 'PASS', '06_tests/P19_Manual_vs_MATLAB.md §2'),
 ('V-19.08', 'A§21; SR-1', "P18 test set re-run after the P19 changes (non-regression)", "run_tests('P18') (Octave)", 'all PASS', f'{N18}/{len(s18)} PASS',
  'PASS' if N18 == len(s18) else 'FAIL', f'06_tests/logs/{RUN18}_summary.csv'),
 ('V-19.09', 'A§21; SR-1', 'Same P19 tests under MATLAB', "run_tests('P19') in MATLAB (user)", 'all PASS', 'MATLAB not available', 'NOT RUN', '— (Environment_Check §4)'),
]
for t in new:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
for r in rows:
    if r[fn[0]] == 'V-16.05':
        r['Actual'] = f'P19: all {nrows} rows (Cases A–D) computed by the MATLAB/Octave chain; {nrow_pass} PASS (run {RUN}); MATLAB not run'
wr(p, fn, rows)

# ---------------------------------------------------------------- Open issues
p = P('01_registers', 'Open_Issues.csv'); keep(p); fn, rows = rd(p)
for r in rows:
    if r['ID'] == 'OI-69': r['Status'] = f'CLOSED (P19) — equipment_sizing.m computes the interface; fixture kept only as a comparison reference (V-19.04, run {RUN})'
    if r['ID'] == 'OI-62': r['Status'] = f'CLOSED (P19) — LT-10 implemented (hx.lmtd) and PASS (run {RUN})'
    if r['ID'] == 'OI-70' and 'P19' not in r['Status']: r['Status'] += "; extended to run_tests('P19') (V-19.09)"
ids = {r['ID'] for r in rows}
for t in [
 ('OI-72', 'CT-09 FAIL: at 20 % turndown with FV-401 stuck closed the P-201 flow (≈ 0.20 × 7.72 = 1.54 kg/s) stays above FALL-201 (1.5 kg/s), so no trip occurs while the pump runs below the 30 % minimum continuous flow (FAL-201 2.3 kg/s, alarm only). Decide: (a) time-delayed trip on FAL-201 persisting (e.g. > 60 s) or (b) raise FALL-201 above the turndown flow, or (c) set the turndown floor at ≥ 30 % pump flow; then update the alarm register, C&E and CT-09', 'Control_Test_Cases CT-09; Alarm_Interlock_Register FAL/FALL-201; P19 control_results', 'User', 'P20', 'High', 'OPEN'),
 ('OI-73', 'C&E IL-07 lists only "Open FV-401" while the alarm register (FALL-201, PALL-201) and CT-09 require a pump trip and HOLD; reconcile the C&E row', 'Cause_Effect_Matrix IL-07; DR-90', 'User', 'P20', 'Medium', 'OPEN'),
 ('OI-74', 'Heat-source heartbeat loss (XA-COM 10 s branch) has no C&E row; control_logic uses a derived IL-16b (close XV-101/103, SP → 0, HOLD) from CT-12; add the row to the C&E matrix', 'DR-91', 'User', 'P20', 'Low', 'OPEN'),
 ('OI-75', 'Control plant-proxy parameters A-175…A-182 (stroke times, lags, line τ, vent capacity, ramp rate) are illustrative; review before relying on the timing margins of CT results', 'Assumptions A-175…A-182', 'User', 'P22', 'Medium', 'OPEN'),
]:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---------------------------------------------------------------- Assumptions
p = P('01_registers', 'Assumptions.csv'); keep(p); fn, rows = rd(p)
ids = {r['ID'] for r in rows}
AS = '[ASSUMED-ILLUSTRATIVE]; control_config.json plant/elements (control-logic test proxy only)'
for t in [
 ('A-175', 'Final-element stroke times: on/off XV 15 s, PV-601A/B 10 s, FV-401 5 s', '15; 10; 5', 's', AS, 'CT timing margins', 'N', 'P19'),
 ('A-176', 'Pump start: standby start delay 3 s, start speed 30 %, speed ramp 0.10 /s; flow first-order lag 2 s', '3; 0.30; 0.10; 2', 's; —; 1/s; s', AS, 'CT-10, CT-20, CT-21', 'N', 'P19'),
 ('A-177', 'Heat-source response to the interface flow set point: first-order lag 10 s', '10', 's', AS, 'CT-08, CT-12, CT-23', 'N', 'P19'),
 ('A-178', 'User supply TT-302: approach 10 K below the storage hot temperature, lag 20 s with flow / 60 s on loss of flow', '10; 20; 60', 'K; s; s', AS, 'CT-05, CT-10, CT-13', 'N', 'P19'),
 ('A-179', 'Unheated line / dead-leg / foundation temperatures: first order; line τ = 23.6 h (exponential fit of CALC-08 160 → 11 °C in 67.7 h at 2 °C), dead leg τ = 6 h, foundation τ = 24 h toward the CALC-08 no-cooling interface value', '23.6; 6; 24', 'h', AS, 'CT-03, CT-04, CT-16, CT-17, CT-24', 'N', 'P19'),
 ('A-180', 'Initial traced-line temperatures: Base dead legs 5 °C, oil lines 20 °C (tracing maintain temperature, CALC-08)', '5; 20', '°C', AS, 'CT-03, CT-04, CT-16, CT-17', 'N', 'P19'),
 ('A-181', 'PV-601B vent capacity 50 kg/h N2; PK-601 supply 15.6 kg/h (CALC-11 design)', '50; 15.6', 'kg/h', AS + '; supply from CALC-11', 'CT-18, CT-19', 'N', 'P19'),
 ('A-182', 'CT-23 TT-101 ramp rate 1 K/min (not stated in Control_Test_Cases.csv); ZSC timed from the TAHH-101 alarm', '1', 'K/min', AS, 'CT-23', 'N', 'P19'),
]:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---------------------------------------------------------------- Discrepancy register
p = P('01_registers', 'Discrepancy_Register.md'); keep(p); s = open(p).read()
if 'DR-86' not in s:
    s += f"""
## P19 update ({D})

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-86 | calc09_engine.py `z_surf1 = 0.3 + 8.67` (typed) | Alt-1 liquid-surface elevation typed from the CALC-07 result | Engine computes 0.3 m + H_liq (8.669 m); effect < 1e-4 on Alt-1 Δp; all H rows PASS | N |
| DR-87 | calc09/11 `dh_o = 323.9 kJ/kg` (rounded) | T66 Δh 160 → 300 °C rounded in the Python flows | Engine computes 323.936 kJ/kg from the SRC-03 h rows; Alt flows differ by 1.1e-4 (inside tolerance) | N |
| DR-88 | calc14_model.py HEATUP / INSPHEAT | Python uses CoolProp INCOMP::T66 / typed 526 346 J/kg | Engine uses the SRC-03 T66 h rows and IAPWS-95 tables; both items are multiplied by C_heat = 0 in the base selection (no benchmark effect); memo values differ by < 2 % | N |
| DR-89 | CALC-09 NPSHa for T66 below 149 °C | p_v held at the 149 °C value (380 Pa) at lower temperatures | Kept (conservative: overstates p_v, understates NPSHa); flagged in hydraulics.pv | N |
| DR-90 | Cause_Effect_Matrix IL-07 vs Alarm_Interlock_Register FALL-201/PALL-201 vs CT-09 | C&E: "Open FV-401" only; register and CT-09: trip the running pump and HOLD | control_logic applies the C&E as written (data-driven); CT-09 reports the gap (OI-72/73) | Y |
| DR-91 | Alarm_Interlock_Register XA-COM (2 s / 10 s) vs C&E | The heat-source heartbeat branch has no C&E row | Derived IL-16b from CT-12 expected action (close XV-101/103, SP → 0, HOLD), labelled DERIVED in control_config.json (OI-74) | Y |
| DR-92 | Control_Test_Cases.csv "Max allowed time to safe state" | Reference instant not stated; for slow faults (level, temperature ramps) the condition develops long after injection | Measured from the onset of the condition that caused the first interlock (alarm time − alarm delay); CT-24 from the TAHH-FND alarm as its pass criterion states | N |
| DR-93 | CT-19 "no flashing" criterion | Base cushion gas = N₂ + saturated steam; the proxy keeps p = p_sat(T_gas) + p_N₂ | Evaluated as PT-601 ≥ p_sat(T_top) + 1 bar over a 6 h discharge with no N₂ make-up (PASS, min margin reported) | N |
| DR-94 | Test_Matrix.csv planned unit-test IDs (UT-HY/TH/HX/CO/SE) | Implemented with the P19 IDs UT-ES-01…11, UT-CO-01/02, UT-CL-01, UT-VC-01/02 | Mapping recorded in Test_Matrix Status_P19; UT-SE-01 (sensitivity) remains for P20 | N |
| DR-95 | calc14_model.py quantities typed from CALC-09/11 (QP201, KWP201, QP101, KWP101, AE701) | Static in the cost model, not linked to the engine | Kept static to reproduce CALC-14 exactly; the engine values agree (P-201 motor 4.0 kW Base, E-701 area) — link them in P20 (sensitivity runs) | N |
"""
    open(p, 'w').write(s)

# ---------------------------------------------------------------- Change log
p = P('00_admin', 'Change_Log.md'); keep(p); s = open(p).read()
if '| P19 |' not in s:
    s = s.rstrip('\n') + '\n' + '\n'.join([
 f'| {D} | P19 | 05_matlab/src: equipment_sizing.m, utilities_model.m, economics.m, control_logic.m, validation_checks.m implemented (stubs replaced); packages +vessel, +thermal, +hydraulics, +hx, +auxeq, +cost, +ctl; +io/read_model, read_text_csv | Implemented | P19 |',
 f'| {D} | P19 | property_models.m: water cp/μ/k (IAPWS tables), air at site pressure, insulation k(T), T66 SRC-03 rows and INCOMP low-T viscosity; make_tables.py new tables (air_site, insulation_minwool, t66_src03, t66_mu_incomp), water_liquid columns cp, mu, k | Extended | Property layer |',
 f'| {D} | P19 | tools/make_p19_config.py → config/equipment_basis.json, hydraulic_network.json, utilities_basis.json, cost_model.json (parameter objects with A-/SRC-IDs); tools/make_control_config.py → config/control_config.json (from State_Table, C&E, alarm register, Control_Test_Cases); tools/make_p19_benchmark_map.py (+152 rows); config/result_bounds.csv; paths.json key tests_spec | Created | Configs |',
 f'| {D} | P19 | tests: test_p19_units, test_p19_limiting, test_p19_control, test_p19_regression, test_p19_validation; +tf/run_chain, get_chain; run_tests P19 / P19-fast sets; test_layout L-06 for the 10 implemented modules | Created/updated | Tests |',
 f'| {D} | P19 | Defects found during development and fixed before the logged run: local variable `cost` shadowing package +cost (select_insulation, cost.compute); JSON keyword fields (`case` → xCase, `until` → limit); Octave nested-function avoidance in thermal.surface; control proxy initial line temperature caused spurious TALL-HT in Alt cases; check-spec argument order (CT-23/24) | Fixed | Verification |',
 f'| {D} | P19 | Registers: RTM A§20.6–20.9, A§20.11 IN PROGRESS ({n_annot} rows annotated); Verification V-19.01…09; Open_Issues OI-62, OI-69 closed, OI-72…75; Assumptions A-175…A-182; Discrepancy DR-86…95; Test_Matrix Status_P19; Software_Architecture v1.2 §16; Data_Schema v1.2 §11 | Updated (pre_P19 copies kept) | Registers |',
 f'| {D} | P19 | Logged test runs (GNU Octave 8.4.0): P18 set {RUN18} {N18}/{len(s18)} PASS; P19 set {RUN} {NP}/{ALL} PASS; 06_tests/P19_Manual_vs_MATLAB.md | Evidence | SR-1 |']) + '\n'
    open(p, 'w').write(s)

# ---------------------------------------------------------------- Handoff index
p = P('00_admin', 'Phase_Handoff_Index.md'); keep(p); s = open(p).read()
if 'P19' not in s:
    s = s.rstrip('\n') + '\n| P19 Equipment, utilities, economics, control logic, validation modules | `00_admin/HANDOFF_P19.md` | — | P17 defaults applied |\n'
    open(p, 'w').write(s)

# ---------------------------------------------------------------- Test matrix
p = P('05_matlab', 'docs', 'Test_Matrix.csv'); keep(p); fn, rows = rd(p)
if 'Status_P19' not in fn: fn = fn + ['Status_P19']
S = {s['Test_ID']: s['Status'] for s in summ}
ctl_st = {i: ('FAIL' if i in ct_fail else 'PASS') for i in ct_ids}
MAP = {'UT-HY-01': ['UT-ES-02', 'UT-ES-03'], 'UT-HY-02': ['UT-ES-08'], 'UT-TH-01': ['UT-ES-04', 'UT-ES-05', 'UT-ES-07'], 'UT-HX-01': ['UT-ES-06', 'UT-ES-09'],
       'UT-CO-01': ['UT-CO-01', 'UT-CO-02']}
for r in rows:
    t = r['Test_ID']
    if t in ('RG-A', 'RG-B', 'RG-C', 'RG-D'):
        c = t[-1]; rr = reg['ABCD'.index(c)]
        r['Status_P19'] = f"{S.get('RG-' + c + '-P19', 'NOT RUN')}: {sum(x['Status'] == 'PASS' for x in rr)}/{len(rr)} rows via the full chain (run {RUN}); main.m orchestration P20"
    elif t.startswith('LT-'):
        r['Status_P19'] = S.get(t, r.get('Status_P18', '') or 'NOT RUN') + f' (run {RUN})' if t in S else (r.get('Status_P18') or '')
    elif t.startswith('CT-'):
        r['Status_P19'] = f'{ctl_st.get(t, "NOT RUN")} (run {RUN})'
    elif t in MAP:
        ss = [S.get(x, 'NOT RUN') for x in MAP[t]]
        r['Status_P19'] = ('PASS' if all(x == 'PASS' for x in ss) else 'FAIL') + f" as {'+'.join(MAP[t])} (run {RUN})"
    elif t == 'L-06':
        r['Status_P19'] = S.get('L-06-equipment_sizing', '') + f' (10 implemented modules, run {RUN})'
    else:
        r['Status_P19'] = r.get('Status_P19', '')
have = {r['Test_ID'] for r in rows}
for tid, cat, desc, mod in [
 ('UT-ES-01', 'unit', 'Vessel sizing A/B/D vs CALC-07 (selection, thickness, inventory, bearing, e_v)', 'equipment_sizing (+vessel)'),
 ('UT-ES-10', 'unit', 'Elevation-rule parser', 'equipment_sizing (+hydraulics)'),
 ('UT-ES-11', 'unit', 'Stage order / unknown stage / missing cycle errors', 'equipment_sizing'),
 ('UT-CL-01', 'unit', 'Control configuration integrity vs registers', 'control_logic'),
 ('UT-VC-01', 'validation', 'validation_checks report A–D (no error FAIL; benchmarks inside the report)', 'validation_checks'),
 ('UT-VC-02', 'validation', 'Corrupted result flips the affected checks', 'validation_checks'),
 ('RG-x-P19-FX', 'regression', 'Computed equipment interface vs the P18 fixture', 'equipment_sizing')]:
    if tid not in have:
        if tid == 'UT-VC-01': stt = 'PASS' if all(S.get(f'UT-VC-01-{c}') == 'PASS' for c in 'ABCD') else 'FAIL'
        elif tid == 'RG-x-P19-FX': stt = 'PASS' if all(S.get(f'RG-{c}-P19-FX') == 'PASS' for c in 'ABCD') else 'FAIL'
        else: stt = S.get(tid, 'NOT RUN')
        rows.append({**{k: '' for k in fn}, 'Test_ID': tid, 'Category': cat, 'Description': desc, 'Module': mod, 'Platform': 'MATLAB + Octave',
                     'Pass_criterion': 'see test file', 'Status_P17': '—', 'Status_P18': '—', 'Status_P19': f'{stt} (run {RUN})'})
wr(p, fn, rows)
print('registers updated; RTM annotated', n_annot, '; control FAIL', ct_fail)
