# Phase 2 Audit — consistency, freeze and acceptance (ENERGY-025, P16)

| Item | Value |
|---|---|
| Prompt | P16 |
| Date | 2026-11-22 |
| Scripts | `03_calcs/p16_audit.py` (checks, benchmark freeze, limiting cases) → `P16_audit_results.json`; `03_calcs/p16_docs.py` (this document, registers) |
| Scope | All `03_calcs` outputs (CALC-07…CALC-15), registers, datasheets, drawings, handoffs P05–P15 |
| Status | Phase 2 calculation set **frozen** at the values in `06_tests/Benchmark_Cases/expected_outputs.csv`. ⛔ Gate: Phase 2 review before coding. |

## 1. Method

The audit is automated so it can be rerun after any change:
1. Each check reads the values from the result files, registers, datasheets and engine sources directly. No values are typed in by hand.
2. Every inconsistency found was traced to its origin, fixed at the source, and the affected calculation chain was rerun.
3. The independent checks of the affected calculations were rerun.
4. The audit was repeated until every check reports CONSISTENT or FIXED.

Status meanings:
- **CONSISTENT** — no issue found.
- **FIXED** — an inconsistency was found and corrected in P16.
- **OPEN** — not resolved, and listed as an open issue.

## 2. Consistency checks

| ID | Area | Check | Status | Evidence | INC |
|---|---|---|---|---|---|
| AC-01 | Design basis | E_use = DBP-03 × DBP-04 (16 MWh_th), mean ambient = DBP-28 and charge supply T_hot…T_hot+10 K (DBP-13/15) in every CALC-10 design run | **CONSISTENT** | 9/9 values agree |  |
| AC-02 | Design basis | Ambient min/mean/max and wind in CALC-08 = DBP-27…30 | **CONSISTENT** | AMB {'min': 2.0, 'mean': 27.0, 'max': 46.0}, wind 5.0 |  |
| AC-03 | Design basis | Dead state T₀/P₀ = DBP-31 in CALC-10 (entropy/exergy) | **CONSISTENT** | T₀ 298.15 K, P₀ 101.325 kPa |  |
| AC-04 | Design basis | Cycles per year 300 (DBP-17) in CALC-13 and CALC-14 | **CONSISTENT** | NCYC = 300 for all cases |  |
| AC-05 | Properties | Therminol 66 ρ, cₚ, μ nodes identical in calc07, calc09, calc10_props, calc11 (all SRC-03) | **CONSISTENT** | 40/40 node comparisons equal |  |
| AC-06 | Properties | Water properties from CoolProp IAPWS-95 in every engine (no second water library in the calculation engines) | **CONSISTENT** | CoolProp "Water" only (iapws library used only in independent checks, by design) |  |
| AC-07 | Geometry | TK-101 D, volume in datasheet and steel mass in CALC-14 trace to CALC-07 | **CONSISTENT** | D 3.2 m; MV 34.73 t/vessel vs steel/4 34.73 t (shell+heads only) |  |
| AC-08 | Insulation | Selected thickness (CALC-08) = CALC-10 cycle model = storage-vessel datasheets | **CONSISTENT** | CALC-10 3/3, datasheets 3/3 |  |
| AC-09 | Hydraulics | Line NPS identical in Line_List.csv, CALC-09 results and the CALC-09 network | **CONSISTENT** | all lines |  |
| AC-10 | Hydraulics / cost | One pipe-length basis: CALC-10 heat-loss lines = Σ L·n excl. R-401; CALC-13 and CALC-14 quantities = Σ L·n incl. R-401 | **FIXED** | physical [240.0, 146.0, 150.0] m; CALC-10 [225.0, 131.0, 135.0] m | INC-04 |
| AC-11 | Hydraulics | P-201 Δp: consistent engine (CALC-09 network + CALC-11 HX-D ΔP) = CALC-11 pump_update = CALC-10 cycle model input | **FIXED** | Base 91.465 kPa; Alt-1 60.893 kPa; Alt-2 77.084 kPa | INC-01 |
| AC-12 | Equipment | P-201 head in datasheets and motor kW in CALC-14 = CALC-11 pump update | **CONSISTENT** | datasheet heads True, motors True |  |
| AC-21 | Equipment | P-201 rated shaft power in CALC-11 = consistent engine; installed motors = IEC ≥ SF × max(design, cold-restart) rated power | **FIXED** | Base 2.711 kW → motor 4.0 kW; Alt-1 1.460 kW → motor 3.0 kW; Alt-2 1.882 kW → motor 3.0 kW | INC-07 |
| AC-13 | Flows | Design flows CALC-09 = hydraulic engine; FAH-101 11.4 kg/s = 1.25 × base design charge flow | **CONSISTENT** | base charge 9.098 kg/s (design, with A-087 basis) vs CALC-10 cycle-average 8.864 kg/s — different quantities by definition (design rating vs simulated average), not an inconsistency |  |
| AC-14 | Control | Alarm set points consistent with design values (LAH between highest simulated level + deadband and design fill limit; FAL-201 case-specific; TAHH-101 = T_sat at PALL; PAHH below PSV set) | **FIXED** | 7/7; highest simulated level 93.9 %, LAH 95.0 % | INC-03 |
| AC-15 | Utilities / cost | CALC-14 electricity quantities = CALC-13 annual totals | **CONSISTENT** | live link |  |
| AC-16 | Inventory / cost | T66 inventory mass identical in CALC-10 and CALC-14 (volume at T_cold 160 °C) | **FIXED** | Alt-1 102.020 t, Alt-2 5.768 t | INC-05 |
| AC-17 | Reporting | CALC-15 KPI table equals the rerun CALC-10/11/14 values | **CONSISTENT** | after rerun |  |
| AC-18 | Tags | Every equipment tag in the CALC-14 equipment list exists in Equipment_Register.csv | **CONSISTENT** | 0 missing |  |
| AC-19 | Drawings | Drawing tags vs registers (P11 check file; drawings not changed since P11) | **CONSISTENT** | OVERALL: PASS |  |
| AC-20 | Documents | Handoff records P10–P15 quote pre-P16 pump energy / ΔP / LCOH values | **FIXED** | Handoffs are dated records and are not rewritten; HANDOFF_P16 and Change_Log list the superseded values | INC-06 |

**Result: 15 CONSISTENT, 6 FIXED, 0 OPEN.**

## 3. Inconsistencies found and how they were resolved

| INC | Finding | Resolution | Files changed | Register |
|---|---|---|---|---|
| INC-01 | Pump Δp basis. CALC-11 computed the HX-D storage-side ΔP (41.4 / 27.9 / 25.7 kPa) and updated the P-201 heads, but CALC-10 still used the A-088 allowance of 50 kPa. As a result, CALC-10 pumping energy, CALC-13 electricity, CALC-14 OPEX, the CALC-15 KPI table and the DS P-201 energy line were all on the old basis. | CALC-10 now reads the CALC-11 pump Δp. The chain was rerun: CALC-10 → CALC-11 (converged; Δp unchanged, E-701 changed in the 4th significant figure) → CALC-13 → CALC-14 → CALC-15. Independent checks were rerun (CALC-13 hand literal updated 13.28 → 12.14 kWh/day). | calc10_engine.py; CALC-10/11/13/14/15 results and md; DS_Base_P-201A-B; CALC13_independent.py | DR-76 |
| INC-02 | LAH-101 = 95 % was flagged in P15 (DR-73) as equal to the normal maximum level. | **Retracted.** The 95 % figure is the CALC-07 design fill limit. The CALC-10 cycle simulation peaks at 93.9 %, so LAH sits 1.1 % above the highest normal level. No change. | Operating_Window_Draft.md note 1 | DR-73 (retracted), OI-59 closed |
| INC-03 | FAL-201 and the FIC-401 minimum-flow set point were 2.3 kg/s for every case. That is 0.30 × the base flow; for the Alt cases the alarm would stand inside the turndown band. | Set points made case-specific: Base 2.3 kg/s, Alt 1.9 kg/s (0.30 × design flow). | Alarm_Interlock_Register.csv, Loop_Register.csv, Control_Philosophy.md | DR-75 closed, OI-61 closed |
| INC-04 | Pipe lengths. Line_List gives one branch per line, and the base L-102/L-103 have n = 4 parallel branches. CALC-14 split the single-branch sums by NPS and rescaled them to 225/131/135 m, which under-counted base NPS 2 by 51 m and left R-401 out of the Alt totals. CALC-11 tracing and CALC-13 insulation also used 131/135 m. | New `pipe_lengths.py` gives one basis: physical length = Σ L·n. R-401 has n = 1, because its "flow share" is a flow fraction, not a branch count. CALC-10 heat loss excludes R-401 (no flow; A-168). CALC-11, CALC-13 and CALC-14 use physical lengths incl. R-401 (240/146/150 m). | pipe_lengths.py; calc11_engine.py; calc13_engine.py; calc14_model.py | DR-71 closed |
| INC-05 | T66 inventory mass. CALC-14 converted the Alt-1 external 3 m³ and the Alt-2 loop volume at 1 005 kg/m³ (25 °C). CALC-10 uses ρ(160 °C) = 914 kg/m³. | CALC-14 aligned to the CALC-10 operating-inventory basis (volumes at T_cold). Independent cost check literal updated. | calc14_model.py; CALC14_workbook_vs_model.py | DR-77 |
| INC-06 | Handoffs P10–P15 quote values that P16 superseded. | Handoffs are dated records and are not rewritten. Superseded values are listed in §4 and in Change_Log. | — | — |
| INC-07 | Pump rated point. CALC-11 scaled the whole normal Δp, including the static head, by 1.25² for the rated point, and used ρ(150 °C) for the Alt-2 suction. The hydraulic basis is 160 °C (Line_List). | Rated point now uses the CALC-09 Δp at 1.25 × flow with the HX term replaced, and ρ at the CALC-09 suction temperature. It matches the consistent engine to < 0.1 %. Alt motors stay at 3.0 kW: the design rule alone gives 2.2 kW, but the 60 °C cold restart needs SF × 2.02 = 2.33 kW (Case C). Default D-16.1. | calc11_engine.py; DS P-201 (3); CALC-11 md | DR-78 |

After the fixes the independent checks were rerun:
- CALC-10: unchanged pass pattern (2 first-pass items FAIL by design, as recorded in P10).
- CALC-13: 7/7 PASS.
- CALC-14: workbook = model, 144/144 lines; hand checks PASS; 0 formula errors in 559 formulas.
- P15 acceptance: 7/7 PASS.

## 4. Values superseded by P16 (pre-P16 → frozen)

| Quantity | Unit | Base | Alt-1 | Alt-2 |
|---|---|---|---|---|
| Pumping energy per cycle W_el | kWh_e | 13.28 → **12.14** | 61.32 → **58.58** | 11.31 → **8.60** |
| Exergy destruction per cycle | kWh | 677.7 → **676.9** | 1,747.1 → **1,745.1** | 1,855.8 → **1,853.9** |
| Round-trip efficiency η_rt | – | 0.9625 → **0.9624** | 0.9814 → **0.9813** | 0.9797 → **0.9796** |
| Discharge-circuit Δp (KPI) | kPa | 100.1 → **91.5** | 83.0 → **60.9** | 101.3 → **77.1** |
| Minimum NPSH margin | m | 197.8 → **199.3** | 3.5 → **7.3** | 11.0 (unchanged) |
| Annual electricity | MWh/yr | 25.87 → **25.53** | 34.30 → **33.49** | 18.64 → **17.84** |
| Grid CO₂ | t/yr | 17.46 → **17.23** | 23.15 → **22.61** | 12.58 → **12.04** |
| FCI (LF 1.02) | ₹ Cr | 40.925 → **40.918** | 25.992 → **25.977** | 16.305 → **16.257** |
| FCI (LF_cal) | ₹ Cr | 14.665 → **14.657** | 17.128 → **17.113** | 7.012 → **6.964** |
| OPEX (LF 1.02) | ₹ lakh/yr | 105.64 → **105.59** | 79.00 → **78.92** | 45.40 → **45.24** |
| LCOH (LF 1.02) | ₹/kWh_th | 12.204 → **12.201** | 8.012 → **8.006** | 4.935 → **4.920** |
| LCOH (LF_cal) | ₹/kWh_th | 4.477 → **4.475** | 5.404 → **5.398** | 2.201 → **2.185** |
| P-201 rated shaft power (CALC-11) | kW | 2.753 → **2.711** | 1.503 → **1.460** | 1.890 → **1.882** |
| Pipe length used for cost/insulation/tracing | m | 225 → **240** | 131 → **146** | 135 → **150** |
| T66 inventory in CALC-14 | t | 0.000 (unchanged) | 102.293 → **102.020** | 6.342 → **5.768** |

The changes are small: LCOH moves by at most 0.69 % (Alt-2, LCOH (LF_cal)). The case ranking and every P15 conclusion are unchanged.

Two P15 statements are corrected:
- DR-73 is retracted.
- The Alt-1 NPSH margin is 7.3 m, not 3.5 m. The earlier figure carried the 50 kPa HX allowance upstream of the pump.

## 5. Benchmark cases (frozen)

Files are in `06_tests/Benchmark_Cases/`:
- `Case_A|B|C|D_inputs.json` — complete input sets: design basis, property sources, CALC-07 geometry, insulation, line list with parallel branches, hydraulic parameters, all 67 cost inputs with low/base/high, and boundary modifiers.
- `expected_outputs.csv` — frozen outputs with tolerance type, tolerance, calculation reference and source field.
- `Limiting_Cases.csv` — limiting-case unit tests.
- `README.md`

| Case | Definition | Expected outputs |
|---|---|---|
| A | Base at design conditions | 63 |
| B | Alt-1 (alternative technology) at design conditions | 67 |
| C | Boundary: Alt-1 at design-minimum ambient 2 °C (CALC-10 cold-day cycle), turndown 0.30 and maximum viscosity (60 °C cold restart), personnel check at 49 °C calm | 33 |
| D | Alt-2 at design conditions (second alternative) | 59 |

Total: **222** frozen outputs.

Outputs per case:
- Stored energy, mass, tank volumes and dimensions.
- Heat loss.
- ΔP per circuit (charge and discharge).
- Pump head, power, motor and NPSHa.
- Mass and energy balance residuals.
- S_gen, Ex_D and the Gouy–Stodola residual.
- Utilities.
- CAPEX, OPEX and LCOH at both location factors.
- KPIs.

**Tolerance policy:**
- Direct algebraic and property quantities: rel 0.1–0.2 %.
- Iterative heat-loss and hydraulic quantities: rel 0.5–1 %.
- Cycle-model energy and exergy quantities: rel 0.5–2 % (time stepping).
- Efficiencies: abs 0.002–0.005.
- Residuals: absolute limits (ε_m ≤ 0.01 %; energy residual ≤ 0.1 % of E_ch; Gouy–Stodola ≤ 1e-3).
- Discrete selections (counts, IEC motor, NPS): exact.
- Cost: rel 0.1 % (deterministic).

If MATLAB uses XSteam (IAPWS-IF97) instead of CoolProp (IAPWS-95), the property differences stay below 0.05 % over 140–230 °C, inside these tolerances (R-35).

### 5.1 Limiting-case unit tests

| ID | Test | Expected | Python | Result |
|---|---|---|---|---|
| LT-01 | Zero flow → zero friction and minor loss (static term unchanged) | ΔP_f + ΔP_m = 0; ΔP_z = ρgΔz | ΔP_f+ΔP_m = 6.06e-12 Pa; ΔP_z = -89241.1 Pa | PASS |
| LT-02a | Insulation resistance → ∞ (k_ins → 0) → zero wall/roof/bridge loss (Base) | Q_walls+roof+bridges = 0; foundation term unchanged (separate path) | walls/roof/bridges 1.50e-11 kW; foundation 0.000 kW | PASS |
| LT-02b | Insulation resistance → ∞ (k_ins → 0) → zero wall/roof/bridge loss (Alt-1) | Q_walls+roof+bridges = 0; foundation term unchanged (separate path) | walls/roof/bridges 1.03e-11 kW; foundation 1.284 kW | PASS |
| LT-02c | Insulation resistance → ∞ (k_ins → 0) → zero wall/roof/bridge loss (Alt-2) | Q_walls+roof+bridges = 0; foundation term unchanged (separate path) | walls/roof/bridges 8.45e-12 kW; foundation 1.746 kW | PASS |
| LT-03 | T_hot → T_cold → zero stored energy | E = 0 | 0.000e+00 J | PASS |
| LT-04 | Ṡ_gen ≥ 0 for every irreversibility source | min source ≥ 0 | Base min 1.75 kWh; Alt-1 min 0.00624 kWh; Alt-2 min 0.000211 kWh | PASS |
| LT-05 | Gouy–Stodola: Ex_D(balance) = T₀ S_gen | relative difference → 0 | Base 2.8e-05; Alt-1 1.2e-04; Alt-2 6.0e-08 | PASS |
| LT-06 | Zero pump Δp → zero hydraulic power | P_hyd = P_shaft = 0 | 0.0 | PASS |
| LT-07 | Laminar friction factor f = 64/Re | f = 0.064 | 0.064000 | PASS |
| LT-08 | Turbulent friction factor vs Colebrook (independent iteration) | f = 0.02064 (Colebrook) | 0.02064 | PASS |
| LT-09 | CRF limit i → 0 gives 1/n | 0.04 | 0.040000 | PASS |
| LT-10 | LMTD with ΔT₁ = ΔT₂ → ΔT (removable singularity) | LMTD = 10 K (no NaN) | — | NOT RUN |
| LT-11 | Internal temperature = ambient → zero loss from walls and bottom; upward surfaces lose only the sky-radiation term (T_sky = T_a − 20 K, A-079) | Q_shell = Q_bottom = 0; Q_top > 0 (sky) | shell/bottom 0.0e+00 W; top 1.63 W/vessel | PASS |
| LT-12 | Ergun: superficial velocity → 0 gives ΔP → 0 | ΔP_bed = 0 | 7.55e-08 Pa | PASS |
| LT-13 | Physical exergy at the dead state = 0 | ex = 0 | 0.0e+00 J/kg | PASS |
| LT-14 | Stored energy scales linearly with mass | E → 2E | — | NOT RUN |
| LT-15 | Hold period with no flows: inventory constant, mass residual 0 | ΔM = 0 (except vent/make-up streams) | — | NOT RUN |
| LT-16 | Equipment count 0 → zero purchased cost (correlation constant a not applied) | C_e = 0 | Alt-1 vessel line C1 uses NV = 0 → TK-101 cost 0: 0 | PASS |

15/15 executed limiting cases PASS. 3 are specified for MATLAB only (no Python implementation of that function exists): NOT RUN.

Two limits were reformulated after the first run:
- **LT-02.** A 100 m layer does not drive a cylinder's loss to zero, because Q ∝ 1/ln(1 + 2t/D). The test now uses k_ins → 0.
- **LT-11.** At T_i = T_a the roof still radiates to a sky 20 K colder (A-079). The test now expects zero loss on the walls and bottom and a positive sky term on the top.

Neither change is a code defect. Both tests were mis-specified.

## 6. Phase 2 acceptance summary (Project Instructions, Phase 2 list)

| # | Phase 2 activity | Evidence | Status |
|---|---|---|---|
| 1 | Conduct technical literature and standards research | Source_Register (SRC-01…75), Standards_Register, Regulatory_Checklist (VERIFY items) | Complete (draft); regulatory determinations open (OI-46) |
| 2 | Establish property data and data provenance | Property_Register, 02_data, Provenance_Manifest; AC-05/AC-06 consistent | Complete |
| 3 | Complete technology comparison | P03 selection matrix; CALC-15 §2 KPI comparison (identical boundary) | Complete |
| 4 | Develop manual calculations | CALC-07…CALC-14 with independent checks (CALC07/08/09/10/13/14 PASS) | Complete |
| 5 | Calculate thermal capacity and storage requirements | CALC-07; Case A/B/D E01–E04 | Complete |
| 6 | Size storage vessels | CALC-07, CALC-11 datasheets; preliminary thickness only (no code compliance claimed) | Complete (preliminary) |
| 7 | Calculate pressure drop and pumping requirements | CALC-09, CALC-11 §3, P16 consistent engine; Case C extremes | Complete |
| 8 | Complete material, energy, entropy and exergy balances | CALC-10 (rerun P16); closures V-10.01…05 | Complete |
| 9 | Select preliminary equipment | CALC-11, 28 datasheets, Equipment_Register | Complete (relief sizing NOT RUN, OI-41) |
| 10 | Prepare PFD and P&ID-level definition | 04_drawings PFD ×3, P&ID sketch, Tag_Consistency_Check PASS; control registers P12 | Complete |
| 11 | Quantify utilities and waste | CALC-13 (rerun P16) | Complete |
| 12 | Develop CAPEX/OPEX screening | CALC-14 xlsx/md (rerun P16) | Complete (Class 4; LF unresolved, OI-54) |
| 13 | Perform sensitivity and scenario analysis | CALC-15: plan of 16 studies + M-1/M-2, preliminary OAT/LHS; final runs in MATLAB P20 by design | Plan complete; runs in P20 |

**Phase 2 conclusion.** Every Phase 2 activity has a deliverable with verification evidence, except the final sensitivity runs, which are a MATLAB deliverable by design (P20). The calculation set is internally consistent (§2) and frozen (§5).

**Carried into Phase 3:**
- Relief sizing (OI-41).
- Regulatory determinations (OI-46).
- 1-D thermocline/stratification model (OI-36).
- Location factor (OI-54).
- MATLAB environment (OI-17).
- Distributor design (OI-35).
- Phase 1/2 user decisions still unanswered (OI-01…OI-05, OI-29, OI-26).

## 7. Calc register and RTM

- `Calc_Register.csv` is complete. Every planned calculation has a status and evidence.
- CALC-06 was still marked NOT STARTED although P06 delivered it. It is now DONE (draft).
- CALC-16.1 and CALC-16.2 were added.
- RTM: the Phase 2 rows (P05–P15 owners) stay **IN PROGRESS**. Their verification method names a later phase, mostly P22 recompute and P26 audit, so they are not marked PASS yet. Each row's evidence now ends with "P16: Phase 2 deliverable frozen; verification pending (…)".

## 8. Rule on frozen values

A frozen expected value changes only with a Change_Log entry that gives the reason, the old value, the new value and the affected cases. `p16_audit.py` must then be rerun and its output attached.
