# HANDOFF P07 — Storage Capacity, Inventory, Vessels, Pressure Classification

**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P07_acceptance_check.txt` — 5/5 PASS.
**Basis:** P06 gate decisions were not returned, so the defaults were applied (G6-1…8; DR-55 option (b)). P07 found that option (b) has its own scope question (DR-58).

All results are a **preliminary academic check, not code-compliant design**.

## 1. Results for P08–P11
| Quantity | BASE C8 (water 150→210 °C) | ALT-1 C5 (T66 + quartzite, 160→300 °C) | ALT-2 C7 (concrete + T66) |
|---|---|---|---|
| Delivered E_dis | 16.00 MWh_th | 16.00 | 16.00 |
| f_use (basis) | 0.90 (assumed A-051) | 0.69 (SRC-06 salt model, A-061) | 0.75 (assumed A-068) |
| **E_nom** | **18.41 MWh_th** | **24.13** | **22.16** |
| Medium | 250.7 t active; 277.0 t in vessels; 279.8 t total water | bed 280.5 m³: 526 t filler; oil 99.3 t in tank + 3 m³ external | 252.7 m³ storage; 560 t concrete; 15.0 km of tube; oil 6.3 m³ |
| Integral vs constant cₚ | +0.19 % at T_mean (+2.5 % at T_cold) | −0.13 % at T_mean; **−12.8 % with room-temperature cₚ** | −2.2 % with the 200 °C cₚ |
| Vessels | **TK-101A–D**: 4 vertical, D 3.2 m, H 11.17 m, 85.5 m³ each (342.1 m³ total) | **TK-201**: D 7.0 m, bed 7.29 m, shell 9.17 m | **TES-301A–D**: 12.0×2.4×2.4 m (69.1 m³), 2-high; **TK-302** expansion tank 2.6 m³ |
| Thermal expansion | 23.2 m³ (7.7 %) | 14.6 m³ oil | 0.83 m³ oil |
| Pressure class | **Pressurised**: p_op 23.20 bar(a); P_d 25 bar(g); T_d 230 °C | **Near-atmospheric**: N₂ +5 kPa(g); T_d 330 °C | Atmospheric store; tube register 10 bar(g) |
| Screening thickness | shell 37.5 mm, heads 37.1 mm (S = 138 MPa secondary, E 0.85, CA 1.5) | bottom course 4.1 mm (one-foot method, G_eff 1.39) | tube: pressure-trivial (0.09 mm needed) |
| Standard family (VERIFY) | ASME VIII-1 / IS 2825 | **No applicable tank standard at 300 °C** (DR-55/58) | Register B31.3; TK-302 gap as Alt-1 |
| Ullage utility | N₂ ≈ 372 kg/cycle (option B) | ≤7.0 kg oil vapour/cycle without condenser | as Alt-1, smaller |
| Bearing / weight | ≈1 020 kN per vessel | 164 kPa (limit 200 assumed) | 106 kPa |
| Storage flows (charge/discharge) | 9.10 / 7.72 kg/s water | 7.43 / 6.30 kg/s oil | via HTF (P09) |

The nozzle schedules (N1…N11 base; N1…N10 Alt-1; module/TK-302 list) are in CALC-07 §§ CB.8, CA1.6 and CA2.6.

## 2. Findings that change earlier assumptions
1. **A closed gas cushion is infeasible at 25 bar(g).** Absorbing 23.2 m³ of expansion needs ≥82 m³ of gas even at 35 bar(g). A pressure-controlled N₂ cushion (B) is provisional; the alternative is a steam-pad pressuriser (D). → **OI-29 (decision)**
2. Spill-back to an atmospheric expansion tank costs ≈1.5 MWh/cycle (9.4 % of E_dis). Rejected.
3. Alt-1 wall loading is driven by granular lateral pressure: G_eff 1.39 vs 0.91 for oil alone. Ratcheting is uncovered (R-18).
4. ASME VIII-1 may not cover +5 kPa(g) vessels either. The honest status for 300 °C oil tanks is "no standard identified; project-specific basis" (DR-58).
5. Alt-2 capacity agrees with DLR measured data scaled by ΔT to within 2.8 %, an independent sanity check.

## 3. Independent check
`03_calcs/independent_checks/CALC07_independent.py`: 12/12 within tolerance (max Δ 0.30 % on calculations; 2.7 % against DLR data). The limitation (same author and inputs) is stated in §5.

## 4. Registers updated
Calc (CALC-07.x DONE draft); Equipment (11 tags); Assumptions A-047r, A-049…A-073; Uncertainty U-27…29; Open issues OI-21/26 updated, OI-29…31; Risk R-17/18; Source SRC-43/44; Discrepancy DR-58/59; RTM v0.6 (44 rows).

## 5. Decisions needed
- **OI-29:** base pressurisation, B (N₂, provisional) or D (steam pad).
- **OI-26 / DR-58:** tank route for 300 °C oil. Recommendation: (c) project-specific basis, with ≤260 °C/API 650 Annex M as a P15 sensitivity case.
- OI-31 is handled in P08, which replaces the assumed f_use values by simulation.
