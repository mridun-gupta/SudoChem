# HANDOFF — P23 (Rev B): Defect fixing, validation, uncertainty, limitations

⛔ **GATE: the user reviews V&V before report writing.**

| Item | Value |
|---|---|
| Date | 2026-11-25 |
| Revision | **Rev B** (full workspace, engine executed). Supersedes Rev A, which was written without the engine; Rev A artefacts are kept or marked superseded. |
| Runtime | GNU Octave 8.4.0; Python 3.13.18 with CoolProp 8.0.0. **MATLAB NOT RUN.** |
| Code changes | `main.m`, `energy_balance.m`, `equipment_sizing.m`, `property_models.m`, `+hydraulics/circuit.m`, `tools/make_control_config.py`, `config/control_config.json` (regenerated), and the new `tests/test_p23.m`. The exact diff is in `05_matlab/patches/P23b_applied.diff`. Pre-change copies are recorded. |
| Register and document changes | Equation_Register, Alarm_Interlock_Register (FALL-201), Cause_Effect_Matrix (IL-07), Open_Issues, Control_Philosophy, Hazard_Screening, and benchmark input text and labels (no values changed). See the Change_Log P23b rows. |

## Acceptance criteria

| Criterion | Status | Evidence |
|---|---|---|
| All defects closed or justified as open | **Met.** 14 closed; 4 open with justification (P22b-08, D22-07, D22-10, D22-11), plus D22-12, which is a validation gap | `06_tests/Defect_List.csv` |
| Regression passes | **Met.** `run_tests('all')`: **165 tests, 164 PASS, 0 FAIL, 1 NOT RUN** (GT-01, MATLAB-only). 222/222 full-chain benchmark rows A–D PASS. Fresh-run KPI regression 47/47. Independent checks 49 PASS / 0 FAIL. M-1 reproduces P20. | `06_tests/logs/P23b_run_tests_all_20261125_122622.log`, `P23b_regression_kpi_*.log`, `P23b_indep_p22b_*.log`, `outputs/20261125_125144_sensitivity/` |
| Validation documented with honest classification | **Met.** The model is not validated as a whole. Water properties: partial validation. Heat loss: not validated (engine gives 28–41 % of measured). ΔP, E-201, cost, control: not validated. Thermocline: not applicable. | `06_tests/Validation_Report.md`, `06_tests/validation/` |

## Defects fixed (root cause → change → evidence)

| Defect | Root cause | Change | Test |
|---|---|---|---|
| **P22b-01 CT-09 (HIGH)** | (a) The C&E parser read only an exact "X", so IL-07's `X(running)` pump trip had been **silently dropped since P19**. (b) The FALL-201 set point of 1.5 kg/s was below the 20 % demand flow of 1.54 kg/s. | The parser now handles qualified marks and fails on unknown ones. FALL-201 for Base is 1.9 kg/s. **IL-07 now also signals the user backup and goes to HOLD (needs your approval, OI-87).** | CT-09 PASS: trip and S4 at t + 11.5 s. 25/25 control tests. |
| P22b-04 / D22-04 | Fixed two passes | Iterate to 100 Pa (max 6 passes); new status COMPLETE_NOT_CONVERGED; Strict error | TS-P23-01/01b; A–D converge in 2 passes |
| P22b-05 / D22-06 | Missing guard | `:motorRange` error | TS-P23-02 |
| P22b-06 / D22-08 | T_sat assigned, not computed | Inverted from the saturation table | TS-P23-03 (10.000 K) |
| P22b-07 | Inner non-convergence silent | WARN plus `eb.unconv_dT` | Case A log |
| P22b-09 | EQ-V09 not coded | `vacuum_check` added (Base, Alt-1) | TS-P23-04 |
| P22b-10 / 11 / 12 | Missing flag; status masking; naming | Regime flag; Alt-2-only warning; `eb.E_del` | TS-P23-06/05/07 |
| P22b-02 / 03, D22-02 | Register and overlay wrong | Register corrected (EQ-T00 added; EQ-T01–T04 not implemented); friction text corrected. The +0.12 % difference was a pipe-ID rounding in the P22a script. | V-22.01/30/32 |

Two test or driver errors from my side are recorded in the matrix:
- **TS-P23-05.** The test first failed because Octave does not update `lastwarn` for a disabled warning. The test was corrected.
- **CT-09, first fix attempt.** It reached S4 only at 83.6 s, which led to the IL-07 HOLD action.

## Key findings for the gate (your decisions)

1. **IL-07 change (OI-87).** Approve "trip pump + user backup + HOLD" on FALL-201/PALL-201, and FALL-201 for Base at 1.9 kg/s. Without this change, CT-09 cannot reach a safe state within 20 s.
2. **Vacuum on cool-down (OI-86, new and high).** With the N₂ supply lost and the store closed and cooled to 2 °C:
   - Base reaches about **0.62 bar(a)**;
   - Alt-1 reaches about **0.16 bar(a)**.

   Choose N₂ backup and reliability, vacuum relief (Alt-1 per API 2000), or an external-pressure rating.
3. **Heat loss (OI-88 / Validation §3.2).**
   - Applied to the Sandia tank, the engine underpredicts by about ×2.4–3.5.
   - With a ×2.1–3.5 multiplier, the Base daily loss is 4.1–6.8 %/day, and the 2 %/day target is missed in 100 % of samples.
   - Decide: (a) adopt a multiplier band of about 2–3.5 and resize the insulation, (b) revise the loss target, or (c) commission measured data. Also decide whether to keep U-30 at ×1–3 (not changed in `Uncertainty.csv` pending your decision).
4. **Storage model.** f_use is an input in every case because the engine is a two-zone model. Accept this for the report, or request a 1-D stratification model (EQ-T03) as future work.
5. **Economics are unchanged.** M-1 LCOH P50: Base 9.41, Alt-1 7.72, Alt-2 4.06 INR/kWh_th. Alt-2 is cheapest in every sample.

## Files

**Code and tests:**
- `05_matlab/src/` (changed files listed above);
- `tests/test_p23.m`;
- `tools/make_control_config.py`;
- `config/control_config.json`;
- `patches/P23b_applied.diff` (`P23_fixes.patch` is marked superseded).

**V&V documents:**
- `06_tests/Validation_Report.md`;
- `00_admin/Limitations.md`;
- `06_tests/Verification_Matrix.csv` (53 rows: 45 PASS, 1 FAIL [heat-loss validation], 5 NOT RUN, 2 N/A);
- `06_tests/Defect_List.csv`.

**Validation and logs:**
- `06_tests/validation/` (Sandia engine run, property tables, M-1 summary and PRCC, loss-multiplier variant);
- `06_tests/logs/P23b_*`.

**Registers and admin:**
- `01_registers/Equation_Register.csv`, `Equation_Register_P23_status.csv`, `Open_Issues.csv`, `Alarm_Interlock_Register.csv`, `Cause_Effect_Matrix.csv`;
- `00_admin/Change_Log.md`.

**Not updated in P23b:** the 686-row `RTM.csv` and `RTM_Final_P26.csv`. Update them after the gate: A§13/14 now PASS (CT-09).
