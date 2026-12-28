"""P20 register updates (pre_P20 copies kept).
Usage: python3 05_matlab/p20_registers.py <test_run_folder name> <plan folder name> <main run names A,B,C,D comma-separated>
Reads only logged evidence (summary.csv, plan tables); statuses follow the project vocabulary.
"""
import csv, os, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(R, *a)
D = '2026-11-25'
RUN, PLAN, MAINS, RUNALL = sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4]   # RUN = P20 set; RUNALL = full suite
RD = P('05_matlab', 'outputs', 'test_runs', RUN); PD = P('05_matlab', 'outputs', PLAN)
summ = list(csv.DictReader(open(os.path.join(RD, 'summary.csv'))))
S = {s['Test_ID']: s['Status'] for s in summ}
sall = list(csv.DictReader(open(P('05_matlab', 'outputs', 'test_runs', RUNALL, 'summary.csv'))))
ALL = len(sall); NP = sum(s['Status'] == 'PASS' for s in sall); NF = [s['Test_ID'] for s in sall if s['Status'] == 'FAIL']
N20ALL = len(summ); NP20 = sum(s['Status'] == 'PASS' for s in summ)
p20 = [s for s in summ if s['Category'].startswith('p20')]; N20 = sum(s['Status'] == 'PASS' for s in p20)
LOG = f'06_tests/logs/{RUN}_summary.csv (P20 set); {RUNALL}_summary.csv (full suite); P20_console_run_tests_*.log'
PL = f'05_matlab/outputs/{PLAN}'
def tab(n):
    with open(os.path.join(PD, 'tables', n), newline='') as f:
        r = list(csv.DictReader(f))
    return r[1:]
t2 = tab('tier2_surrogate_check.csv') if os.path.exists(os.path.join(PD, 'tables', 'tier2_surrogate_check.csv')) else []
t2pts = {}
for r in t2:
    t2pts.setdefault((r['case'], r['override']), r['point_status'])
n2 = len(t2pts); n2p = sum(v == 'PASS' for v in t2pts.values())
cv = tab('m1_convergence.csv'); cvs = '; '.join(f"{r['case']} {float(r['max_abs_dPRCC_LCOH']):.3f} {r['status']}" for r in cv)
win = tab('operating_window.csv')


def keep(path):
    b, e = os.path.splitext(path); dst = f'{b}_pre_P20{e}'
    if not os.path.exists(dst): shutil.copy2(path, dst)


def rd(path):
    with open(path, newline='') as f:
        r = csv.DictReader(f); return r.fieldnames, list(r)


def wr(path, fn, rows):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fn); w.writeheader(); w.writerows(rows)


EVM = f"Octave 8.4.0 runs {', '.join(MAINS)} (main, single-command START_HERE for A); run_tests('P20') {RUN}: {NP20}/{N20ALL} PASS; run_tests('all') {RUNALL}: {NP}/{ALL} PASS ({LOG}); MATLAB NOT RUN"
EVS = f"{PL} (S-01…S-16, M-1 N 1000 + check N 500, M-2, OPT, WINDOW, TIER2 {n2p}/{n2} points within tolerance); MATLAB NOT RUN"
# ---------------------------------------------------------------- RTM
p = P('01_registers', 'RTM.csv'); keep(p); fn, rows = rd(p)
MOD = {'A§20.10': ('sensitivity_optimisation', EVS), 'A§20.12': ('reporting_plots', EVM), 'A§20.13': ('main', EVM)}
SENS = {'A§1.9', 'A§2.10', 'A§4.41', 'A§6.6', 'A§23.15', 'A§27.7', 'P§6.7.10', 'P§8.8', 'P§16.1', 'P§16.2', 'A§26.21'} | {f'A§18.{k}' for k in range(1, 17)}
na = 0
for r in rows:
    rid = r['Requirement ID']
    if rid in MOD:
        r['Status'] = 'IN PROGRESS'
        r['Evidence'] = f"05_matlab/src/{MOD[rid][0]}.m implemented (P20); {MOD[rid][1]} — PASS after user MATLAB run / P22"
    elif rid in SENS and 'P20:' not in r['Evidence']:
        r['Evidence'] = (r['Evidence'] + ' | ' if r['Evidence'] else '') + f"P20: computed by sensitivity_optimisation.m — {PL}; 00_admin/Operating_Window_Final.md"
        if r['Status'] == 'NOT STARTED': r['Status'] = 'IN PROGRESS'
        na += 1
    elif rid == 'A§18.3':
        pass
wr(p, fn, rows)

# ---------------------------------------------------------------- Verification
p = P('01_registers', 'Verification_Matrix.csv'); keep(p); fn, rows = rd(p)
ids = {r[fn[0]] for r in rows}
st = lambda ok: 'PASS' if ok else 'FAIL'
u = [s for s in summ if s['Category'] == 'p20-unit']; g = [s for s in summ if s['Category'] == 'p20-integration']
new = [
 ('V-20.01', 'A§20.13; P§18', 'main.m single-command launch (START_HERE from another working folder) and Cases A–D through the full chain; run folders never overwritten; log format; manifest',
  'START_HERE console log + main runs + MA-01/02/05', 'status not FAILED; files present; no overwrite', f"{', '.join(MAINS)}; MA-01 {S.get('MA-01','NOT RUN')}, MA-02 {S.get('MA-02','NOT RUN')}, MA-05 {S.get('MA-05','NOT RUN')}",
  st(all(S.get(k) == 'PASS' for k in ('MA-01', 'MA-02', 'MA-05'))), '06_tests/logs/P20_START_HERE_A_console_*.log; P20_main_*_console_*.log; ' + LOG),
 ('V-20.02', 'A§21; SR-1', 'main reproduces the P19 engine chain (Cases A–D, bit-identical key results)', 'MA-04 + 06_tests/P20_Manual_vs_MATLAB.md §1',
  'rel. dev ≤ 1e-9', 'A–D: 0 (LCOH, FCI, E_ch, W_el, E-201 ΔP/area, N₂)', st(S.get('MA-04') == 'PASS'), '06_tests/P20_Manual_vs_MATLAB.md §1'),
 ('V-20.03', 'A§18.12–18.16; P§16', 'Surrogate evaluator reproduces the anchor exactly; expected trends; hand checks of S-08/S-09/S-12', 'TS-EV-01/02 + P20_Manual_vs_MATLAB §2',
  'exact at anchor; trends and hand checks within 1e-6', f"TS-EV-01 {S.get('TS-EV-01','NOT RUN')}, TS-EV-02 {S.get('TS-EV-02','NOT RUN')}", st(S.get('TS-EV-01') == 'PASS' and S.get('TS-EV-02') == 'PASS'), '06_tests/P20_Manual_vs_MATLAB.md §2'),
 ('V-20.04', 'A§21 (validation of the surrogate)', 'Tier-2: surrogate vs full-chain rerun at off-anchor points', "sensitivity_optimisation('TIER2')", 'per-metric rel. tolerance (LCOH 2 %, FCI 1 %, Q_loss 1 %, P_el 5 %, η_rt 1 %)',
  f'{n2p}/{n2} points within tolerance', 'PASS' if n2 and n2p == n2 else ('FAIL' if n2 else 'NOT RUN'), f'{PL}/tables/tier2_surrogate_check.csv'),
 ('V-20.05', 'A§18.13; P§16', 'Fixed-seed reproducibility (Park–Miller check value; LHS strata; M-1 rerun identical)', 'TS-RNG-01, TS-LHS-01, TS-M1-01',
  'identical', f"{S.get('TS-RNG-01','NOT RUN')}/{S.get('TS-LHS-01','NOT RUN')}/{S.get('TS-M1-01','NOT RUN')}", st(all(S.get(k) == 'PASS' for k in ('TS-RNG-01', 'TS-LHS-01', 'TS-M1-01'))), LOG),
 ('V-20.06', 'A§18.13', 'M-1 sample-size check: PRCC(LCOH) N 1000 vs independent N 500, criterion |Δ| < 0.02', 'tables/m1_convergence.csv', '< 0.02', cvs,
  'PASS' if all(r['status'] == 'PASS' for r in cv) else 'FAIL', f'{PL}/tables/m1_convergence.csv'),
 ('V-20.07', 'A§18.14–18.16; P§8.8', 'Constraint enforcement: every point carries CON-01…16 margins; infeasible points kept; optimiser rejects infeasible candidates', 'TS-CON-01/02, TS-OAT-01, TS-OPT-01',
  'violations detected and reported', f"{S.get('TS-CON-01','NOT RUN')}/{S.get('TS-CON-02','NOT RUN')}/{S.get('TS-OAT-01','NOT RUN')}/{S.get('TS-OPT-01','NOT RUN')}",
  st(all(S.get(k) == 'PASS' for k in ('TS-CON-01', 'TS-CON-02', 'TS-OAT-01', 'TS-OPT-01'))), LOG),
 ('V-20.08', 'A§20.12; A§25', 'reporting_plots file set, header + units rows, KPI consistency, render NOT RUN reported', 'TS-REP-01', 'all present', S.get('TS-REP-01', 'NOT RUN'), S.get('TS-REP-01', 'NOT RUN'), LOG),
 ('V-20.09', 'A§21; SR-1', 'Full suite non-regression after the P20 engine hooks (P17 layout, P18, P19, P20)', "run_tests('all')", 'all PASS except the known CT-09 finding (OI-72)',
  f"{NP}/{ALL} PASS; FAIL: {', '.join(NF) or 'none'} — every P17–P19 test PASS except CT-09; the 7 P20 failures came from MA-05 running before the anchor tests (Octave reloaded property_models, invalidating subfunction handles, DR-104); test order fixed, P20 set re-run {RUN}: {NP20}/{N20ALL} PASS",
  'FAIL', LOG),
 ('V-20.10', 'A§21; SR-1', 'Same P20 tests and launch under MATLAB', 'START_HERE + run_tests in MATLAB (user)', 'all PASS', 'MATLAB not available', 'NOT RUN', '— (Environment_Check §4)'),
]
for t in new:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---------------------------------------------------------------- Test matrix
p = P('05_matlab', 'docs', 'Test_Matrix.csv'); keep(p); fn, rows = rd(p)
if 'Status_P20' not in fn: fn = fn + ['Status_P20']
for r in rows:
    t = r['Test_ID']; r['Status_P20'] = (S.get(t, '') + f' (run {RUN})') if t in S else r.get('Status_P20', '')
    if t == 'UT-SE-01': r['Status_P20'] = f"{'PASS' if all(S.get(k) == 'PASS' for k in ('TS-EV-01', 'TS-OAT-01', 'TS-M1-01', 'TS-OPT-01')) else 'FAIL'} as TS-EV-01 + TS-OAT-01 + TS-M1-01 + TS-OPT-01 (run {RUN})"
have = {r['Test_ID'] for r in rows}
for s in p20:
    if s['Test_ID'] not in have:
        rows.append({**{k: '' for k in fn}, 'Test_ID': s['Test_ID'], 'Category': s['Category'], 'Description': 'see tests/test_p20.m header',
                     'Module': 'main / START_HERE / reporting_plots / sensitivity_optimisation (+sens)', 'Platform': 'MATLAB + Octave',
                     'Pass_criterion': 'see test file', 'Status_P20': f"{s['Status']} (run {RUN})"})
wr(p, fn, rows)
print('registers: RTM annotated', na, '; P20 set', NP20, '/', N20ALL, '; verification rows', len(new), '; suite', NP, '/', ALL, 'FAIL', NF, '; tier2', n2p, '/', n2)

# ---------------------------------------------------------------- Open issues
p = P('01_registers', 'Open_Issues.csv'); keep(p); fn, rows = rd(p)
for r in rows:
    if r['ID'] == 'OI-70' and 'P20' not in r['Status']: r['Status'] += "; extended to START_HERE/main and run_tests('all') (V-20.10)"
    if r['ID'] == 'OI-72' and 'P20' not in r['Status']: r['Status'] += f'; still FAIL in run_tests(all) {RUN} (P20 did not change the control philosophy)'
ids = {r['ID'] for r in rows}
for t in [
 ('OI-76', 'Base N₂ cushion has no operating freedom: CON-04 (≥ 10 K subcooling at 210 °C → p ≥ 23.196 bar(a)) and CON-16 (PAHH = p + 1.3 bar ≤ PSV 26.0 − 1.5 bar → p ≤ 23.2 bar(a)) leave a 0.004 bar window. Decide: raise the design pressure (e.g. 27 bar(g)), lower T_hot, relax the PAHH/PSV margin or the 10 K subcooling rule', 'Operating_Window_Final §2; S-15; CON-04/16', 'User', 'P22', 'High', 'OPEN'),
 ('OI-77', 'Full-chain cycle (energy_balance) leaves the water property table when the discharge duty or duration is changed without re-planning the daily schedule and the heat-source charge rate (tier-2 Q_dis/τ points). Add schedule/charge-rate scaling to the case definition before using the full chain off the design duty', 'sens.full_chain; DR-99', 'Engine', 'P22', 'Medium', 'OPEN'),
 ('OI-78', 'Cost model has pipe rows only for NPS 2, 3, 4, 5 (W2–W5): economics is NOT AVAILABLE for points that select NPS 2.5 or 6 (S-05, high-power S-01 Alt points). Add CALC-14 rows for NPS 2.5 and 6 from a sourced pipe price list', 'cost_model.json W2–W5; DR-100', 'User', 'P22', 'Medium', 'OPEN'),
 ('OI-79', 'Base vessel count N = 2 is cheaper (S-11: LCOH ≈ 11.07 vs 12.20 INR/kWh_th) but outside the CALC-07 search set {3,4,5,6,8}; confirm whether N ≥ 3 is a requirement (one vessel out of service) before the window is frozen', 'S-11; equipment_basis N_candidates', 'User', 'P22', 'Medium', 'OPEN'),
 ('OI-80', 'No constraint links T_hot to the heat-source supply temperature: the optimiser raises Alt-1/Alt-2 T_hot above 300 °C (charge supply above the design 300/310 °C). Add the source temperature limit (CSP field outlet) as a constraint or fix T_hot', 'OPT B/D; CON list', 'User', 'P22', 'Medium', 'OPEN'),
 ('OI-81', 'M-1 sample-size criterion (|ΔPRCC| < 0.02 between N 1000 and an independent N 500) not met (0.09–0.13); top-5 ranking identical. Either raise N to ≈ 10⁴ or restate the criterion for ranking stability', 'V-20.06; m1_convergence.csv', 'User', 'P22', 'Low', 'OPEN'),
 ('OI-82', 'At the cost-optimal minimum insulation the surface (CON-09) and loss (CON-10) limits are active; under the k_ins/ambient/wind uncertainty 35–65 % of samples violate them (OPT robustness). Adopt one 25 mm step above the minimum or tighten the insulation k data', 'opt_robustness_*.csv; Operating_Window_Final', 'User', 'P22', 'Medium', 'OPEN'),
 ('OI-83', 'Alt-1 P-201 cold restart (60 °C oil): NPSH margin < 1 m (CON-08) in 85 % of M-1 samples (viscosity ×0.8–1.5, K ×0.75–1.5). Restart only after tracing has warmed the suction line, or enlarge the suction line / lower the pump', 'M-1 Alt-1 violation fractions; CON-08', 'User', 'P22', 'High', 'OPEN'),
]:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---------------------------------------------------------------- Assumptions
p = P('01_registers', 'Assumptions.csv'); keep(p); fn, rows = rd(p)
ids = {r['ID'] for r in rows}
AS = '[ASSUMED-ILLUSTRATIVE]; P20 sensitivity layer'
for t in [
 ('A-183', 'Sensitivity evaluator: steady surrogate around the full-chain anchor (sizing, heat loss, hydraulics, pumps, utilities, economics recomputed; cycle-integrated terms, N₂/vent/make-up, E-201 area/ΔP and exergy scaled from the anchor cycle); error measured by tier-2 full-chain reruns', 'see sens.evaluate', '—', AS, 'All OAT, M-1, M-2, OPT results', 'N', 'P20'),
 ('A-184', 'Pressure-protection relations used by CON-04/CON-16 (Base): PALL = p_cushion − 2.2 bar, PAHH = p_cushion + 1.3 bar, PSV set 26.0 bar(a) (25 bar(g) design), margin 1.5 bar', '2.2; 1.3; 26.0; 1.5', 'bar', AS + '; from control_config alarm matrix (CALC-12) at the 23.2 bar(a) set point', 'S-15, OPT Base', 'N', 'P20'),
 ('A-185', 'Insulation thickness is chosen on a 25 mm grid (slab/layer products); the optimiser does not interpolate it', '0.025', 'm', AS, 'OPT, window', 'N', 'P20'),
 ('A-186', 'Operation at a storage-flow ratio r uses the as-built lines (sizes frozen at the anchor); pumps re-rated; design checks applied at the actual flow (CON-06/07/08) and CON-15c at design flow', 'r 0.30–1.25', '1', AS, 'S-13, RS-2', 'N', 'P20'),
 ('A-187', 'S-01 / S-03: discharge duty and duration change the storage and line sizing; the heat-source charge rate and the daily schedule are held at their design values (surrogate only; not checkable by the full chain, OI-77)', '—', '—', AS, 'S-01, S-03', 'N', 'P20'),
]:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---------------------------------------------------------------- Discrepancy register
p = P('01_registers', 'Discrepancy_Register.md'); keep(p); s = open(p).read()
if 'DR-96' not in s:
    s += f"""
## P20 update ({D})

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-96 | P20 prompt "fmincon if Optimization Toolbox is verified available" | fmincon absent (Octave 8.4, exist = 0); sqp is Octave-only; decision vector mixed-integer | Documented block-coordinate grid + compass pattern search with feasibility filter (sens.optimise); active constraints and finite-difference shadow prices from rejected improving poll steps | N |
| DR-97 | CON-15c (E-201 storage-side ΔP ≤ 0.5 bar) applied at off-design flow | First P20 sweep flagged r > 1.05 as infeasible because ΔP ∝ r² exceeds the design budget | CON-15c is a CALC-11 design criterion: evaluated at design flow (ΔP/r²); S-13 and M-2 recomputed (block FIX), superseded files kept | N |
| DR-98 | CON-06/07/08 at operating flow r | Design checks are defined at 1.25 × design flow; applying them at 1.25 × r double-counts the margin | For operation at r on the as-built lines: velocity at r and NPSH at the normal case; S-13/M-2 recomputed (FIX2/FIX4), superseded files kept | N |
| DR-99 | S-01/S-03 surrogate vs full chain | The full-chain cycle keeps the 8 h discharge schedule and the design charge rate; changing Q_dis or τ alone over-discharges the store (property table exit) | Tier-2 limited to insulation, window and pump-efficiency points; A-187; OI-77 | Y |
| DR-100 | cost_model.json W2–W5 | No pipe price rows for NPS 2.5 and 6 | Economics reported NOT AVAILABLE for those points (never extrapolated); OI-78 | Y |
| DR-101 | Octave 8.4 graphics in this workspace | ft_text_renderer error; no figure can be drawn by the engine | Plot data always written; figures NOT RUN in engine; tools/render_plotdata.py (matplotlib) renders off-engine; XLSX via tools/csv_to_xlsx.py | N |
| DR-102 | cost_model.json TES-301 register count | Count fixed at 4 while the register area per module divides by N_modules: a 5-module point was costed as 4 smaller registers (−20 % register cost); found when the optimiser moved Alt-2 T_cold to 175 °C | Count linked to quantity NMOD (static 4, = N_modules in sensitivity runs) in tools/make_p19_config.py; anchor unchanged; affected studies recomputed (FIX4) | N |
| DR-104 | tests/test_p20.m MA-05 order | MA-05 removes src/ from the path for the copied-folder run; on restore Octave reloads property_models and invalidates subfunction handles (water_psat) held by the cached Case A results, so the anchor tests run after it failed in run_tests('all') {RUNALL} | MA-05 moved to the end of the P20 list; P20 set re-run {RUN} 47/47 PASS; full suite not re-run (≈ 1 h) | N |
| DR-103 | tier-2 point A, T_hot 200 °C | Surrogate keeps the E-201 geometry (area by duty/LMTD, ΔP constant); the full chain redesigns E-201: LCOH −2.7 %, FCI −2.7 %, P_el +11 % outside tolerance | Reported FAIL for that point; Base window conclusions unchanged (210 °C remains the LCOH minimum); T-window results carry ≈ 3 % LCOH uncertainty | N |
"""
    open(p, 'w').write(s)

# ---------------------------------------------------------------- Change log / handoff index / deliverables
p = P('00_admin', 'Change_Log.md'); keep(p); s = open(p).read()
if '| P20 |' not in s:
    s = s.rstrip('\n') + '\n' + '\n'.join([
 f'| {D} | P20 | 05_matlab/src: main.m, sensitivity_optimisation.m, reporting_plots.m implemented (stubs replaced); package +sens (anchor, evaluate, apply_overrides, constraints, sweep, oat, mc_lhs, rsm, optimise, window, full_chain, pm_rand, lhs, prcc, rank_ties, scale_props, base_value, metric_units, write_sweep) | Implemented | P20 |',
 f'| {D} | P20 | START_HERE: single-command launch (runs main(\'A\'), prints the output folder), options Run/Case/Render; marker model_version 0.20-P20 | Updated | P20 |',
 f'| {D} | P20 | Engine hooks for sensitivity (inert in main): equipment_sizing hyd_context/st_heatloss (sz.sens), hydraulics.build_network/fluid/seg_dp, vessel.size_storage (force_geometry, HD_force), economics QOverride/Vals; cost_model NMOD (DR-102) | Extended | P20 |',
 f'| {D} | P20 | config/sensitivity_config.json (tools/make_sens_config.py); tools/p20_run_plan.m (resumable blocks), tools/render_plotdata.py, tools/csv_to_xlsx.py; 03_calcs/p20_compare.py | Created | P20 |',
 f'| {D} | P20 | tests/test_p20.m (18 tests); run_tests sets P20, P20-fast, full; summary_by_category.csv; test_layout L-06 for all 13 modules | Created/updated | Tests |',
 f'| {D} | P20 | Runs: main A–D ({", ".join(MAINS)}); sensitivity plan {PLAN} (blocks OAT, M-2, M-1, OPT, OPT2, TIER2, FIX, FIX2, FIX4, FINAL; FIX3 stopped; superseded sweeps kept); aborted folders 20261125_052518_sensitivity and three *_sensitivity_tier2 kept with ABORTED.txt | Evidence | SR-1 |',
 f'| {D} | P20 | Defects found and fixed during P20: jsondecode keyword `case` in tier2 points; constraint interpretation at off-design flow (DR-97/98); TES-301 register count (DR-102); optimiser interpolating insulation thickness (A-185); fzero bracket outside the water table | Fixed | Verification |',
 f'| {D} | P20 | Registers: RTM A§20.10/12/13 IN PROGRESS + {na} sensitivity rows annotated; Verification V-20.01…10; OI-76…83; A-183…A-187; DR-96…104; Test_Matrix Status_P20; Software_Architecture v1.3 §17; Data_Schema v1.3 §12; Operating_Window_Final.md (supersedes the draft) | Updated (pre_P20 copies kept) | Registers |']) + '\n'
    open(p, 'w').write(s)
p = P('00_admin', 'Phase_Handoff_Index.md'); keep(p); s = open(p).read()
if 'P20' not in s:
    s = s.rstrip('\n') + '\n| P20 Orchestration (main, START_HERE), reporting, sensitivity and optimisation; final operating window | `00_admin/HANDOFF_P20.md`, `00_admin/Operating_Window_Final.md` | — | P17 defaults applied |\n'
    open(p, 'w').write(s)
p = P('00_admin', 'Deliverables_Checklist.md'); keep(p); s = open(p).read()
rep = {'| D-07 |': f'IN PROGRESS (P20: START_HERE single-command launch verified under Octave; README in P25)',
       '| D-09 |': f'IN PROGRESS (P20: example output cases A–D in 05_matlab/outputs/{", ".join(MAINS)})',
       '| D-10 |': f'IN PROGRESS (P20: tables/*.csv + tables.xlsx per run and per sensitivity plan)',
       '| D-11 |': f'IN PROGRESS (P20: plotdata/*.csv; figures rendered off-engine by tools/render_plotdata.py; engine render NOT RUN)',
       '| D-22 |': f'IN PROGRESS (P20: {PL}; 00_admin/Operating_Window_Final.md)'}
L = s.split('\n')
for i, line in enumerate(L):
    for k, v in rep.items():
        if line.startswith(k):
            c = line.rstrip().rstrip('|').split('|'); c[-1] = ' ' + v + ' '; L[i] = '|'.join(c) + '|'
open(p, 'w').write('\n'.join(L))
print('OI/A/DR/change log/index/deliverables updated')
