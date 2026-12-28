# Datasheet — E-201 (Base): Discharge heat exchanger (HX-D)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | E-201 — storage hot water (tube side) heats user pressurised hot water (shell side) |
| 2 | Equipment type | Shell-and-tube, 1-shell/4-tube-pass shells in series (TEMA E-shell type, fixed tubesheet — VERIFY); 3 shells × 184 tubes |
| 3 | Quantity / sparing | 1 train (no spare; storage-side bypass HV-201 for maintenance) |
| 4 | Fluid / phase | Both sides treated water, liquid |
| 5 | Capacity and operating range (turndown) | Duty 2.002 MW (2.000 MW to user + casing loss, A-104); turndown 30 % (rating check below) |
| 6 | Flow: normal / min / max | Storage side 7.71 kg/s normal / 30 % / 125 %; user side 11.53 kg/s |
| 7 | Temperature: normal / design | Storage 208.9 → 150 °C; user 140 → 180 °C / design 230 °C both sides |
| 8 | Pressure: normal / design | Tube 23.2 bar(a) / 27.1 bar(g) (CALC-09 §9); shell 15 bar(a) (A-103) / 16 bar(g) (A-120) |
| 9 | Material of construction | Tubes carbon steel seamless (SA-179 or equivalent, VERIFY); shells, channels SA-516 Gr 70 / SA-106 B; tubesheets SA-266/SA-516 (VERIFY) |
| 10 | Dimensions / volume | Tubes 19.05 × 1.65 mm, L 3.66 m, triangular pitch 23.8 mm; shell ID ≈ 373 mm; baffle spacing 298 mm (0.80 D_s) |
| 11 | Thermal duty / heat-transfer area | ΔT_lm,cf 17.81 K; F 0.842; U 1,284 W/m²K (fouled; clean 2,968) vs SRC-54 water–water range 800–1500 ✓; A_req 104.0 m², installed 120.9 m² (+16 %) |
| 12 | Pressure drop / head | Tube (storage) 41.4 kPa ≤ 50 kPa budget (A-088 ✓); shell (user) 34.2 kPa (A-103 assumed 30 kPa → updated) |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | 75 mm mineral wool + cladding; casing loss 2 kW (A-104) |
| 15 | Corrosion / fouling allowance | CA 1.5 mm shells/channels; fouling 0.0002 m²K/W each side (A-116) |
| 16 | Connections / nozzles | Storage in/out NPS 3 (L-201/L-202); user in/out NPS 4 (user side, outside Line_List scope); vents/drains each shell, both sides |
| 17 | Instrumentation | TT-201 (storage in), TT-202 (storage out), TT-301 (user return), TT-302/TIC-302 (user supply → SC-201A/B speed), FT-301, PDT-201 (storage-side ΔP), QI-301 (duty) |
| 18 | Utilities | None |
| 19 | Relief devices / safeguards | PSV-301 thermal relief on shell (user) side, set 16 bar(g) (blocked-in user side heated by storage side); tube-rupture case: storage side 23 bar → user side 15 bar — PSV-301 relief capacity for tube rupture to be checked P14 |
| 20 | Footprint | 3 shells stacked ≈ 4.7 m × 1.5 m (incl. channel heads, bundle pull space 3.7 m) |
| 21 | Cleaning / maintenance access | Fixed tubesheet: tube side mechanically cleanable (channel covers); shell side chemical cleaning only (clean treated water both sides); isolation and bypass HV-201 |
| 22 | Standard / code to verify | TEMA (class R or C, VERIFY); ASME VIII-1 / IS 2825 for pressure parts |
| 23 | Assumptions, uncertainty, margins | Kern shell-side method ±25 % (U-37); U from film coefficients cross-checked with SRC-54; area margin 15 % (A-115); geometry A-117; ΔP budgets A-119 |
| 24 | Governing equations and calculation references | EQ-X01, EQ-X03, EQ-X05…X07 (ε-NTU N-shell, Gnielinski, Kern) — CALC-11 §2 |
| 25 | Normal and upset checks | normal (as designed, clean+fouled area margin): Q = 2.043 MW, user out 180.9 °C, storage out 148.7 °C; turndown 30 % (both flows 0.30×): Q = 0.647 MW, user out 183.2 °C, storage out 145.3 °C; upset: storage inlet −10 K (late discharge), storage flow 1.25×: Q = 1.990 MW, user out 179.8 °C, storage out 151.8 °C; upset: user return +10 K (150 °C): Q = 1.747 MW, user out 185.0 °C, storage out 157.4 °C |
