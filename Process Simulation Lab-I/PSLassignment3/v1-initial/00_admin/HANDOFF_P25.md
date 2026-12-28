# HANDOFF P25 — Presentation, README and Python migration note

Date: 2026-11-25. Runtime: GNU Octave 8.4.0, Python 3.13.18 (NumPy 2.5.3, CoolProp 8.0.0). **MATLAB was not run.**
Status: **All P25 deliverables are ready for the final audit.** The four gate decisions remain with the user: OI-87 (IL-07), OI-86 (vacuum), OI-88/U-30 (heat loss) and f_use.

## 1 Deliverables

| Deliverable | Location | Notes |
|---|---|---|
| Presentation (Claude Slides, 12 slides) | Artifact [chat link removed] (version 1795615562-5b7b); source `08_presentation/deck/project/` | User chose "Both" formats |
| Presentation (.pptx, 12 slides, native charts, speaker notes) | `08_presentation/ENERGY025_Presentation.pptx` | Built from the same content file; `validate.py` PASSED; render checked |
| Deck sources | `08_presentation/deck_content.py`, `build_deck.py`, `make_pptx.js`, `render_pptx.sh`, `preview_slides.js` | `make_deck.py` (P24 version) marked SUPERSEDED |
| Deck number check | `08_presentation/deck_crosscheck.py`, `deck_crosscheck.log`, `deck_ledger.csv` | **0 mismatches** |
| README | `05_matlab/README.md` (rewritten) | Every run instruction re-executed in P25 (§3) |
| Migration note | `09_python_migration/Migration_Note.md` (rewritten) | 13/13 modules mapped |
| CoolProp coverage check | `09_python_migration/checks/coolprop_coverage_check.py`; log `06_tests/logs/P25_coolprop_coverage_20261125_141350.log` | Re-run, not copied |
| Optional port with test | `09_python_migration/energy025_port/hydraulics.py`, `test_hydraulics_port.py`, `port_test_results.csv`; log `06_tests/logs/P25_python_port_hydraulics_20261125_140911.log` | 12/12 PASS at 1e-6 relative |
| Defect fix | `05_matlab/tests/run_tests.m`; `05_matlab/patches/P25_run_tests.diff`, `run_tests.m.pre_P25` | P25-01, CLOSED |

## 2 Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| **Presentation numbers match the report** | **Met** (details below) | `08_presentation/deck_crosscheck.log` |
| **README instructions reproducible** | **Met after one fix** (details below) | `06_tests/logs/P25_readme_check_20261125_140614.log`, `P25_fix_L02_20261125_141135.log`, `P25_rerun_P20fast_20261125_141144.log`, `P25_indep_caseA_20261125_141209.log`, `P25_indep_p22b_20261125_141209.log` |
| **Migration mapping covers all 13 modules** | **Met.** All 13 required modules are in Migration_Note §4, plus START_HERE, the test harness and the GUI (not ported, with reason). The CoolProp check was re-run. Cantera, BioSTEAM and DWSIM were evaluated and rejected with reasons. Licences come from installed metadata. One module (`+hydraulics`, water service) was ported and tested | `09_python_migration/Migration_Note.md` §2–§6 |

**Presentation numbers match the report:**
- All 68 slide numbers were re-read from their result files: 68 OK.
- All 68 appear in the report text.
- All 123 numeric tokens on the slides appear in the report.
- The .pptx contains all 68.

**README instructions reproducible.** The checks were run from `05_matlab` as working folder:
- `START_HERE` ran Case A: `COMPLETE_WITH_WARNINGS`, with all 21 KPIs identical to the P23b reference run.
- `run_tests('p23-unit')` gave 5/5.
- `run_tests('P20-fast')` first gave 33/34. **L-02 failed**: defect P25-01, below.
- After the fix:
  - `layout` gave 29/29, both from `05_matlab` and from `/tmp`;
  - `P20-fast` gave **34/34**.
- Both independent Python checks were re-run with the commands in the README:
  - `indep_caseA.py`: 58 PASS, 0 FAIL, 2 INFO;
  - `indep_p22b.py` (with A/B/C): 49 PASS, 0 FAIL, 15 INFO.

## 3 Defect found and fixed in P25

**Symptom (P25-01, LOW).** When Octave is started in the project root, `tests/run_tests.m` calls `rmpath(root)`. Octave 8.4 maps that to "." and refuses it, with a warning. Root stays on the path, so layout test L-02 ("uncontrolled folder on path") fails.

**Why it was not seen before.** The P23b full run (165 tests: 164 PASS, 0 FAIL, 1 NOT RUN) was launched from another folder. So the README's own `cd 05_matlab` instruction would have failed this test.

**Fix.** The root is now removed by filtering the path string (`patches/P25_run_tests.diff`).

**Scope.** This is test-harness code only. No engine file changed, so no reported number changes. The full `run_tests('all')` suite was **not** rerun after the fix. The fix touches only the path set-up before the tests, and the affected sets (layout, P20-fast) were rerun.

## 4 What the presentation contains (12 slides)

1. Cover.
2. Problem and boundary (PFD).
3. Technology selection.
4. Design basis.
5. Storage vessel.
6. Pressure drop and pumping (system curve).
7. Balances and exergy.
8. Control philosophy.
9. Economics (LCOH).
10. Sensitivity and operating window.
11. V&V and limitations (Sandia comparison).
12. Recommendations, with the open gate decisions.

Every number is formatted by `rpt_lib.n()` from the same result files and format specs as the report. Gate decisions are shown as open.

## 5 Notes for the final audit

**CoolProp version.** The earlier P25 draft of the migration note and the log `06_tests/logs/P22_indep_caseA_20261125_132038.log` say CoolProp **8.1.0**. The installed version, and the one that generated the property tables, is **8.0.0**. All P25 re-runs record 8.0.0. The 8.1.0 log came from a previous session; it is not reproduced here and should be treated as superseded by `P25_indep_caseA_20261125_141209.log`.

**`indep_p22b.py` without arguments.** Run without arguments, it reports 40 checks (27 PASS). It silently omits the checks that need engine outputs. The README now gives the full command.

**Fresh Case A run.** The README check produced a new run folder, `outputs/20261125_140614_A_379e86d7`. The report still quotes the P23b reference run `20261125_122622_A_379e86d7`; the two KPI tables are identical.

**Not done in P25:**
- MATLAB run;
- GUI render;
- a full `run_tests('all')` after the P25-01 fix.

## 6 Next phase

Final audit (Phase 5 acceptance checklist):
- confirm the deliverables checklist against the files;
- obtain the user's gate decisions;
- if the user approves IL-07 or changes the heat-loss or f_use treatment, re-run the affected cases and rebuild the report and deck. `build_report.py` → `crosscheck_numbers.py`, then `build_deck.py` → `make_pptx.js` → `deck_crosscheck.py`.
