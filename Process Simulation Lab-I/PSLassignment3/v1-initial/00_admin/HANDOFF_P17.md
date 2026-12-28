# HANDOFF P17 — MATLAB architecture, data schema, APIs, launch and test strategy

| Item | Value |
|---|---|
| Date | 2026-11-23 |
| Phase | 3 (MATLAB development), design step. **No engine implementation.** |
| Previous gate | P16 ⛔ (Phase 2 review before coding). Not answered. The P17 prompt is taken as acceptance of the P16 defaults, including D-16.1 (keep the 3.0 kW Alt P-201 motors). |
| Status | ⛔ **GATE: user approves the architecture and the GUI approach** before P18 |

## 1. What was done

1. **Environment check first** (`05_matlab/docs/Environment_Check.md`).
   - MATLAB is **not available**. GNU Octave was absent and was installed (8.4.0, apt), together with gnuplot-nox and fonts.
   - Python 3 with CoolProp 8.0.0 and iapws is available.
   - The Octave feature probe passed for every common-subset feature the engine needs: jsondecode/jsonencode, `+package` folders, error identifiers, inputParser, containers.Map, fzero, fminsearch, ode45, seeded rng.
   - The following were not available: `readtable`, `string`, `tiedrank`, `uifigure`, `which -all`, and headless figure rendering.
   - Consequence: engine runtime tests can run here **under Octave only**. MATLAB and GUI tests are the user's local runs and are NOT RUN here.
2. **Architecture** (`05_matlab/docs/Software_Architecture.md` v1.0):
   - folder layout;
   - layer model (P§18.1 → A§20.14);
   - launch, path and data-discovery rules;
   - run-folder and logging rules;
   - catalogue of error and warning identifiers;
   - APIs of all 13 modules and the helper packages;
   - the as-built calculation order, with solver tolerances;
   - the GUI decision;
   - the test strategy;
   - traceability;
   - the module header template.
3. **Data schema** (`05_matlab/docs/Data_Schema.md`):
   - marker and configured paths;
   - config parameter objects {value, unit, source, provenance};
   - accepted units by quantity kind, with degC and delta_degC kept apart;
   - bounds file;
   - long-format source data and wide-format property tables, with a units row and metadata;
   - SHA-256 manifest;
   - results struct in SI;
   - run folder, log and test-summary formats;
   - benchmark map.
4. **Module-to-requirement table** (`Module_Requirement_Map.csv`). It is generated from the registers by `tools/make_module_map.py`:
   - 96/96 equations mapped;
   - 222/222 frozen benchmark outputs mapped;
   - 18/18 limiting cases mapped;
   - 25/25 control tests mapped;
   - sensitivity studies S-01…S-16, M-1 and M-2 mapped;
   - RTM rows per module;
   - the Python reference script per module.
5. **Test matrix** (`Test_Matrix.csv`): 90 tests in total, made up of 85 planned engine and GUI tests plus 5 P17 layout tests.

   | Category | Tests |
   |---|---|
   | Regression | 4 cases (222 outputs) |
   | Limiting | 18 |
   | Control | 25 |
   | Unit | 13 |
   | Invalid input | 10 |
   | Smoke | 4 |
   | Integration | 5 |
   | GUI (MATLAB only) | 6 |
   | Layout (P17) | 5 |
6. **Layout stubs**, to illustrate the layout:
   - `START_HERE.m`, which works: it resolves the root through the marker file, sets a controlled path, checks for shadowing and returns ctx;
   - `energy025_project.json` and `config/paths.json`;
   - 13 module stubs, each with the full header, raising `ENERGY025:<module>:notImplemented`;
   - `tests/run_tests.m` and the `+tf` harness;
   - `tests/test_layout.m`.

   The **layout check under Octave 8.4.0 gave 29/29 PASS** after two defects were found and fixed. First, run_tests left the project root on the path. Second, the L-05 test had no route to START_HERE. All four run folders are kept. **This is a layout check, not an engine test and not a MATLAB test.**
7. **Solver flowchart** revised to v1.0 to match the as-built order (DR-81). The P06 version is kept as `Solver_Flowchart_pre_P17.*`.
8. **Registers** (pre_P17 copies kept):
   - RTM rows A§20.14–20.17 and P§18.1–18.3 moved to IN PROGRESS. They are complete at design level; PASS requires the implemented code.
   - Open_Issues: OI-17 partly closed; note added to OI-62; OI-64…68 added.
   - Risk: R-35 revised; R-36 and R-37 added.
   - Verification: V-17.1…17.5 added (V-17.3, the MATLAB layout run, is NOT RUN).
   - Discrepancy register: DR-79…81 added.
   - Change_Log, Phase_Handoff_Index and Deliverables_Checklist (D-04, D-29) updated.

## 2. Key design decisions (proposed)

| # | Decision | Basis |
|---|---|---|
| A1 | Engine in `src/` with 13 modules plus helper packages (`+io +log +units +props +vessel +thermal +hx +hydraulics +pump +cycle +aux +ctl +cost +sens`). `main` orchestrates only. | P§18.3, A§20.14 |
| A2 | The calculation order follows the **as-built Phase 2 chain**: storage → heat loss → HX → hydraulics (HX ΔP) → cycle (60 s fixed step, cyclic steady state) → balances → exergy → aux → utilities → economics → validation → reporting. | Frozen benchmarks come from this chain (P16 INC-01; DR-81) |
| A3 | Internal SI only. Units are converted once, in input_validation. Each parameter carries provenance; ASSUMED-ILLUSTRATIVE values raise warnings. | SR-2, SR-3 |
| A4 | Root is found from `mfilename('fullpath')` plus the marker file. Only `src/` goes on the path (plus `tests/` and `gui/` on request). Inputs are found by explicit path, then by exact filename in configured directories. Ambiguity stops the run. Outputs are never overwritten. | P17 instruction 4 |
| A5 | Benchmarks are compared with the frozen P16 rule and tolerances, through a separate `benchmark_map.csv`. The frozen files are never edited. | P16 freeze |
| A6 | The minimal `+tf` harness runs in MATLAB and Octave. There is no matlab.unittest, and every test result records its platform. | Environment_Check §3 |

## 3. ⛔ Gate decisions requested

| ID | Decision | Default applied if no answer |
|---|---|---|
| G17-1 | Approve the architecture (Software_Architecture v1.0, Data_Schema v1.0) | Approved as written |
| G17-2 (OI-64) | **GUI approach.** A programmatic `uifigure` app in `.m` files (recommended: text-authored, diffable, engine kept separate by layout) or App Designer `.mlapp` (binary; cannot be authored or reviewed as text here). Either way, the GUI cannot be run in this environment. | Programmatic uifigure |
| G17-3 (OI-66) | **Property method.** Tables generated from CoolProp 8.0.0 IAPWS-95, the same EOS as the benchmarks, with interpolation error ≤ 6.1e-6 relative, as the primary method. XSteam/IF97 is an optional cross-check only, because its cₚ deviates by 0.081 %. This revises earlier decision G-3. | Tables primary |
| G17-4 (OI-67) | Engine restricted to the MATLAB/Octave common subset, so that engine tests can run here | Yes |
| G17-5 (OI-65) | Minimum MATLAB release for your local runs. R2020b or later is proposed [ASSUMED-ILLUSTRATIVE]. Please state your release. | R2020b+ assumed; not claimed as tested |

## 4. Limitations

- **No MATLAB release has been tested.** Engine tests will run under GNU Octave 8.4.0 here. MATLAB, GUI and figure rendering need your local run: `addpath('<root>/tests'); run_tests('all')` and `run_tests('gui')`. Please record the MATLAB version, the OS and the summary.csv.
- The 13 modules are stubs. Every engine test in Test_Matrix.csv is NOT RUN.
- Octave and MATLAB random streams differ. M-1 is therefore checked statistically against tolerance, not sample by sample.
- `config/case_*.json`, `bounds.csv`, `benchmark_map.csv` and `data/tables` are specified but not yet generated. Their generators (`tools/make_configs.py`, `tools/make_tables.py`) are P18 work.

## 5. Next (P18, after the gate)

1. Generate the configs from the frozen JSON, the property tables with their manifest, and the bounds and benchmark map.
2. Implement `+io`, `+units`, `+log`, `input_validation` and `property_models`, plus the first engine modules, following the P18 prompt.
3. Run the unit, invalid-input and smoke tests under Octave, and record their PASS or FAIL results with evidence.

## 6. Files

Docs:
- `05_matlab/docs/Software_Architecture.md`
- `05_matlab/docs/Data_Schema.md`
- `05_matlab/docs/Module_Requirement_Map.csv`
- `05_matlab/docs/Test_Matrix.csv`
- `05_matlab/docs/Environment_Check.md`

Code (layout only):
- `05_matlab/START_HERE.m`
- `05_matlab/energy025_project.json`
- `05_matlab/config/paths.json`
- `05_matlab/src/*.m` (13 stubs)
- `05_matlab/tests/run_tests.m`
- `05_matlab/tests/+tf/*.m`
- `05_matlab/tests/test_layout.m`

Tools and evidence:
- `05_matlab/tools/make_module_map.py`
- `05_matlab/tools/p17_accept.py`
- `05_matlab/p17_registers.py`
- `05_matlab/outputs/test_runs/20261123_0952*/summary.csv`

Drawings:
- `04_drawings/Solver_Flowchart.mmd/.svg/.pdf` (v1.0)
- `04_drawings/Solver_Flowchart_pre_P17.*`

Registers (as listed in §1.8):
- `00_admin/P17_acceptance_check.txt`
