# HANDOFF P16 — Phase 2 audit and benchmark freeze

| Item | Value |
|---|---|
| Prompt | P16 |
| Date | 2026-11-22 |
| Status | Complete. Acceptance check 7/7 PASS (`00_admin/P16_acceptance_check.txt`). |
| Gate | ⛔ **Phase 2 review before coding.** P17 (MATLAB environment and architecture) does not start until this gate is answered. |
| Decisions carried in | P15 defaults applied (D-15.1 keep 375/400 mm; D-15.2 loss target at mean ambient; D-15.3 fix set points in P16). P13/P14 defaults still apply. |

## 1. Deliverables

| File | Content |
|---|---|
| `00_admin/Phase2_Audit.md` | 21 automated consistency checks; 7 inconsistencies with resolutions; superseded values; benchmark summary; limiting cases; Phase 2 acceptance summary (13 activities); rule on frozen values |
| `06_tests/Benchmark_Cases/Case_A_inputs.json` … `Case_D_inputs.json` | Complete input sets: design basis, property sources, CALC-07 geometry, insulation, line list with parallel branches, hydraulic parameters, 67 cost inputs (low/base/high), boundary modifiers |
| `06_tests/Benchmark_Cases/expected_outputs.csv` | 222 frozen outputs with tolerance type and value, calculation reference and source field |
| `06_tests/Benchmark_Cases/Limiting_Cases.csv` | 18 limiting-case unit tests: 15 executed in Python (all PASS), 3 specified for MATLAB only |
| `06_tests/Benchmark_Cases/README.md` | Comparison rule and verification-vs-validation statement |
| `03_calcs/p16_audit.py`, `p16_docs.py`, `pipe_lengths.py` | Audit, freeze and documentation scripts; single pipe-length basis |
| `03_calcs/P16_audit_results.json`, `P16_superseded_values.json`, `pre_P16/` | Machine-readable audit results; pre-P16 copies of the changed result files and engines |
| Rerun outputs | CALC-10, 11, 13, 14 (xlsx rebuilt, 0 errors in 559 formulas) and 15 result files, md reports and datasheets |

## 2. Benchmark cases

| Case | Definition | Outputs |
|---|---|---|
| A | Base at design conditions | 63 |
| B | Alt-1 (T66 thermocline) at design conditions | 67 |
| C | Boundary: Alt-1 at 2 °C ambient (cold-day cycle), turndown 0.30 and 60 °C cold restart (maximum viscosity; laminar/transitional flow at turndown), personnel check at 49 °C calm | 33 |
| D | Alt-2 (concrete modules) at design conditions | 59 |

**Frozen headline values (LF 1.02 / LF_cal 0.299):**

| Quantity | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| E_nom (MWh_th) | 18.41 | 24.13 | 22.16 |
| η_rt | 0.9624 | 0.9813 | 0.9796 |
| Ex_D per cycle (kWh) | 676.9 | 1 745.1 | 1 853.9 |
| P-201 Δp, normal (kPa) | 91.5 | 60.9 | 77.1 |
| Pumping energy (kWh_e/cycle) | 12.14 | 58.58 | 8.60 |
| FCI (₹ Cr) | 40.92 / 14.66 | 25.98 / 17.11 | 16.26 / 6.96 |
| LCOH (₹/kWh_th) | 12.20 / 4.47 | 8.01 / 5.40 | 4.92 / 2.19 |

## 3. Inconsistencies found

All 21 checks end CONSISTENT (15) or FIXED (6); none are open.

- **INC-01: pump Δp basis.** CALC-10 through CALC-15 still used the 0.5 bar HX allowance after CALC-11 had computed the HX ΔP. CALC-10 was rerun and the chain repeated.
- **INC-02: LAH-101 (DR-73) retracted.** The CALC-10 peak level is 93.9 %, below LAH 95 %. No change.
- **INC-03: FAL-201 / FIC-401.** The set points are now case-specific: 2.3 kg/s for the base, 1.9 kg/s for the Alt cases.
- **INC-04: pipe lengths.** There is now a single basis: Σ L·n, with R-401 at n = 1. Cost, insulation and tracing use 240/146/150 m. DR-71 is closed.
- **INC-05: T66 inventory basis.** CALC-14 is aligned to the CALC-10 basis (volumes at 160 °C).
- **INC-06: superseded handoff values.** Listed in Phase2_Audit §4; the dated handoffs are not rewritten.
- **INC-07: pump rated point.** CALC-11 now uses the exact rated point and the correct Alt-2 suction density. The Alt motors stay at 3.0 kW because the 60 °C cold restart needs 2.33 kW against the 2.2 kW frame.

**Effect of the fixes:** LCOH moves by at most 0.69 %. The ranking and the P15 conclusions are unchanged.

**One P15 figure corrected:** the Alt-1 NPSH margin is 7.3 m, not 3.5 m.

## 4. Verification evidence

- **V-16.01:** audit 0 OPEN (PASS).
- **V-16.02:** limiting cases 15/15 executed PASS (PASS).
- **V-16.03:** 4 cases frozen (PASS).
- **V-16.04:** independent checks rerun (PASS). CALC-13 7/7, CALC-14 144/144 lines and hand checks, P15 7/7; the CALC-10 pattern is unchanged.
- **V-16.05:** MATLAB reproduction is NOT RUN; that is P19–P22.

Two limiting cases were reformulated after their first run. Both were test-specification errors, not code defects:
- **LT-02:** a thick but finite layer is not a valid limit for a cylinder.
- **LT-11:** at T_i = T_a the roof still loses heat by sky radiation.

## 5. Register updates

| Register | Entries |
|---|---|
| Assumptions | A-168…A-170 |
| Risk | R-35 |
| Open_Issues | OI-59 and OI-61 closed; OI-34 and OI-57 notes; new OI-62, OI-63 |
| Verification | V-16.01…V-16.05 |
| Calc_Register | CALC-06 corrected to DONE (draft); CALC-16.1 DONE (frozen); new CALC-16.2 |
| Discrepancy | DR-71, DR-73, DR-75 closed; DR-65 note; new DR-76…DR-78 |
| RTM | 394 Phase 2 rows annotated "P16: Phase 2 deliverable frozen; verification pending (…)" |
| Alarm, Loop, Control_Philosophy | INC-03 |
| Change_Log, Phase_Handoff_Index | Updated |

RTM statuses stay IN PROGRESS, because the RTM's own verification method for these rows is in P22/P26. Pre-P16 copies of the registers are kept as `*_pre_P16.*`.

## 6. Phase 2 acceptance summary

Twelve of the 13 Phase 2 activities are complete, as drafts with verification evidence. The thirteenth, sensitivity and scenario analysis, has its plan done and preliminary runs; the full runs are the P20 MATLAB deliverable by design.

Items carried into Phase 3:
- Relief sizing (OI-41).
- Regulatory determinations (OI-46).
- 1-D thermocline model (OI-36).
- Location factor (OI-54).
- MATLAB environment (OI-17).
- Distributor design (OI-35).
- Unanswered Phase 1/2 decisions.

## 7. ⛔ Gate — decisions requested before coding

| ID | Question | Default if not answered |
|---|---|---|
| G-1 | Approve the frozen Phase 2 set and benchmark Cases A–D as the MATLAB reference | Approve |
| G-2 | MATLAB environment and GUI approach (OI-17, DR-02): App Designer `.mlapp` or programmatic `uifigure` in `.m` files; Optimization Toolbox available? | Programmatic `uifigure`; no toolbox assumed (grid + fminsearch) |
| G-3 | Property library in MATLAB (R-35): SRC-03 tables + XSteam (IF97), or a CoolProp bridge | SRC-03 tables + IF97 |
| D-16.1 | Keep the installed Alt P-201 motors at 3.0 kW (cold restart governs) | Keep |
| — | Still open from earlier gates: base case/application (OI-01/02), T_ret (OI-03), pressurisation concept (OI-29), Alt tank design basis (OI-26), location factor (OI-54) | Provisional choices stay as documented |

**Handoff to P17:** the benchmark set in `06_tests/Benchmark_Cases/` and the module mapping in each expected output's `Calc_ref` column.
