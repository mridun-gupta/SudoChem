# Change Log — P22/P23 entries

These entries are to be appended to `00_admin/Change_Log.md`. That file has no P19–P21 rows either, so the gap is recorded as OI-P23-03. Same table format:

| Date | Prompt | File | Change | Reason / root cause |
|---|---|---|---|---|
| 2026-11-25 | P22 | 06_tests/Verification_Report.md, Verification_Matrix.csv, Defect_List.csv, independent/indep_caseA.py (+ results), logs/P22_indep_caseA_20261125_132038.log, 00_admin/HANDOFF_P22.md | Created | Independent verification (Case A, 58/58 PASS); D22-01…12 raised |
| 2026-11-25 | P23 | 01_registers/Equation_Register_P23_status.csv | Created. Adds status, implementing location, audit state and evidence for all 96 EQ-IDs, and supersedes the stale Status column | **D22-02** root cause: the register was not maintained after the P06 gate |
| 2026-11-25 | P23 | Same overlay: EQ-S06, EQ-C04, EQ-C10 notes | Definitions fixed: E_use = f_use·E_nom (usable); E_del = 16.0 MWh delivered at S-302 (used in LCOH, specific CAPEX, A-E02, A-E12). No numerical change | **D22-03** root cause: the symbol was reused after the CALC-10 cycle fixed delivery at 16 MWh. Benchmark label rename pending (OI-P23-02) |
| 2026-11-25 | P23 | Same overlay: EQ-H04/H06 | The implemented route is stated once: Churchill all-regime, with Colebrook as the reference check (+0.12 %, immaterial) | **D22-05** root cause: the P16 basis text was written without updating the register |
| 2026-11-25 | P23 | 05_matlab/patches/P23_fixes.patch | Created. Covers main.m (D22-04: fixed-point iteration with HxTol and MaxPasses, status COMPLETE_NOT_CONVERGED, Strict error) and equipment_sizing.m (D22-06: :motorRange guard; D22-08: T_sat from p_op with an EQ-V06 flag), plus tests TS-P23-01…03. **Not applied and not tested** | Engine tree incomplete in the Project (D22-01). Untested edits were not put into the tested chain |
| 2026-11-25 | P23 | 06_tests/independent/p23_validation_uq.py (+ p23_property_validation.csv, p23_uq_samples.csv, p23_uq_summary.csv, log P23_validation_uq_20261125_132512.log) | Created | Property validation (IAPWS-95 vs IF97) and propagation of technical uncertainty. First run failed: p_op was evaluated at 230 °C instead of 220 °C (script bug, not an engine bug). Fixed and rerun |
| 2026-11-25 | P23 | indep_caseA.py | Rerun as regression: 58/58 PASS (unchanged) | Regression of the independent suite |
| 2026-11-25 | P23 | 06_tests/Verification_Matrix.csv, Defect_List.csv | Updated: P23 column, V-23.01…08 added, defect statuses | P23 |
| 2026-11-25 | P23 | 06_tests/Validation_Report.md (supersedes 01_registers/Validation_Plan.md v0.1, kept), 00_admin/Limitations.md, 00_admin/HANDOFF_P23.md | Created | P23 deliverables |
