# Datasheet — TK-201 (Alt-1): Thermocline storage tank (T66 + quartzite/sand)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | TK-201 — single-tank dual-media thermocline, direct T66 charge (top in at 300 °C) and discharge (top out) |
| 2 | Equipment type | Flat-bottom vertical atmospheric tank, cone/dome roof, top and bottom distributors in 0.5 m plenums; packed bed; N₂ blanket |
| 3 | Quantity / sparing | 1 × 100 % |
| 4 | Fluid / phase | Therminol 66 liquid + quartzite/sand bed (φ 0.25); gas space N₂ + T66 vapour (y ≈ 0.27 at 296 °C, CALC-10) |
| 5 | Capacity and operating range (turndown) | E_nom 24.13 MWh_th; bed 280.5 m³; filler 526 t; oil 99.3 t; hot inventory 15–75 % (CALC-10) |
| 6 | Flow: normal / min / max | Charge 7.47 kg/s; discharge 6.30 kg/s; 0.30–1.25 × |
| 7 | Temperature: normal / design | Hot 296 °C / cold 163 °C / design 330 °C (A-055) |
| 8 | Pressure: normal / design | +5 kPa(g) blanket / +7.5 / −0.5 kPa(g) (A-067); floor bearing 164 kPa |
| 9 | Material of construction | Carbon steel shell (one-foot screening t ≥ 4.1 mm before minimum-thickness rules); internal insulating liner option against ratcheting (R-04) |
| 10 | Dimensions / volume | D 7.0 m × shell H 9.17 m; bed 7.29 m |
| 11 | Thermal duty / heat-transfer area | Charge 2.33 MW_th; discharge storage side 2.00 MW_th |
| 12 | Pressure drop / head | Bed Ergun 0.48 kPa (flagged, OI-28); distributors 0.6–0.7 kPa (CALC-09) |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | 375 mm mineral wool; loss 11.5 kW all-hot; foundation 0.5 m insulating layer — soil interface 119 °C > 90 °C → foundation cooling ducts required (OI-32) |
| 15 | Corrosion / fouling allowance | CA 1.0 mm (A-059) |
| 16 | Connections / nozzles | CALC-07 CA1.6: N1 top distributor NPS 3, N2 bottom NPS 4, N3/N4 blanket + P/V relief, N5 vent → E-701, N6 drain grid DN80, N7 radar level, N8 3 × multipoint TC strings, N9 manways/filler hatch, N10 sample |
| 17 | Instrumentation | TT-201/1–n ×3 strings (thermocline position, channelling), LT-201 radar, PT-201 blanket, TT foundation, AT-201 (oil sample) |
| 18 | Utilities | N₂ blanket (≈ 3.9 kg/day); foundation cooling air (fans, P13) |
| 19 | Relief devices / safeguards | PVRV-201 (+7.5/−0.5 kPa), emergency vent (fire, P14), flame arrester on vent (FA-701), oil-vapour condenser E-701; bund for 110 % oil inventory (P14) |
| 20 | Footprint | ≈ 8 m dia + 1.5 m ring → ≈ 11 × 11 m incl. bund |
| 21 | Cleaning / maintenance access | Roof manways, filler hatch; bed replacement is a major outage |
| 22 | Standard / code to verify | No tank standard identified for 300 °C (DR-55/58); API 650 Annex M ≤ 260 °C sensitivity; project-specific basis required |
| 23 | Assumptions, uncertainty, margins | f_use 0.69 (A-061), δ = 3 K (A-108), ratcheting not covered (R-04) |
| 24 | Governing equations and calculation references | EQ-S04, EQ-T01/T02, EQ-H11 (CALC-07 CA1, CALC-09 §4); CALC-10 §3 |
| 25 | Normal and upset checks | Second-law feasible only with δ ≥ 1.7 K (CALC-10 §3) ✓ δ 3 K; channelling (bed ΔP < 1 kPa) → distributor design (OI-35); vapour venting 12.6 kg/cycle → E-701 required |
