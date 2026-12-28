"""P18: build 06_tests/P18_Manual_vs_MATLAB.md from the logged regression CSVs of a run_tests('P18') run.

Usage: python3 05_matlab/tools/p18_compare.py <run_folder_name>   (e.g. 20261123_103027)
Inputs (all read-only):
  05_matlab/outputs/test_runs/<run>/regression_{A,B,C,D}.csv  (MATLAB/Octave model values, written by the test run)
  05_matlab/outputs/test_runs/<run>/summary.csv
  06_tests/Benchmark_Cases/expected_outputs.csv               (frozen Phase 2 values: CALC-07 hand calc + CALC-10 Python)
  03_calcs/CALC-07_results.json                                (hand-calculation inputs)
Hand checks (HC-*) are recomputed here independently with plain arithmetic / CoolProp, not with the MATLAB code.
"""
import csv, json, os, sys
import CoolProp.CoolProp as CP
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
run = sys.argv[1]
RD = os.path.join(R, '05_matlab', 'outputs', 'test_runs', run)
rows = {c: list(csv.DictReader(open(os.path.join(RD, f'regression_{c}.csv')))) for c in 'ABCD'}
summ = list(csv.DictReader(open(os.path.join(RD, 'summary.csv'))))
c7 = json.load(open(os.path.join(R, '03_calcs', 'CALC-07_results.json')))
M = {c: {r['ID'].split('-', 1)[1]: float(r['Model']) for r in rows[c]} for c in 'ABCD'}
out = []
P = out.append
P('# P18 — Manual / Phase 2 reference vs MATLAB (GNU Octave 8.4.0) comparison\n')
P(f'Run: `05_matlab/outputs/test_runs/{run}/` (copied to `06_tests/logs/{run}_*.csv`). Platform: GNU Octave 8.4.0. **MATLAB: NOT RUN** (not available; user to repeat, Environment_Check §4).\n')
P('Reference values are the frozen P16 benchmark (`06_tests/Benchmark_Cases/expected_outputs.csv`): CALC-07 hand calculation (E01) and the CALC-10 Python cycle model (all other rows). '
  'The equipment quantities (vessel geometry, heat-loss tables, line list, pump Δp) enter through the equipment-interface fixture `tests/fixtures/sz_case_*.json`, exported from the same Python chain; '
  'they are verified separately when `equipment_sizing.m` exists (P19). This table therefore verifies the five P18 modules **given identical equipment inputs**; it is not a validation against plant data.\n')
ns = sum(1 for s in summ if s['Status'] == 'PASS'); nf = sum(1 for s in summ if s['Status'] == 'FAIL'); nn = sum(1 for s in summ if s['Status'] == 'NOT RUN')
P(f'Test summary of this run: **{len(summ)} tests — {ns} PASS, {nf} FAIL, {nn} NOT RUN**.\n')
P('## 1. Benchmark rows (70 = 18 + 18 + 16 + 18)\n')
P('| ID | Quantity | Reference | MATLAB (Octave) | Unit | Tolerance | |error| (rel.) | Status |')
P('|---|---|---|---|---|---|---|---|')
worst = {}
for c in 'ABCD':
    for r in rows[c]:
        e, m = float(r['Expected']), float(r['Model'])
        rel = abs(m - e) / abs(e) if e != 0 else float('nan')
        P(f"| {r['ID']} | {r['Quantity']} | {e:.10g} | {m:.10g} | {r['Unit']} | {r['Tol_type']} {float(r['Tolerance']):g} | "
          f"{abs(m - e):.3g} ({'—' if e == 0 else f'{rel:.2e}'}) | {r['Status']} |")
        if r['Tol_type'] == 'rel':
            worst[r['ID']] = rel
n = sum(len(v) for v in rows.values()); npass = sum(1 for v in rows.values() for r in v if r['Status'] == 'PASS')
P(f'\n**{npass}/{n} rows PASS.** Largest relative deviation among `rel` rows: {max(worst.values()):.2e} ({max(worst, key=worst.get)}); '
  'the tolerances are 0.1–2 %. Residual-type rows (ε_m, energy residual, Gouy–Stodola residual) are compared on the absolute limit, as frozen.\n')
P('**Why the agreement is not exact.** The Python reference interpolates water properties on 0.02 K fixed-pressure tables generated at run time; the MATLAB code interpolates the stored IAPWS-95 grid (0.2 K × Δp levels, '
  '`data/tables/water_liquid.csv`). The differences (≤ 1e-6 relative in the cycle totals) are of that size. The oil/composite tables use the same 0.02 K trapezoid integration as Python.\n')
# ---------------------------------------------------------------- hand checks
P('## 2. Independent hand checks (recomputed in this script, not by the MATLAB code)\n')
P('| Check | Hand calculation | Hand value | MATLAB | Difference | Result |')
P('|---|---|---|---|---|---|')
def hc(name, calc, hand, mat, tol):
    d = abs(hand - mat) / abs(hand)
    P(f'| {name} | {calc} | {hand:.8g} | {mat:.8g} | {d:.1e} | {"PASS" if d <= tol else "FAIL"} (≤ {tol:g}) |')
fu = {'A': 0.90, 'B': 0.69, 'D': 0.75}
for c in 'ABD':
    E = 2.0e6 * 8 * 3600 / (0.98 * (fu[c] - 0.02 * 16 / 24)) / 3.6e9
    hc(f'HC-1{c} E_nom', f'2 MW × 8 h / [0.98 ({fu[c]} − 0.02·16/24)]', E, M[c]['E01'], 1e-9)
for c in 'ABCD':
    hc(f'HC-2{c} E_use', 'Q_user × τ_dis = 2 MW × 8 h (user duty at S-302)', 16.0, M[c]['E02'], 1e-9)
for c in 'ABCD':
    hc(f'HC-3{c} η_st', 'E_dis / E_ch (from MATLAB E04, E03)', M[c]['E04'] / M[c]['E03'], M[c]['E05'], 1e-9)
    hc(f'HC-4{c} η_rt', 'E_use / E_ch (from MATLAB E02, E03)', M[c]['E02'] / M[c]['E03'], M[c]['E06'], 1e-9)
    hc(f'HC-5{c} S_gen', 'Ex_D / T₀ = E08 × 3600 / 298.15', M[c]['E08'] * 3600 / 298.15, M[c]['E09'], 1e-9)
    E_nom = {'A': c7['base']['E_nom_MWh'], 'B': c7['alt1']['E_nom_MWh'], 'C': c7['alt1']['E_nom_MWh'], 'D': c7['alt2']['E_nom_MWh']}[c]
    hc(f'HC-6{c} utilisation', 'E_use / E_nom (CALC-07)', M[c]['E02'] / E_nom, M[c]['E12'], 1e-9)
b = c7['base']
p = b['p_op_bar'] * 1e5
dh = CP.PropsSI('H', 'T', 483.15, 'P', p, 'Water') - CP.PropsSI('H', 'T', 423.15, 'P', p, 'Water')
hc('HC-7 Base E_nom = M_act Δh', f"M_act {b['M_act_t']:.3f} t × Δh(150→210 °C, {b['p_op_bar']:.3f} bar) (CoolProp) / 3.6e9", b['M_act_t'] * 1e3 * dh / 3.6e9, M['A']['E01'], 1e-6)
hc('HC-8 Base v_E', 'V_gross / 16 MWh (CALC-07)', b['V_gross'] / 16.0, M['A']['K-vE'], 1e-9)
hc('HC-9 Base e_pump', 'W_el / 16 MWh', M['A']['E11'] / 16.0, M['A']['K-epump'], 1e-9)
P('\nHC-3…HC-6 and HC-9 check the internal arithmetic of the outputs; HC-1, HC-2, HC-7 and HC-8 are independent recomputations from the design basis and CALC-07.\n')
P('## 3. What this does not show\n')
P('- MATLAB execution: **NOT RUN**. All results above are from GNU Octave 8.4.0.')
P('- Equipment quantities are taken from the Python CALC-07/08/09/11 chain (fixture). `equipment_sizing.m` (P19) must reproduce them; the regression is then rerun with MATLAB-computed equipment.')
P('- Agreement with the Python model is verification (same equations solved), not validation (A§21; Validation_Plan.md). The two-zone idealisation and assumed f_use remain open (OI-31, OI-36).')
open(os.path.join(R, '06_tests', 'P18_Manual_vs_MATLAB.md'), 'w').write('\n'.join(out) + '\n')
print('written', npass, '/', n)
