# HANDOFF P03 — Storage Technology and HTF/Medium Screening (Phase 1)

**Date:** 2026-11-21 | **Prompt:** P03 | **Status:** COMPLETE — waiting at ⛔ GATE

## 1. What was done
- **P02 gate.** You were asked for the application, basis and site. Your answer: *"For every such conditions, do consider the industry level real world case studies and suitable application and examples."* Basis and site were not answered.
  - Applied as stated: **DB-2, Jodhpur, application (a) process heat** kept as **provisional working assumptions**.
  - P01/P02 proposals remain provisional.
  - Real-world case studies drive the evidence (DR-50).
- **Case studies gathered** (web search; result text only): Heineken Seville, SEGS I, Solar One, Sandia thermocline, Archimede, Andasol, EnergyNest, DLR PCM, India One, Tata Steel/Kraftblock. Sources SP-16…SP-29; verify in P05.
- **Screening properties computed** in `P03_screening.py`:
  - CoolProp 8.0 for water (IAPWS-95), Therminol 66 and VP-1;
  - Zavoico correlations for Solar Salt;
  - published HITEC table.
  - Rock, porosity, concrete and PCM latent heat are flagged as unsourced estimates.
- **Screen.** 11 configurations; kill criteria K1–K5 (3 killed: C1, C10, C11; salt options retained only with an intermediate loop); 18-criterion weighted matrix.
- **Robustness:**
  - ±25 % on each weight: top 3 unchanged in 36/36 cases;
  - equal weights: C7 ties C3 for 3rd;
  - Monte Carlo (N = 10,000): C8 first in 99.9 %;
  - judgement stress tests: C5 overtakes C8 in 3 of 5 cases, but the top-3 set never changes.
- **Plausibility check.** Heineken's 800 m³ at 120–210 °C → 82.3 MWh theoretical vs 68 MWh reported (≈83 % usable).
- **Selected (proposed):**

| Role | Option | Window | Pressure class |
|---|---|---|---|
| **BASE** | C8 pressurised-water stratified tanks | 210/150 °C | Pressurised (~25 bar(g) placeholder) |
| **ALT-1** | C5 Therminol 66 + quartzite thermocline | 300/160 °C | Near-atmospheric, N₂ |
| **ALT-2** | C7 concrete + T66 HTF | 300/160 °C | Atmospheric solid store |

All three share the same boundary and KPIs.

## 2. Files
| Path | Status |
|---|---|
| `00_admin/Selection_Rationale.md` | new |
| `01_registers/Technology_Selection_Matrix.csv` | new |
| `03_calcs/independent_checks/P03_screening.py` | new (reproducible script) |
| `03_calcs/P03_property_screen.csv`, `P03_robustness.csv`, `P03_stress_tests.txt` | new |
| `00_admin/Design_Basis_v1.md` + `.csv` | new (P02 draft preserved) |
| `01_registers/Risk.csv` | new (R-01…R-14) |
| `01_registers/Assumptions.csv` | A-033…A-040 appended |
| `01_registers/RTM.csv` | v0.3: 19 rows updated; 59 IN PROGRESS; v0.2 backup kept |
| `01_registers/Discrepancy_Register.md` | DR-47…DR-51 appended |
| `00_admin/Change_Log.md` | appended |

## 3. Acceptance criteria (P03)
| Criterion | Result |
|---|---|
| ≥5 configurations evaluated against all criteria | PASS — 11 screened; 8 scored on all 18 criteria |
| Weights and scoring documented | PASS — weights sum 100 with rationale; scoring rules; K02 computed |
| Robustness test reported | PASS — OAT ±25 %, equal weights, Monte Carlo, plus score stress tests |
| Base + 2 alternatives with temperatures, concept, consistent boundary | PASS (proposed; gate pending) |
| Every property value sourced or flagged | PASS — `[SOURCED-PRELIMINARY]` or `[UNSOURCED-ESTIMATE]` on every value |

## 4. Points to challenge (P§2)
1. **Base vs Alt-1 is judgement-sensitive (DR-48).** If you discount the Heineken precedent or weigh the pressure-vessel penalty more heavily, the oil–rock thermocline becomes base. Both are carried forward either way.
2. **Pressurised storage changes the vessel work.** The base vessel is a true pressure vessel: p_sat is 19.1 bar(a) at 210 °C. That means a code family for pressure vessels and a check of Indian statutory applicability (DR-49, R-01). NPSH/flashing then becomes the dominant pump constraint (R-02).
3. **The base's cold end has no margin.** T_cold 150 °C equals T_ret + ΔT_app exactly; P15 should test it.
4. **The salt exclusion depends on T_ret = 140 °C (DR-47).** Please confirm the realistic return temperature of the intended user.

## 5. ⛔ User decisions required before P04
1. **Base case:** C8 pressurised water [recommended] or C5 oil–rock thermocline.
2. **Alternatives:** C5 + C7 [recommended], or swap C7 for C3 two-tank oil (they tie under equal weights).
3. **Confirm or replace the provisional basis:** application (a), DB-2, Jodhpur; T_min 180 °C; T_ret 140 °C.
4. Outstanding P01/P02 items (still provisional), in the order of P02 handoff section 6:
   - not-applicable approvals and template readings;
   - 13-tab GUI list;
   - DR-06, DR-07/22, DR-10, DR-12, DR-13, DR-18, DR-46;
   - value of charged heat (TI-28).

## 6. What P04 needs
- All P01–P03 outputs (Project, plus attach `RTM.csv`).
- Your decisions from section 5.
- P04 consolidates the 13 Phase-1 items into `Phase1_Handoff.md` and creates the remaining empty registers.
