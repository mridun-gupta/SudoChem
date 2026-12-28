# ENERGY-025 — P22 Independent Verification Report (Rev B)

| Item | Value |
|---|---|
| Phase / prompt | Phase 4, P22. Verification only, not validation. |
| Revision | **Rev B (P22b), 2026-11-25.** Supersedes Rev A (P22a), which had only the Project copy of the code and could not run the engine. Rev A is kept in `06_tests/archive_P22a/`. |
| Code verified | The full original-workspace tree `05_matlab/` (104 `.m` files in `src/`). SHA-256 of every audited file: `06_tests/audit/P22b_src_sha256.txt`. |
| Runtime | GNU Octave 8.4.0 (engine and tests); Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, CoolProp 8.0.0 (independent scripts). **MATLAB: not available, NOT RUN.** |
| Earlier claims used? | No. Every PASS below rests on a run executed and observed in this session, or on a file read in this session (SR-9). |
| Overall verdict | **Verification largely passes, with one high-severity control defect.** The equations reproduce the frozen benchmarks in all four cases: 222/222 full-chain regression rows, plus independent recomputation for Cases A and B. The suite gives 155/157 PASS. The one failure is CT-09 (pump protection), now with a root cause. The audit found that the registered stratification and thermocline models are not what the code implements. |

## 1 What was executed

| Run | Command | Result | Evidence |
|---|---|---|---|
| Full test suite | `run_tests('all')` (Octave) | **157 tests: 155 PASS, 1 FAIL (CT-09), 1 NOT RUN (GT-01, MATLAB-only)**, 2956 s | `logs/P22b_run_tests_all_20261125_110936.log`, `logs/20261125_110937_summary.csv`, `_summary_by_category.csv` |
| Case A (Base) | `main('A')` | COMPLETE_WITH_WARNINGS; validation_checks 60/60 PASS | `05_matlab/outputs/20261125_111009_A_379e86d7/`, `logs/P22b_cases_ABC_20261125_110936.log` |
| Case B (Alt-1) | `main('B')` | COMPLETE_WITH_WARNINGS; 64/64 PASS | `outputs/20261125_111222_B_ac4a08d5/`, `logs/P22b_cases_BC_20261125_110936.log` |
| Case C (Alt-1 boundary) | `main('C')` | COMPLETE_WITH_WARNINGS; 64/64 PASS | `outputs/20261125_112045_C_19f65f83/` |
| Independent script (new) | `python3 -I indep_p22b.py <A> <B> <C>` | 64 checks: 49 PASS, 0 FAIL, 15 INFO | `independent/indep_p22b_results.csv`, `logs/P22b_indep_p22b_20261125_110936.log` |
| Independent script (P22a) | `python3 -I indep_caseA.py` (rerun) | 60 checks: 58 PASS, 0 FAIL, 2 INFO | `logs/P22b_rerun_indep_caseA_20261125_110936.log` |
| Engine-output trends | `python3 -I p22b_engine_trends.py <A>` | 7/7 PASS | `independent/p22b_engine_trends.csv` |
| KPI regression | `python3 -I p22b_regression_kpi.py <A> <B> <C>` | 33/33 PASS | `independent/p22b_regression_kpi.csv` |

Notes on the runs:
- **Run warnings.** The only warning in each case is the concrete-cₚ extrapolation message. It is raised even in cases that contain no concrete (P22b-11).
- **Driver error.** My first case-driver script asked for a non-existent field (`meta.out_dir`) after Case A had finished. Cases B and C were relaunched with `meta.run_dir`. This was a driver error, not an engine error.

## 2 Equation audit (instruction 1)

**Method.** Every one of the 96 register rows was mapped to `file:line` in `05_matlab/src`. Untagged equations were found by reading the code; tagged ones by `grep`. Each implementation was compared with the register text. Table: `06_tests/audit/P22b_Equation_Audit.csv`.

| Verdict | Rows |
|---|---|
| Consistent, line-referenced and read | 74 |
| Deviation | 4 (EQ-T01, EQ-T03, EQ-T04, EQ-V06) |
| Not implemented in code | 5 (EQ-S03, EQ-V09, EQ-T02, EQ-C02, EQ-U05) |
| Not applicable | 2 (EQ-S05 PCM; EQ-E07 superseded by the EOS form, as the register allows) |
| Tag located, body not reviewed line by line | 11 (EQ-A5.2a, A8.15, S04, V07, V08, E02, E06, B01, B02, B03, U01) |

The 11 unreviewed rows are exercised numerically by the closure and regression checks (§4), but they were **not** read line by line.

**Main findings:**

1. **Storage models (P22b-02).** `+cycle/build.m:2-5,14` implements **two well-mixed zones** with a zone approach δ.
   - EQ-T01 (Schumann thermocline PDE), EQ-T02 (Wakao–Kaguei h_v) and EQ-T03 (1-D multi-node stratified tank) are **not implemented**; EQ-T04 does not match its register row either.
   - The P23 status overlay calls them IMPLEMENTED. That is wrong.
   - This is why f_use is an input (Limitations §1).
2. **Friction route (P22b-03).** `+hydraulics/friction.m:8-10` uses 64/Re below 2300, Churchill (flagged) for 2300–4000, and Colebrook (Newton, |Δx| < 1e-12) at 4000 and above. Haaland is used as the check value.
   - This matches the **original** register exactly.
   - P22a's D22-05 closure, the P23 overlay and `Case_A_inputs.json:206` all say "Churchill all-regime". **They are wrong.**
   - So the +0.12 % line-friction difference of the independent script is not a correlation difference.
3. **Hydraulics.**
   - Δp is assembled as fric + equip + static (`+hydraulics/circuit.m:108`). Vessel internal pressure stays separate (`+vessel/size_storage.m:41`), as SR-4 requires.
   - Ergun form (`circuit.m:131-134`) and 3-K fittings (`kfit.m:10`) are correct.
   - The Alt-2 tube register (`circuit.m:140`) uses Colebrook in the 2300–4000 range without the transitional flag (P22b-10).
4. **E-201.** Gnielinski with Petukhov f, and tube ΔP with the 4-per-pass return loss (`+hx/tube_side.m:6-9`), are correct.
   - Kern shell side (`+hx/shell_side.m:6-12`): the Dₑ constant 0.907 is the exact triangular-pitch derivation, so it is correct (some texts print 0.917). The wall-viscosity correction is omitted.
5. **Entropy/exergy.** `entropy_exergy.m:67,71` implements EQ-A5.4, with heat loss entering at +Q/T_a. The Gouy–Stodola total (`:113`) is checked against the exergy balance (`:100,115`). The second-law guard is at `:106-108`.
6. **Gaps and robustness.**
   - D22-04 (fixed 2 passes, `main.m:129,146`), D22-06 (`equipment_sizing.m:235-236`) and D22-08 (`equipment_sizing.m:136`) are **confirmed** at those lines.
   - EQ-V09 (cool-down vacuum check) has no implementation (P22b-09).

## 3 Independent recomputation (instruction 2)

**`indep_p22b.py` was written in this session from the equations and input data only.** No MATLAB code was translated.

| Block | Compared with | Result |
|---|---|---|
| E-201 Case A tube side, from datasheet geometry only (Colebrook-smooth f, Gnielinski) | Engine datasheet | ΔP 41.46 vs 41.41 kPa (+0.11 %). Re 89 986 vs 89 648. Area exact. Q = U·A_req·F·LMTD = 2.006 vs 2.002 MW. **This closes the P22a gap "E-201 ΔP used as an input".** |
| Alt-1 capacity, bed, tank (B and C) | Benchmarks | E_nom 24.128 MWh, e_v 90.31 kWh/m³, V_bed 280.54 m³, D 7 m, H_bed 7.290 m, H_shell 9.169 m, filler 526.0 t, oil 99.28 t, ΔV 14.60 m³, bearing 164.3 kPa. All within tolerance. |
| Alt-1 P-201 circuit (B), own sizing rule and Ergun | Benchmarks | Friction 17.227 vs 17.231 kPa. Static 3.924 kPa. Δp normal 60.889 vs 60.893 kPa. Δp max 92.388 vs 92.394 kPa. H_r 11.338 m. P_shaft 1.459 kW. Motor 2.2 kW. Velocities match. |
| Alt-1 E-201 oil-side ΔP | Engine KPI (Case B) | Implied 27.885 vs 27.884 kPa |
| Closures on engine outputs (A/B/C) | Engine tables | See the table below |

| Closure check | A | B | C |
|---|---|---|---|
| Storage-CV mass residual (%) | 3.4e-10 | −2.4e-11 | −2.7e-11 |
| Σ Ė_D by source = total | Yes | Yes | Yes |
| All Ė_D sources ≥ 0 | Yes | Yes | Yes |
| η_rt arithmetic | Exact | Exact | Exact |
| η_rt vs benchmark | PASS | PASS | PASS |
| LCOH re-derived | ≤ 1e-4 | ≤ 1e-4 | ≤ 1e-4 |

**Also re-executed:**
- **`indep_caseA.py`** (P22a independent script) gives 58/58 PASS. It covers:
  - capacity and mass;
  - vessel;
  - ΔP, pump and NPSH;
  - heat loss (+3.8 % on the total, D22-11);
  - Ṡ_gen/Ė_D screening;
  - CAPEX/OPEX/LCOH.
- **Fresh-run KPI regression** against `expected_outputs.csv` gives 33/33 PASS.

**Not independent for B/C:** heat loss, cycle energies, and exergy by source. Case D was checked by engine regression only.

## 4 Checks (instruction 4)

| Check | Status | Evidence |
|---|---|---|
| Dimensional consistency and unit conversions | PASS | V-22.11 (unit tests 27/27; independent rows in SI) |
| Mass closure | PASS (Alt-1/2 caveat P22b-08) | V-22.12 |
| Energy closure | PASS | V-22.13 (≤ 1.5e-8) |
| Entropy/exergy consistency | PASS | V-22.14/15 |
| ΔP and pump power | PASS | V-22.07/08/33 |
| Vessel volume | PASS | V-22.04/05 |
| Limiting cases | PASS | V-22.17 (5 independent + LT 18/18) |
| Trend: ΔP ∝ Q^n | PASS | V-22.18 (engine n = 1.989) |
| Trend: loss ↓ with insulation | PASS | V-22.19 (engine 86.8 → 10.1 kW over 0.05–0.50 m) |
| Trend: cool-down faster at low ambient | PASS | V-22.20 (engine 0.0450 > 0.0415 K/h) |
| Solver convergence | **FAIL** (code level) | V-22.24 |
| Sensitivity reproducibility | PASS | V-22.25 (TS-RNG-01, TS-LHS-01, TS-M1-01) |
| Start-up/shutdown logic | **FAIL** | V-22.26 (CT-09) |
| Sensor, actuator, utility and comms failures | **FAIL** | V-22.27: 133/137 criteria |
| Regression | PASS | V-22.28: 222/222 full-chain rows A–D; 33/33 KPI rows |

**Solver convergence (V-22.24).**
- Cyclic steady state is enforced (`+cycle/solve.m:37-45`).
- The E-201 fixed point is not enforced in code. Its observed change between passes is only 0.021, 0.0027 and 0.0028 Pa for A, B and C.
- In Case A, 17 of 1,440 inner steps hit the iteration cap: the temperature residual is 0 K and the 1e-8 kg mass tolerance is unmet. They are reported as "converged" (P22b-07).

**CT-09 root cause (P22b-01).** At 20 % demand with FV-401 stuck closed, FT-201 is 1.54 kg/s. That stays above the FALL-201 trip set point of 1.5 kg/s, so nothing trips. In addition:
- IL-07's only C&E action is "Open FV-401", which cannot help when FV-401 is the failed valve;
- CT-09 expects a pump trip that the C&E matrix does not contain.

The pump keeps running below its 2.3 kg/s minimum continuous flow with only an alarm.

## 5 Verification vs validation

Everything above is **verification**: the code solves the stated equations, consistently, and reproduces the frozen benchmarks. It says nothing about physical accuracy.
- Heat loss is not validated (V-23.02 FAIL, carried over from P23).
- The two-zone storage model with an assumed f_use has never been compared with measured profiles.

## 6 Limitations of this verification

- One verifier.
- Octave only: MATLAB behaviour and the GUI (GT-01) are unverified.
- 11 equation bodies were not read line by line.
- B/C heat loss and the cycle model were not independently recomputed.
- k_ins and E-201 geometry are shared inputs.
- CALC-14 line items C2–C13 were not re-derived.
- Line numbers refer to the source files whose hashes are in `P22b_src_sha256.txt`.

**Deliverables:**
- `06_tests/Verification_Matrix.csv` (43 rows: 30 PASS, 10 FAIL, 2 NOT RUN, 1 N/A);
- `06_tests/Defect_List.csv`;
- `06_tests/audit/`;
- `06_tests/independent/indep_p22b.py`, `p22b_engine_trends.py`, `p22b_regression_kpi.py` and their CSVs;
- `06_tests/logs/P22b_*`;
- `00_admin/HANDOFF_P22.md`.
