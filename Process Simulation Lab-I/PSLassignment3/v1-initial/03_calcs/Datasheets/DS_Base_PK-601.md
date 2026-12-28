# Datasheet — PK-601 (Base): N₂ pressurisation package (cushion)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | PK-601 — supplies dry N₂ to the vessel gas cushion; with PV-601A (admit) / PV-601B (vent) split-range under PIC-601 |
| 2 | Equipment type | Skid: N₂ generator (PSA) or bulk/cylinder supply + booster compressor C-601 + receiver V-601 (< 1000 L to stay outside SMPV(U) — VERIFY, DR-57) |
| 3 | Quantity / sparing | 1 package; booster 2 × 100 % (A-123) |
| 4 | Fluid / phase | N₂ ≥ 99.5 % (A-123), gas |
| 5 | Capacity and operating range (turndown) | Daily demand 72.8 kg (CALC-10); peak period rate 10.4 kg/h (D1); design 15.6 kg/h |
| 6 | Flow: normal / min / max | 0 (charge) – 10.4 kg/h; design 15.6 kg/h |
| 7 | Temperature: normal / design | Ambient (25 °C) / 60 °C |
| 8 | Pressure: normal / design | Delivery ≥ 26 bar(a) to PV-601A; booster design 30 bar(g); downstream of PCV limited and protected by PSV-601 at ≤ 25 bar(g) |
| 9 | Material of construction | CS/SS (dry gas) |
| 10 | Dimensions / volume | Receiver ≤ 0.9 m³ (A-123) |
| 11 | Thermal duty / heat-transfer area | Compressor after-cooler (vendor) |
| 12 | Pressure drop / head | n/a |
| 13 | Power | Booster ≈ 1.0 kW (isothermal 0.50 kW / 0.5, from 7 to 26 bar(a), estimate); PSA power: vendor data NOT AVAILABLE |
| 14 | Insulation and heat-loss basis | None |
| 15 | Corrosion / fouling allowance | n/a (dry N₂) |
| 16 | Connections / nozzles | DN25 to vessel gas header N3 |
| 17 | Instrumentation | PT-601, PIC-601, AT-601 (O₂ in N₂), FQI-601 (N₂ totaliser — leak detection) |
| 18 | Utilities | Electricity; instrument air (if PSA) |
| 19 | Relief devices / safeguards | PSV-601 (capacity ≥ booster maximum flow); NRV on supply; fail-closed PV-601A |
| 20 | Footprint | ≈ 3 × 2 m skid |
| 21 | Cleaning / maintenance access | Vendor package; standby booster |
| 22 | Standard / code to verify | SMPV(U) 2016 (receiver), PESO; Factories Act |
| 23 | Assumptions, uncertainty, margins | Demand from equilibrium model (U-34); purity and receiver size A-123 |
| 24 | Governing equations and calculation references | EQ-B02 (CALC-10 §2.3, §5); CALC-11 §5 |
| 25 | Normal and upset checks | N₂ supply failure: cushion pressure decays only on cool-down; CALC-07 cool-down case stays positive ✓ — alarm PT-601 low; PCV fails open: PSV-601 relieves before vessel PSVs (set below) |
