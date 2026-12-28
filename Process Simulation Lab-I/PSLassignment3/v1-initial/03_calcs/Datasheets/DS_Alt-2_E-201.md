# Datasheet — E-201 (Alt-2): Discharge heat exchanger (HX-D), oil/water

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | E-201 — T66 (shell side) heats user pressurised hot water (tube side) |
| 2 | Equipment type | Shell-and-tube, 1-shell/4-tube-pass shells in series (TEMA E-shell type, fixed tubesheet — VERIFY); 2 shells × 276 tubes |
| 3 | Quantity / sparing | 1 train |
| 4 | Fluid / phase | T66 liquid / water liquid |
| 5 | Capacity and operating range (turndown) | Duty 2.003 MW; turndown 30 % |
| 6 | Flow: normal / min / max | Oil 6.38 kg/s; user 11.53 kg/s; 0.30–1.25 × |
| 7 | Temperature: normal / design | Oil 288.6 → 150 °C; user 140 → 180 °C / oil side 330 °C, user side 230 °C |
| 8 | Pressure: normal / design | Oil ≈ 1–3 bar(a) / 10 bar(g) (A-073/P09); user 15 bar(a) / 16 bar(g) |
| 9 | Material of construction | CS throughout (T66 non-corrosive, SRC-03); tubes seamless CS |
| 10 | Dimensions / volume | Tubes 19.05 × 1.65 mm, L 3.66 m; shell ID ≈ 453 mm; baffle spacing 204 mm |
| 11 | Thermal duty / heat-transfer area | ΔT_lm,cf 41.33 K; F 0.831; U 558 W/m²K (clean 740) vs SRC-54 light oils–water 350–700 ✓; A_req 104.6 m², installed 120.9 m² |
| 12 | Pressure drop / head | Oil (shell) 25.7 kPa ≤ 50 kPa (A-088 ✓); user (tube) 27.2 kPa |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | 100 mm mineral wool; casing loss 3 kW (A-104) |
| 15 | Corrosion / fouling allowance | CA 1.0 mm; fouling 0.0002 m²K/W each side (A-116) |
| 16 | Connections / nozzles | Oil NPS 3; user NPS 4; vents/drains |
| 17 | Instrumentation | TT-201/202, TT-301/302 (TIC-302 → SC-201A/B), FT-301, PDT-201, QI-301 |
| 18 | Utilities | None |
| 19 | Relief devices / safeguards | PSV-301 user side (thermal, set 16 bar(g)); tube rupture: water into hot oil → steam flash in oil system (hazard, P14) — user side at higher pressure than oil |
| 20 | Footprint | 2 shells ≈ 4.7 × 1.5 m |
| 21 | Cleaning / maintenance access | Tube side (water) mechanically cleanable; shell side (oil) chemical |
| 22 | Standard / code to verify | TEMA, ASME VIII-1 / IS 2825 |
| 23 | Assumptions, uncertainty, margins | Kern ±25 % (U-37); A-115…A-117, A-119 |
| 24 | Governing equations and calculation references | EQ-X01, EQ-X03, EQ-X05…X07 — CALC-11 §2 |
| 25 | Normal and upset checks | normal (as designed, clean+fouled area margin): Q = 2.030 MW, user out 180.6 °C; turndown 30 % (both flows 0.30×): Q = 0.625 MW, user out 181.7 °C; upset: storage inlet −10 K (late discharge), storage flow 1.25×: Q = 2.275 MW, user out 185.5 °C; upset: user return +10 K (150 °C): Q = 1.893 MW, user out 187.9 °C — **tube rupture is a key hazard for oil/water HX (water flashing in 300 °C oil), P14** |
