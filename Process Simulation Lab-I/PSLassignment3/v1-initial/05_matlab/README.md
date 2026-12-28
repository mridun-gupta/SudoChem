# ENERGY-025 — MATLAB/Octave model of CSP thermal storage (storage vessel and pressure drop)

README revision P25 (2026-11-25). It describes the P23b code state plus the P25 fix P25-01 (see §9).

> **Preliminary academic model (SR-6).** Its results are **verified**: the code solves the stated equations, as shown by independent recalculation and 165 tests. They are **not validated** against plant data (`../06_tests/Validation_Report.md`). Do not use them for design, purchase or safety decisions. Four design decisions are still open for the user: OI-87 (IL-07), OI-86 (vacuum), OI-88/U-30 (heat loss) and the f_use modelling choice.

## 1 Purpose

The engine models one system boundary (CSP field interface → storage → discharge heat exchanger E-201 → process interface) for three storage concepts:

| Configuration | Storage | Case files |
|---|---|---|
| **Base** | Pressurised hot water, 4 × TK-101A–D, 150–210 °C | `case_A.json` |
| **Alt-1** | Single-tank thermocline, Therminol 66 + quartzite bed | `case_B.json`, `case_C.json` (cold day) |
| **Alt-2** | Concrete modules with T66 tube registers | `case_D.json` |

For each case, one run of `main` computes:
- design basis checks;
- storage capacity and vessel sizing;
- insulation and heat loss;
- line and equipment pressure drop, and pump head, power, motor and NPSH;
- a cyclic-steady-state charge/hold/discharge cycle;
- mass, energy, entropy and exergy balances;
- utilities and screening CAPEX/OPEX/LCOH;
- validation checks and report tables.

`control_logic` (a discrete-time sequence and interlock model) and `sensitivity_optimisation` are run on demand.

The calculation engine (`src/`) is headless. The GUI (`gui/`) only calls the engine.

## 2 Requirements — only what has been verified

| Item | Status | Evidence |
|---|---|---|
| **GNU Octave 8.4.0** (Linux x86-64) | **Verified.** All results, tests and logs in this project come from this runtime. No Octave packages (`pkg load …`) are used | `../06_tests/logs/P23b_run_tests_all_20261125_122622.log`, `P25_readme_check_20261125_140614.log` |
| **MATLAB**, any release | **NOT RUN, UNVERIFIED.** The code is written to run in MATLAB and avoids toolbox functions (no `fmincon`; the optimiser is a grid plus compass search). The GUI uses `uigridlayout` `Scrollable` and `uistyle`, which suggests **R2020b or later**. This is an expectation, not a tested requirement | `docs/Software_Architecture.md`, HANDOFF_P20/P21 |
| **MATLAB toolboxes** | None are known to be needed. **UNVERIFIED** (no MATLAB `matlab.codetools.requiredFilesAndProducts` run) | — |
| **GUI** (`uifigure`) | **NOT RUN.** Octave has no `uifigure`. The GUI logic is tested through presenter tests GM-01…12; GT-01 is MATLAB-only and reported NOT RUN | HANDOFF_P21, OI-84 |
| Python 3 (optional, independent checks only) | Verified with Python 3.13.18, NumPy 2.5.3, CoolProp 8.0.0. Not needed to run the engine | `../06_tests/logs/P25_indep_*.log` |
| Run time (Octave 8.4, this workspace) | Case A ≈ 2 min; B, C ≈ 8 min; D ≈ 6 min (P23b run logs); `run_tests('all')` ≈ 55 min of summed test time | the logs above; run.log time stamps |

## 3 Folder structure

```
05_matlab/
  START_HERE.m             bootstrap: finds the root from energy025_project.json (never pwd), sets a controlled path
  energy025_project.json   project marker file
  config/                  case_A…D.json, base_case.json, bounds.csv, result_bounds.csv, paths.json,
                           equipment_basis.json, hydraulic_network.json, cost_model.json, control_config.json,
                           sensitivity_config.json, utilities_basis.json, benchmark_map.csv
  data/                    tables/ (IAPWS-95 water, water_sat, steam, N₂, T66 SRC-03, T66 low-T viscosity,
                           air, insulation) + manifest.csv (SHA-256 of every table) + src/
  src/                     the 13 modules required by the assignment (§4) and helper packages
                             +io +units +ptab +cycle +vessel +thermal +hydraulics +hx +auxeq +cost +ctl +sens
  gui/                     energy025_app.m, +ui, +guictl, gui_smoke_test.m, GUI_Manual_Test_Checklist.md
  tests/                   run_tests.m, +tf (harness), test_*.m, fixtures/
  outputs/                 one time-stamped folder per run (never overwritten); test_runs/; sensitivity runs
  docs/                    Software_Architecture.md, Data_Schema.md, Module_Requirement_Map.csv, Test_Matrix.csv
  tools/                   Python helpers that generated configs and property tables (make_tables.py uses CoolProp)
                           and render_plotdata.py (draws figures from plotdata/ CSVs)
  patches/                 P23b_applied.diff (applied, tested), P25_run_tests.diff (applied, tested),
                           P23_fixes.patch (superseded by P23b_applied.diff; kept for the record)
```

The 13 required modules in `src/` are:
- `input_validation`
- `property_models`
- `material_balance`
- `energy_balance`
- `entropy_exergy`
- `equipment_sizing`
- `utilities_model`
- `control_logic`
- `economics`
- `sensitivity_optimisation`
- `validation_checks`
- `reporting_plots`
- `main`

Each module documents its purpose, inputs, outputs, units, assumptions, dependencies, error IDs and test cases in its header (`help <module>`).

## 4 START_HERE usage

Start Octave (or MATLAB) **in any folder** and call `START_HERE` by its path, or `cd` to `05_matlab` first:

```matlab
cd <project>/05_matlab
START_HERE                          % bootstrap, run Case A, print the output folder
START_HERE('Case','B')              % another case: A (Base), B (Alt-1), C (Alt-1 cold day), D (Alt-2), or a case JSON
ctx = START_HERE();                 % bootstrap only (adds <root>/src), returns the context struct
ctx = START_HERE('Run', true);      % bootstrap and run; ctx.lastRun = output folder
ctx = START_HERE('Tests', true);    % also adds <root>/tests (needed for run_tests)
ctx = START_HERE('GUI', true);      % also adds <root>/gui (MATLAB only)
START_HERE('Render', true)          % ask reporting_plots to draw figures with engine graphics
ctx.restorePath();                  % restore the path saved on entry
```

From a shell:

```
cd <project>/05_matlab && octave-cli --no-gui --quiet --eval "START_HERE"
```

`START_HERE` adds only `src/` (plus `tests/` or `gui/` when asked). It never uses `genpath(root)`. It also checks that none of the 13 modules is shadowed.

## 5 Running cases

```matlab
ctx = START_HERE();
results = main('A', 'Ctx', ctx);                     % one case
results = main('B', 'Write', false);                 % no files written
results = main('A', 'Studies', {'S-04','S-05'});     % add sensitivity studies (minutes per study)
results = main('A', 'Strict', true);                 % error if the E-201 ΔP fixed point does not converge
```

`main` options include:
- `'MaxPasses'` (default 6);
- `'HxTol'` (default 100 Pa);
- `'Stages'`, `'LogLevel'`, `'OutRoot'` and `'Stamp'` (see `help main`).

**E-201 ΔP fixed point.** The cycle and the E-201 design are coupled through the storage-side ΔP:
- the first pass uses the A-088 allowance of 0.5 bar;
- later passes use the computed E-201 ΔP;
- iteration stops when the change is ≤ `HxTol` = 100 Pa, or after `MaxPasses` = 6;
- the residual is written to `manifest.json`.

**Run status.** A run ends with one of these statuses:

| Status | Meaning |
|---|---|
| `COMPLETE` | All stages ran with no warnings |
| `COMPLETE_WITH_WARNINGS` | All stages ran, with logged warnings, such as the T66 extrapolation to T₀ or cycle steps at the gas-iteration limit. The four reference runs end here |
| `COMPLETE_NOT_CONVERGED` | The E-201 ΔP fixed point is not within `HxTol` after `MaxPasses`. With `'Strict', true` this raises `ENERGY025:main:notConverged` instead |
| `FAILED:<error id>` | A module raised an error. The ID is logged and the error is rethrown |

**Reference runs (P23b).** These are the runs that the report quotes:
- `outputs/20261125_122622_A_379e86d7`
- `outputs/20261125_122808_B_ac4a08d5`
- `outputs/20261125_123630_C_19f65f83`
- `outputs/20261125_124447_D_71d347d0`

Sensitivity runs:
- `outputs/20261125_054758_sensitivity` (P20);
- M-1 re-run: `../06_tests/validation/p23b_M1_summary.csv`.

## 6 Outputs

Each run writes `outputs/<stamp>_<case>_<config-hash>/`. The folder contains:

| Item | Content |
|---|---|
| `run.log` | Time-stamped INFO/WARN/ERROR lines per module |
| `manifest.json` | Status, convergence (passes, residual), warnings, platform, config SHA-256 |
| `config_used.json` | Exact resolved inputs, with a provenance tag per value |
| `results.json` | KPIs with units, status, validation summary |
| `tables/*.csv` | KPI, energy balance, stream table, line ΔP, pumps, exergy by source, equipment list, CAPEX, OPEX, benchmark comparison. Row 2 is the units row |
| `datasheets/` | One `.md` per major equipment item (TK-101, E-201, P-201, …) |
| `plotdata/*.csv` | Data behind every figure |
| `figures/` | Only with `'Render', true` **and** working graphics; see §8 |
| `anchor.mat` | State used to start sensitivity studies without rerunning the chain |

## 7 Tests

```matlab
ctx = START_HERE('Tests', true);
run_tests('all')        % all 165 tests (≈ 55 min under Octave 8.4)
run_tests('P20-fast')   % layout + P20 unit tests (34 tests, ≈ 1 min) — good smoke test
run_tests('p23-unit')   % P23 unit tests (5)
run_tests('control')    % the 25 control-logic fault-injection tests CT-01…25
run_tests('CT-09')      % any single test ID
```

The named sets are `'all'`, `'full'`, `'P18'`, `'P19'`, `'P19-fast'`, `'P20'`, `'P20-fast'` and `'P21'`. Any category name also works:
- `layout`, `unit`, `control`, `limiting`, `regression`, `validation`, `invalid input`;
- `p20-unit`, `p20-integration`, `p23-unit`, `p23-integration`;
- `gui-model`, `gui`.

**Each test run writes** `outputs/test_runs/<stamp>/summary.csv` and `summary_by_category.csv`, and copies the log to `../06_tests/logs/`.

**Last observed results:**

| Run | Result | Log |
|---|---|---|
| `run_tests('all')`, P23b | **165 tests: 164 PASS, 0 FAIL, 1 NOT RUN** (GT-01, MATLAB-only) | `../06_tests/logs/P23b_run_tests_all_20261125_122622.log` |
| README check, P25, from `05_matlab` as working folder: `START_HERE` (Case A); `p23-unit`; `P20-fast` | Case A `COMPLETE_WITH_WARNINGS`, all 21 KPIs identical to the P23b reference run; p23-unit 5/5; P20-fast 33/34 — **L-02 FAIL** (defect P25-01, §9) | `../06_tests/logs/P25_readme_check_20261125_140614.log` |
| After the P25-01 fix | `layout` 29/29 from both `05_matlab` and `/tmp`; `P20-fast` **34/34** from `05_matlab` | `../06_tests/logs/P25_fix_L02_*.log`, `P25_rerun_P20fast_*.log` |

**Regression benchmarks.** The benchmarks are in `../06_tests/Benchmark_Cases/expected_outputs.csv`, with per-row tolerances. The full chain gave 222/222 rows PASS for A–D in P23b.

**Independent checks without MATLAB/Octave** (Python 3, NumPy, CoolProp; run from `../06_tests/independent/`):

```
python3 -I indep_caseA.py                                  # 60 checks: 58 PASS, 0 FAIL, 2 INFO (rerun P25)
python3 -I indep_p22b.py ../../05_matlab/outputs/20261125_122622_A_379e86d7 \
                         ../../05_matlab/outputs/20261125_122808_B_ac4a08d5 \
                         ../../05_matlab/outputs/20261125_123630_C_19f65f83
                                                           # 64 checks: 49 PASS, 0 FAIL, 15 INFO (rerun P25)
```

Pass the three run folders to `indep_p22b.py`. Without them it runs only the 40 checks that need no engine output.

## 8 GUI

```matlab
ctx = START_HERE('GUI', true);
app = energy025_app();        % MATLAB only
gui_smoke_test                % MATLAB only: writes outputs/gui_smoke/<stamp>/smoke_log.csv
```

The GUI has 13 tabs:
- Design basis
- Streams
- Operating conditions
- Storage vessel
- Pressure drop and hydraulics
- Equipment
- Material and energy balances
- Entropy and exergy
- Utilities
- Economics
- Automation
- Sensitivity
- Reports

Every tab shows a red "PRELIMINARY … NOT validated" banner, and ASSUMED inputs are highlighted in amber. **It has never been rendered (OI-84).** Whoever first runs it in MATLAB should:
1. Follow `gui/GUI_Manual_Test_Checklist.md` (GT-M01…M22).
2. Return the smoke log, the filled checklist and the MATLAB release they used.

## 9 Troubleshooting

| Symptom | Cause and action |
|---|---|
| `ENERGY025:START_HERE:rootNotFound` | `energy025_project.json` is not in `05_matlab/` (or up to 3 levels above `START_HERE.m`). Do not run from a copied `src/` alone |
| `'START_HERE' undefined` | The working folder is not `05_matlab`. `cd` there, or `addpath('<project>/05_matlab')` once and call `START_HERE` |
| `Undefined function 'io.find_input'` or another package function | `src/` is not on the path. Call `START_HERE` first and do not `rmpath` it |
| `run_tests` reports **L-02 FAIL "uncontrolled folder on path: …/05_matlab"** | Fixed in P25 (P25-01). Under Octave 8.4, when the working folder is the root, `rmpath(root)` maps to "." and was refused. If it reappears, check that `tests/run_tests.m` holds the P25 change (`patches/P25_run_tests.diff`) |
| `ENERGY025:main:unknownCase` | Use A, B, C or D, or the path of a case JSON inside `config/` |
| `ENERGY025:main:notConverged` (with `'Strict', true`) or status `COMPLETE_NOT_CONVERGED` | The E-201 ΔP fixed point did not reach 100 Pa in `MaxPasses`. Check `manifest.json` convergence, or raise `'MaxPasses'` |
| `ENERGY025:input_validation:*` | A value is outside `config/bounds.csv` or has no provenance tag. The message names the field |
| `ENERGY025:input_validation:phaseViolation` | Base case: the ullage pressure is below p_sat(T_hot + subcooling margin) (EQ-V06) |
| `ENERGY025:property_models:outOfRange` | A state outside the property tables. Check temperatures and pressures |
| `ENERGY025:equipment_sizing:motorRange` | The required motor exceeds the IEC list in `equipment_basis.json`. Extend the list or check the flow and head inputs |
| Warning "T66 cp and rho extrapolated … 290.00 K" | Expected. T₀ = 290 K lies below the first SRC-03 row (300.15 K). The extrapolation is logged and used only for the dead state |
| Warning "steps reached the gas-iteration limit" | Expected in the reference runs (summed \|dT\| = 0 K). The step energy is still closed; see the energy-balance closure in `run.log` |
| `ft_text_renderer` warnings, or no figures | Octave graphics stack. Use `python3 tools/render_plotdata.py <run folder>` on `plotdata/` |

## 10 Known limitations

The full list is in `../00_admin/Limitations.md`. The ones most relevant to running the code:

- **MATLAB and the GUI have never been run.** All evidence is from Octave 8.4.0.
- **Not validated.** Agreement with published data is limited to property tables and the Sandia thermocline benchmark comparison (`../06_tests/Validation_Report.md`).
- **The four gate decisions are open:**
  - IL-07 action (OI-87). CT-09 passes with the P23b fix; the action change awaits approval.
  - Vessel vacuum on cool-down (OI-86).
  - Heat loss as a lower bound (OI-88/U-30).
  - f_use is an input, not modelled.
- **PRCC convergence criterion is not met** (OI-81), although the ranking is stable.
- **Mechanical results are screening only.** No code-compliant vessel design, and no pressure-vessel classification claimed.
- **Line lengths, fittings and elevations** in `hydraulic_network.json` are ASSUMED-ILLUSTRATIVE (A-086). Pressure-drop results scale with them.
