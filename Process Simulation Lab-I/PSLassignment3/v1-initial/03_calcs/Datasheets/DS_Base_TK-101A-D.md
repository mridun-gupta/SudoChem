# Datasheet — TK-101A–D (Base): Pressurised hot-water storage vessels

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
