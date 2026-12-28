# HANDOFF — P21: GUI (programmatic uifigure) on the tested engine

| Item | Value |
|---|---|
| Phase / prompt | Phase 3, P21 |
| Date | 2026-11-25 |
| GUI approach | The P21 prompt placeholder ("GUI approach decision: <…>") was not answered, so the P17 default G17-2 applies: a **programmatic `uifigure` app** written as `.m` files (Software_Architecture §9, §18; DR-105). |
| Runtime here | GNU Octave 8.4.0. **MATLAB not available. Octave has no `uifigure`, so the GUI itself is NOT RUN.** No screenshots exist, because nothing was rendered (P21 instruction 5). |
| Evidence | `run_tests('P21')` run **20261125_073312**: 41 PASS, 0 FAIL, 1 NOT RUN. The NOT RUN test is GT-01, which is MATLAB-only. The pass count covers 29 layout tests plus GM-01…GM-12. |
| Smoke test | `gui/gui_smoke_test.m` (GT-01) was executed under Octave and recorded **all 12 steps NOT RUN** (uifigure unavailable). Log: `05_matlab/outputs/gui_smoke/20261125_073518/smoke_log.csv`. Manual checklist with expected results: `05_matlab/gui/GUI_Manual_Test_Checklist.md`. |
| Engine non-regression | `run_tests('P20')` run **20261125_073525**: 47/47 PASS, after `main` was extended to accept a case struct. |
| Handoff item | **Software complete for independent verification.** The GUI still needs a MATLAB run (OI-84). |

## 1. What was built

| File | Role |
|---|---|
| `gui/energy025_app.m` | MATLAB `uifigure` app with 13 tabs, a red "PRELIMINARY … NOT validated" banner, a toolbar, a status lamp and a status text area. The toolbar holds case drop-down, Load case, Open file…, Save case…, Reset to case, Run / Calculate, Load run folder…, Export report…. The programmatic API returned by `app = energy025_app('Visible','off')` is the same set of functions the buttons call. |
| `gui/+ui/render_view.m` | Draws a view model: one uitable per table (column names "header [unit]") and one uiaxes per plot. On input tables, value and unit are editable and ASSUMED rows are amber. On the Equipment tab, selecting a row shows that item's datasheet. |
| `gui/+guictl/*` (17 functions) | The presenter: everything the GUI shows or triggers, with no UI code.<br>- `load_case`, `revalidate`, `fields`, `set_field`, `save_case`: inputs, validated by `input_validation`.<br>- `run_case` → `main`; `load_run` → `anchor.mat`.<br>- `status_lines`: convergence, warnings, validation verdict and the PRELIMINARY line.<br>- `view`: tables and plots for each tab.<br>- `automation` → `control_logic`; `sens_point` and `sens_keys` → `sens.evaluate`.<br>- `export` → `reporting_plots`; `read_tables` reads plan and report CSVs.<br>- `units_for`, `convert`: display units through `units.to_si`. |
| `gui/gui_smoke_test.m` | GT-01, steps GS-01…GS-12: launch invisible → 13 tabs → load A (ASSUMED badges) → invalid edit rejected → valid MW edit, then Reset → Run (status, run-folder files) → GUI LCOH = main LCOH → every results tab has a table → CT-01 replay → sensitivity point → export → close. Writes `smoke_log.csv`. |
| `gui/GUI_Manual_Test_Checklist.md` | GT-M01…M22, each with an expected result taken from the tested presenter and the P20 Case A run. Examples: 73 fields / 22 ASSUMED; the rejection text for T_supply_out = 100 °C; LCOH 12.2013 / 4.4747; P-201 Δp 91.47 kPa; CT-01 PASS and CT-09 FAIL; t_ins 0.20 m infeasible on CON-09/10. |
| `src/main.m` | Now also accepts a decoded (GUI-edited) case struct. The struct is validated like a file, copied to `<run>/case_input.json`, given case id `<letter>-edit`, and run without benchmark comparison (DR-107). |
| `tests/test_p21_guictl.m`, `tests/run_tests.m` | GM-01…GM-12 and GT-01; new test set `P21`. |

### Prompt requirements → how they are met

| Prompt requirement | How it is met | Evidence |
|---|---|---|
| 1. All 13 tabs (union of A§21 and P§19) | `guictl.tabs` defines them and the app builds one `uitab` each | GM-01 PASS |
| 2. Unit-aware inputs validated by `input_validation` | Display unit per field; conversion by the engine unit layer; every edit re-validates the whole case. A rejected edit leaves the case unchanged and shows the engine error id/message. | GM-02/03/04 PASS |
| 2. Provenance badges / warnings for ASSUMED values | Every ASSUMED-ILLUSTRATIVE field of `vrep` carries the ASSUMED badge (Case A: 22, of which 10 on Design basis and 12 on Operating conditions). The tab note counts them, and every tab carries the NOT-validated note. | GM-02, GM-06 PASS |
| 2. Run/Calculate, Reset, Load/Save case | `run_case` → `main`; Reset restores the loaded file; Save never overwrites; reload round-trips edits and provenance | GM-05, GM-07 PASS |
| 2. Status bar | `status_lines`: run status, validation verdict, per-pass cycle convergence, E-201 fixed-point change, warnings, errors, PRELIMINARY line | used in GM-07; text listed in the checklist (GT-M12) |
| 2. Results tables, plots | View models for 9 results tabs, with cool-down, system-curve and exergy-bar plots | GM-06 PASS (Cases A, B, D; spot values equal the stored results) |
| 2. Datasheet and report export | `export` → `reporting_plots` into a new folder | GM-10 PASS |
| 2. Automation: state machine status and fault replay | `control_logic` tables (states, alarms, interlocks, 25 tests); Replay shows expected vs actual, events and the state sequence | GM-08 PASS (equals `control_logic` for CT-01) |
| 3. No engineering calculations in callbacks | Callbacks call `guictl` only. The lint over `gui/` finds 0 uses of engine-internal packages, modules or solvers. | GM-11 PASS |
| 4. Smoke test | Written (GT-01). It is NOT RUN, honestly recorded, and the manual checklist is provided. | smoke_log.csv; OI-84 |
| 5. Screenshots only if rendered | None: nothing was rendered | — |

## 2. What remains unverified

- **The `uifigure` layer.** This covers layout, callbacks, `uitable` editing, `addStyle` highlighting, axes drawing and dialogs. It was syntax-checked (GM-12 parses every file) but never executed.
- **Specific risks to check in MATLAB:**
  - `uigridlayout` `Scrollable` (R2020b+).
  - `uistyle`/`addStyle` on uitable (R2019b+).
  - The order of `TG.Children`, which the smoke test compares with the tab order.
  - Mixed numeric/char cells in the value column.
- **Unit-cell UX.** Changing only the unit cell re-reads the shown value in the new unit (OI-85).
- **Not validated results.** GUI results are engine results: verified against the stated equations, **not validated** against plant data (SR-6). The GUI labels them that way on every tab.

## 3. For the independent verifier (Phase 4)

```matlab
cd <root>/05_matlab; addpath(pwd); ctx = START_HERE('GUI', true);
addpath(fullfile(ctx.root, 'tests')); run_tests('P21')      % GM-01…12 + GT-01 (GT-01 runs only in MATLAB)
run_tests('all')                                            % full suite (≈ 1 h)
app = energy025_app();                                      % then follow gui/GUI_Manual_Test_Checklist.md
```

Please return:

- `outputs/test_runs/<stamp>/summary.csv`
- `outputs/gui_smoke/<stamp>/smoke_log.csv`
- the filled checklist
- the MATLAB release and OS

## 4. Registers updated (pre_P21 copies kept)

- RTM: A§21.*, P§19.*, A§20.14 (27 rows annotated; status IN PROGRESS until the MATLAB run).
- Verification: V-21.01…08. V-21.07 (GUI smoke) is NOT RUN; the other seven are PASS.
- Open issues: OI-84 (MATLAB GUI run), OI-85 (unit-cell UX). OI-64 annotated.
- Discrepancies: DR-105…107.
- Test_Matrix: Status_P21.
- Also updated: Change_Log, Phase_Handoff_Index, Deliverables D-08, Software_Architecture v1.4 §18.
