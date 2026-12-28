# HANDOFF P13 — Utilities, Environment, Regulatory Checks and Hazard Screening

**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P13_acceptance_check.txt`, 5/5 PASS. Independent check: 7/7 PASS.
**Basis:** The P12 decisions (D-12.1…D-12.3) were not returned, so their defaults stand. The base case is B + M4 (N₂ cushion + vent condenser E-701).

**Not a compliance statement, HAZOP or QRA (SR-6).** Every regulatory item is `VERIFY`. No SIL is assigned.

## 1. Deliverables
| Item | File |
|---|---|
| Utilities and environment calculation | `03_calcs/CALC-13_Utilities_Environment.md` (engine `calc13_engine.py`, results `CALC-13_results.json`, writer `calc13_md.py`) |
| Independent check | `03_calcs/independent_checks/CALC13_independent.py` + `_results.md` (7/7 PASS) |
| Indian regulatory and standards checklist (26 items, all VERIFY) | `00_admin/Regulatory_Checklist.md` |
| Preliminary hazard screening (21 hazards) | `00_admin/Hazard_Screening.md` + `.csv` (generator `05_matlab/p13_build.py`) |
| Register updates | `05_matlab/p13_registers.py`; pre-P13 copies kept |
| Acceptance check | `00_admin/P13_acceptance_check.txt` |

## 2. Utility quantities for P14 (per year: 300 cycles + 65 standby days)
| Quantity | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Electricity (MWh/yr) | **25.9** | **34.3** | **18.6** |
| · pumps | 4.0 | 18.4 | 3.4 |
| · N₂ supply (PSA + booster) | 7.2 | 0.33 | 0.02 |
| · controls/instruments/panel cooling (assumed 1.5 kW) | 13.1 | 13.1 | 13.1 |
| · instrument air / fans / tracing / other | 1.5 | 2.4 | 2.1 |
| Coincident peak / annual-average demand (kW) | 9.9 / 2.95 | 12.9 / 3.91 | 4.8 / 2.13 |
| N₂ (t/yr) | 22.5 | 1.29 | 0.06 |
| Instrument air (Nm³/h) | 1.45 | 1.45 | 1.09 |
| DM water (t/yr) | 77.3 (8.1 make-up + 69.3 inspection refill) | 0 | 0 |
| Cooling water (m³/yr) | 37.5 (sample cooler) | 0 | 0 |
| T66 make-up (t/yr) | — | 1.11 (4.80 if E-701 condensate not returned) | 0.06 |
| Used oil to recycler (t/yr) | — | 1.02 | 0.06 |
| Thermal loss (MWh_th/yr) | 172.3 (3.6 % of delivered) | 117.9 (2.5 %) | 113.3 (2.4 %) |
| CO₂ from grid electricity (t/yr, 0.675 tCO₂/MWh) | 17.5 | 23.1 | 12.6 |
| Insulation replacement / maintenance waste (kg/yr) | 488 / 27 | 284 / 59 | 276 / 37 |

Steam, fuel, refrigeration, solvents and immersion heaters are **not applicable**. CALC-13 §4 gives the reason for each.

## 3. Findings
1. **Parasitic electricity is small:** 0.4–0.7 % of the 4 800 MWh_th/yr delivered. Pumping is not the largest use in the base or Alt-2 cases: the assumed controls/panel-cooling load and, in the base case, N₂ generation are larger. The base cushion vents its N₂ every charge, and the PSA has to remake it. M3 (cold-side cushion) is **not** a remedy, because it raises N₂ use to 268.8 kg/cycle. N₂ recovery (RR-6) is the option to test in P15.
2. **Thermal losses dominate the environmental footprint** (113–172 MWh_th/yr). Idle-line cool-down is 22–26 % of the per-cycle loss (RR-5).
3. **Base hazards are pressure and flashing:**
   - a hot-zone release flashes 21 % of the water to steam (≈15 t per vessel);
   - the gas cushion stores ≈284 MJ.

   Relief sizing (OI-41) and the vessel's regulatory class (RC-01 Boilers Act; RC-02 SMPV(U) for a high-pressure gas cushion) are critical.
4. **Alt hazards are fire:** oil at 300 °C is above its flash and fire points. Fire and gas detection are not yet in the P12 tag set (HZ-11, OI-49).
5. **HX-D tube rupture runs in opposite directions** in Base and Alt (HZ-18), so each case needs its own relief case.
6. **Regulatory correction:** the Factories Act 1948 was repealed by the OSH Code 2020, in force 21 Nov 2025 (DR-66, RC-05).
7. **Nitrate-salt oxidiser hazard: NOT APPLICABLE** to the selected cases. It is kept with a note.

## 4. Register changes
- **New:** A-131…A-148, SRC-55…SRC-63, U-38…U-42, R-24…R-29 (R-05 oil fire and R-17 N₂ updated), OI-46…OI-53, EQ-U01…U05, V-13.01…05, CALC-13.1–13.4, DR-66…68.
- **Closed or progressed:** OI-37 closed (screening quantities). OI-32 is in progress, with air cooling selected and sizing moved to OI-52.
- **RTM → v1.2:** 24 P13 rows set to IN PROGRESS.

## 5. Data quality and limitations
- **Grid factor:** the CEA PDFs could not be opened. The 0.675 (v22.0, FY 2025-26) and 0.710 (v21.0) values come from CEA search text and secondary summaries, so the status is SNIPPET. No Rajasthan-specific CEA factor was found.
- **Auxiliary loads (A-132…A-138) are assumptions.** The controls/panel-cooling load is the largest base-case electricity use and also the least certain (U-38).
- **Regulatory research is at snippet level.** No primary legal text was opened in full.
- **E-701 in the base case is applied by post-processing** of CALC-10 (DR-68).

## 6. Decisions for review (defaults apply if not answered)
| ID | Decision | Default |
|---|---|---|
| D-13.1 | Actuators | Pneumatic spring-return (fail-safe). Instrument air comes from the PK-601 feed-air compressor (base) or a small package (Alt) |
| D-13.2 | Alt N₂ blanket supply | Small on-site generator (≈147 cylinders/yr would be needed for Alt-1 if bottled) |
| D-13.3 | Foundation soil criterion | Size for 75 °C and 90 °C; adopt 75 °C unless a better source is found (DR-67) |
| D-13.4 | Base inspection drain | Temporary storage and reuse (RR-3) |

## 7. Next phase (P14)
Use §2 for OPEX. Relief/PSV sizing (OI-41) should cover these cases:
- fire;
- regulator failure;
- vacuum;
- tube rupture in both directions.

P14 should also add the fire/gas detection tags (OI-49) and update the "Factories Act" datasheet references (DR-66).
