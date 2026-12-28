# ENERGY-025 — P11 Preliminary Equipment Datasheets (all 28, combined)

Individual files: `03_calcs/Datasheets/DS_*.md`; workbook `Datasheets_P11.xlsx`.

---

## Datasheet — E-201 (Base): Discharge heat exchanger (HX-D)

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

---

## Datasheet — E-701 (Base): Cushion vent condenser (measure M4)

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

---

## Datasheet — INS/HT-Base (Base): Insulation and heat-tracing schedule

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | Thermal insulation of TK-101A–D, piping, E-201, E-701; freeze-protection tracing HT-701…704 on small-bore dead legs |
| 2 | Equipment type | Mineral wool + aluminium cladding; self-regulating electric tracing (dead legs only) |
| 3 | Quantity / sparing | — |
| 4 | Fluid / phase | — |
| 5 | Capacity and operating range (turndown) | Vessels 325 mm; lines 75 mm (CALC-08); tracing ≈ 40 m small-bore at maintain 5 °C (A-125) |
| 6 | Flow: normal / min / max | n/a |
| 7 | Temperature: normal / design | Service ≤ 230 °C |
| 8 | Pressure: normal / design | n/a |
| 9 | Material of construction | Mineral wool k(T) per SRC-45 (A-042r); Al cladding ε 0.15 (A-043) |
| 10 | Dimensions / volume | Vessel insulation ≈ 4 × 125 m² × 0.325 m |
| 11 | Thermal duty / heat-transfer area | Vessel loss 275 kWh/day; piping 179 kWh/day (CALC-10) |
| 12 | Pressure drop / head | n/a |
| 13 | Power | Tracing ≈ 0.2–0.4 kW only below 5 °C ambient (estimate) |
| 14 | Insulation and heat-loss basis | CALC-08 surface model; idle-line cool-down CALC-10 (OI-39) |
| 15 | Corrosion / fouling allowance | CUI inspection points (P14) |
| 16 | Connections / nozzles | n/a |
| 17 | Instrumentation | TC on traced legs; tracing panel alarms |
| 18 | Utilities | Electricity 230 V tracing |
| 19 | Relief devices / safeguards | Personnel protection where surface > 60 °C |
| 20 | Footprint | — |
| 21 | Cleaning / maintenance access | Removable boxes on flanges/valves |
| 22 | Standard / code to verify | IS/ASTM C547 insulation; IEC 60079 if any hazardous area (none expected for base) |
| 23 | Assumptions, uncertainty, margins | A-042r, A-043, A-125 |
| 24 | Governing equations and calculation references | EQ-L01…L11 (CALC-08), EQ-B03 (CALC-10) |
| 25 | Normal and upset checks | Water lines cannot freeze from air temperature at the 1.8 °C record minimum (CALC-08 §5); dead legs traced |

---

## Datasheet — P-201A/B (Base): Discharge circulation pumps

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

---

## Datasheet — PK-601 (Base): N₂ pressurisation package (cushion)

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

---

## Datasheet — PK-704 (Base): Treated make-up water package

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | PK-704 — deaerated treated make-up water to the cold zone (replaces vented/condensed-out water and sampling) |
| 2 | Equipment type | Skid: storage tank T-704 (N₂-blanketed), dosing pumps P-704A/B (positive displacement, high pressure) |
| 3 | Quantity / sparing | Tank 1; pumps 2 × 100 % |
| 4 | Fluid / phase | Treated deaerated water (DM/softened quality — P13), liquid |
| 5 | Capacity and operating range (turndown) | Demand 26.8 kg/day with E-701 (227 kg/day without); pump design 10 kg/h; tank 1.0 m³ ≈ 37 days |
| 6 | Flow: normal / min / max | Intermittent on level/inventory demand; 0–10 kg/h |
| 7 | Temperature: normal / design | 25 °C / 60 °C |
| 8 | Pressure: normal / design | Pump discharge ≥ 25 bar(a) / 30 bar(g) |
| 9 | Material of construction | Tank SS 304; pumps SS |
| 10 | Dimensions / volume | T-704 1.0 m³ |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | ≈ 24 bar differential |
| 13 | Power | ≈ 0.1 kW each (estimate) |
| 14 | Insulation and heat-loss basis | None |
| 15 | Corrosion / fouling allowance | n/a (SS) |
| 16 | Connections / nozzles | DN15 to cold header (L-203) |
| 17 | Instrumentation | LT-704, AT-704 (conductivity), FQI-704 |
| 18 | Utilities | Treated water supply (plant), N₂ blanket |
| 19 | Relief devices / safeguards | PSV on pump discharge (vendor); NRV-704 |
| 20 | Footprint | ≈ 2 × 1.5 m |
| 21 | Cleaning / maintenance access | Tank manway |
| 22 | Standard / code to verify | Water quality per P13 (VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-110 make-up at 25 °C; with/without E-701 per CALC-10 M4 |
| 24 | Governing equations and calculation references | EQ-A5.1 / EQ-A7.12 (CALC-10 §5) |
| 25 | Normal and upset checks | Make-up unavailable: inventory falls ≈ 27 kg/day (0.01 %/day) — non-critical; high conductivity → alarm (P12) |

---

## Datasheet — PSV-Base (Base): Relief devices (preliminary list)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | PSV-101A–D (one per vessel), PSV-301 (E-201 shell/user side thermal & tube-rupture), PSV-601 (N₂ supply downstream of PCV), PSV-704 (make-up pump discharge, vendor) |
| 2 | Equipment type | Spring-loaded safety relief valves (conventional or balanced — P14) |
| 3 | Quantity / sparing | One per protected item; changeover pair on vessels if continuous operation required (P14) |
| 4 | Fluid / phase | PSV-101: N₂/steam vapour (cushion) or two-phase in fire case; PSV-301: water/steam |
| 5 | Capacity and operating range (turndown) | Sizing NOT RUN — P14 (API 520/521 VERIFY) |
| 6 | Flow: normal / min / max | Governing cases to evaluate: fire (insulated vessel credit), N₂ regulator fail-open (≤ 15.6 kg/h), blocked-in thermal expansion, tube rupture (E-201) |
| 7 | Temperature: normal / design | 230 °C |
| 8 | Pressure: normal / design | Set: PSV-101 ≤ 25 bar(g); PSV-301 16 bar(g); PSV-601 below vessel set (P14) |
| 9 | Material of construction | CS body, SS trim |
| 10 | Dimensions / volume | TBD P14 (vessel nozzle N4 reserved) |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Inlet loss ≤ 3 % of set (practice, VERIFY) |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | Inlet piping insulated |
| 15 | Corrosion / fouling allowance | n/a |
| 16 | Connections / nozzles | Discharge to safe location (steam/N₂ to atmosphere via silencer) |
| 17 | Instrumentation | Lift indication optional |
| 18 | Utilities | None |
| 19 | Relief devices / safeguards | Locked-open isolation if changeover valves used |
| 20 | Footprint | On vessel top |
| 21 | Cleaning / maintenance access | Removable for bench testing |
| 22 | Standard / code to verify | API 520/521; ASME VIII-1 UG-125…; IBR/state rules (VERIFY) |
| 23 | Assumptions, uncertainty, margins | Set = design pressure (A-056) |
| 24 | Governing equations and calculation references | P14 hazard screening |
| 25 | Normal and upset checks | NOT RUN — P14 |

---

## Datasheet — S-201A/B (Base): Pump suction strainers

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | S-201A/B — protect P-201A/B from diffuser/vessel debris (start-up and after maintenance) |
| 2 | Equipment type | Simplex basket strainer, bolted cover, one per pump |
| 3 | Quantity / sparing | 2 (one per pump; standby pump provides redundancy) |
| 4 | Fluid / phase | Water 150 °C liquid |
| 5 | Capacity and operating range (turndown) | 37.8 m³/h rated |
| 6 | Flow: normal / min / max | 7.72 / 2.32 / 9.65 kg/s |
| 7 | Temperature: normal / design | 150 / 230 °C |
| 8 | Pressure: normal / design | 23.2 bar(a) / 27.1 bar(g) |
| 9 | Material of construction | Body CS; basket stainless 316 |
| 10 | Dimensions / volume | NPS 5 line size; perforated basket with mesh (aperture 0.5–1 mm, A-122), open area ≥ 3 × pipe area |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | 0.10 bar clean at normal flow (A-093, ±50 %, SRC-52); alarm at 0.25 bar (P12) |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | Removable insulation jacket |
| 15 | Corrosion / fouling allowance | CA 1.5 mm |
| 16 | Connections / nozzles | NPS 5 flanged in/out; DN15 drain; DN15 vent |
| 17 | Instrumentation | PDT-201A/B |
| 18 | Utilities | None |
| 19 | Relief devices / safeguards | Pump isolation boundary includes strainer |
| 20 | Footprint | In-line |
| 21 | Cleaning / maintenance access | Basket removal with pump isolated and drained to X-703 |
| 22 | Standard / code to verify | ASME B16.5 flanges / B31.3 (VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-093 ΔP ±50 % |
| 24 | Governing equations and calculation references | EQ-H10 (CALC-09) |
| 25 | Normal and upset checks | Blocked basket → PDI high alarm → switch to standby pump; NPSHa margin remains > 100 m even at 1 bar strainer ΔP ✓ |

---

## Datasheet — SC-701 / X-703 (Base): Sampling cooler and drain/waste route

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | SC-701 sample cooler (water chemistry sampling); X-703 maintenance drain route (vessel/loop drain via cooling to ≤ 60 °C) — waste stream W-703 |
| 2 | Equipment type | SC-701: coil-in-shell sample cooler; X-703: drain header + portable/temporary drain cooler + drain pit (A-124) |
| 3 | Quantity / sparing | SC-701 ×1; X-703 header ×1 |
| 4 | Fluid / phase | Water 150–210 °C → < 40 °C (sample); drained water ≤ 60 °C |
| 5 | Capacity and operating range (turndown) | Sample 10 kg/cycle (A-111); full vessel drain 69 t (once per inspection interval, P14) |
| 6 | Flow: normal / min / max | Sample ≈ 0.02 kg/s while sampling; drain ≤ 1 kg/s |
| 7 | Temperature: normal / design | 230 °C design (hot side) |
| 8 | Pressure: normal / design | 25 bar(g) hot side; cooling water 6 bar(g) |
| 9 | Material of construction | SS 316 coil |
| 10 | Dimensions / volume | SC-701 ≈ 0.3 m² |
| 11 | Thermal duty / heat-transfer area | ≈ 15 kW during sampling (0.02 kg/s × ΔT 180 K) |
| 12 | Pressure drop / head | n/a |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | Personnel protection only |
| 15 | Corrosion / fouling allowance | SS |
| 16 | Connections / nozzles | From N10 (DN15) and N6 (DN50) drains |
| 17 | Instrumentation | AT-701 (O₂, pH, conductivity) |
| 18 | Utilities | Cooling water ≈ 0.5 m³/h intermittent (plant utility, P13) |
| 19 | Relief devices / safeguards | Double block-and-bleed on drains; sample cooler cooling-water flow interlock (manual) |
| 20 | Footprint | ≈ 1 × 1 m sample panel |
| 21 | Cleaning / maintenance access | Panel at grade |
| 22 | Standard / code to verify | Effluent discharge consent / local rules (P13, VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-111, A-124 |
| 24 | Governing equations and calculation references | CALC-10 §5 (W-703) |
| 25 | Normal and upset checks | Drain of hot water without cooling prevented by procedure + TI on drain; drain water quality checked before discharge |

---

## Datasheet — TK-101A–D (Base): Pressurised hot-water storage vessels

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | TK-101A, TK-101B, TK-101C, TK-101D — stratified pressurised-water thermal storage (direct charge from heat source, discharge via E-201) |
| 2 | Equipment type | Vertical cylindrical pressure vessel, 2:1 ellipsoidal heads, skirt-supported; top and bottom radial stratification diffusers; common gas-cushion header |
| 3 | Quantity / sparing | 4 × 25 % (no spare; one vessel can be isolated for inspection with 75 % capacity remaining) |
| 4 | Fluid / phase | Treated, deaerated water, single-phase liquid (subcooled ≥ 10 K, EQ-V06); gas space N₂ + saturated steam (≈82 mol % steam at 210 °C, CALC-10 §2.3) |
| 5 | Capacity and operating range (turndown) | Gross 85.5 m³ each, 342.1 m³ total; water 277.0 t; E_nom 18.41 MWh_th (150→210 °C); hot inventory swings 7–88 % of capacity over the daily cycle (CALC-10). Turndown: any flow 0–1.25 × rated |
| 6 | Flow: normal / min / max | Charge 8.86 kg/s total (CALC-10; design 9.10) ÷ 4; discharge 7.72 kg/s normal ÷ 4; min 0.30 ×, max 1.25 × (A-087) |
| 7 | Temperature: normal / design | Hot zone 207.7–209.3 °C, cold zone 149.1–149.7 °C / design 230 °C (A-055); MDMT to verify (outdoor, 1.8 °C record min) |
| 8 | Pressure: normal / design | 23.20 bar(a) gas cushion (= p_sat(220 °C)), +1.0 bar hydrostatic at bottom / design 25 bar(g); **external pressure / vacuum: OPEN (OI-86)** — P23b EQ-V09: closed cool-down to 2 °C with N₂ lost ends at 0.62 bar(a); the P07 value of 3.81 bar(a) neglected the steam share of the cushion and is superseded (P24 Rev B) |
| 9 | Material of construction | Shell/heads SA-516 Gr 70 or IS 2002 equivalent (allowable stress 138 MPa from secondary source SRC-43/44, VERIFY ASME II-D); nozzles SA-105/SA-106 B; internals (diffusers) carbon steel; external aluminium cladding |
| 10 | Dimensions / volume | ID 3.2 m × T/T 9.57 m, overall 11.17 m; shell ≥ 37.5 mm, heads ≥ 37.1 mm incl. CA (screening, E = 0.85); steel ≈ 34.7 t each (no nozzles/skirt); operating mass ≈ 104 t each |
| 11 | Thermal duty / heat-transfer area | Charge ≈ 2.37 MW_th (7 h); discharge 2.00 MW_th storage side (8 h) |
| 12 | Pressure drop / head | Diffuser ΔP 0.18–0.19 kPa each (K = 2.0, A-092; CALC-09). Vessel internal pressure is NOT a pump duty (SR-4) |
| 13 | Power | None (static equipment) |
| 14 | Insulation and heat-loss basis | 325 mm mineral wool + Al cladding (CALC-08 t_sel); loss 14.9 kW all-hot at 27 °C ambient, cycle mean 11.5 kW (CALC-10); skirt hot-box detail |
| 15 | Corrosion / fouling allowance | CA 1.5 mm (A-059); O₂ < limits by deaerated make-up and N₂ cushion; water chemistry per P13 |
| 16 | Connections / nozzles | Per CALC-07 CB.7: N1 hot diffuser (NPS 2), N2 cold diffuser (NPS 2), N3 N₂ cushion DN25, N4 PSV (size P14), N5 vent → E-701 DN50, N6 bottom drain DN50, N7a/b level taps, N8 multipoint TC well DN80, N9 manway DN500, N10 sample DN15, N11 gas-balance header DN50 |
| 17 | Instrumentation | TT-101A1…D6 (6-point stratification profile per vessel), LT-101A–D (gas/liquid interface, GWR), PT-101A–D, LSHH-101A–D / LSLL-101A–D (independent), TT-gas header; see Instrument_Index.csv |
| 18 | Utilities | N₂ via PK-601 (≈73 kg/day); treated make-up water via PK-704; no electricity |
| 19 | Relief devices / safeguards | PSV-101A–D set ≤ 25 bar(g) (sizing NOT RUN — P14, API 520/521 VERIFY: fire, N₂ regulator failure, blocked outlet); PSV-601 on N₂ supply; E-701 vent condenser; LSHH trips XV-101; vessel isolation XV-1A1…D2 |
| 20 | Footprint | 4 vessels in a row, insulated OD ≈ 3.9 m, 1.5 m clear spacing (A-057): ≈ 20.1 m × 3.9 m plus 3 m access aisle → ≈ 20 × 7 m pad |
| 21 | Cleaning / maintenance access | DN500 manway per vessel for diffuser inspection; platform at top nozzles; drain via SC-701/X-703; one vessel isolatable while three remain in service |
| 22 | Standard / code to verify | ASME VIII-1 or IS 2825 (VERIFY scope); state pressure-vessel / Factories Act rules (DR-49); IBR non-applicability to be confirmed; SMPV(U) for any N₂ receiver > 1000 L (DR-57). No compliance claimed (SR-6) |
| 23 | Assumptions, uncertainty, margins | f_use 0.90 (A-051); 5 % dead zone (A-052); 5 % inventory margin (A-050); allowable stress parametric/secondary (A-047r); gas-space saturation upper bound (U-34) |
| 24 | Governing equations and calculation references | EQ-S01, EQ-V01…V07, EQ-V10 (CALC-07 CB.1–CB.9); EQ-L01…L11 (CALC-08); EQ-B02 (CALC-10) |
| 25 | Normal and upset checks | Normal: min ullage 20.7 m³ ≥ 5 % of gross (17.1 m³) ✓ (CALC-10). Upset: N₂ loss during cool-down → 0.62 bar(a) at 2 °C, **vacuum — FAIL, OI-86 open** (P23b EQ-V09; supersedes the P07 3.81 bar(a) result); overtemperature: T_sat(23.2 bar) = 220 °C, alarm at 215 °C (P12); charge with T_S101 > 215 °C → divert/stop (XV-101); loss of cushion pressure → flashing risk in hot zone (alarm PT-601 low, P12) |

---

## Datasheet — VLV-Base (Base): Valve schedule (actuated, control, check, manual major)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | XV-101 (S-101 charge inlet isolation, fail-close), XV-102 (3-way divert of off-spec charge to cold header, SC-08), XV-103 (S-102 outlet, fail-close), XV-1A1…XV-1D2 (vessel hot/cold port isolation, actuated), HV-201 (E-201 storage bypass, manual locked-closed), FV-401 (min-flow recirculation), PV-601A (N₂ admit, fail-close), PV-601B (vent, fail-close), NRV-201A/B (pump discharge check), NRV-101 (charge inlet check) |
| 2 | Equipment type | XV: quarter-turn ball or gate with actuator; FV-401: globe control valve, equal %; PV-601A/B: small globe (gas); NRV: swing or dual-plate check |
| 3 | Quantity / sparing | As listed (8 vessel port XVs) |
| 4 | Fluid / phase | Water liquid; PV-601: N₂ / N₂ + steam |
| 5 | Capacity and operating range (turndown) | FV-401: 9.1 m³/h at ΔP 2.12 bar → Kv 6.0, select Kv ≈ 7.5 (+25 %); PV-601A/B: 0–16 kg/h N₂ (vendor sizing) |
| 6 | Flow: normal / min / max | Per line (Line_List.csv) |
| 7 | Temperature: normal / design | 150–210 °C / 230 °C |
| 8 | Pressure: normal / design | 23.2 bar(a) / 27.1 bar(g) loop; pressure class ASME 300 (VERIFY B16.34 P-T rating at 230 °C) |
| 9 | Material of construction | Bodies A216 WCB / A105; trim SS; seats metal (hot water) |
| 10 | Dimensions / volume | XV-101/103 NPS 4; XV-102 NPS 4 3-way; XV-1xx NPS 2; FV-401 NPS 2 (trim per Kv); PV-601A/B DN15 |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Isolation valves in CALC-09 3-K losses (gate K); FV-401 takes pump shut-off head |
| 13 | Power | Actuators: electric or pneumatic (instrument air or N₂ — P12) |
| 14 | Insulation and heat-loss basis | Removable jackets |
| 15 | Corrosion / fouling allowance | Body CA per B16.34 |
| 16 | Connections / nozzles | Flanged |
| 17 | Instrumentation | ZSO/ZSC limit switches on all XV; positioners on FV/PV |
| 18 | Utilities | Actuator air/power |
| 19 | Relief devices / safeguards | Fail positions above (P12 confirms); locked-open on PSV paths |
| 20 | Footprint | In-line |
| 21 | Cleaning / maintenance access | Double isolation on 23 bar hot-water equipment boundaries (P&ID safe-isolation boundaries) |
| 22 | Standard / code to verify | ASME B16.34, IEC 60534 (control valve sizing), B31.3 |
| 23 | Assumptions, uncertainty, margins | Kv by ISO/IEC liquid formula Kv = Q√(SG/ΔP) (incompressible, non-choked — check cavitation at 150 °C with p_v 4.8 bar: P2 ≫ p_v ✓) |
| 24 | Governing equations and calculation references | CALC-11 §6; CALC-09 §6 (authority/VFD) |
| 25 | Normal and upset checks | Throttling not used for flow control (VFD); FV-401 only below 30 % flow; XV-101 closes on LSHH/TSHH (P12) |

---

## Datasheet — E-201 (Alt-1): Discharge heat exchanger (HX-D), oil/water

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | E-201 — T66 (shell side) heats user pressurised hot water (tube side) |
| 2 | Equipment type | Shell-and-tube, 1-1 single-pass (true counterflow) shells in series; 2 shells × 101 tubes |
| 3 | Quantity / sparing | 1 train |
| 4 | Fluid / phase | T66 liquid / water liquid |
| 5 | Capacity and operating range (turndown) | Duty 2.003 MW; turndown 30 % |
| 6 | Flow: normal / min / max | Oil 6.59 kg/s; user 11.53 kg/s; 0.30–1.25 × |
| 7 | Temperature: normal / design | Oil 292.6 → 160 °C; user 140 → 180 °C / oil side 330 °C, user side 230 °C |
| 8 | Pressure: normal / design | Oil ≈ 1–3 bar(a) / 10 bar(g) (A-073/P09); user 15 bar(a) / 16 bar(g) |
| 9 | Material of construction | CS throughout (T66 non-corrosive, SRC-03); tubes seamless CS |
| 10 | Dimensions / volume | Tubes 19.05 × 1.65 mm, L 6.1 m; shell ID ≈ 280 mm; baffle spacing 280 mm |
| 11 | Thermal duty / heat-transfer area | ΔT_lm,cf 53.59 K; F 1.000; U 584 W/m²K (clean 787) vs SRC-54 light oils–water 350–700 ✓; A_req 64.0 m², installed 73.7 m² |
| 12 | Pressure drop / head | Oil (shell) 27.9 kPa ≤ 50 kPa (A-088 ✓); user (tube) 4.5 kPa |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | 100 mm mineral wool; casing loss 3 kW (A-104) |
| 15 | Corrosion / fouling allowance | CA 1.0 mm; fouling 0.0002 m²K/W each side (A-116) |
| 16 | Connections / nozzles | Oil NPS 3; user NPS 4; vents/drains |
| 17 | Instrumentation | TT-201/202, TT-301/302 (TIC-302 → SC-201A/B), FT-301, PDT-201, QI-301 |
| 18 | Utilities | None |
| 19 | Relief devices / safeguards | PSV-301 user side (thermal, set 16 bar(g)); tube rupture: water into hot oil → steam flash in oil system (hazard, P14) — user side at higher pressure than oil |
| 20 | Footprint | 2 shells ≈ 7.1 × 1.5 m |
| 21 | Cleaning / maintenance access | Tube side (water) mechanically cleanable; shell side (oil) chemical |
| 22 | Standard / code to verify | TEMA, ASME VIII-1 / IS 2825 |
| 23 | Assumptions, uncertainty, margins | Kern ±25 % (U-37); A-115…A-117, A-119 |
| 24 | Governing equations and calculation references | EQ-X01, EQ-X03, EQ-X05…X07 — CALC-11 §2 |
| 25 | Normal and upset checks | normal (as designed, clean+fouled area margin): Q = 2.073 MW, user out 181.5 °C; turndown 30 % (both flows 0.30×): Q = 0.679 MW, user out 185.3 °C; upset: storage inlet −10 K (late discharge), storage flow 1.25×: Q = 2.282 MW, user out 185.7 °C; upset: user return +10 K (150 °C): Q = 1.937 MW, user out 188.8 °C — **tube rupture is a key hazard for oil/water HX (water flashing in 300 °C oil), P14** |

---

## Datasheet — E-701/V-701/FA-701 (Alt-1): Blanket vent system (oil-vapour condenser, knock-out pot, flame arrester)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | E-701 condenser + V-701 knock-out pot + FA-701 flame arrester — removes flammable T66 vapour from TK-201 blanket vent (OI-38, R-22) |
| 2 | Equipment type | Finned-tube/coil condenser cooled by cold-leg oil slip-stream; vertical KO pot; end-of-line deflagration flame arrester |
| 3 | Quantity / sparing | 1 each |
| 4 | Fluid / phase | N₂ + T66 vapour (73/27 mol %) → condensate T66 |
| 5 | Capacity and operating range (turndown) | Duty avg 273 W, design 1.0 kW; condenses ≈ 12.3 kg/cycle (CALC-10 M4) |
| 6 | Flow: normal / min / max | Vent gas ≈ 2.3 kg/h during charge |
| 7 | Temperature: normal / design | Gas 296 → 173 °C / 330 °C |
| 8 | Pressure: normal / design | +5 kPa(g) / +7.5 kPa(g) (tank envelope) |
| 9 | Material of construction | CS |
| 10 | Dimensions / volume | E-701 1.58 m²; V-701 ≈ 50 L |
| 11 | Thermal duty / heat-transfer area | U = 20 W/m²K (gas-film controlled; SRC-54 gases–water 5–35); LMTD 47.4 K; A_req 1.05 m² |
| 12 | Pressure drop / head | < 0.5 kPa (must stay within blanket PVRV margin) |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | Insulated (coolant 160 °C) |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | From TK-201 N5; condensate to TK-201 via V-701 seal leg |
| 17 | Instrumentation | TT-701, LG/LSH-701 |
| 18 | Utilities | None |
| 19 | Relief devices / safeguards | FA-701 on atmospheric outlet; vent routed to safe location (P14 hazardous-area classification) |
| 20 | Footprint | On tank roof |
| 21 | Cleaning / maintenance access | Isolable; KO pot drain |
| 22 | Standard / code to verify | ISO 16852 (flame arresters), IEC 60079-10-1 area classification (VERIFY) |
| 23 | Assumptions, uncertainty, margins | Saturated ullage (U-34); design ×3 duty |
| 24 | Governing equations and calculation references | CALC-11 §4; CALC-10 §9 |
| 25 | Normal and upset checks | Coolant loss: vapour passes FA-701 → alarm TT-701 high; oil loss 3.8 t/yr without E-701 |

---

## Datasheet — INS/HT-Alt-1 (Alt-1): Insulation, heat tracing and N₂ blanket

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | Insulation of storage and oil lines; heat-tracing circuits HT-101…104 on oil lines and pump casings (maintain ≥ 20 °C); N₂ blanket regulator PCV-601 |
| 2 | Equipment type | Mineral wool + Al cladding; self-regulating/power-limiting tracing rated for exposure ≥ 330 °C (VERIFY product class, no vendor) |
| 3 | Quantity / sparing | 4 tracing circuits (A-125) |
| 4 | Fluid / phase | — |
| 5 | Capacity and operating range (turndown) | Tracing 5.1 W/m × 146 m = 0.75 kW design (CALC-08 basis at 2 °C) |
| 6 | Flow: normal / min / max | n/a |
| 7 | Temperature: normal / design | Maintain 20 °C; exposure 330 °C |
| 8 | Pressure: normal / design | n/a |
| 9 | Material of construction | Mineral wool (SRC-45) |
| 10 | Dimensions / volume | Lines 75 mm |
| 11 | Thermal duty / heat-transfer area | Piping loss 141 kWh/day (CALC-10) |
| 12 | Pressure drop / head | n/a |
| 13 | Power | 0 in normal cycle (thermostat); design load above |
| 14 | Insulation and heat-loss basis | CALC-08; CALC-10 idle-line model |
| 15 | Corrosion / fouling allowance | Oil-soaked insulation fire risk → non-absorbent insulation near flanges (P14) |
| 16 | Connections / nozzles | n/a |
| 17 | Instrumentation | TC per circuit; tracing panel alarms |
| 18 | Utilities | Electricity |
| 19 | Relief devices / safeguards | Tracing over-temperature limiter |
| 20 | Footprint | — |
| 21 | Cleaning / maintenance access | Removable boxes |
| 22 | Standard / code to verify | IEC 60079-30 if hazardous area; IEEE 515 (VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-084, A-125 |
| 24 | Governing equations and calculation references | CALC-08 §5 |
| 25 | Normal and upset checks | Cold day (2 °C): idle lines stay ≥ 20 °C over 17 h (τ ≈ 68 h to 11 °C, CALC-08) ✓; extended outage → drain-back to TK-703 |

---

## Datasheet — P-101A/B (Alt-1): Charge return pumps (oil)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | P-101A/B — draws cold T66 from TK-201 bottom and returns it to the heat source at S-102 (5 bar(g), A-086) |
| 2 | Equipment type | Centrifugal hot-oil pump with VFD |
| 3 | Quantity / sparing | 2 × 100 % |
| 4 | Fluid / phase | T66 ≈ 160–165 °C liquid |
| 5 | Capacity and operating range (turndown) | Rated 36.6 m³/h × 57.9 m |
| 6 | Flow: normal / min / max | 7.47 kg/s (CALC-10) / 30 % / 125 % |
| 7 | Temperature: normal / design | 160–165 °C / 330 °C |
| 8 | Pressure: normal / design | Δp 455 kPa normal (incl. 495 kPa end pressure); casing 10 bar(g) |
| 9 | Material of construction | As P-201 |
| 10 | Dimensions / volume | Suction NPS 5, discharge NPS 3 |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Head 57.9 m rated; NPSHa ≥ 17.8 m |
| 13 | Power | Shaft 8.79 kW; motor 11 kW; daily 51.0 kWh (CALC-10) |
| 14 | Insulation and heat-loss basis | Insulated, traced |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | Strainer S-101A/B; NRV-101A/B; isolation |
| 17 | Instrumentation | FT-101, PT-101A/B, PDT-101A/B, VT-101A/B, SC-101A/B |
| 18 | Utilities | Electricity |
| 19 | Relief devices / safeguards | Min-flow line; high discharge pressure trip (S-102 blocked) |
| 20 | Footprint | ≈ 3.5 × 2.5 m |
| 21 | Cleaning / maintenance access | Drain to TK-703 |
| 22 | Standard / code to verify | As P-201 |
| 23 | Assumptions, uncertainty, margins | S-102 pressure A-086 dominates head |
| 24 | Governing equations and calculation references | CALC-09 §4 |
| 25 | Normal and upset checks | Cold restart 60 °C governs Δp 462 kPa (CALC-09 §7) within 11 kW |

---

## Datasheet — P-201A/B (Alt-1): Discharge circulation pumps (oil)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | P-201A/B — T66 circulation, cold leg (after E-201) → TK-201 bottom |
| 2 | Equipment type | Centrifugal, hot-oil service (ISO 2858 type, VERIFY), seal-less or mechanical seal suitable for hot oil; VFD |
| 3 | Quantity / sparing | 2 × 100 % |
| 4 | Fluid / phase | T66 at 150–160 °C, liquid |
| 5 | Capacity and operating range (turndown) | Rated 31.0 m³/h × 15.6 m; 30 % turndown by VFD |
| 6 | Flow: normal / min / max | 6.30 / 1.89 / 7.88 kg/s |
| 7 | Temperature: normal / design | 150–160 °C / 330 °C (A-055) |
| 8 | Pressure: normal / design | Δp 83 kPa (CALC-09) → 61 kPa (CALC-11); casing 10 bar(g) |
| 9 | Material of construction | Cast steel / ductile iron (VERIFY for 330 °C); SS impeller |
| 10 | Dimensions / volume | Suction NPS 5, discharge NPS 3 |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Head 9.3 → 6.8 m; NPSHa ≥ 7.5 m vs NPSH3 3 m (ratio ≥ 1.3 ✓) |
| 13 | Power | Shaft rated 2.01 → 1.46 kW; motor 3.0 kW; cold restart 60 °C governs (CALC-09 §7) |
| 14 | Insulation and heat-loss basis | Insulated casing; traced |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | Strainer S-201A/B, NRV, isolation, warm-up bypass |
| 17 | Instrumentation | PT-201A/B, PT-202, PDT-201A/B, VT-201A/B, SC-201A/B, FIC-401 |
| 18 | Utilities | Electricity |
| 19 | Relief devices / safeguards | FV-401 min-flow; low-suction trip; leak detection (oil) |
| 20 | Footprint | ≈ 3.5 × 2.5 m |
| 21 | Cleaning / maintenance access | Drain to TK-703 |
| 22 | Standard / code to verify | ISO 2858/5199 or API 610 (VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-087, A-090, A-094, A-101 |
| 24 | Governing equations and calculation references | CALC-09 §4, §7; CALC-11 §3 |
| 25 | Normal and upset checks | Motor margin after HX update ✓; cold restart (60 °C oil) Δp up to 131 kPa within motor (CALC-09 §7) |

---

## Datasheet — S-101A/B, S-201A/B (Alt-1): Pump suction strainers (oil)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | S-101A/B, S-201A/B — protect oil pumps (debris, filler fines in Alt-1) |
| 2 | Equipment type | Simplex basket strainer per pump |
| 3 | Quantity / sparing | One per pump |
| 4 | Fluid / phase | T66 150–165 °C |
| 5 | Capacity and operating range (turndown) | Pump rated flow |
| 6 | Flow: normal / min / max | Per pump datasheet |
| 7 | Temperature: normal / design | 150–165 / 330 °C |
| 8 | Pressure: normal / design | ≈ 1–2 bar(a) / 10 bar(g) |
| 9 | Material of construction | CS body, SS basket |
| 10 | Dimensions / volume | NPS 5; aperture 0.5–1 mm (A-122); finer basket for Alt-1 start-up (filler fines) |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | 0.10 bar clean (A-093); alarm 0.25 bar |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | Removable jacket, traced |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | Flanged; drain to TK-703 |
| 17 | Instrumentation | PDT-201A/B, PDT-101A/B |
| 18 | Utilities | None |
| 19 | Relief devices / safeguards | Within pump isolation boundary |
| 20 | Footprint | In-line |
| 21 | Cleaning / maintenance access | Basket removal with pump isolated, oil drained |
| 22 | Standard / code to verify | B16.5 / B31.3 |
| 23 | Assumptions, uncertainty, margins | A-093 ±50 % |
| 24 | Governing equations and calculation references | CALC-09 |
| 25 | Normal and upset checks | Fines carry-over from bed (Alt-1) → PDI high → standby pump; NPSHa margin Alt-1 P-201 7.5 m — strainer ΔP 1 bar would erode it → alarm at 0.25 bar is essential |

---

## Datasheet — TK-201 (Alt-1): Thermocline storage tank (T66 + quartzite/sand)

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

---

## Datasheet — TK-703/P-703 (Alt-1): Oil drain / first-fill tank and transfer pump

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | TK-703 — receives drained loop/HX oil (drain-back for long outages, CALC-08 §5) and stores fresh oil for first fill and make-up; P-703 transfer pump |
| 2 | Equipment type | Horizontal atmospheric tank, N₂-blanketed, heat-traced; gear pump |
| 3 | Quantity / sparing | 1 + 1 pump (portable spare acceptable) |
| 4 | Fluid / phase | T66 ≤ 200 °C on receipt (drain cooled via loop first) |
| 5 | Capacity and operating range (turndown) | 10 m³ (loop + HX inventory ≈ 3–6.3 m³ + make-up drums) (A-126) |
| 6 | Flow: normal / min / max | Transfer 5 m³/h |
| 7 | Temperature: normal / design | 40–200 °C / 250 °C |
| 8 | Pressure: normal / design | +5 kPa(g) / +7.5/−0.5 kPa(g) |
| 9 | Material of construction | CS |
| 10 | Dimensions / volume | ≈ D 2.0 m × L 3.5 m |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Pump ≈ 3 bar |
| 13 | Power | Pump ≈ 1.5 kW (estimate) |
| 14 | Insulation and heat-loss basis | 50 mm + tracing to keep oil ≥ 20 °C (pumpable, A-048) |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | Drain header in; fill/transfer out; blanket; vent via FA |
| 17 | Instrumentation | LT-703, TT-703 |
| 18 | Utilities | N₂, tracing power |
| 19 | Relief devices / safeguards | PVRV-703; bund 110 % |
| 20 | Footprint | ≈ 4.5 × 2.5 m in bund |
| 21 | Cleaning / maintenance access | Manway |
| 22 | Standard / code to verify | API 650/IS 803 style atmospheric tank ≤ 260 °C (VERIFY); Petroleum Rules (T66 flash point 170–184 °C, SRC-03/04 — classification VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-126 |
| 24 | Governing equations and calculation references | CALC-08 §5; CALC-10 §5 (make-up) |
| 25 | Normal and upset checks | First fill: oil heated through the charge loop; 300 °C oil must not be drained directly (procedure) |

---

## Datasheet — VLV/PSV-Alt-1 (Alt-1): Valve and relief schedule (oil system)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | XV-101/XV-103 (charge isolation), XV-102 (off-spec divert), XV-201 (discharge isolation), FV-401 (min-flow), PCV-601 (blanket), PVRV-201/302, PSV-301 (user side), PSV-201 (oil side thermal relief of blocked-in HX/register), NRV-201A/B, NRV-101A/B |
| 2 | Equipment type | As base; fire-safe valves for oil service (API 607 type, VERIFY) |
| 3 | Quantity / sparing | As listed |
| 4 | Fluid / phase | T66; N₂ |
| 5 | Capacity and operating range (turndown) | FV-401: 7.4 m³/h at 1.75 bar → Kv 5.4, select ≈ 6.7 |
| 6 | Flow: normal / min / max | Per Line_List |
| 7 | Temperature: normal / design | 150–300 °C / 330 °C |
| 8 | Pressure: normal / design | ≤ 10 bar(g); ASME class 150/300 (VERIFY P-T at 330 °C) |
| 9 | Material of construction | WCB/A105, SS trim, graphite packing |
| 10 | Dimensions / volume | Line size; FV-401 NPS 2 |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | In CALC-09 |
| 13 | Power | Actuators |
| 14 | Insulation and heat-loss basis | Removable jackets |
| 15 | Corrosion / fouling allowance | B16.34 |
| 16 | Connections / nozzles | Flanged (minimise flanges in oil service — leak/fire) |
| 17 | Instrumentation | Limit switches, positioners |
| 18 | Utilities | Actuator air/power |
| 19 | Relief devices / safeguards | PSV/PVRV sizing NOT RUN — P14 |
| 20 | Footprint | In-line |
| 21 | Cleaning / maintenance access | Drain to TK-703 |
| 22 | Standard / code to verify | B16.34, IEC 60534, API 607, API 2000 (venting) — VERIFY |
| 23 | Assumptions, uncertainty, margins | Kv liquid formula; viscosity correction negligible at 160 °C (μ ≈ 1.3 mPa·s) |
| 24 | Governing equations and calculation references | CALC-11 §6 |
| 25 | Normal and upset checks | Fire case relief and oil-spill bunding: P14 |

---

## Datasheet — E-201 (Alt-2): Discharge heat exchanger (HX-D), oil/water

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

---

## Datasheet — INS/HT-Alt-2 (Alt-2): Insulation, heat tracing and N₂ blanket

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | Insulation of storage and oil lines; heat-tracing circuits HT-101…104 on oil lines and pump casings (maintain ≥ 20 °C); N₂ blanket regulator PCV-601 |
| 2 | Equipment type | Mineral wool + Al cladding; self-regulating/power-limiting tracing rated for exposure ≥ 330 °C (VERIFY product class, no vendor) |
| 3 | Quantity / sparing | 4 tracing circuits (A-125) |
| 4 | Fluid / phase | — |
| 5 | Capacity and operating range (turndown) | Tracing 5.1 W/m × 150 m = 0.77 kW design (CALC-08 basis at 2 °C) |
| 6 | Flow: normal / min / max | n/a |
| 7 | Temperature: normal / design | Maintain 20 °C; exposure 330 °C |
| 8 | Pressure: normal / design | n/a |
| 9 | Material of construction | Mineral wool (SRC-45) |
| 10 | Dimensions / volume | Lines 75 mm |
| 11 | Thermal duty / heat-transfer area | Piping loss 149 kWh/day (CALC-10) |
| 12 | Pressure drop / head | n/a |
| 13 | Power | 0 in normal cycle (thermostat); design load above |
| 14 | Insulation and heat-loss basis | CALC-08; CALC-10 idle-line model |
| 15 | Corrosion / fouling allowance | Oil-soaked insulation fire risk → non-absorbent insulation near flanges (P14) |
| 16 | Connections / nozzles | n/a |
| 17 | Instrumentation | TC per circuit; tracing panel alarms |
| 18 | Utilities | Electricity |
| 19 | Relief devices / safeguards | Tracing over-temperature limiter |
| 20 | Footprint | — |
| 21 | Cleaning / maintenance access | Removable boxes |
| 22 | Standard / code to verify | IEC 60079-30 if hazardous area; IEEE 515 (VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-084, A-125 |
| 24 | Governing equations and calculation references | CALC-08 §5 |
| 25 | Normal and upset checks | Cold day (2 °C): idle lines stay ≥ 20 °C over 17 h (τ ≈ 68 h to 11 °C, CALC-08) ✓; extended outage → drain-back to TK-703 |

---

## Datasheet — P-201A/B (Alt-2): Discharge circulation pumps (oil)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | P-201A/B — T66 circulation, cold leg (after E-201) → TES-301 inlet headers |
| 2 | Equipment type | Centrifugal, hot-oil service (ISO 2858 type, VERIFY), seal-less or mechanical seal suitable for hot oil; VFD |
| 3 | Quantity / sparing | 2 × 100 % |
| 4 | Fluid / phase | T66 at 150–160 °C, liquid |
| 5 | Capacity and operating range (turndown) | Rated 31.0 m³/h × 19.3 m; 30 % turndown by VFD |
| 6 | Flow: normal / min / max | 6.30 / 1.89 / 7.88 kg/s |
| 7 | Temperature: normal / design | 150–160 °C / 330 °C (A-055) |
| 8 | Pressure: normal / design | Δp 101 kPa (CALC-09) → 77 kPa (CALC-11); casing 10 bar(g) |
| 9 | Material of construction | Cast steel / ductile iron (VERIFY for 330 °C); SS impeller |
| 10 | Dimensions / volume | Suction NPS 5, discharge NPS 3 |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Head 11.3 → 8.6 m; NPSHa ≥ 15.0 m vs NPSH3 3 m (ratio ≥ 1.3 ✓) |
| 13 | Power | Shaft rated 2.48 → 1.88 kW; motor 3.0 kW; cold restart 60 °C governs (CALC-09 §7) |
| 14 | Insulation and heat-loss basis | Insulated casing; traced |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | Strainer S-201A/B, NRV, isolation, warm-up bypass |
| 17 | Instrumentation | PT-201A/B, PT-202, PDT-201A/B, VT-201A/B, SC-201A/B, FIC-401 |
| 18 | Utilities | Electricity |
| 19 | Relief devices / safeguards | FV-401 min-flow; low-suction trip; leak detection (oil) |
| 20 | Footprint | ≈ 3.5 × 2.5 m |
| 21 | Cleaning / maintenance access | Drain to TK-703 |
| 22 | Standard / code to verify | ISO 2858/5199 or API 610 (VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-087, A-090, A-094, A-101 |
| 24 | Governing equations and calculation references | CALC-09 §4, §7; CALC-11 §3 |
| 25 | Normal and upset checks | Motor margin after HX update ✓; cold restart (60 °C oil) Δp up to 155 kPa within motor (CALC-09 §7) |

---

## Datasheet — S-201A/B (Alt-2): Pump suction strainers (oil)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | S-201A/B — protect oil pumps (debris, filler fines in Alt-1) |
| 2 | Equipment type | Simplex basket strainer per pump |
| 3 | Quantity / sparing | One per pump |
| 4 | Fluid / phase | T66 150–165 °C |
| 5 | Capacity and operating range (turndown) | Pump rated flow |
| 6 | Flow: normal / min / max | Per pump datasheet |
| 7 | Temperature: normal / design | 150–165 / 330 °C |
| 8 | Pressure: normal / design | ≈ 1–2 bar(a) / 10 bar(g) |
| 9 | Material of construction | CS body, SS basket |
| 10 | Dimensions / volume | NPS 5; aperture 0.5–1 mm (A-122); finer basket for Alt-1 start-up (filler fines) |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | 0.10 bar clean (A-093); alarm 0.25 bar |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | Removable jacket, traced |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | Flanged; drain to TK-703 |
| 17 | Instrumentation | PDT-201A/B |
| 18 | Utilities | None |
| 19 | Relief devices / safeguards | Within pump isolation boundary |
| 20 | Footprint | In-line |
| 21 | Cleaning / maintenance access | Basket removal with pump isolated, oil drained |
| 22 | Standard / code to verify | B16.5 / B31.3 |
| 23 | Assumptions, uncertainty, margins | A-093 ±50 % |
| 24 | Governing equations and calculation references | CALC-09 |
| 25 | Normal and upset checks | Fines carry-over from bed (Alt-1) → PDI high → standby pump; NPSHa margin Alt-1 P-201 7.5 m — strainer ΔP 1 bar would erode it → alarm at 0.25 bar is essential |

---

## Datasheet — TES-301A–D (Alt-2): Concrete storage modules with T66 tube register

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | TES-301A–D — solid-media sensible storage; HTF in embedded steel tube register; modules in parallel |
| 2 | Equipment type | Cast concrete block with embedded tube register and end headers, insulated enclosure, on insulated foundation with cooling ducts |
| 3 | Quantity / sparing | 4 × 25 % |
| 4 | Fluid / phase | Concrete (solid), T66 liquid in tubes |
| 5 | Capacity and operating range (turndown) | E_nom 22.16 MWh_th; 252.7 m³; concrete 560 t; tubes 15.0 km |
| 6 | Flow: normal / min / max | Charge 7.07 kg/s total; discharge 6.30 kg/s; 0.30–1.25 × |
| 7 | Temperature: normal / design | Hot 299 °C, cold 160 °C / 330 °C |
| 8 | Pressure: normal / design | Register ≈ 2–4 bar(a) / 10 bar(g) (A-073) |
| 9 | Material of construction | High-temperature concrete (mix per SRC-09/13, VERIFY); CS tubes 18 × 2 mm (A-069) |
| 10 | Dimensions / volume | Each 12.0 × 2.4 × 2.4 m (A-071); stacked 2 × 2 → 12 × 4.8 × 4.8 m |
| 11 | Thermal duty / heat-transfer area | Internal approach δ = 10 K (A-108); exergy penalty 385 kWh/cycle (CALC-10) |
| 12 | Pressure drop / head | Register 0.05 kPa (laminar, CALC-09) + headers 20 kPa (A-095) |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | 400 mm mineral wool; loss 10.1 kW all-hot; foundation interface 129 °C → cooling ducts (OI-32) |
| 15 | Corrosion / fouling allowance | Tube CA within 2 mm wall (fabrication-governed) |
| 16 | Connections / nozzles | Inlet/outlet headers NPS 3 per module; header vents/drains; ≥ 6 embedded TCs per module |
| 17 | Instrumentation | TT-311A1…TT-311D6 (embedded, 6 per module), TT headers, FT per module (balancing), PT headers |
| 18 | Utilities | Foundation cooling air |
| 19 | Relief devices / safeguards | Register thermal relief (blocked-in heating) — P14; first heat-up stepwise for moisture release (PR-C04) |
| 20 | Footprint | ≈ 14 × 7 m incl. insulation |
| 21 | Cleaning / maintenance access | Headers accessible; embedded tubes not repairable (module replacement) |
| 22 | Standard / code to verify | B31.3 for register; concrete per IS 456 / HT concrete practice (VERIFY) |
| 23 | Assumptions, uncertainty, margins | f_use 0.75 (A-068); k_c 1.2–2.0 |
| 24 | Governing equations and calculation references | EQ-S04, EQ-T04 (CALC-07 CA2), CALC-10 §3 |
| 25 | Normal and upset checks | Pinch with δ = 10 K feasible (min 7.9 K, CALC-10 §3); module flow imbalance → per-module FT and balancing valves |

---

## Datasheet — TK-302 (Alt-2): T66 expansion tank

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | TK-302 — absorbs oil thermal expansion of the Alt-2 closed loop; N₂-blanketed; tied into cold leg (L-202) |
| 2 | Equipment type | Horizontal atmospheric tank on elevated support (pump suction head) |
| 3 | Quantity / sparing | 1 |
| 4 | Fluid / phase | T66 ≈ 150 °C; gas N₂ + trace vapour |
| 5 | Capacity and operating range (turndown) | 2.61 m³ (CALC-07); gas space 1.1–1.3 m³ over the cycle (CALC-10) |
| 6 | Flow: normal / min / max | Expansion flow < 0.1 m³/h |
| 7 | Temperature: normal / design | 150 °C / 330 °C (CALC-07 label) |
| 8 | Pressure: normal / design | +5 kPa(g) / +7.5/−0.5 kPa(g) |
| 9 | Material of construction | CS |
| 10 | Dimensions / volume | ≈ D 1.2 m × L 2.4 m |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Static head for P-201 NPSH (CALC-09) |
| 13 | Power | None |
| 14 | Insulation and heat-loss basis | 100 mm |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | Expansion line DN50 to L-202; blanket; PVRV; drain; level |
| 17 | Instrumentation | LT-302, PT-302, TT-302T |
| 18 | Utilities | N₂ (≈ 0.2 kg/day) |
| 19 | Relief devices / safeguards | PVRV-302; vent via FA |
| 20 | Footprint | ≈ 3 × 1.5 m elevated |
| 21 | Cleaning / maintenance access | Manway |
| 22 | Standard / code to verify | Scope gap at 300 °C label (DR-55/58) — at 150 °C service API 650/IS 803 style may apply (VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-107 gas at 150 °C |
| 24 | Governing equations and calculation references | EQ-V04, EQ-B02 (CALC-07 CA2.5, CALC-10) |
| 25 | Normal and upset checks | Level low → pump trip (NPSH); level high → overfill alarm |

---

## Datasheet — TK-703/P-703 (Alt-2): Oil drain / first-fill tank and transfer pump

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | TK-703 — receives drained loop/HX oil (drain-back for long outages, CALC-08 §5) and stores fresh oil for first fill and make-up; P-703 transfer pump |
| 2 | Equipment type | Horizontal atmospheric tank, N₂-blanketed, heat-traced; gear pump |
| 3 | Quantity / sparing | 1 + 1 pump (portable spare acceptable) |
| 4 | Fluid / phase | T66 ≤ 200 °C on receipt (drain cooled via loop first) |
| 5 | Capacity and operating range (turndown) | 10 m³ (loop + HX inventory ≈ 3–6.3 m³ + make-up drums) (A-126) |
| 6 | Flow: normal / min / max | Transfer 5 m³/h |
| 7 | Temperature: normal / design | 40–200 °C / 250 °C |
| 8 | Pressure: normal / design | +5 kPa(g) / +7.5/−0.5 kPa(g) |
| 9 | Material of construction | CS |
| 10 | Dimensions / volume | ≈ D 2.0 m × L 3.5 m |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Pump ≈ 3 bar |
| 13 | Power | Pump ≈ 1.5 kW (estimate) |
| 14 | Insulation and heat-loss basis | 50 mm + tracing to keep oil ≥ 20 °C (pumpable, A-048) |
| 15 | Corrosion / fouling allowance | CA 1.0 mm |
| 16 | Connections / nozzles | Drain header in; fill/transfer out; blanket; vent via FA |
| 17 | Instrumentation | LT-703, TT-703 |
| 18 | Utilities | N₂, tracing power |
| 19 | Relief devices / safeguards | PVRV-703; bund 110 % |
| 20 | Footprint | ≈ 4.5 × 2.5 m in bund |
| 21 | Cleaning / maintenance access | Manway |
| 22 | Standard / code to verify | API 650/IS 803 style atmospheric tank ≤ 260 °C (VERIFY); Petroleum Rules (T66 flash point 170–184 °C, SRC-03/04 — classification VERIFY) |
| 23 | Assumptions, uncertainty, margins | A-126 |
| 24 | Governing equations and calculation references | CALC-08 §5; CALC-10 §5 (make-up) |
| 25 | Normal and upset checks | First fill: oil heated through the charge loop; 300 °C oil must not be drained directly (procedure) |

---

## Datasheet — VLV/PSV-Alt-2 (Alt-2): Valve and relief schedule (oil system)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | XV-101/XV-103 (charge isolation), XV-102 (off-spec divert), XV-201 (discharge isolation), FV-401 (min-flow), PCV-601 (blanket), PVRV-201/302, PSV-301 (user side), PSV-201 (oil side thermal relief of blocked-in HX/register), NRV-201A/B |
| 2 | Equipment type | As base; fire-safe valves for oil service (API 607 type, VERIFY) |
| 3 | Quantity / sparing | As listed |
| 4 | Fluid / phase | T66; N₂ |
| 5 | Capacity and operating range (turndown) | FV-401: 7.4 m³/h at 2.16 bar → Kv 4.8, select ≈ 6.1 |
| 6 | Flow: normal / min / max | Per Line_List |
| 7 | Temperature: normal / design | 150–300 °C / 330 °C |
| 8 | Pressure: normal / design | ≤ 10 bar(g); ASME class 150/300 (VERIFY P-T at 330 °C) |
| 9 | Material of construction | WCB/A105, SS trim, graphite packing |
| 10 | Dimensions / volume | Line size; FV-401 NPS 2 |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | In CALC-09 |
| 13 | Power | Actuators |
| 14 | Insulation and heat-loss basis | Removable jackets |
| 15 | Corrosion / fouling allowance | B16.34 |
| 16 | Connections / nozzles | Flanged (minimise flanges in oil service — leak/fire) |
| 17 | Instrumentation | Limit switches, positioners |
| 18 | Utilities | Actuator air/power |
| 19 | Relief devices / safeguards | PSV/PVRV sizing NOT RUN — P14 |
| 20 | Footprint | In-line |
| 21 | Cleaning / maintenance access | Drain to TK-703 |
| 22 | Standard / code to verify | B16.34, IEC 60534, API 607, API 2000 (venting) — VERIFY |
| 23 | Assumptions, uncertainty, margins | Kv liquid formula; viscosity correction negligible at 160 °C (μ ≈ 1.3 mPa·s) |
| 24 | Governing equations and calculation references | CALC-11 §6 |
| 25 | Normal and upset checks | Fire case relief and oil-spill bunding: P14 |
