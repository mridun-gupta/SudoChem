# Datasheet — P-201A/B (Base): Discharge circulation pumps

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | P-201A/B — circulates storage water hot vessel tops → E-201 → cold vessel bottoms (cold-leg location) |
| 2 | Equipment type | Centrifugal, end-suction or inline, single stage; mechanical seal (cooled seal plan — VERIFY API 682/vendor); VFD SC-201A/B |
| 3 | Quantity / sparing | 2 × 100 % (one running, one standby, auto-changeover on trip) |
| 4 | Fluid / phase | Water 150 °C liquid at 23 bar(a) suction |
| 5 | Capacity and operating range (turndown) | Rated 37.8 m³/h × 17.19 m (engine P16/P23b: 1.10 × H at 1.25 × flow; the CALC-09 value 18.8 m is superseded — CA-01, P26); turndown to 30 % by VFD, min stable flow ≈ 30 % BEP protected by FV-401 (A-102) |
| 6 | Flow: normal / min / max | 7.72 kg/s normal / 2.32 / 9.65 kg/s |
| 7 | Temperature: normal / design | 150 °C / 230 °C |
| 8 | Pressure: normal / design | Suction 23.2 bar(a); differential 100 kPa normal (CALC-09) → 91 kPa with E-201 as designed (CALC-11); casing design 27.1 bar(g) |
| 9 | Material of construction | Casing carbon steel or ductile iron rated for 27 bar(g)/230 °C (VERIFY); impeller CS/SS; seal faces SiC/carbon |
| 10 | Dimensions / volume | Suction NPS 5 (L-202), discharge NPS 3 (L-203); size from vendor curve (not available, no model number) |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Head normal 11.1 m (CALC-09) → 10.2 m (CALC-11 HX update); NPSHa ≥ 202 m vs NPSH3 3.0 m assumed (ratio ≥ 1.3, ANSI/HI 9.6.1) |
| 13 | Power | Shaft at rated 2.97 kW (CALC-09) → 2.71 kW; motor 4.0 kW IEC (≥ 1.15 SF ✓); input at normal 1.42 kW (CALC-11 head); daily energy 12.1 kWh (CALC-10 rerun P16) |
| 14 | Insulation and heat-loss basis | Casing insulated with removable jacket (personnel protection); seal cooling not counted |
| 15 | Corrosion / fouling allowance | Casing CA 1.5 mm (A-059) |
| 16 | Connections / nozzles | Suction with S-201A/B strainer and isolation; discharge NRV-201A/B + isolation; warm-up bypass on standby pump; casing vent/drain |
| 17 | Instrumentation | PT-201A/B (suction), PT-202 (discharge header), PDT-201A/B (strainer), VT-201A/B (vibration), TT bearing (vendor), SC-201A/B speed, YS run status, FT-201 for min-flow logic FIC-401 |
| 18 | Utilities | Electricity 415 V (P13); seal flush/cooling per seal plan (VERIFY) |
| 19 | Relief devices / safeguards | Min-flow recirculation FV-401 (R-401); low-suction-pressure and low-flow trips (P12); check valve NRV-201A/B prevents reverse flow through standby |
| 20 | Footprint | ≈ 2 × (1.2 m × 0.6 m) baseplates + 1 m access → ≈ 3.5 × 2.5 m |
| 21 | Cleaning / maintenance access | Each pump isolatable (double block for 23 bar hot water — safe-isolation boundary on P&ID) with drain and vent to SC-701/X-703 |
| 22 | Standard / code to verify | ISO 5199 / ISO 2858 or API 610 (VERIFY selection for 23 bar, 150 °C); IEC 60034-30-1 motor efficiency class |
| 23 | Assumptions, uncertainty, margins | η_p 0.60, η_m 0.90, VFD 0.95 (A-094/A-101); illustrative pump curve (A-101); TDH +10 % (A-090), flow +25 % (A-087) |
| 24 | Governing equations and calculation references | EQ-A5.3, EQ-H12…H15 (CALC-09 §4); E-201 ΔP update CALC-11 §3 |
| 25 | Normal and upset checks | NPSH margin at max flow PASS (CALC-09); motor ok after HX update: P_shaft·SF = 3.12 kW ≤ 4.0 kW ✓; loss of cushion pressure: NPSHa still > 100 m at 150 °C (cold leg) ✓; standby start with cold casing → warm-up bypass |
