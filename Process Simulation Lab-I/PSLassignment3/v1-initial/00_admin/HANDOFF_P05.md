# HANDOFF P05 — Literature, Standards and Property Data

**Date:** 2026-11-21 | **Status:** COMPLETE with registered gaps (acceptance: `00_admin/P05_acceptance_check.txt`)

**Basis:** the decisions field was empty again. Sending the P05 prompt was taken as approval of the recommended Phase 1 set: base C8, Alt-1 C5, Alt-2 C7; DB-2; Jodhpur; T_ret 140 °C (Index updated). This remains reversible.

## 1. What was done
- An external research task (web) opened primary or official sources for water (NIST/IAPWS), Therminol 66 (Solutia bulletin), thermocline filler (Pacheco 2002), concrete (DLR 2008), Jodhpur climate (IMD), standards scope (API errata, Boilers Act 2025, Petroleum Act, SMPV(U)), and tariff/FX/CO₂ data.
- This session opened the UniSA/ARENA quartzite report (SRC-28), giving a measured cₚ(T).
- Raw tables were transcribed to `02_data/raw/`. Processed SI CSVs with the required columns are in `02_data/processed/`. Every transformation is recorded in `02_data/Provenance_Manifest.md`.
- Cross-checks and five plots are in `03_calcs/Property_Comparison.md` and `03_calcs/figures/`.
- Standards and regulations are in `00_admin/Standards_Register.md` (all VERIFY).
- Registers updated:
  - Source v2 (SRC-01…31; SP-01…29 re-statused; un-opened SP rows barred as design inputs)
  - Property (24 rows)
  - Assumptions A-035r/36r/37r and A-041…A-048
  - Uncertainty U-09r/10r and U-21…26
  - Open issues OI-12…16 updated; OI-21…27 new
  - Discrepancy DR-52…57

## 2. Key findings
| # | Finding | Impact |
|---|---|---|
| 1 | Water p_sat(210 °C) = 19.077 bar(a) (NIST, confirms DBP-38). p_sat reaches the 25 bar(g) placeholder at ≈227 °C. | Hard ceiling on base T_hot; subcooling/NPSH governs (P07, P09) |
| 2 | 300 °C is **outside API 650 Annex M (≤260 °C) and API 620 (≤121 °C)**. | Alt-1/Alt-2 tank design route needs a decision (**DR-55 / OI-26**) |
| 3 | T66 vapour pressure ≈31 kPa at 300 °C. | "Near-atmospheric" storage needs vapour management (blanket, vent, condenser) |
| 4 | T66 pumpability limit is 11 °C, not −3 °C. | Heat tracing/keep-warm for Alt lines (DR-52, A-048) |
| 5 | Bed porosity measured 0.22–0.25, not 0.30. Quartzite cₚ rises 0.92→1.00 kJ/kg·K over 160–300 °C. | Constant cₚ would understate solid energy ≈13 % |
| 6 | Heineken analogue: 814 m³ / 68.8 MWh_th; "120 °C" lower temperature not confirmed. | Re-check usable fraction in P07 (DR-56) |
| 7 | Boilers Act 2025 covers steam-generating vessels; a subcooled water store appears outside. SMPV(U) excludes liquid under an inert blanket. T66 (flash ≥93 °C) appears exempt from Petroleum Act Ch. II. | All are definition-level screens; written determinations needed (OI-12) |
| 8 | Design max ambient 46 °C is below the 48.8 °C record. | Extreme case 49 °C added (A-046) |

## 3. Weak data / high uncertainty → P15 sensitivity
| ID | Item | Band |
|---|---|---|
| W-01 | Quartzite k (literature 5.69, T unknown), ρ 2500 | k ±30 %, ρ ±5 % |
| W-02 | Quartzite–T66 compatibility at 300 °C (Sandia data are salt) | qualitative risk R-04/R-08 |
| W-03 | Concrete k 1.2–2.0; cₚ 1026–1181 | uniform bands |
| W-04 | T66 single-manufacturer data, old edition; CoolProp μ −5.7 % at 160 °C | μ ±10 %, cₚ/k ±3–5 % |
| W-05 | Ergun particle diameter for the rock+sand mix undefined; no measured bed ΔP | P06/P09 must define d_p and a validity check |
| W-06 | Insulation k(T), emissivity, pipe roughness, K-values: assumed | ±20 % / 0.05–0.3 / ±50 % |
| W-07 | Wind speed, DNI not obtained | wind 1–10 m/s |
| W-08 | Costs: CEPCI absolute, correlation base years, medium prices, labour, demand charge conflict | P14 (OI-24, OI-27) |
| W-09 | Allowable stresses not obtained | thickness parametric until OI-21 is closed |

## 4. Standards-scope gaps → P07
- Base: ASME VIII-1 / IS 2825 route; allowables needed (OI-21).
- Alt-1/Alt-2 at 300 °C: no API tank scope. Recommended **option (b)**: ASME VIII-1 low-pressure screening, with ≤260 °C as a sensitivity case (OI-26, user decision).
- DBP-43 pressurisation choice interacts with SMPV(U) (DR-57).

## 5. Decisions needed
**OI-26 / DR-55** (tank route at 300 °C). Default if no answer: option (b).
