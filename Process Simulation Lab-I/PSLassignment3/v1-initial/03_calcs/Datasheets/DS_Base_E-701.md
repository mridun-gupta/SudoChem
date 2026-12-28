# Datasheet — E-701 (Base): Cushion vent condenser (measure M4)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | E-701 — condenses steam from the vented N₂/steam cushion gas before PV-601B; condensate drains back to the gas-balance header |
| 2 | Equipment type | Small shell-and-tube or coil-in-shell condenser; vapour shell side, cooling water tube side (slip-stream of cold charge return L-104) |
| 3 | Quantity / sparing | 1 (bypass to PV-601B for maintenance — then venting reverts to CALC-10 design case) |
| 4 | Fluid / phase | Shell: N₂ + steam (≈82 mol % steam) condensing; tube: water 149 °C liquid |
| 5 | Capacity and operating range (turndown) | Average 16.8 kW during charge, design 25.2 kW (×1.5); condenses ≈ 200 kg steam/cycle; residual vented ≈ 16.8 kg/cycle |
| 6 | Flow: normal / min / max | Vent gas ≈ 41 kg/h during charge (CALC-10); coolant 1.0 kg/s slip-stream (A-121) |
| 7 | Temperature: normal / design | Gas 209.3 → 159.7 °C; coolant 149.7 → 155.6 °C / 230 °C |
| 8 | Pressure: normal / design | Both sides ≈ 23.2 bar(a) / 25 bar(g) (part of the vessel pressure envelope) |
| 9 | Material of construction | Shell CS (SA-516 Gr 70/SA-106 B); tubes stainless 316L (non-condensable/condensate corrosion — VERIFY) |
| 10 | Dimensions / volume | Area 2.43 m² installed (≈ 20 tubes 19.05 mm × 2 m) |
| 11 | Thermal duty / heat-transfer area | Q_des 25.2 kW; LMTD 26.0 K; U = 500 W/m²K (SRC-54 'vapours with some non-condensibles – water' 500–700, lower bound); A_req 1.94 m² |
| 12 | Pressure drop / head | Gas side < 5 kPa; coolant side < 10 kPa (taken from the 21.6 kPa field-side differential across the charge circuit) |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | Insulated (heat recovered into the cold charge return) |
| 15 | Corrosion / fouling allowance | CA 1.5 mm shell; tubes 316L |
| 16 | Connections / nozzles | Gas in from N5 header DN50; condensate return DN25 by gravity to N11 gas-balance header; non-condensables out DN25 to PV-601B; coolant in/out DN50 |
| 17 | Instrumentation | TT-701 (gas outlet), TI coolant, PV-601B downstream |
| 18 | Utilities | None (coolant = process slip-stream) |
| 19 | Relief devices / safeguards | Within the vessel PSV envelope (no isolation valve between E-701 and vessel without lock-open — P14) |
| 20 | Footprint | ≈ 2.5 × 0.6 m on the vessel top platform (above N11 for gravity drain) |
| 21 | Cleaning / maintenance access | Removable head; isolation from L-104 slip-stream |
| 22 | Standard / code to verify | ASME VIII-1 / IS 2825; TEMA C |
| 23 | Assumptions, uncertainty, margins | Equilibrium gas composition (U-34); screening condensation estimate (CALC-10 §9 M4), not re-simulated; ×1.5 duty and ×1.25 area margin (A-121) |
| 24 | Governing equations and calculation references | EQ-A5.2b, EQ-X01 (CALC-11 §4); CALC-10 §9 M4 |
| 25 | Normal and upset checks | Normal: recovers ≈ 118 kWh and ≈ 200 kg water per cycle. Upset: coolant lost (no charge flow) → venting only occurs during charge, so no duty without coolant ✓; condensate line blocked → TT-701 high alarm, vent reverts to uncondensed (CALC-10 case) |
