"""P17 register updates (pre_P17 copies kept). Run once; idempotent guard on IDs."""
import csv, os, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(R, *a)
D = '2026-11-23'

def keep(path):
    b, e = os.path.splitext(path); dst = f'{b}_pre_P17{e}'
    if not os.path.exists(dst): shutil.copy2(path, dst)

def rd(path):
    with open(path, newline='') as f:
        r = csv.DictReader(f); return r.fieldnames, list(r)

def wr(path, fn, rows):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fn); w.writeheader(); w.writerows(rows)

# ---- RTM
p = P('01_registers', 'RTM.csv'); keep(p); fn, rows = rd(p)
ev = {'A§20.14': 'Software_Architecture.md §2–§3 (layers, folder separation); START_HERE controlled path; layout test L-02 PASS (Octave)',
      'A§20.15': 'Header template Software_Architecture §13; units per API §7 and Data_Schema §5; stubs carry the header',
      'A§20.16': 'API §7 (all 13 modules) and Data_Schema §2/§5',
      'A§20.17': 'Error/warning catalogue Software_Architecture §4; per-module errors §7; stubs raise notImplemented IDs (L-04 PASS)',
      'P§18.1': 'Software_Architecture §3 layer table',
      'P§18.2': 'Software_Architecture §13 header template; applied to 13 stubs',
      'P§18.3': 'Software_Architecture §2, §8 helper packages; main orchestrates only'}
for r in rows:
    if r['Requirement ID'] in ev:
        r['Status'] = 'IN PROGRESS'
        r['Evidence'] = ('05_matlab/docs/' if 'Software' in ev[r['Requirement ID']] else '') + ev[r['Requirement ID']] + ' (design level, P17; PASS after P18–P20 implementation review)'
wr(p, fn, rows)

# ---- Open issues
p = P('01_registers', 'Open_Issues.csv'); keep(p); fn, rows = rd(p)
for r in rows:
    if r['ID'] == 'OI-17':
        r['Status'] = 'PARTLY CLOSED (P17) — availability checked: no MATLAB; GNU Octave 8.4.0 installed for engine tests (Environment_Check.md). GUI approach → OI-64 (gate)'
    if r['ID'] == 'OI-62':
        r['Status'] = 'OPEN — P17 note: engine is in the MATLAB/Octave common subset, so LT-10/14/15 can also run under Octave here'
new = [
 ('OI-64', 'Approve GUI approach: programmatic uifigure app in .m files (recommended) vs App Designer .mlapp', 'Software_Architecture §9', 'User', 'P17 gate', 'High', 'OPEN (gate; default = programmatic uifigure)'),
 ('OI-65', 'Confirm minimum MATLAB release for local runs (R2020b+ proposed, ASSUMED-ILLUSTRATIVE) and report version/OS of the local run', 'Software_Architecture §9; Environment_Check §4', 'User', 'P22', 'Medium', 'OPEN'),
 ('OI-66', 'Approve property method: IAPWS-95 tables generated from CoolProp 8.0.0 (primary); XSteam/IF97 optional cross-check only (revises G-3)', 'Environment_Check §5; DR-80', 'User', 'P17 gate', 'Medium', 'OPEN (gate; default = tables)'),
 ('OI-67', 'Approve Octave-compatible engine subset (no classdef/table/string/toolboxes in src/)', 'Software_Architecture §1.5', 'User', 'P17 gate', 'Medium', 'OPEN (gate; default = yes)'),
 ('OI-68', 'Headless figure rendering fails under Octave here; figures NOT RUN, plot data CSV only, until local MATLAB run', 'Environment_Check §1', 'P19/P22', 'P22', 'Low', 'OPEN'),
]
ids = {r['ID'] for r in rows}
for t in new:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---- Risk
p = P('01_registers', 'Risk.csv'); keep(p); fn, rows = rd(p)
for r in rows:
    if r['ID'] == 'R-35':
        r['Mitigation'] = ('P17: property tables generated from the benchmark EOS (CoolProp 8.0.0 IAPWS-95) are primary; measured table interpolation error ≤ 6.1e-6 rel. '
                           'IF97 deviation vs IAPWS-95 measured: ρ 1.2e-5, h 1.8e-4, s 1.4e-4, cₚ 8.1e-4 (the earlier "< 0.05 %" claim is wrong for cₚ, DR-80), μ 2.5e-5; IF97 optional cross-check only')
        r['Likelihood'] = 'L'
ids = {r['ID'] for r in rows}
for t in [('R-36', 'MATLAB-specific behaviour not exercised (tests run only in Octave here)', 'No MATLAB licence in the execution environment', 'Defects that appear only in MATLAB (GUI, rendering, function differences) are found late', 'M', 'M', 'Common-subset engine; platform recorded per test; user local MATLAB run of run_tests(\'all\') and (\'gui\') before P22', 'P19–P22'),
          ('R-37', 'GUI not executable here', 'uifigure unsupported in Octave; no MATLAB', 'GUI acceptance relies on the user\'s local run', 'H', 'M', 'GUI is a thin client of main; headless GUI tests GT-01…06 written for MATLAB; status NOT RUN until local evidence', 'P20/P22')]:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---- Verification
p = P('01_registers', 'Verification_Matrix.csv'); keep(p); fn, rows = rd(p)
ids = {r[fn[0]] for r in rows}
for t in [
 ('V-17.1', 'A§20 / OI-17', 'Execution-environment check (MATLAB/Octave availability, feature probe)', 'which/version; Octave probe scripts', 'record', 'No MATLAB; Octave 8.4.0; plotting headless FAIL; which -all not implemented', 'PASS', '05_matlab/docs/Environment_Check.md §1–§2'),
 ('V-17.2', 'A§20.14; P§18.1', 'Layout check: root by marker, controlled path, unique module resolution, stub error IDs', 'tests/run_tests(\'all\') under Octave 8.4.0', '29/29', '29/29 PASS after 2 defects fixed (runs 095214, 095224, 095233 kept)', 'PASS', '05_matlab/outputs/test_runs/20261123_095241/summary.csv'),
 ('V-17.3', 'A§20.14', 'Layout check under MATLAB', 'run_tests(\'all\') in MATLAB', '29/29', 'MATLAB unavailable', 'NOT RUN', '— (user local run)'),
 ('V-17.4', 'P§21 / R-35', 'Property method: IF97 vs IAPWS-95 and table interpolation error', 'Python (CoolProp 8.0.0, iapws)', 'table error ≪ benchmark tolerance', 'table ≤ 6.1e-6 rel; IF97 cₚ 8.1e-4', 'PASS', '05_matlab/docs/Environment_Check.md §5'),
 ('V-17.5', 'A§20 / P17 acceptance', 'Traceability coverage of Module_Requirement_Map', 'tools/make_module_map.py', '96 eq, 222 outputs, 18 LT, 25 CT mapped', '96/96, 222/222, 18/18, 25/25', 'PASS', '05_matlab/docs/Module_Requirement_Map.csv'),
]:
    if t[0] not in ids: rows.append(dict(zip(fn, t)))
wr(p, fn, rows)

# ---- Discrepancy register (markdown append)
p = P('01_registers', 'Discrepancy_Register.md'); keep(p)
s = open(p).read()
if 'DR-79' not in s:
    s += f"""
## P17 update ({D})

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-79 | `06_tests/Benchmark_Cases/Case_*_inputs.json` properties.water | Text says "CoolProp 6.x"; the environment that produced the frozen values has CoolProp 8.0.0 | Leave frozen file unchanged; record version in config_used/manifest; correct the text only with a Change_Log entry at P22 | N |
| DR-80 | Risk R-35 | "IF97 vs IAPWS-95 < 0.05 %" is wrong for cₚ (0.081 % measured) | R-35 mitigation rewritten; IAPWS-95 tables primary (OI-66) | Y (OI-66, gate) |
| DR-81 | `04_drawings/Solver_Flowchart.mmd` (P06 v0.1) | Order (HX after simulation) and integrator (ode15s) differ from the as-built Phase 2 chain that produced the benchmarks | Flowchart revised to v1.0; P06 version kept as Solver_Flowchart_pre_P17.mmd/svg | N |
"""
    open(p, 'w').write(s)

# ---- Change log
p = P('00_admin', 'Change_Log.md'); keep(p)
s = open(p).read()
if '| P17 |' not in s:
    s = s.rstrip('\n') + '\n' + '\n'.join([
 f'| {D} | P17 | 05_matlab/docs/Software_Architecture.md v0.0 → v1.0 | Rewritten: layout, layers, launch/discovery rules, error catalogue, 13 module APIs, numerics, GUI decision, test strategy, header template | P17 architecture |',
 f'| {D} | P17 | 05_matlab/docs/Data_Schema.md, Module_Requirement_Map.csv, Test_Matrix.csv, Environment_Check.md; 05_matlab/tools/make_module_map.py | Created | P17 deliverables |',
 f'| {D} | P17 | 05_matlab/START_HERE.m, energy025_project.json, config/paths.json, src/*.m (13 stubs), tests/run_tests.m, tests/+tf/*, tests/test_layout.m | Created (layout stubs only; engine not implemented) | P17 layout illustration |',
 f'| {D} | P17 | tests/run_tests.m, tests/test_layout.m | Two defects found by the layout run and fixed (root left on path; L-05 had no route to START_HERE); START_HERE uses a path scan because Octave lacks which -all | Verification |',
 f'| {D} | P17 | 04_drawings/Solver_Flowchart.mmd/.svg/.pdf → v1.0 | Revised to the as-built order (DR-81); P06 copy kept as Solver_Flowchart_pre_P17.* | Consistency |',
 f'| {D} | P17 | Registers: RTM A§20.14–20.17, P§18.1–18.3 → IN PROGRESS; Open_Issues OI-17 partly closed, OI-62 note, OI-64…68; Risk R-35 revised, R-36/37; Verification V-17.1…17.5; Discrepancy DR-79…81 | Updated (pre_P17 copies kept) | Registers |',
 f'| {D} | P17 | Environment: GNU Octave 8.4.0, gnuplot-nox, fonts-dejavu-core installed via apt | Tooling | Engine test runtime |']) + '\n'
    open(p, 'w').write(s)

# ---- Phase handoff index
p = P('00_admin', 'Phase_Handoff_Index.md'); keep(p)
s = open(p).read()
if 'P17' not in s:
    s = s.replace('| P16 Phase 2 audit & benchmark freeze | `00_admin/HANDOFF_P16.md`, `00_admin/Phase2_Audit.md` | ⛔ Phase 2 review before coding | Pending |',
                  '| P16 Phase 2 audit & benchmark freeze | `00_admin/HANDOFF_P16.md`, `00_admin/Phase2_Audit.md` | ⛔ Phase 2 review before coding | Not answered; P17 prompt taken as acceptance of defaults |')
    s = s.rstrip('\n') + '\n| P17 MATLAB architecture, data schema, APIs, test strategy | `00_admin/HANDOFF_P17.md` | ⛔ Architecture and GUI approach | Pending |\n'
    open(p, 'w').write(s)

# ---- Deliverables checklist
p = P('00_admin', 'Deliverables_Checklist.md'); keep(p)
s = open(p).read()
s = s.replace('| D-04 | MATLAB source code and project folder | A§26.4 | P§25.2 | `05_matlab/` | P17–P20 | NOT STARTED |',
              '| D-04 | MATLAB source code and project folder | A§26.4 | P§25.2 | `05_matlab/` | P17–P20 | IN PROGRESS (P17 layout, architecture, schema; engine not implemented) |')
s = s.replace('| D-29 | Numerical solver / calculation flowchart | A§19.2 | (DR-05 union) | `04_drawings/Solver_Flowchart.mmd` | P06 | NOT STARTED |',
              '| D-29 | Numerical solver / calculation flowchart | A§19.2 | (DR-05 union) | `04_drawings/Solver_Flowchart.mmd` | P06 | IN PROGRESS (v1.0 as-built order, P17) |')
open(p, 'w').write(s)
print('registers updated')
