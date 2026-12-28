
---
title: "ENERGY-025 — CSP Thermal Storage: Storage Vessel and Pressure Drop"
subtitle: "Technical report — preliminary academic design, model and verification (P24 Rev B)"
---

**Status.** This is a preliminary academic engineering design exercise. It is **not** a certified plant design, not a code-compliant vessel or piping design and not a certified safety design (SR-6). The model is **verified** against its stated equations; it is **not validated** as a whole against physical data (Chapter 12). Values labelled [ASSUMED-ILLUSTRATIVE] are design-basis choices made for this exercise, not plant or vendor data.

| Item | Value |
|---|---|
| Assignment | ENERGY_025_Assignment_J24IMT624 (sections 1–27) |
| Report revision | P24 Rev B, 2026-11-25. Supersedes the P24 Rev A report, which was written before the engine package was restored and the P23b fixes were applied |
| Results basis | Engine runs `20261125_122622_A_379e86d7` (Base), `20261125_122808_B_ac4a08d5` (Alt-1), `20261125_123630_C_19f65f83` (Alt-1 cold/boundary case C), `20261125_124447_D_71d347d0` (Alt-2); test run `20261125_122622`; sensitivity `20261125_054758_sensitivity`; M-1 re-run `20261125_125144_sensitivity` |
| Run environment | GNU Octave 8.4.0 (engine), Python 3.13 with CoolProp 8.0.0 (independent checks, figures). **MATLAB was never run**; the GUI (`uifigure`) has never been rendered |
| Number provenance | Every number in this report is written by the build script from a result file and logged in `07_report/number_ledger.csv`; `07_report/number_crosscheck.log` re-reads each source independently |
| Open gate decisions | OI-87 (IL-07 change), OI-86 (vacuum on cool-down), OI-88 / U-30 (heat-loss multiplier and loss target), usable-fraction modelling. They are reported as **open**; nothing in this report presents them as decided |

# Contents

- 1 Executive summary and design basis
- 2 Literature, standards review and data provenance
- 3 Process description, PFD and stream table
- 4 Governing equations, assumptions and numerical method
- 5 Storage vessel design
- 6 Pressure drop, pumping and hydraulic equipment
- 7 Equipment design calculations and datasheets
- 8 Material, energy, entropy and exergy balances
- 9 Automation philosophy, loop register, sequence and alarm matrix
- 10 Utilities, environmental considerations and safety screening
- 11 CAPEX and OPEX, sensitivity and optimisation
- 12 Verification and validation
- 13 Limitations
- 14 Recommendations
- References
- Appendix A — Requirements traceability (assignment sections 1–27)
- Appendix B — Equation register index
- Appendix C — Variable dictionary
- Appendix D — Equipment datasheets (engine values, P23b)
- Appendix E — Loop, alarm and interlock registers
- Appendix F — Assumptions cited in this report
- Appendix G — Reproduction

A Word table of contents can be inserted at this point in Word (References → Table of Contents); a static list is used so that the PDF export shows it.

# Abbreviations

| Abbreviation | Meaning |
|------------|------------------------------------------------------------|
| A§n | Assignment section n |
| AACE | Association for the Advancement of Cost Engineering |
| BPCS | Basic process control system |
| C&E | Cause-and-effect (matrix) |
| CEPCI | Chemical Engineering Plant Cost Index |
| CON-nn | Model constraint nn (CALC-15) |
| CRF | Capital recovery factor |
| CSP | Concentrated solar power |
| CT-nn | Control test case nn |
| DBP-nn | Design-basis parameter nn |
| DM | Demineralised (water) |
| DR-nn | Discrepancy register entry |
| EQ-xx | Equation register entry |
| ESD | Emergency shutdown |
| FCI | Fixed capital investment |
| HMI | Human–machine interface |
| HTF | Heat-transfer fluid |
| HTHW | High-temperature hot water |
| HX, HX-D | Heat exchanger; discharge heat exchanger (tag E-201) |
| IAPWS | International Association for the Properties of Water and Steam |
| IL-nn | Interlock nn |
| LCOH | Levelised cost of heat (here: storage cost adder) |
| LF | Location factor |
| LHS | Latin hypercube sampling |
| LMTD | Log-mean temperature difference |
| NPS | Nominal pipe size |
| NPSH(a/r) | Net positive suction head (available/required) |
| NTU | Number of transfer units |
| OAT | One-at-a-time (sensitivity) |
| OI-nn | Open issue nn |
| OPEX | Operating expenditure |
| P&ID | Piping and instrumentation diagram |
| PFD | Process flow diagram |
| PLC | Programmable logic controller |
| PRCC | Partial rank correlation coefficient |
| PSA | Pressure-swing adsorption (N₂ generation) |
| PSV | Pressure safety valve |
| RTM | Requirements traceability matrix |
| SIF, SIS | Safety instrumented function / system |
| SIL | Safety integrity level (not assigned) |
| SOC | State of charge |
| SR-n | Project standing rule n (project instructions §28) |
| SRC-nn | Source register entry |
| T66 | Therminol 66 heat-transfer oil |
| TES | Thermal energy storage |
| U-nn | Uncertainty register entry |
| A-nnn | Assumption register entry |
| VFD | Variable-frequency drive |
| V&V | Verification and validation |

Table: Abbreviations used in this report.

# Nomenclature

Symbols are defined here once and again beside the equations where they are first used. Subscripts: *c* cold, *h* hot, *op* operating, *d* design, *ch* charge, *dis* discharge, *in/out* inlet/outlet.

| Symbol | Meaning | SI unit |
|--------------|--------------------------------------------------|------------------|
| A | Heat-transfer or surface area | m² |
| cₚ | Specific isobaric heat capacity | J kg⁻¹ K⁻¹ |
| CA | Corrosion allowance | m |
| D | Inside diameter (vessel, pipe) | m |
| E | Weld joint efficiency (thickness screening) | – |
| E_nom | Nominal stored energy between T_cold and T_hot | J (reported MWh_th) |
| E_dis | Energy discharged at the storage boundary per cycle (S-201 − S-202) | J (MWh_th) |
| E_del | Heat delivered to the user per cycle at S-302 | J (MWh_th) |
| E_use | Usable energy = f_use·E_nom | J (MWh_th) |
| E_ch | Charge heat per cycle (S-101 − S-102) | J (MWh_th) |
| Ė_D, X_D | Exergy destruction rate / per cycle | W / J (kWh) |
| Ex | Exergy flow | W |
| f | Darcy friction factor | – |
| f_use | Usable fraction of nominal capacity | – |
| f_hold | Fraction of E_nom lost during the design hold | – |
| F | LMTD correction factor | – |
| g | Gravitational acceleration, 9.80665 | m s⁻² |
| h | Specific enthalpy; film coefficient (context) | J kg⁻¹; W m⁻² K⁻¹ |
| H | Pump head; vessel height (context) | m |
| k | Thermal conductivity | W m⁻¹ K⁻¹ |
| K | Minor-loss coefficient | – |
| L | Length | m |
| ṁ | Mass flow rate | kg s⁻¹ |
| M | Mass (inventory) | kg |
| N | Number of vessels or shells | – |
| NTU | Number of transfer units | – |
| p, P | Pressure | Pa (also bar(a), bar(g)) |
| P_shaft, P_in | Pump shaft power; electrical input | W |
| Q̇ | Heat rate | W |
| Q_v | Volumetric flow rate | m³ s⁻¹ |
| r | Flow ratio ṁ/ṁ_normal | – |
| R | Radius | m |
| Re | Reynolds number | – |
| s | Specific entropy | J kg⁻¹ K⁻¹ |
| S | Allowable stress (screening) | Pa |
| Ṡ_gen, S_gen | Entropy generation rate / per cycle | W K⁻¹ / J K⁻¹ |
| SF | Motor service (sizing) factor | – |
| t | Wall or insulation thickness; time (context) | m; s |
| T | Temperature | K (also °C) |
| T₀, P₀ | Dead state, 298.15 K and 101.325 kPa | K, Pa |
| U | Overall heat-transfer coefficient | W m⁻² K⁻¹ |
| v | Mean velocity | m s⁻¹ |
| V | Volume | m³ |
| Ẇ | Work rate (positive when done by the control volume) | W |
| Δp, ΔP | Pressure difference (line, equipment or pump differential) | Pa |
| ΔT_lm | Log-mean temperature difference | K |
| ε | Pipe roughness; HX effectiveness (context) | m; – |
| ε_m | Mass-balance closure residual | % |
| η_p, η_m | Pump hydraulic efficiency; motor efficiency | – |
| η_dis | Discharge-path thermal efficiency | – |
| η_st, η_rt, η_ex | Storage, round-trip and exergy efficiency (KPI definitions, Chapter 8) | – |
| μ | Dynamic viscosity | Pa s |
| ρ | Density | kg m⁻³ |
| τ | Duration (discharge, hold) | s (h) |
| φ, ϕ | Bed porosity; vessel fill fraction (context) | – |

Table: Nomenclature.


# 1 Executive summary and design basis

## 1.1 Purpose and scope

The assignment (A§1–A§3) asks for a modular engineering model of a CSP thermal-storage system with emphasis on the **storage vessel** and the **pressure drop** of its hydraulic circuits, linking capacity, equipment sizing, utilities, cost and automation for a base case and at least two alternatives, and recommending an operating window. The assignment fixes none of the storage medium, heat-transfer fluid, plant scale, site or temperatures. These were therefore set as an illustrative academic design basis (Section 1.4), and every such value carries the label [ASSUMED-ILLUSTRATIVE].

The system boundary runs from the heat-source interface (streams S-101 supply and S-102 return; the CSP field, receiver and its pumps are outside) through the storage, its pumps, piping and the discharge heat exchanger E-201, to the user interface (S-301 return, S-302 product). The product is heat delivered to an industrial user as high-temperature hot water at not less than 180 °C (DBP-10).

## 1.2 Headline results

Table 1.1 compares the three configurations. All three deliver 16 MWh_th per daily cycle to the user at S-302 (2 MW_th for 8 h).

| KPI | Base (Case A) | Alt-1 (Case B) | Alt-2 (Case D) |
|------------------------------|----------------------|----------------------|----------------------|
| Storage concept | Stratified pressurised-water vessels (C8) | Single-tank T66 + quartzite thermocline (C5) | Concrete modules with T66 tube register (C7) |
| Temperature window (°C) | 150 → 210 | 160 → 300 | 160 → 300 |
| Nominal stored energy E_nom (MWh_th) | 18.41 | 24.13 | 22.16 |
| Heat delivered per cycle at S-302 (MWh_th) | 16.00 | 16.00 | 16.00 |
| Storage volume (m³) | 342.1 gross, 4 vessels | 280.5 bed | 252.7 modules |
| Round-trip efficiency η_rt (–) | 0.9624 | 0.9813 | 0.9796 |
| Exergy efficiency η_ex (–) | 0.876 | 0.740 | 0.728 |
| Exergy destruction per cycle (kWh) | 677 | 1745 | 1854 |
| Standing heat loss, 27 °C, 5 m/s (kW, model) | 14.87 | 11.53 | 10.14 |
| Daily loss (% of E_nom, model) | 1.94 | 1.15 | 1.10 |
| P-201 differential, normal flow (kPa) | 91.5 | 60.9 | 77.1 |
| P-201 installed motor (kW) | 4 | 3 | 3 |
| Annual electricity, all TES loads (MWh_e/yr) | 25.5 | 33.5 | 17.8 |
| FCI, LF 1.02 (INR crore) | 40.9 | 26.0 | 16.3 |
| LCOH, LF 1.02 / LF 0.30 (INR/kWh_th) | 12.20 / 4.47 | 8.01 / 5.40 | 4.92 / 2.19 |
| LCOH, M-1 uncertainty P50 [P5–P95] (INR/kWh_th) | 9.41 [5.32–14.50] | 7.72 [5.55–10.37] | 4.06 [2.53–5.93] |

Table: Table 1.1 — Headline results for the three configurations on identical boundaries (engine P23b runs; M-1 from 06_tests/validation/p23b_M1_summary.csv).

The main conclusions are:

1. **Capacity and vessel.** The Base case needs 18.41 MWh_th of nominal capacity to deliver 16 MWh_th; the difference comes from the assumed usable fraction f_use = 0.90 (A-051), the hold loss and the discharge-path loss. It is stored in 4 vertical pressure vessels of 3.2 m diameter and 11.17 m overall height (342.1 m³ gross), holding 279.8 t of water under an N₂ cushion at 23.20 bar(a). The vessels are **pressurised storage**; their screening shell thickness is 37.5 mm including corrosion allowance (ASME VIII-1 UG-27 *form* only, VERIFY).
2. **Pressure drop.** The Base discharge pump P-201 needs 91.5 kPa at normal flow, of which E-201 and the strainer (equipment) are 51.8 kPa and line friction plus fittings 36.1 kPa. The 23 bar(a) vessel pressure is **not** a pump duty: it acts on both suction and discharge of the closed loop (SR-4, Section 6.8). A 4 kW motor covers the rated point with margin; NPSH margin is large (203 m available).
3. **Efficiency.** Round-trip energy efficiency is high in all cases (0.962–0.981). Exergy efficiency separates the cases: the water store matches the 140 → 180 °C user window better (0.876) than the 300 °C oil stores (0.740 and 0.728). E-201 heat transfer is the largest source of exergy destruction in every case (Chapter 8).
4. **Cost.** Alt-2 (concrete) has the lowest levelised storage cost in every deterministic scenario and in every one of the 1000 M-1 uncertainty samples. Base and Alt-1 swap places with the location factor. Capital is about 80 % of annualised cost (Chapter 11).
5. **Heat loss is the weakest result.** The surface model is verified, but applied to the only usable published tank (Sandia, SRC-06) it gives only 28 %–41 % of the measured loss. With the implied correction, the Base daily loss is 4.07–6.78 %/day against the 2 %/day target (DBP-24). The insulation and loss conclusions are therefore lower bounds (Chapter 12).
6. **New safety finding.** If the N₂ supply is lost and a store cools to 2 °C with its gas space closed, the Base gas space falls to about 0.62 bar(a) and the Alt-1 tank to about 0.16 bar(a), i.e. vacuum (EQ-V09, OI-86). The P07 hand check, which reported no vacuum, neglected the water-vapour share of the cushion pressure and is superseded.

## 1.3 Decisions still open (gate items)

These items were raised at the P23 verification-and-validation gate and are not decided. The report shows the consequence of each and does not assume an answer.

| ID | Item | Status in this report |
|---|---|---|
| OI-87 | IL-07 low-low flow interlock now trips P-201, signals the user backup and puts the sequence on HOLD; FALL-201 for Base raised to 1.9 kg/s | Implemented in the control configuration and tested (CT-09 PASS); **awaiting approval** |
| OI-86 | Vacuum on cool-down (Base 0.62 bar(a), Alt-1 0.16 bar(a)) | **Open.** Options: reliable N₂ backup, vacuum relief, external-pressure rating |
| OI-88, U-30 | Heat-loss model correction and the 2 %/day target | **Open.** Engine losses reported as computed and treated as lower bounds; U-30 kept at ×1–3 in the register |
| U-27 | Usable fraction f_use is an input (two-zone storage model) | **Open.** A 1-D stratification/thermocline model is listed as future work |

## 1.4 Design basis

The design basis (00_admin/Design_Basis_v1) was fixed in P03 and carried unchanged into the engine configuration files. Its principal values are listed below; all are [ASSUMED-ILLUSTRATIVE] unless stated.

| ID | Parameter | Base | Alt-1 | Alt-2 |
|---|---|---|---|---|
| DBP-01/02 | Application; site | Industrial process heat; Jodhpur, Rajasthan | same | same |
| DBP-03/04/05 | Discharge power; duration; usable energy | 2.0 MW_th; 8 h; 16 MWh_th | same | same |
| DBP-06/08 | Charge window; rated charge power | 7 h; 2.406 MW_th | same | same |
| DBP-10/11/12 | User supply / return; E-201 minimum approach | 180 °C / 140 °C; 10 K | same | same |
| DBP-13/14 | Hot / cold storage temperature | 210 / 150 °C | 300 / 160 °C | 300 / 160 °C |
| DBP-16/17/18 | Schedule; cycles per year; design hold | 06:00–22:00, 300 d/yr; 300; 16 h | same | same |
| DBP-20/22 | Availability; design life | 0.95; 25 yr | same | same |
| DBP-23 | Turndown | 0.30 | 0.30 | 0.30 |
| DBP-24 | Allowable standing loss | ≤ 2 % of E_nom per day | same | same |
| DBP-25/26 | Velocity limits; ΔP budget per circuit | ≤ 2.5 m/s discharge, ≤ 1.0 m/s suction; 3.0 bar | same | same |
| DBP-27/28/29/30 | Ambient min / mean / max; design wind | 2 / 27 / 46 °C; 5 m/s | same | same |
| DBP-31 | Dead state | T₀ = 298.15 K, P₀ = 101.325 kPa | same | same |
| DBP-33/34 | Cost basis; value of charged heat | INR 2026; 0 (storage cost adder only) | same | same |
| DBP-38 | Pressure class | Pressurised (N₂ cushion) | Near-atmospheric (N₂ blanket) | Atmospheric solid store; register at pump pressure |

Table: Table 1.2 — Principal design-basis parameters (00_admin/Design_Basis_v1.csv).

The application (DBP-01), site (DBP-02) and scale (DBP-03) remain [USER-DECISION REQUIRED] items that were not selected at the P02 gate; DB-2 is used provisionally throughout.


# 2 Literature, standards review and data provenance

## 2.1 Storage technology review and selection

Eleven candidate storage concepts were screened in P03 (00_admin/Selection_Rationale.md). Three were removed by kill criteria because they need a heat source or receiver outside the defined interface: two-tank direct solar salt at 550 °C (C1), packed rock bed with air (C10) and receiver-integrated cast iron (C11). The remaining eight were scored on 18 weighted criteria covering the project-instruction list (temperature window, energy density, cₚ, ρ and μ, conductivity, pressure, stability, corrosion, freeze risk, pumping, heat transfer, vessel volume, heat loss, safety, complexity, maturity, data availability and cost).

The result is given in Table 2.1.

| Option | Concept | Weighted score (0–100) | Rank |
|---|---|---|---|
| C8 | Pressurised-water stratified vessels, 150–210 °C (Heineken Seville type, SRC-14/15/16) | 78.0 | 1 — **Base** |
| C5 | Single-tank thermocline, T66 + quartzite/sand, 160–300 °C (Solar One type, SRC-06) | 74.8 | 2 — **Alt-1** |
| C7 | Concrete modules with embedded tube register, T66 HTF, 160–300 °C (DLR/EnergyNest type, SRC-09/10) | 70.4 | 3 — **Alt-2** |
| C3 | Two-tank direct T66, 160–300 °C | 66.2 | 4 |
| C9 | Latent PCM (nitrate), finned tubes | 63.8 | 5 |
| C6 | Thermocline, nitrate salt + quartzite | 62.2 | 6 |
| C4 | Two-tank low-melting nitrate (HITEC) | 61.0 | 7 |
| C2 | Two-tank indirect solar salt, oil field | 53.4 | 8 |

Table: Table 2.1 — Technology screening result (01_registers/Technology_Selection_Matrix.csv).

The ranking of the top three was unchanged in all 36 one-at-a-time ±25 % weight perturbations. The scores are judgements on a 1–5 scale and are not measured quantities. Nitrate-salt options lost mainly on freeze risk near the 140 °C user return and on safety (oxidiser). The water store wins on maturity, stability, pumping and data availability but pays for pressure (K06) and vessel volume (K12); these two penalties drive its cost in Chapter 11.

## 2.2 Published systems used as evidence

Table 2.2 lists the real systems whose published data were used, and how.

| System | What was used | Source and access status |
|---|---|---|
| Heineken Seville pressurised-water storage (≈ 800 m³ in several vessels, ≈ 120–210 °C) | Concept, vessel count and capacity density plausibility | SRC-14, SRC-15, SRC-16 (snippets) |
| Solar One thermocline; Sandia 2.3 MWh thermocline test | Usable fraction ≈ 0.69 (A-061), porosity, bed H/D range, tank heat loss used for validation | SRC-06 (opened), SRC-07/08 (snippets) |
| DLR/Züblin concrete storage test module | Module tube density, energy density 25.6 kWh/m³ at 40 K, first-heating issues | SRC-09 (opened) |
| EnergyNest thermal battery | Module concept and maturity | SRC-10 (abstract), SRC-11 (snippets) |

Table: Table 2.2 — Real systems used as evidence.

## 2.3 Standards and regulations to verify

No code or regulation was applied as a compliance basis. Code formula *forms* (for example ASME VIII-1 UG-27 for shell thickness, ASME B31.3 for pipe wall) are used only as screening checks and every such item is marked VERIFY. The regulatory checklist (00_admin/Regulatory_Checklist.md) holds 26 items, all VERIFY; none was confirmed from a full primary legal text. The items that could change the design are listed in Table 2.3.

| ID | Instrument or standard | Why it matters | Status |
|---|---|---|---|
| RC-01 | Boilers Act 2025 (SRC-17) | A gas-cushioned store heated to 210 °C may or may not fall in scope (steam generated for external use is the test) | VERIFY |
| RC-02 | SMPV(U) Rules 2016 (SRC-19) | Vessel with a compressed-gas cushion; exclusions for heated liquid under an inert blanket | VERIFY |
| RC-05 | OSH Code 2020 (in force 21 Nov 2025; SRC-55, SRC-62) | Replaces the Factories Act 1948 for pressure-plant inspection | VERIFY |
| RC-09 | Hazardous and Other Wastes Rules 2016 (SRC-58) | Spent heat-transfer oil is "used oil" (Alt-1/Alt-2) | VERIFY |
| RC-13 | National Building Code Part 4; fire NOC | Alt cases hold oil above its fire point | VERIFY |
| RC-18 | ASME VIII-1 / IS 2825 (SRC-41) | Base vessel design, allowables (ASME II-D not accessed; SRC-43/44 secondary) | VERIFY |
| RC-19 | API 650 Annex M (SRC-20) | Covers only up to 260 °C; Alt-1 tank at 300 °C is outside it (DR-55) | VERIFY — scope gap |
| RC-25 | Relief and depressuring (API 520/521 type) | PSV/vacuum-relief sizing (OI-41, OI-86) | VERIFY — not sized |

Table: Table 2.3 — Regulatory and standards items that could change the design (00_admin/Regulatory_Checklist.md).

## 2.4 Data provenance

Property data were taken from evaluated databases where available and tested against an independent formulation in P23 (Section 12.5). Table 2.4 summarises the sources and their status.

| Data | Source | Range used | Status |
|---|---|---|---|
| Water ρ, h, s, cₚ, μ, k, p_sat | IAPWS-95 via CoolProp (SRC-05), checked against NIST (SRC-01) and IAPWS-IF97 (SRC-02) | 140–225 °C, 15–26 bar(a) | Partial validation: max deviation 0.081 % at 140 °C (worst point) |
| Therminol 66 ρ, cₚ, k, μ, p_v | Manufacturer bulletin (SRC-03); compared with CoolProp INCOMP::T66 | 27–360 °C | Plausibility only (same underlying data); μ differs by up to 6 % |
| Quartzite and sand | Jacobs and Bruno (SRC-28); Sandia (SRC-06) | 160–300 °C | Secondary; porosity 0.25 assumed (A-035r) |
| Concrete ρ, cₚ, k | SRC-09, SRC-12 | 200–400 °C; extrapolated to 160 °C | cₚ below 200 °C extrapolated (U-10r) |
| Mineral-wool insulation k(T) | Johns Manville MinWool-1200 (SRC-45) | 24–371 °C | Single manufacturer; snippet |
| Air properties | CoolProp (SRC-29) | 2–60 °C, 98.8 kPa | Library |
| Climate | IMD Jodhpur normals and extremes (SRC-25) | — | Opened |
| Cost data | Towler and Sinnott (SRC-64), CEPCI (SRC-24, SRC-65), Indian market listings (SRC-67 to SRC-71), FBIL rate (SRC-22) | 2010 → 2026 | Snippets except SRC-64; see Chapter 11 |

Table: Table 2.4 — Data provenance summary (01_registers/Source_Register.csv, Property_Register.csv).

Values are labelled in the registers as measured, published correlation, calculated, assumed or illustrative. The assumption register holds 192 entries; those cited in this report are listed in Appendix F with their values.


# 3 Process description, PFD and stream table

## 3.1 Process description (Base case)

During the solar charge window (08:00–15:00, 7 h), hot pressurised water at 210 °C from the heat source (S-101) enters the top radial diffusers of the four storage vessels TK-101A–D (S-103). The same mass of cold water at about 150 °C leaves the bottom diffusers (S-104) and returns to the heat source (S-102). The vessels are charged directly; there is no charge heat exchanger, and the field-side pump that drives charging is outside the boundary. A stratified hot zone grows downward through the vessels.

During discharge (06:00–08:00 and 16:00–22:00), hot water is drawn from the top of the vessels (S-201) through E-201, where it heats the user's hot-water circuit from 140 °C (S-301) to 180 °C (S-302), and is pumped back by P-201A/B (duty/standby, on the cold leg) into the bottom diffusers (S-202). A minimum-flow recirculation line with FV-401 protects the pump below 30 % flow.

The vessels share a common gas header. The ullage pressure is held at 23.2 bar(a) by a pressure-controlled N₂ cushion: PV-601A admits N₂ from the PSA package PK-601 (U-601) when the gas space must grow, and PV-601B vents through the vent condenser E-701 (V-702) when the hot water expands. Water lost with the vent and with sampling (W-703) is replaced by the make-up package PK-704 (M-704). The 10 K subcooling at 210 °C (T_sat(p_op) = 220 °C) keeps the stored water single-phase.

The alternatives keep the same user interface and E-201 service. Alt-1 stores heat in a single atmospheric thermocline tank TK-201 filled with quartzite and sand, through which T66 flows directly from the heat source; P-101 returns cold oil to the field. Alt-2 passes T66 through steel tube registers cast into four concrete modules TES-301A–D, with an N₂-blanketed expansion tank TK-302.

## 3.2 Operating modes covered

Normal charging, holding and discharging; start-up (first fill and heat-up); shutdown; turndown to 30 % of design flow; simultaneous charge and discharge at part load; and disturbance cases (off-spec charge temperature, loss of power, N₂, instrument air or communications, sensor and actuator failures). The modes are implemented as the state machine of Chapter 9 and tested in CT-01…CT-25 (Section 9.6).

## 3.3 Process flow diagram and P&ID-level sketch

Figure 3.1 shows the Base PFD with the system boundary, stream numbers and major equipment. The Alt-1 and Alt-2 PFDs are in 04_drawings (PFD_Alt1, PFD_Alt2). Figure 3.2 is the P&ID-level sketch of the critical equipment (vessels, P-201, E-201, cushion system) with isolation, control and check valves, vents, drains, relief devices, sample points, bypasses and instrument tags. Tag consistency between drawings, registers and datasheets was checked in P11 (04_drawings/Tag_Consistency_Check.txt).


![Figure 3.1 — Base-case PFD with the system boundary (04_drawings/PFD_Base.dot; rotated, read with the page turned clockwise).](figures/PFD_Base_rot.png){height=22.5cm}




![Figure 3.2 — P&ID-level sketch of the Base critical equipment (04_drawings/PID_Sketch_Base.dot; rotated, read with the page turned clockwise).](figures/PID_Sketch_Base_rot.png){height=22.5cm}



## 3.4 Stream table

Table 3.1 lists the Base streams at their period-average state (charge for S-1xx; discharge for S-2xx and S-3xx; hold for utilities). Flows are period averages from the CALC-10 cycle simulation; the engine reproduces the per-cycle masses (Table 3.2). The full tables for all three cases and all periods are in 03_calcs/stream_tables.

| Stream | Description | Phase | ṁ (kg/s) | T (°C) | p (bar(a)) | ρ (kg/m³) | Energy (kW) | Entropy (kW/K) | Exergy (kW) |
|------|--------------------------|------------|-------|------|------|------|-------|-------|-------|
| S-101 | Hot medium from heat source (charge supply) | liquid, subcooled 10.5 K | 8.864 | 210.00 | 23.41 | 853.1 | 7028.2 | 18.230 | 1592.8 |
| S-103 | Hot medium entering storage (charge) | liquid, subcooled 10.3 K | 8.864 | 209.74 | 23.20 | 853.4 | 7017.4 | 18.209 | 1588.5 |
| S-104 | Cold medium leaving storage (charge return) | liquid, subcooled 70.6 K | 8.864 | 149.37 | 23.20 | 918.6 | 4660.0 | 12.996 | 785.1 |
| S-102 | Cold medium returned to heat source | liquid, subcooled 70.8 K | 8.864 | 149.20 | 23.20 | 918.8 | 4653.3 | 12.981 | 783.1 |
| S-201 | Hot medium to HX-D (discharge) | liquid, subcooled 10.7 K | 7.713 | 208.91 | 23.03 | 854.4 | 6077.1 | 15.784 | 1371.2 |
| S-202 | Cooled medium from HX-D returned to storage (after P-201) | liquid, subcooled 70.0 K | 7.713 | 149.97 | 23.20 | 918.1 | 4074.3 | 11.355 | 688.9 |
| S-301 | User return to HX-D (pressurised hot water) | liquid, subcooled 58.3 K | 11.534 | 140.00 | 15.00 | 926.8 | 5593.6 | 15.811 | 879.6 |
| S-302 | PRODUCT — user heat at ≥ T_min | liquid, subcooled 17.3 K | 11.534 | 180.00 | 14.70 | 887.3 | 7593.2 | 20.430 | 1501.9 |
| U-601 | N₂ make-up to gas space | gas | 1.23e-04 | 25.0 | 23.20 | 26.3 | −0.0006 | −0.00012 | 0.0340 |
| M-704 | Medium make-up | liquid | 2.62e-03 | 25.0 | 23.20 | 998.0 | 0.0054 | −0.00000 | 0.0058 |
| W-703 | Drain: sampling / degraded medium | liquid | 1.16e-04 | 149.7 | 1.01 | 918.3 | 0.0609 | 0.00017 | 0.0103 |

Table: Table 3.1 — Base-case stream table: charge period (S-1xx), discharge period (S-2xx, S-3xx) and utility/waste streams; energy, entropy and exergy flows relative to T₀, P₀ (03_calcs/stream_tables/Streams_Base_*.csv, CALC-10).

The charge-period storage-side flow (8.864 kg/s) is larger than the discharge flow (7.713 kg/s) because the charge window is shorter than the discharge period. The product stream S-302 carries 1999.6 kW more energy than S-301 and 622.3 kW more exergy: about 2 MW of heat at an exergy-to-energy ratio near 0.31, which reflects the moderate user temperature.

| Stream | Mass per daily cycle (kg) |
|----------|--------------------|
| S-101 | 2.234e+05 |
| S-102 | 2.234e+05 |
| S-201 | 2.232e+05 |
| S-202 | 2.232e+05 |
| S-301 | 3.322e+05 |
| S-302 | 3.322e+05 |
| V-702 | 289.5 |
| U-601 | 72.82 |
| M-704 | 226.7 |
| W-703 | 10 |

Table: Table 3.2 — Base-case stream masses per daily cycle from the P23b engine run (tables/stream_table.csv).


## 3.5 Process flowchart

Figure 3.3 is the A§19 process flowchart: inputs, state-of-charge calculation, permissives, mode decisions, closure checks, interlocks, exception handling and outputs. In P24 its N₂-loss exception text was corrected to the P23b vacuum finding (EQ-V09, OI-86).


![Figure 3.3 — Process flowchart (A§19; 04_drawings/Process_Flowchart.mmd).](figures/Process_Flowchart.png){height=21cm}




# 4 Governing equations, assumptions and numerical method

## 4.1 Conventions

All calculations are in SI units; results are reported in convenient multiples (MWh_th, kPa, bar(a)). Heat Q̇ is positive into a control volume; work Ẇ is positive when done by the control volume (A§8). Entropy generation is Ṡ_gen ≥ 0 with the sign convention of Equation (4.16). The dead state is T₀ = 298.15 K, P₀ = 101.325 kPa (DBP-31); each substance is referred to its own pure state at T₀, P₀. Each equation carries its register ID (01_registers/Equation_Register.csv, 97 rows); Appendix B lists the implementation status of every ID.

## 4.2 Storage capacity

The energy delivered per cycle and the nominal capacity that must be installed are (EQ-S06, CALC-07 CB.1):


$$ E_{del} = \dot{Q}_{dis}\,\tau_{dis}, \text{   } E_{nom} = \frac{E_{del}}{\eta_{dis}\left(f_{use} - f_{hold}\right)}, \text{   } f_{hold} = f_{loss,day}\,\frac{\tau_{hold}}{24\ \mathrm{h}} \text{     }(4.1) $$


where E_del is the heat delivered to the user per cycle at S-302 (J), Q̇_dis is the rated discharge power (W), τ_dis the discharge duration (s), η_dis the discharge-path thermal efficiency (–, 0.98, A-049), f_use the usable fraction of nominal capacity (–) and f_hold the fraction of E_nom lost during the hold τ_hold. The usable energy is E_use = f_use E_nom.

For sensible storage the nominal energy is the enthalpy difference of the active mass M_act (EQ-S01), with the constant-cₚ approximation (EQ-S02) used only as a check:


$$ E_{nom} = M_{act}\int_{T_c}^{T_h} c_p(T)\,\mathrm{d}T = M_{act}\left[h(T_h,p_{op}) - h(T_c,p_{op})\right] \approx M_{act}\,\bar{c}_p\,(T_h - T_c) \text{     }(4.2) $$


For the composite media of Alt-1 and Alt-2, the volumetric storage density is (EQ-S04):


$$ e_v = (1-\phi)\,\rho_s\int_{T_c}^{T_h} c_{p,s}\,\mathrm{d}T + \phi\,\rho_{o}\left[h_o(T_h) - h_o(T_c)\right], \text{   } V_{bed} = \frac{E_{nom}}{e_v} \text{     }(4.3) $$


with φ the bed porosity, ρ_s and c_p,s the solid density and heat capacity and h_o the oil enthalpy.

## 4.3 Vessel volume, pressure and thickness

Liquid volume, thermal expansion and gross volume (EQ-V02, EQ-V04, EQ-V03):


$$ V = \frac{M}{\rho(T,p)}, \text{   } \Delta V = M\left(\frac{1}{\rho_h} - \frac{1}{\rho_c}\right), \text{   } V_{gross} = \frac{V_{liq,max}}{\phi_{max}} \text{     }(4.4) $$


The operating ullage pressure keeps the hot water subcooled (EQ-V06); the hydrostatic term at the bottom is reported separately from the line pressure drop (EQ-V05):


$$ p_{op} = p_{sat}\left(T_h + \Delta T_{sub}\right), \text{   } p_{bottom} = p_{d} + \rho_c\,g\,H \text{     }(4.5) $$


Shell and 2:1 head thickness are screened with the ASME VIII-1 UG-27/UG-32 *forms* (EQ-V10; VERIFY, not a code calculation):


$$ t_{shell} = \frac{P\,R}{S\,E - 0.6\,P} + CA, \text{   } t_{head} = \frac{P\,D}{2\,S\,E - 0.2\,P} + CA \text{     }(4.6) $$


The closed cool-down vacuum check (EQ-V09, implemented in P23b) assumes N₂ admission is lost, the gas space keeps its N₂ inventory and the liquid contracts as it cools to T_end:


$$ p_{end} = p_{N_2,0}\,\frac{T_{end}}{T_0}\,\frac{V_{g,0}}{V_{g,end}} + p_v(T_{end}), \text{   } p_{N_2,0} = p_{op} - p_v(T_h) \text{     }(4.7) $$


where p_v is the vapour pressure of the stored liquid, V_g the gas volume and T₀ here the initial gas temperature.

## 4.4 Heat loss

Steady loss through each surface is the conduction through the insulation equal to the surface loss by convection and radiation (EQ-L01–L03); the outer surface temperature T_s is found by root finding:


$$ \dot{Q} = \frac{T_i - T_s}{R_{ins}} = A_o\left[h_{conv}\,(T_s - T_\infty) + \varepsilon\,\sigma\,(T_s^4 - T_{sur}^4)\right], \text{   } R_{ins} = \frac{\ln(r_o/r_i)}{2\pi k L} \text{     }(4.8) $$


with h_conv from mixed convection, Nu³ = Nu_F³ + Nu_N³ (EQ-L08), Churchill–Chu for natural convection on vertical surfaces (EQ-L04), Churchill–Bernstein for the cylinder in cross-flow (EQ-L05) and flat-plate forms for heads and roofs (EQ-L06/L07); σ is the Stefan–Boltzmann constant and ε the cladding emissivity (0.15, A-043). A thermal-bridge allowance of 15 % (Base) or 10 % (Alt) is added (A-078). The lumped cool-down is C dT/dt = −Q̇(T) (EQ-L11).

## 4.5 Pressure drop

Each line segment combines Darcy–Weisbach friction, 3-K minor losses and elevation (EQ-H01, EQ-H07, EQ-H08):


$$ \Delta p_{line} = \left(f\,\frac{L}{D} + \sum K\right)\frac{\rho v^2}{2} + \rho\,g\,\Delta z, \text{   } K = \frac{K_1}{Re} + K_i\left(1 + \frac{K_d}{D_{in}^{0.3}}\right) \text{     }(4.9) $$


with Re = ρvD/μ (EQ-H02). The friction factor is f = 64/Re for Re < 2300, Churchill (all-regime, flagged) for 2300 ≤ Re < 4000 and Colebrook, solved by Newton iteration to |Δx| < 10⁻¹², for Re ≥ 4000 (EQ-H03–H06):


$$ \frac{1}{\sqrt{f}} = -2\log_{10}\left(\frac{\varepsilon/D}{3.7} + \frac{2.51}{Re\sqrt{f}}\right) \text{     }(4.10) $$


Equipment losses scale with the square of flow from their rated values (E-201 from its own rating, Section 7.2; strainer 0.1 bar at normal flow, A-093). The packed bed of Alt-1 uses the Ergun equation (EQ-H11), flagged because the bimodal bed is outside its established range (OI-28). The pump differential is built explicitly from its parts (EQ-H12):


$$ \Delta p_{pump} = (p_{end} - p_{start}) + \sum \Delta p_{friction} + \sum \Delta p_{equipment} + \sum \rho\,g\,\Delta z \text{     }(4.11) $$


In a closed loop through one vessel p_end = p_start, so the vessel pressure does not enter the pump duty (SR-4).

## 4.6 Pump power

Head, shaft power and electrical input follow A§5 (EQ-A5.3, EQ-H13, EQ-H14), with a 10 % head margin at 1.25 × flow (A-090), service factor SF = 1.15 and the next IEC motor rating (A-099):


$$ H = \frac{\Delta p_{pump}}{\rho g}, \text{   } P_{shaft} = \frac{\rho\,g\,Q_v\,H}{\eta_p}, \text{   } P_{in} = \frac{P_{shaft}}{\eta_m\,\eta_{VFD}}, \text{   } P_{motor} \ge SF\cdot P_{shaft,rated} \text{     }(4.12) $$


with η_p = 0.60 and η_m = 0.90 (A-094), η_VFD = 0.95 (A-101). NPSH available is checked against NPSH3 = 3.0 m with the ANSI/HI 9.6.1 margin (ratio ≥ 1.3 and ≥ 1.0 m; SRC-53).

## 4.7 Heat exchanger

E-201 is designed by the ε-NTU method with the LMTD as a check (EQ-X01–X05, EQ-A5.2b):


$$ \dot{Q} = U\,A\,F\,\Delta T_{lm}, \text{   } \Delta T_{lm} = \frac{\Delta T_1 - \Delta T_2}{\ln\left(\Delta T_1/\Delta T_2\right)}, \text{   } \frac{1}{U_o} = \frac{1}{h_o} + R_{f,o} + \frac{d_o \ln(d_o/d_i)}{2k_w} + \frac{d_o}{d_i}R_{f,i} + \frac{d_o}{d_i h_i} \text{     }(4.13) $$


Tube-side h_i uses Gnielinski with the Petukhov friction factor (EQ-X06); shell-side h_o and ΔP use Kern's method (EQ-X07).

## 4.8 Balances

Mass balance and closure residual (A§5, A§7; EQ-A5.1, EQ-A7.12):


$$ \dot{m}_{in} = \dot{m}_{product} + \dot{m}_{recycle} + \dot{m}_{waste} + \frac{\mathrm{d}M}{\mathrm{d}t}, \text{   } \varepsilon_m = 100\,\frac{\sum \dot{m}_{in} - \sum \dot{m}_{out} - \mathrm{d}M/\mathrm{d}t}{\max\left(\sum \dot{m}_{in},\ \varepsilon\right)} \text{     }(4.14) $$


Energy balance (A§8; EQ-A8.15):


$$ \sum \dot{H}_{in} + \dot{Q} - \dot{W} = \sum \dot{H}_{out} + \frac{\mathrm{d}E_{cv}}{\mathrm{d}t} \text{     }(4.15) $$


Entropy generation with heat crossing the boundary at temperature T_k (A§5; EQ-A5.4, EQ-E01):


$$ \dot{S}_{gen} = \frac{\mathrm{d}S_{cv}}{\mathrm{d}t} + \sum \dot{S}_{out} - \sum \dot{S}_{in} - \sum_k \frac{\dot{Q}_k}{T_k} \ \ge 0 \text{     }(4.16) $$


Exergy destruction by the Gouy–Stodola theorem and the exergy balance (A§5; EQ-A5.5a/b), with the physical flow exergy (EQ-E03):


$$ \dot{E}_D = T_0\,\dot{S}_{gen}, \text{   } Ex_{in} + Ex_{fuel} = Ex_{product} + Ex_{waste} + \dot{E}_D, \text{   } ex = (h - h_0) - T_0\,(s - s_0) \text{     }(4.17) $$


The KPIs are defined in 00_admin/KPI_Definitions.md: storage efficiency η_st = E_dis/E_ch at the storage boundary; round-trip efficiency η_rt = E_del/(E_ch + E_aux,th), the heat delivered to the user over the charge heat plus any auxiliary heat (none in these designs); and exergy efficiency η_ex = Ex_use/(Ex_ch + W_el + Ex_aux), where Ex_use is the exergy gain of the user stream (S-301 → S-302) and Ex_ch the exergy given up by the charge stream (S-101 → S-102). KPI_Definitions.md writes E_use for the delivered heat; this report uses E_del, as the engine does since P23b (P22b-12), and keeps E_use = f_use E_nom for usable capacity.

## 4.9 Economics

Purchased equipment is escalated from the correlation basis by the CEPCI ratio, location factor LF and exchange rate (EQ-C01, EQ-C08); capital follows A§16 and OPEX A§17 (EQ-A16.17, EQ-A17.12); the levelised cost uses the capital recovery factor (EQ-C09, EQ-C10):


$$ C_{2026} = C_{2010}\,\frac{CEPCI_{2026}}{CEPCI_{2010}}\,LF\,FX, \text{   } CAPEX = \sum_i C_{eq,i}\,F_{inst,i} + C_{piping} + C_{I\&C} + C_{civil} + C_{eng} + C_{cont} \text{     }(4.18) $$



$$ OPEX = C_{feed} + C_{utilities} + C_{labour} + C_{consumables} + C_{maintenance} + C_{waste} - C_{byproduct} \text{     }(4.19) $$



$$ CRF = \frac{i\,(1+i)^n}{(1+i)^n - 1}, \text{   } LCOH = \frac{FCI\cdot CRF + OPEX}{E_{del}\,N_{cyc}\,A} \text{     }(4.20) $$


with i = 10 % real and n = 25 yr (A-017), N_cyc = 300 cycles/yr and availability A = 0.95. C_feed = 0 because charged heat is not valued (DBP-34), so LCOH is the storage cost adder only.

## 4.10 Storage model and principal assumptions

The engine represents each store as **two well-mixed zones** (hot and cold) with temperature-dependent properties (EQ-T00). Base water moves between the zones; in Alt-1 and Alt-2 the composite storage material is converted between zones at the rate fixed by the oil energy flow, with an internal approach δ (3 K Alt-1, 10 K Alt-2; A-108). The registered transient thermocline and multi-node models (EQ-T01–T03) are **not implemented**, so the usable fraction is an **input**:


$$ E_{use} = f_{use}\,E_{nom}, \text{   } f_{use} = 0.90\ \text{(Base, A-051)},\ 0.69\ \text{(Alt-1, SRC-06)},\ 0.75\ \text{(Alt-2, A-068)} \text{     }(4.21) $$


This is the largest structural limitation of the capacity results (Chapter 13). The other assumptions with the largest effect on results are the heat-loss multiplier (U-30), the E-201 storage-side ΔP method (±25 %, U-37), the fitting K values (±25–50 %, U-14), pump efficiency (A-094) and the location factor (Chapter 11). Appendix F lists every assumption ID cited in the report.


## 4.11 Numerical method

The workflow follows A§6 and project instructions §17 (Figure 4.1, the A§19 solver flowchart, redrawn in P24 to the as-built order of main.m; this closes DR-P24-01):

1. **Validate** inputs, units and bounds (input_validation.m); a phase check confirms the Base cushion keeps the hot water subcooled.
2. **Properties** from tabulated IAPWS-95 water data (0.02 K inverse grid), the T66 manufacturer table and solid correlations, with out-of-range errors.
3. **Size** the storage (Equations 4.1–4.6), evaluate heat loss (surface temperature by root finding to 10⁻¹⁰ K) and the hydraulic circuits (Colebrook by Newton iteration to |Δx| < 10⁻¹²).
4. **Simulate** the daily cycle with a fixed 60 s explicit step (1 440 steps), the coupled hot-zone/gas update by fixed-point iteration (tolerance 10⁻⁸ kg and 10⁻⁹ K, at most 30 iterations), repeated until **cyclic steady state** (|ΔT_end| < 10⁻⁴ K and |ΔM|/M < 10⁻⁷, at most 60 cycles; otherwise ENERGY025:cycle:notConverged).
5. **Design E-201** from the cycle flows and temperatures and feed its storage-side ΔP back to the hydraulics. Since P23b this **recycle is iterated** until two successive ΔP values differ by less than 100 Pa (at most 6 passes); otherwise the run is marked COMPLETE_NOT_CONVERGED, or stops in strict mode.
6. **Balances**, auxiliaries, utilities and economics; **validation checks**; **outputs** to a time-stamped run folder that is never overwritten.

Table 4.1 records the convergence of the four benchmark runs. In Case A, 17 of 1 440 steps per cycle reach the inner iteration cap when the vent/admission branch switches; the state is then held at the last gas evaluation, so mass is exact and the summed temperature residual is 0 K. Since P23b this is logged as a warning instead of passing silently. Convergence demonstrates that the equations are solved, not that the model is physically valid (Chapter 12).

| Case | E-201 fixed-point passes | Last \|ΔΔP\| (Pa) | Inner steps at iteration cap | Run status |
|--------------|----------|------------|------------|----------------------|
| A Base | 2 | 2.06e-02 | 17 | COMPLETE_WITH_WARNINGS |
| B Alt-1 | 2 | 2.74e-03 | 0 | COMPLETE_WITH_WARNINGS |
| C Alt-1 boundary | 2 | 2.83e-03 | 0 | COMPLETE_WITH_WARNINGS |
| D Alt-2 | 2 | 1.45e-03 | 0 | COMPLETE_WITH_WARNINGS |

Table: Table 4.1 — Convergence record of the P23b runs (manifest.json of each run). COMPLETE_WITH_WARNINGS records the logged warnings (property extrapolation, inner iteration cap, EQ-V09 vacuum).



![Figure 4.1 — Numerical solver and calculation flowchart, as built (A§19; 04_drawings/Solver_Flowchart.mmd v1.1).](figures/Solver_Flowchart.png){height=22cm}


## 4.12 Software architecture, GUI and Python migration

The engine is split into the 13 modules required by A§20 plus helper packages, with data, model, solver, GUI and reporting separated (Table 4.2). Each module header documents purpose, inputs, outputs, units, assumptions, dependencies, error IDs and tests. The calculation engine has no dependency on the GUI.

The GUI (05_matlab/gui/energy025_app.m) is a programmatic `uifigure` app with tabs for design basis, streams, operating conditions, storage vessel, hydraulics, equipment, balances, entropy and exergy, utilities, economics, automation, sensitivity and reports, unit-aware inputs, validation, run/reset, status and convergence messages, result tables and plots, datasheet export and warnings for assumed data. Its presenter logic passes 12 tests under Octave, but **the GUI itself has never been rendered**, because MATLAB was not available (OI-84).

A Python migration note (09_python_migration/Migration_Note.md) maps every module to NumPy, SciPy, pandas, Matplotlib and CoolProp. CoolProp covers water, N₂, air and T66; it does not cover the quartzite, sand and concrete fillers, so their tables are ported. Cantera, BioSTEAM and DWSIM were assessed and not adopted because no reaction occurs and none models stratified storage. The independent checks in Chapter 12 are already written in Python.

| Module (A§20) | Responsibility |
|--------------------------|------------------------------------------------------------|
| input_validation.m | Schema, units to SI, bounds, provenance hashes; error IDs ENERGY025:input_validation:* |
| property_models.m | Water (IAPWS tables), T66 (SRC-03), N₂, air, solids; range checks and extrapolation warnings |
| material_balance.m | Overall and component mass balances, closure ε_m (EQ-A5.1, A7.12) |
| energy_balance.m (+cycle) | Daily cycle simulation to cyclic steady state; energy balance and KPIs |
| entropy_exergy.m | Entropy generation and exergy destruction by source; Gouy–Stodola check |
| equipment_sizing.m (+vessel, +thermal, +hydraulics, +hx, +auxeq) | Storage, heat loss, hydraulics, E-201, auxiliaries, datasheets; EQ-V09 vacuum check |
| utilities_model.m | Electricity, N₂, air, water, oil make-up, CO₂ |
| control_logic.m (+ctl) | State machine, alarms, interlocks from control_config.json; CT-01…CT-25 |
| economics.m (+cost) | CAPEX/OPEX/LCOH at both location factors |
| sensitivity_optimisation.m (+sens) | OAT studies S-01…S-16, M-1 LHS/PRCC, constrained optimisation |
| validation_checks.m | Closures, plausibility, constraints CON-01…16, benchmark comparison |
| reporting_plots.m | Tables, datasheets, plot data, results.json |
| main.m | Orchestration, convergence loop, run folder with manifest |

Table: Table 4.2 — MATLAB modular architecture (05_matlab/src; full mapping in 05_matlab/docs/Module_Requirement_Map.csv).



# 5 Storage vessel design

This chapter covers the first of the two central topics (project instructions §6.1–6.4, 6.7; A§11). The Base vessels are treated in full; the Alt-1 tank and the Alt-2 modules follow in Section 5.7. Every number is the P23b engine value; the P07/P08 hand calculations (CALC-07, CALC-08) were reproduced by the engine within the benchmark tolerances (06_tests/P18–P20_Manual_vs_MATLAB.md).

## 5.1 Required capacity: nominal versus usable

**Objective and basis.** Deliver E_del = 2.0 MW_th × 8 h = 16 MWh_th per cycle at S-302 (DBP-03/04) after a 16 h hold (DBP-18), with a discharge-path efficiency η_dis = 0.98 (A-049) and, in the sizing step, the hold loss taken at the allowable 2 %/day (DBP-24).

**Substitution (Equation 4.1, Base).** f_hold = 0.02 × 16/24 = 0.01333; η_dis(f_use − f_hold) = 0.98 × (0.90 − 0.01333) = 0.86893; E_nom = 16 / 0.86893 = **18.41 MWh_th**. The usable capacity is E_use = 0.90 × 18.41 = 16.57 MWh_th. Dimensional check: MWh/(–·–) = MWh.

**Active mass (Equation 4.2).** At the ullage pressure p_op = p_sat(220 °C) = 23.196 bar(a), h(210 °C) − h(150 °C) = Δh = 264.45 kJ/kg (IAPWS-95). Hence M_act = E_nom/Δh = 18.41 × 3.6×10⁹ J / 264453 J/kg = **250.7 t**. With a constant cₚ at the mean temperature the mass would be 251.1 t (0.19 % more), so the constant-property approximation is acceptable for checking but the integral form is used (project instructions §6.2).

**Interpretation.** Nominal capacity exceeds delivered energy by 15.1 % for Base, 50.8 % for Alt-1 and 38.5 % for Alt-2. The difference is set almost entirely by f_use, which is an input in all three cases (Section 4.10, U-27). Table 5.1 summarises the three stores.

| Quantity | Base (A) | Alt-1 (B) | Alt-2 (D) | Source |
|--------------------------|----------------|----------------------|----------------------|------------|
| Usable fraction f_use (input) | 0.90 (A-051) | 0.69 (SRC-06) | 0.75 (A-068) | Assumption register |
| η_dis (f_use − f_hold), engine | 0.8689 | 0.6631 | 0.7219 | regression rows *-E12 |
| Nominal stored energy E_nom (MWh_th) | 18.41 | 24.13 | 22.16 | *-E01 |
| Charge heat per cycle E_ch (MWh_th) | 16.62 | 16.30 | 16.33 | *-E03 |
| Storage discharge per cycle E_dis (MWh_th) | 16.027 | 16.033 | 16.034 | *-E04 |
| Storage medium | 279.8 t water | 526 t filler + 99.3 t oil | 560 t concrete + 6.31 m³ oil | *-V-* rows |
| Store volume (m³) | 342.1 | 280.5 | 252.7 | *-V-* rows |
| Volumetric storage density (kWh/m³) | 53.8 (gross vessel) | 90.3 (bed) | 92.1 (module) | derived / *-e_v |
| Gross volume per usable MWh (m³/MWh) | 21.38 | 22.05 | 15.96 | *-K-vE |

Table: Table 5.1 — Capacity, nominal versus usable energy and storage inventory (engine P23b, regression_p19_*.csv).

The Base volumetric density of the gross vessel volume is lower than the bed density of the oil–rock store, but the Base energy density of the water itself (ρ_c Δh ≈ 67 kWh/m³) is of the same order as the published Heineken figure of about 85 kWh/m³ over a wider ΔT (SRC-14/16; plausibility only).

## 5.2 Inventory, volumes, thermal expansion and fill levels

The water inventory comprises the active mass, a 5 % design margin (A-050), a 5 % dead zone above the top and below the bottom diffuser (A-052) and about 3 m³ in the external loop (A-054): **279.8 t** in total. Because all the water stays in the vessels (single-medium direct storage), the largest liquid volume occurs in the all-hot state. Using ρ(210 °C) = 853.06 kg/m³ and ρ(150 °C) = 918.05 kg/m³ at p_op (Equation 4.4), the thermal expansion between all-cold and all-hot is **ΔV = 23.22 m³**. With a minimum ullage of 5 % of gross volume in the all-hot state (A-053), the gross volume is **342.1 m³**; the fill fraction swings between ϕ_max = 0.95 (all hot) and ϕ_min = 0.882 (all cold). The minimum operating inventory is the dead-zone water plus the diffuser submergence; the vessels run liquid-full under the gas cushion, so no separate pump heel is needed.

## 5.3 Vessel number, geometry and orientation

Vertical vessels with 2:1 ellipsoidal heads were chosen because height favours stratification. The search covered N = 3, 4, 5, 6 and 8 vessels with D = 3.2, 3.6 and 4.0 m under the constraints D ≤ 4.0 m (road transport, A-057), overall height ≤ 18 m and 2.5 ≤ H/D ≤ 4.5, and selected the feasible option with the least steel (CALC-07 CB.7). The result is **4 × TK-101A–D**, D = 3.2 m, tangent length 9.57 m, overall height 11.17 m, 85.5 m³ each, steel (shell and heads only) 138.9 t. The vessels are connected in parallel with balanced manifolds and a common gas header (nozzle N11). The P20 cost optimiser found that 3 vessels of about 3.2–3.3 m would lower LCOH by about 0.58 INR/kWh_th with H/D at its 4.5 limit (Section 11.7); whether N may be changed is a user decision (OI-79).

## 5.4 Pressure classification and mechanical screening

**Classification (project instructions §6.4).** The Base store is **pressurised storage**: the ullage is held at p_op = 23.20 bar(a), the saturation pressure at 220 °C, which keeps the 210 °C water 10 K subcooled; the vessel is an unfired pressure vessel. The design pressure is 25 bar(g) at the top (DBP-38 placeholder; 12 % above p_op) and the design temperature 230 °C (T_h + 20 K, A-055). The design temperature is a metal temperature; at the design pressure the saturation temperature is about 226 °C, well above the 210 °C maximum water temperature, so the stored water stays subcooled at all operating states. Alt-1 is **near-atmospheric** (+5 kPa(g) N₂ blanket) and Alt-2 is an **atmospheric** solid store whose only pressure parts are the tube register and headers.

**Thickness screening (Equation 4.6, EQ-V10; ASME VIII-1 UG-27 form, VERIFY).** At the bottom the design pressure is P = 25 bar(g) + ρ_c g H = 26.01 bar(g). With R = 1.6 m, S = 138 MPa for SA-516 Gr 70 at 230 °C (secondary source SRC-43, VERIFY in ASME II-D, OI-21), E = 0.85 (spot radiography, A-058) and CA = 1.5 mm (A-059):

t_shell = 2.6005×10⁶ × 1.6 / (138×10⁶ × 0.85 − 0.6 × 2.6005×10⁶) + 0.0015 = 37.45 mm,

which matches the engine value **37.45 mm** (heads 37.1 mm). The hydrostatic share of the bottom design pressure is 3.9 %: the vessel pressure is dominated by the cushion, not by the liquid head. **This is vessel internal pressure; it is not a line pressure drop** (SR-4).

**Not evaluated (VERIFY for detailed design):** thermal-cycling fatigue (about 7 500 cycles of the stratified front moving through the shell over 25 years), nozzle loads, seismic (IS 1893) and wind (IS 875) loads, PWHT and toughness, hydrotest loads on foundations, and the skirt hot-box detail. No code compliance is claimed.

## 5.5 Gas cushion, inventory management and vacuum on cool-down

The ullage must stay above p_op at every state of charge. Four concepts were compared in CALC-07 CB.6: a closed N₂ cushion needs an impractically large gas volume (82–2 516 m³ depending on design pressure), a spill-back expansion tank rejects about 1.5 MWh per cycle, and a steam pad may bring the vessel within the Boilers Act (RC-01). The **pressure-controlled N₂ cushion** was selected: N₂ is admitted on cool-down and the gas (N₂ plus steam) is vented through E-701 as the water expands. The engine gives an annual N₂ use of 22.5 t/yr.

**Vacuum (EQ-V09, Equation 4.7, new in P23b).** If N₂ admission is lost and the closed store cools to the 2 °C minimum ambient, the gas space keeps only its N₂: at 210 °C the cushion is mostly steam (p_v(210 °C) ≈ 19 bar of the 23.2 bar(a)), so the N₂ partial pressure is only about 4 bar. As the water contracts and the steam condenses, the Base gas space falls to **0.624 bar(a)**, 0.389 bar below atmosphere. The Alt-1 tank reaches **0.160 bar(a)**. Alt-2 was not evaluated. The P07 hand calculation (CALC-07 CB.6) reported 3.81 bar(a) and "no vacuum"; it treated the whole cushion as N₂ and is **superseded**. The P11 datasheet DS_Base_TK-101A-D was corrected in P24. The Base vessels therefore need one of: a reliable N₂ backup with an interlocked low-pressure alarm (PAL-601 exists), a vacuum-relief device, or an external-pressure rating. This is OI-86, open (Chapter 10).

## 5.6 Insulation, heat loss and cool-down

**Model and boundary conditions (project instructions §6.7).** Each vessel surface is a conduction layer of mineral wool, k(T) from SRC-45 at the layer mean temperature, with aluminium cladding (ε = 0.15, A-043). The outer surface loses heat by mixed convection and radiation (Equation 4.8). The design case is the whole store at T_h; ambient 27 °C, wind 5 m/s (DBP-28/30). Internal film and steel wall resistances are below 0.5 % of the insulation resistance and are neglected (CALC-08 §1.1). Nozzles, supports and skirts are covered by a 15 % thermal-bridge allowance (A-078); they are not calculated individually.

**Thickness selection.** The thickness is the largest of three criteria, rounded up to 25 mm: personnel protection (surface ≤ 60 °C at 49 °C calm, ASTM C1055 basis, SRC-47), the 2 %/day loss limit (DBP-24) and an economic optimum with illustrative costs. For Base the first two both give **0.325 m**. Figure 5.1 shows the daily loss and the surface temperature against thickness for the three cases (P20 OAT study S-04).


![Figure 5.1 — Daily standing loss (left) and outer surface temperature at 49 °C calm ambient (right) versus insulation thickness; CON-10 and CON-09 limits marked (05_matlab/outputs/20261125_054758_sensitivity/plotdata/fig_oat_S-04_*.csv).](figures/fig_insulation.png){width=15.5cm}


**Results.** Table 5.2 gives the loss by surface for one vessel. The four vessels lose 12.93 kW before the allowance and **14.87 kW** after it, which is **1.94 % of E_nom per day** — just inside the 2 %/day limit. The maximum surface temperature at the 46 °C design maximum ambient is 48.1 °C.

| Surface (one vessel) | Outer area (m²) | Loss (W) | Surface T (°C) |
|--------------------|------------|----------|------------|
| shell | 117.97 | 2658.8 | 29.1 |
| top head | 11.63 | 287.9 | 27.7 |
| bottom head | 11.63 | 286.4 | 29.1 |

Table: Table 5.2 — Base heat loss by surface for one TK-101 vessel at 27 °C, 5 m/s, before the 15 % thermal-bridge allowance (engine plotdata/fig_heatloss_surfaces.csv).

**Cool-down.** Figure 5.2 shows the lumped store temperature after isolation. The mean temperature falls by 0.66 K during the 16 h design hold at 27 °C and by 3.21 K in a 72 h outage at 2 °C. Water cannot freeze in the store, since the design minimum ambient is 2 °C and the record minimum 1.8 °C (SRC-25); exposed instrument dead legs need freeze-protection tracing (A-085). A lumped temperature understates how long the *outlet* temperature of a stratified store stays usable, so these times are conservative indicators.


![Figure 5.2 — Lumped cool-down of the Base store after isolation, at 2 °C and 27 °C ambient (engine plotdata/fig_cooldown_*.csv).](figures/fig_cooldown.png){width=15.5cm}


**Reliability of the loss result.** These are model values. Applied to the only usable published tank, the same functions give 28–41 % of the measured loss (Section 12.5). The loss and insulation results are therefore **lower bounds**; with the correction implied by that comparison the Base store would lose about 4–7 %/day and miss DBP-24 (OI-88).

## 5.7 Alternative stores

**Alt-1, TK-201 (thermocline).** A single flat-bottom tank, D = 7.0 m, bed height 7.29 m (H/D ≈ 1.04), shell height 9.17 m, holding 526 t of quartzite and sand (porosity 0.25, A-035r) and 99.3 t of T66 (Equation 4.3: e_v = 90.3 kWh/m³ of bed). Floor bearing is 164 kPa against an assumed 200 kPa limit (A-064, no geotechnical data). The oil expands by 14.6 m³ between 160 and 300 °C; the ullage is N₂-blanketed at +5 kPa(g), and the oil vapour vented on heat-up (saturated ullage y ≈ 0.29 at 300 °C) makes a vent condenser mandatory. Insulation 0.375 m gives 11.53 kW (1.15 %/day). Without cooling, the soil under the hot floor would reach 119 °C against a 90 °C criterion (A-077), so foundation air cooling is required. The shell was screened with the API 650 one-foot method only as an indication (4.08 mm bottom course): at 300 °C the tank is outside API 650 Annex M and API 620 (DR-55), so a project-specific design basis is needed. Thermal ratcheting of the wall against the settling filler is not calculated (R-04).

**Alt-2, TES-301A–D (concrete).** 4 modules of 69.12 m³ (12.0 × 2.4 × 2.4 m, A-071), 252.7 m³ in total with 560 t of concrete and 15.0 km of 18 mm tube (tube density from SRC-09); e_v = 92.1 kWh/m³. The store is atmospheric; the oil (≈ 6.3 m³) is held at pump pressure in the register and expands into the N₂-blanketed tank TK-302 (2.61 m³). A hoop check of the tube at 10 bar(g) gives a required wall far below the 2 mm wall, so the tube wall is set by fabrication and corrosion. Insulation 0.400 m gives 10.14 kW; the soil interface would reach 129 °C without cooling. First-heating moisture release and concrete–tube thermal stress are not calculated.

## 5.8 Nozzles, supports, access and foundations (Base)

Each TK-101 vessel has a top radial diffuser N1 (hot port) and a bottom radial diffuser N2 (cold port; ≤ 1.0 m/s at pump suction), sized for the larger of the charge and discharge flows divided equally among the vessels; N3 N₂ cushion (DN25); N4 PSV (size not run, OI-41); N5 vent to E-701 (DN50); N6 bottom drain (DN50); N7a/b level taps; N8 multipoint thermocouple well (≥ 6 points, stratification profile); N9 DN500 manway; N10 sample point; N11 gas-balance header. The vessels stand on skirts on reinforced-concrete pads with 1.5 m spacing for insulation and maintenance (A-057); the operating weight is about 1 020 kN per vessel, and wind and seismic loads are not calculated. One vessel can be isolated for inspection while three remain in service.


# 6 Pressure drop, pumping and hydraulic equipment

This is the second central topic (project instructions §6.5–6.6). The chapter keeps three different pressures apart throughout: **line pressure drop** (friction and fittings in pipes), **equipment and storage-medium pressure loss** (E-201, strainer, diffusers, packed bed, tube register) and **vessel internal pressure** (cushion or blanket plus hydrostatic head, Chapter 5). They are added only where Equation 4.11 builds an explicit pump differential (SR-4).

## 6.1 Hydraulic network and line sizing

The Base network has four circuits: the **charge circuit** L-101 to L-104 (driven by the field pump outside the boundary; the storage side only sets the differential the field pump must supply), the **discharge circuit** L-201 (hot leg from the top headers to E-201), L-202 (pump suction) and L-203 (cold return to the bottom headers), and the **minimum-flow recirculation** R-401. Lines are ASME B36.10M Schedule 40 carbon steel with ε = 0.045 mm (A-045). For each line the smallest NPS meeting the velocity limits of DBP-25 at 1.25 × normal flow (A-087) was chosen from three candidates; L-202 was then enlarged to NPS 5 for suction velocity. Table 6.1 lists the result.

| Line | Circuit | Service | T (°C) | L (m) | NPS | ID (m) | v at 1.25 × flow (m/s) | Δz (m) |
|------|----------------|--------|-----|-----|----|------|---------|------|
| L-101 | Charge (field-driven) | discharge | 210 | 40 | 4 | 0.1023 | 1.62 | 11.67 |
| L-102 | Charge (field-driven) | discharge | 210 | 10 | 2 | 0.0525 | 1.54 | 0.00 |
| L-103 | Charge (field-driven) | discharge | 150 | 10 | 2 | 0.0525 | 1.43 | −1.00 |
| L-104 | Charge (field-driven) | discharge | 150 | 40 | 4 | 0.1023 | 1.51 | 0.00 |
| L-201 | Discharge P-201 | discharge | 210 | 30 | 3 | 0.0779 | 2.37 | −10.67 |
| L-202 | Discharge P-201 | suction | 150 | 5 | 5 | 0.1282 | 0.81 | −0.50 |
| L-203 | Discharge P-201 | discharge | 150 | 30 | 3 | 0.0779 | 2.20 | 1.00 |
| R-401 | Min-flow recirculation | discharge | 150 | 15 | 2 | 0.0525 | 1.17 | 0.00 |

Table: Table 6.1 — Base line list with selected sizes and velocities at 1.25 × normal flow (engine tables/line_dp.csv; all velocities within DBP-25).

## 6.2 Flow regime, friction and minor losses

At normal flow all Base segments are fully turbulent (the regime counter of CALC-09 found 0 laminar and 0 transitional segment-cases in 63 evaluated), so Colebrook (Equation 4.10) applies inside its range; Haaland and Churchill agree with it within 1.4 % (CALC-09). Fittings use the 3-K method (Darby, SRC-36/48) with coefficients for flanged 90° elbows, gate valves, swing checks and tees; entrance K = 0.5 and exit K = 1.0 (A-091). Published K values scatter by ±25–50 % (SRC-52, U-14); this scatter is carried as K_scale 0.75–1.5 in the uncertainty study.

## 6.3 Base P-201 discharge circuit: worked build-up

**Objective.** Pump differential for P-201 at normal discharge flow ṁ = 7.717 kg/s (30.3 m³/h).

**Substitution (Equation 4.11).** The loop starts and ends in the same vessels, so p_end − p_start = 0. Line friction and fittings over L-201, L-202 and L-203: **36.12 kPa**. Equipment: E-201 storage side 41.41 kPa (from its own rating, Section 7.2), suction strainer 10.00 kPa (A-093) and the two diffusers (K = 2 on nozzle velocity, A-092): **51.78 kPa** in total. Static term: only the hot/cold density difference over the loop height acts (thermosiphon), **3.56 kPa**. Total:

Δp_pump = 0 + 36.12 + 51.78 + 3.56 = **91.47 kPa**, i.e. H = Δp/(ρg) = **10.16 m** at the 150 °C suction density.

**Interpretation.** E-201 is 45 % of the pump duty and the strainer 11 %; both are equipment terms without vendor data. The 23.2 bar(a) vessel pressure does not appear: it raises NPSHa and the piping design pressure, not the pump head. The circuit Δp is far inside the 3.0 bar budget of DBP-26.

## 6.4 System curve

Figure 6.1 is the P-201 system curve from the engine: total differential, its dynamic part and the static thermosiphon term against storage-side flow. The minimum (0.30 ×), normal and maximum (1.25 ×) points are 11.6, 91.5 and 140.7 kPa; the rated point adds a 10 % head margin at maximum flow (A-090). The log-log slope of the dynamic part is close to 2 (1.99 in the P22b trend test), as expected for turbulent flow with Q²-scaled equipment terms.


![Figure 6.1 — P-201 system curve, Base (engine plotdata/fig_syscurve_P201*.csv).](figures/fig_system_curve.png){width=15.5cm}


## 6.5 Pump selection, power and NPSH

Table 6.2 compares all pumped circuits. For Base, the rated point (Q = 37.8 m³/h, H = 17.19 m) needs P_shaft = ρ g Q_v H/η_p = **2.71 kW** at η_p = 0.60 (A-094). SF × P_shaft = 1.15 × 2.711 = 3.12 kW, so the next IEC motor is **4 kW**. At normal flow the electrical input is 1.42 kW (η_m 0.90, η_VFD 0.95). NPSHa is at least 203 m because the suction is under the 23 bar(a) cushion and 70 K subcooled; cavitation is not a constraint for Base. The pump is a horizontal centrifugal hot-water pump, 2 × 100 % (duty/standby, A-100), placed on the **cold leg** after E-201 so that seals and suction see 150 °C rather than 210 °C. No vendor curve was used; pump efficiency at the duty point must be confirmed before purchase (the M-1 study found the 4 kW motor too small only if η_p < 0.5, Section 12.6).

| Pump | Friction + fittings (kPa) | Equipment (kPa) | Static (kPa) | Δp normal (kPa) | Δp min (kPa) | Δp max (kPa) | H normal (m) | H rated (m) | P_shaft rated (kW) | Motor (kW) | P_in normal (kW) | NPSHa min (m) |
|------------|-------|-------|------|-------|------|------|------|------|-------|-----|------|------|
| Base P-201 | 36.1 | 51.8 | 3.56 | 91.5 | 11.6 | 140.7 | 10.16 | 17.19 | 2.71 | 4 | 1.42 | 203.3 |
| Alt-1 P-201 | 17.2 | 39.7 | 3.92 | 60.9 | 9.3 | 92.4 | 6.79 | 11.34 | 1.46 | 3 | 0.78 | 11.3 |
| Alt-2 P-201 | 19.8 | 55.8 | 1.45 | 77.1 | 8.5 | 119.1 | 8.60 | 14.62 | 1.88 | 3 | 0.98 | 15.0 |
| Alt-1 P-101 (charge return) | 20.3 | 11.5 | −71.57 | 455.2 | – | – | – | 57.95 | 8.79 | 11 | 6.85 | 17.8 |

Table: Table 6.2 — Pump differential build-up (Equation 4.11), head, power and NPSH for each pumped circuit (engine regression rows *-H-*; Alt-1 P-101 from tables/pumps.csv). The P-101 static term is negative because it includes the 495 kPa end-pressure rise to the S-102 interface less the elevation gain.

**Flow control.** A VFD on each pump is recommended instead of a throttling valve: at 30 % turndown the screening comparison gives 2.32 kW throttled against 0.06 kW with a VFD for Base (CALC-09 §6; the VFD figure is optimistic because motor and drive efficiency fall at low load). The case rests on controllability and minimum-flow margin rather than energy, since all values are a few kW. The minimum-flow line R-401 with FV-401 opens below 30 % of normal flow.

## 6.6 Charge circuit

The charge flow is driven by the heat-source pump outside the boundary. The storage side requires a differential at S-101/S-102 of **21.6 kPa** at normal flow for Base, 55.3 kPa for Alt-2 (through the tube registers) and 106.9 kPa for Alt-1, whose charge inflow discharges into an atmospheric tank and whose return oil is pumped back to the 5 bar(g) interface by P-101 (A-086). These are boundary conditions for the heat-source side.

## 6.7 Temperature, viscosity and cold-restart effects

For water the property effect is small: re-evaluating every Base segment at the end temperatures of its range changes the P-201 differential by −3.0 % to +0.9 % (CALC-09 §7). For the oil cases, viscosity dominates below about 60 °C. Table 6.3 shows the Alt-1 restart with all oil at 60 °C: the flow becomes laminar at turndown and transitional at normal flow (flagged), the differential rises above the normal-temperature value and NPSHa falls to 7.17 m. The installed 3 kW motor still covers the cold-restart rated point (2.02 kW shaft). In the M-1 uncertainty study, however, 85 % of Alt-1 samples violated the cold-restart NPSH margin (CON-08), so restart should be on warmed suction lines only (OI-83).

| Quantity (Alt-1, oil at 60 °C) | Turndown 0.30 | Normal | Max 1.25 |
|--------------------------|------------|------------|------------|
| P-201 Δp (kPa) | 1.84 | 87.4 | 137.4 |
| Minimum Reynolds number | 1545 | 5151 | 6439 |

Table: Table 6.3 — Alt-1 cold restart with all oil at 60 °C (boundary Case C, engine regression rows C-H-*).

## 6.8 Separation of vessel pressure, equipment loss and line pressure drop

Table 6.4 lists, for each case, the four pressure quantities side by side.

| Case | (a) Vessel internal pressure | (b) Line friction + fittings | (c) Equipment / storage-medium loss | (d) Static term | Pump differential |
|---|---|---|---|---|---|
| Base | 23.20 bar(a) cushion; design 25 bar(g); +3.9 % hydrostatic at bottom | 36.1 kPa | 51.8 kPa (E-201, strainer, diffusers) | 3.56 kPa | 91.5 kPa |
| Alt-1 (P-201) | +5 kPa(g) blanket; oil column at floor | 17.2 kPa | 39.7 kPa (E-201, strainer, distributors, Ergun bed) | 3.92 kPa | 60.9 kPa |
| Alt-2 (P-201) | Atmospheric store; register design 10 bar(g) | 19.8 kPa | 55.8 kPa (E-201, register, headers) | 1.45 kPa | 77.1 kPa |

Table: Table 6.4 — Vessel pressure, line pressure drop, equipment loss and pump differential kept separate (SR-4); quantities are summed only in the last column.


# 7 Equipment design calculations and datasheets

## 7.1 Equipment list

Table 7.1 lists the major equipment. Every item has a P11 datasheet with all A§11 / project §10 fields (tag and service, type, capacity and range, flows, normal and design T and P, material, dimensions, duty and area, ΔP and head, power, insulation, allowances, connections, instruments, utilities, relief and safeguards, footprint, access, standard to verify, assumptions and margins, governing equations and normal/upset checks) in 03_calcs/Datasheets. The numerical fields that the engine computes are re-issued from the P23b runs in Appendix D; where they differ from P11, the engine values govern.

| Tag | Service | Type | Design in | Datasheet |
|--------------|--------------------------|------------------|----------|------------------|
| TK-101A–D | Pressurised hot-water storage vessels (Base) | Vertical, 2:1 heads, skirt | Section 5.1–5.6 | Appendix D.1 |
| P-201A/B | Discharge circulation pump (all cases) | Horizontal centrifugal, VFD, 2 × 100 % | Section 6.3–6.5 | Appendix D.1–D.3 |
| E-201 | Discharge heat exchanger (all cases) | Shell-and-tube | Section 7.2 | Appendix D.1–D.3 |
| E-701 | Vent condenser (Base, Alt-1) | Double pipe, cooled by cold-leg slip stream | Section 7.3 | Appendix D.1, D.2 |
| PK-601 | N₂ PSA package with booster (Base) | Package | Section 7.3 | 03_calcs/Datasheets/DS_Base_PK-601.md |
| PK-704 | Make-up water package (Base) | Package | Section 7.3 | DS_Base_PK-704.md |
| S-201A/B | Suction strainers | Basket, duplex | Section 6.3 | DS_Base_S-201A-B.md |
| PSV-101A–D, PSV-601 | Relief devices | Spring PSV | Section 10.4 | DS_Base_PSV-Base.md (sizing NOT RUN, OI-41) |
| TK-201 | Thermocline tank (Alt-1) | Vertical flat-bottom tank | Section 5.7 | Appendix D.2 |
| P-101A/B | Charge-return pump (Alt-1) | Horizontal centrifugal | Section 6.5 | Appendix D.2 |
| TES-301A–D, TK-302 | Concrete modules; oil expansion tank (Alt-2) | Cast modules; N₂-blanketed tank | Section 5.7 | Appendix D.3 |

Table: Table 7.1 — Major equipment and where it is designed (01_registers/Equipment_Register.csv, 57 tags).

## 7.2 Discharge heat exchanger E-201

**Objective.** Transfer 2.0 MW to the user (HTHW 140 → 180 °C at 15 bar(a), A-103) plus the casing loss (A-104), with the storage-side ΔP inside the 0.5 bar allowance (A-119) and at least 15 % area margin (A-115).

**Method.** ε-NTU design with the LMTD check (Equation 4.13). Tubes 19.05 × 1.65 mm on a 1.25 d_o triangular pitch, fouling 0.0002 m²K/W each side (A-116). Tube-side h by Gnielinski–Petukhov (valid 3×10³ ≤ Re ≤ 5×10⁶), shell-side h and ΔP by Kern. The search covered 1-2N shells in series with F ≥ 0.80 and true counterflow 1-1 shells, tube lengths 2.44–6.10 m and baffle spacing 0.3–1.0 D_s, and took the fewest shells, then the least area.

**Base substitution.** ΔT₁ = 208.9 − 180 = 28.91 K, ΔT₂ = 150 − 140 = 10.0 K, so ΔT_lm = (28.91 − 10)/ln(28.91/10) = 17.81 K. The capacity ratio C_r = 0.679 and ε = 0.855 give NTU = 3.31 in counterflow; a single 1-2 shell cannot reach this (temperature cross), two give F = 0.45, so **three 1-4 shells in series** (F = 0.842) are needed. With U = 1284 W/m²K: A = Q/(U F ΔT_lm) = 2.002×10⁶ / (1284.0 × 0.8415 × 17.814) = 104.0 m²; installed 120.9 m² (16 % margin). Storage-side ΔP 41.4 kPa. The independent P22b re-rating from the datasheet geometry gave 41.46 kPa (+0.11 %) and the same area.

Table 7.2 summarises the three exchangers.

**Interpretation.** The Base water/water duty has a small LMTD because the storage window (210 → 150 °C) is only about 29 K and 10 K above the user window at the two ends. That is why E-201 is large and why it dominates exergy destruction less in Base than in the oil cases (Chapter 8). The oil cases have a large LMTD but low shell-side coefficients (oil), and need two shells each.

| Case | Arrangement | Duty (MW) | LMTD (K) | F (–) | U clean / service (W/m²K) | A required (m²) | A installed (m²) | Tubes × length | Tube-side ΔP (kPa) | Shell-side ΔP (kPa) |
|------|--------------|------|------|-----|----------|-------|-------|---------|-------|-------|
| Base | 1-2N, N = 3, Np = 4 | 2.002 | 17.81 | 0.842 | 2968 / 1284 | 104.0 | 120.9 | 184 × 3.66 m | 41.4 | 34.2 |
| Alt-1 | 1-1, N = 2, Np = 1 | 2.003 | 53.59 | 1.000 | 787 / 584 | 64.0 | 73.7 | 101 × 6.10 m | 4.5 | 27.9 |
| Alt-2 | 1-2N, N = 2, Np = 4 | 2.003 | 41.33 | 0.831 | 740 / 558 | 104.6 | 120.9 | 276 × 3.66 m | 27.2 | 25.7 |

Table: Table 7.2 — Discharge heat exchanger E-201 design (03_calcs/CALC-11_results.json; Base storage water on the tube side, Alt cases user water on the tube side).

**Materials and code (VERIFY).** Carbon-steel shell and tubes for Base (treated water both sides); carbon steel for the oil cases. TEMA type and ASME VIII-1 to verify. **Tube rupture** in Base sends storage water at 23 bar(a) into the 15 bar(a) user circuit (HZ-18); the user-side relief must cover this case.

## 7.3 Auxiliary equipment

**E-701 vent condenser (Base).** Condenses the steam in the vented cushion gas with a 1 kg/s slip stream of cold-leg water: design duty 25.2 kW, U = 500 W/m²K (lower-bound literature value, SRC-54), LMTD 26.0 K, installed area 2.43 m². It recovers about 200 kg of steam per cycle to the cold zone (measure M4, Section 8.6). For Alt-1 a vent condenser is mandatory for flammable-vapour control.

**PK-601 N₂ package (Base).** PSA generator plus booster to the cushion pressure; design 15.6 kg/h (peak 10.4 kg/h), about 73 kg/day.

**PK-704 make-up water (Base).** Deaerated, demineralised make-up; 26.8 kg/cycle with E-701 in service against 227 kg/cycle without it.

**Control valves (preliminary Kv).** FV-401 minimum-flow valve (Base): Kv required 5.98, selected 7.47. The flow-control valve is omitted because the pumps are on VFDs.

**Heat tracing (Alt cases).** Self-regulating tracing on oil lines that cannot drain back: 5.11 W/m, 0.75 kW (Alt-1) and 0.77 kW (Alt-2), used only after outages longer than about 68 h below 11 °C.


# 8 Material, energy, entropy and exergy balances

## 8.1 Boundary, control volumes and method

The overall boundary is that of Figure 3.1. Control volumes are each storage vessel or tank (with its gas space), the discharge loop, E-201 and the auxiliary packages. The engine simulates the daily cycle (D1 discharge 2 h, C charge 7 h, H1 hold 1 h, D2 discharge 6 h, H2 hold 8 h; A-106) with a fixed 60 s step until cyclic steady state, and evaluates the balances over the converged cycle. Streams include feeds (S-101 charge supply), products (S-302), returns (S-102, S-301), utilities (U-601 N₂, M-704 make-up, electricity) and wastes (V-702 vent, W-703 drains). There is no reaction, so the component balances are water, N₂ and (Alt) oil and solids. Sign conventions are those of Section 4.1.

## 8.2 Material balance and closure

The Base storage medium circulates; per daily cycle 2.234e+05 kg pass through the charge circuit and 2.232e+05 kg through the discharge loop (Table 3.2). Net external flows are small: 289.5 kg/cycle vented (steam and N₂), 72.8 kg N₂ admitted, 226.7 kg water made up and 10 kg drained for sampling (without the vent condenser credit, which is a recommended measure). Table 8.1 gives the closure residuals; all are at round-off level. For Alt-1 and Alt-2 the oil-inventory change is computed from boundary flows rather than from the zone states, so their medium closure checks circulation and vapour bookkeeping but not the liquid inventory itself (open defect P22b-08, low severity).

| Closure residual (Equation 4.14, %) | Base A | Alt-1 B | Alt-1 C | Alt-2 D |
|------------------------------|------------|------------|------------|------------|
| Total inventory ε_m,t | −1.6e-09 | 3.1e-16 | 4.7e-15 | −1.0e-15 |
| Storage medium ε_m,o | −1.3e-09 | 1.1e-14 | 2.6e-14 | −7.1e-16 |
| N₂ ε_m,N2 | −2.6e-06 | 0.0e+00 | 0.0e+00 | 0.0e+00 |
| Energy residual of medium (kWh/cycle) | −2.6e-04 | −1.1e-05 | −1.1e-05 | −2.8e-05 |

Table: Table 8.1 — Mass-balance closure per daily cycle (criterion |ε_m| ≤ 0.01 %; engine regression rows *-R-*).

## 8.3 Energy balance

Table 8.2 gives the daily energy balance. Storage efficiency is 0.964 for Base against about 0.983 for the oil stores; the Base store loses more because four small vessels have more surface per unit of stored energy than one large tank, and because the cushion vent carries steam (about 166 kWh per cycle in CALC-10). Piping losses are comparable to vessel losses, and most of them come from liquid-full lines cooling during idle periods. Pump work is below 0.1 % of the charge heat in Base. The duty of each heat-transfer item is: charge 16.62 MWh_th over 7 h (≈ 2.37 MW average, direct, no exchanger), E-201 2.002 MW during discharge, E-701 up to 25 kW.

| Term (kWh per daily cycle) | Direction | Base | Alt-1 | Alt-2 |
|------------------------------------|--------|----------|----------|----------|
| Charge heat E_ch (S-101 − S-102) | in | 16624.4 | 16305.0 | 16333.7 |
| Pump electricity W_el | in | 12.1 | 58.6 | 8.6 |
| Heat delivered to user E_del | out | 16000.0 | 16000.0 | 16000.0 |
| Vessel heat loss | out | 275.1 | 189.4 | 171.2 |
| Line heat loss (incl. idle-line cool-down) | out | 179.4 | 141.5 | 148.8 |
| E-201 casing loss | out | 16.0 | 24.0 | 24.0 |
| Motor and VFD losses | out | 1.8 | 8.5 | 1.2 |
| Vent gas (V-702), make-up and drain enthalpy, by difference | out | 164.3 | 0.2 | −3.0 |
| η_st = E_dis/E_ch | KPI | 0.9641 | 0.9833 | 0.9816 |
| η_rt = E_del/E_ch | KPI | 0.9624 | 0.9813 | 0.9796 |
| Energy-balance closure (max relative residual) | check | 1.5e-08 | 4.4e-10 | 8.9e-10 |

Table: Table 8.2 — Daily energy balance over the overall boundary (engine tables/energy_balance.csv). The vent/make-up line is the remainder of the listed terms; the engine's full balance including these streams closes to the residual in the last row.

## 8.4 Entropy balance

Entropy generation (Equation 4.16) is evaluated by source: heat loss across the insulation to ambient (heat crossing at the ambient temperature), finite-temperature-difference heat transfer in E-201, mixing and internal transfer in the store, friction in lines and equipment (Ṡ = ṁΔp/(ρT) for the pumped liquid, with the pump work dissipated in the fluid), motor and drive losses, and the throttling and mixing of the vent gas. Every source is non-negative in all cases (P22b check V-22.15). The total per cycle is 8173 kJ/K for Base and about 2.6 times more for the oil cases (Table 8.3). The Gouy–Stodola residual |Ė_D(balance) − T₀S_gen|/Ė_D is 2.7e-05 (Base), 1.2e-04 (Alt-1) and 6.0e-08 (Alt-2).

## 8.5 Exergy balance and destruction ranking

The reference environment is T₀ = 298.15 K, P₀ = 101.325 kPa; physical exergy only, since there is no chemical change and electricity enters as pure exergy. Figure 8.1 and Table 8.3 rank the sources. **E-201 heat transfer dominates every case** — 70 % of Base destruction and 84 % for Alt-1 — because storage at 300 °C serves a 140 → 180 °C user. This is the reason the oil stores, despite their higher storage efficiency, have a lower exergy efficiency (0.740 and 0.728 against 0.876). The second Alt-2 source is the 10 K solid–oil approach inside the concrete (internal transfer).


![Figure 8.1 — Exergy destroyed per daily cycle by source (engine tables/exergy_by_source.csv, runs A, B, D).](figures/fig_exergy.png){width=15.5cm}



| Exergy destruction source (kWh per cycle, share) | Base | Alt-1 | Alt-2 |
|----------------------------------|----------------|----------------|----------------|
| Vessel heat loss to ambient | 92.7 (14 %) | 78.0 (4 %) | 71.1 (4 %) |
| Internal mixing / solid–oil transfer | 8.0 (1 %) | 116.2 (7 %) | 385.4 (21 %) |
| Line heat loss | 61.1 (9 %) | 58.8 (3 %) | 63.0 (3 %) |
| Friction (pumping) | 8.2 (1 %) | 18.4 (1 %) | 6.8 (0 %) |
| Motor and VFD | 1.7 (0 %) | 8.4 (0 %) | 1.2 (0 %) |
| E-201 finite-ΔT heat transfer | 474.5 (70 %) | 1465.3 (84 %) | 1326.4 (72 %) |
| Vent throttling and mixing | 30.6 (5 %) | 0.0 (0 %) | 0.0 (0 %) |
| Total, Gouy–Stodola (kWh) | 676.9 | 1745.1 | 1853.9 |
| Entropy generation per cycle (kJ/K) | 8173 | 21071 | 22385 |
| Exergy efficiency η_ex (–) | 0.8764 | 0.7400 | 0.7284 |

Table: Table 8.3 — Exergy destruction by source and entropy generation (engine tables/exergy_by_source.csv; regression rows *-E07, *-E09).

## 8.6 Measures to reduce exergy destruction

The measures below were quantified in CALC-10 §9 by re-simulation (M1–M3) or screening (M4–M5).

| Measure | Effect (Base unless stated) | Status |
|---|---|---|
| M4 Vent condenser E-701 on the cushion vent, cooled by the cold leg | ≈ −53 kWh/cycle exergy destruction, ≈ −118 kWh/cycle energy, ≈ 60 t/yr less make-up water; for Alt-1 it recovers ≈ 3.7 t/yr of oil and is needed anyway for vapour control | **Recommended, included in the design** (E-701) |
| M1 Insulation +100 mm on vessels and +50 mm on lines | −32.5 kWh/cycle (Base), −24 (Alt-1), −22 (Alt-2); +0.5 points η_ex | Recommended; the P20 window already moves Base to 0.35 m (OI-82) |
| M5 Match the storage window to the user (e.g. Base 190 → 150 °C) | Halves E-201 destruction (30 → 16 kWh per MWh delivered) but needs 51 % more water and vessel volume | Reported as a trade-off; not adopted |
| M3 Move the cushion gas to the cold side | Small net effect (−4 kWh/cycle); 79 % less steam venting but 3.7 × the N₂ | Not adopted |
| M2 VFD instead of throttling | Throttling would add 4 kWh/cycle | Adopted |

Table: Table 8.4 — Measures to reduce exergy destruction (03_calcs/CALC-10_Balances.md §9).


# 9 Automation philosophy, loop register, sequence and alarm matrix

## 9.1 Control philosophy

The system is controlled by a PLC or DCS with remote I/O and a SCADA/HMI server (00_admin/Control_Philosophy.md). Protection is layered: (1) process design (cold-leg pumps, subcooling, minimum ullage); (2) the basic process control system (BPCS) with regulatory loops, sequences, alarms and interlocks IL-01…IL-17; (3) alarms with operator response; (4) **candidate** independent safety functions SIF-1…SIF-5 and ESD-1 on separate sensors and logic; (5) mechanical relief; (6) mitigation. The safety functions are **candidates only**: no HAZOP, LOPA or SIL determination has been made, so no SIL is assigned and no risk reduction is claimed (A§14).

Final elements fail to a safe position: charge isolation XV-101/103 fail closed, divert XV-102 fails to divert, N₂ admit and vent valves PV-601A/B fail closed, the minimum-flow valve FV-401 fails open and the pumps stop on loss of power or I/O. The heat source (outside the boundary) receives a remote flow set point and a heartbeat and must divert or stop by its own logic when XV-101 closes (interface agreement OI-43). The user plant receives a "storage available / off-spec / backup required" signal.

## 9.2 Loop register

Table 9.1 lists the 26 loops and monitoring points: charge flow (FIC-101), delivered temperature by VFD speed (TIC-302 cascading to SIC-201), cushion pressure split-range admit/vent (PIC-601), vessel levels (LIC-101), minimum flow (FIC-401), differential pressure across strainers and E-201 (PDI-201/202), pump vibration (VI-201), stratification profiles (TI-101), vent-condenser and gas analysis (TIC-701, AI-701, AI-601 oxygen for N₂ asphyxiation), make-up level, heat tracing, foundation temperature (Alt), valve position monitoring and ESD-1.

| Loop | Process variable | Final element | Set point / range | Failure position | Case |
|-------|----------------------|------------------|------------------------|--------------|------|
| FIC-101 | Charge flow FT-101 (kg/s) | Field pump VFD (outside boundary); XV-101/XV-103 on/off | SP = min(ṁ_ch,design 9.10 kg/s, heat-source availability); range 2.7–11.4 kg/s (0.30–1.25 ×, A-087) | XV-101/103 fail CLOSED; interface SP → 0 | Base/Alt-1/Alt-2 |
| TIC-302 | User supply temperature TT-302 (°C) | SC-201A/B | SP 182 °C (T_min 180 + 2 K); speed 30–100 % | VFD fails to stop (pump off); hold-last on comms loss ≤ 10 s then stop | Base/Alt-1/Alt-2 |
| PIC-601 | Gas-cushion pressure PT-601 (bar(a)) | PV-601A, PV-601B | SP 23.20 bar(a) (= p_sat 220 °C, CALC-07); admit < 23.0, vent > 23.4 | PV-601A/B fail CLOSED | Base |
| PIC-601 | Blanket pressure PT-201 (Alt-1) / PT-302 (Alt-2) (kPa(g)) | PCV-601, PVRV-201/302 | SP +5 kPa(g) (A-067) | Regulator fails as-is; PVRV mechanical | Alt-1/Alt-2 |
| LIC-101 | Liquid level LT-101A–D (% of shell) and total inventory (calc) | P-704A/B | Normal level 88–94 % (gas 5.2–9.8 m³/vessel, CALC-10); make-up on inventory < M_set − 50 kg | P-704 stops | Base |
| LIC-201 | Oil level LT-201 (Alt-1) / LT-302 (Alt-2) | P-703 | Alt-1 level swing per CALC-10 oil expansion; Alt-2 TK-302 1.1–1.3 m³ gas | — | Alt-1/Alt-2 |
| FIC-401 | Pump loop flow FT-201 | FV-401 (globe, fail OPEN) | Open below 35 % of normal flow; SP 0.30 × design flow: Base 0.30 × 7.72 = 2.3 kg/s; Alt 0.30 × 6.30 = 1.9 kg/s (A-102; P16 INC-03) | FV-401 fails OPEN | Base/Alt-1/Alt-2 |
| SIC-201 | Pump speed / run status SC-201A/B | SC-201A/B | Duty pump selected weekly (run-hour equalisation) | VFD to stop | Base/Alt-1/Alt-2 |
| VI-201 | Vibration VT-201A/B (mm/s RMS) | — | Normal < 2.8 mm/s | — | Base/Alt-1/Alt-2 |
| TI-205 | Pump bearing TE-205A/B and motor winding TE-206A/B (°C) | — | Normal per vendor | — | Base/Alt-1/Alt-2 |
| PI-201 | Pump suction PT-201A/B; discharge PT-202 | — | Base suction ≈ 23 bar(a); Alt ≈ 1–1.5 bar(a) | — | Base/Alt-1/Alt-2 |
| PDI-201 | Strainer ΔP PDT-201A/B | — | Clean 0.10 bar (A-093) | — | Base/Alt-1/Alt-2 |
| PDI-202 | HX-D storage-side ΔP PDT-201 (fouling) | — | Design 41 kPa base, 28/26 kPa Alt (CALC-11) | — | Base/Alt-1/Alt-2 |
| TI-101 | Charge inlet temperature TT-101 | XV-102 (3-way) | On-spec ≥ T_hot,set − 5 K = 205 °C (base) / 295 °C (Alt-1) / 305 °C (Alt-2); 2 K hysteresis, 30 s delay | XV-102 fails to DIVERT (cold header) | Base/Alt-1/Alt-2 |
| TI-103 | Charge return temperature TT-103 (cold-port break-through) | Interface SP → 0; XV-101/103 | End charge when TT-103 > T_cold + 15 K (thermocline reaches bottom diffuser) | — | Base/Alt-1/Alt-2 |
| TI-101P | Vessel/bed temperature profiles TT-101A1…D6 (base), TT-211A1…C10 (Alt-1), TT-311A1…D6 (Alt-2) | — | Top TT ≤ 212 °C (base) / 302 °C (Alt) | Bad TC → excluded from SOC with alarm | Base/Alt-1/Alt-2 |
| TI-201 | HX-D storage in/out TT-201/TT-202; user return TT-301 | — | TT-202 ≈ 150 °C (base) / 160 °C (Alt-1) / 150 °C (Alt-2) | — | Base/Alt-1/Alt-2 |
| FI-301 | User flow FT-301; duty QI-301 | — | Normal 11.5 kg/s; duty 2.0 MW | — | Base/Alt-1/Alt-2 |
| TIC-701 | Vent condenser outlet TT-701 | — | Base ≈ 160 °C; Alt-1 ≈ 173 °C | — | Base/Alt-1 |
| AI-701 | Water chemistry AT-701 (O₂, conductivity, pH) | — | Limits per P13 water-chemistry spec (VERIFY): O₂ < 0.1 mg/kg, conductivity < 30 µS/cm (A-127, illustrative) | — | Base |
| AI-601 | N₂ purity AT-601; N₂ use FQI-601 | — | O₂ in N₂ < 0.5 %; daily N₂ ≈ 73 kg (CALC-10) | — | Base |
| LIC-704 | Make-up tank T-704 level LT-704; quality AT-704; temperature TT-704; totaliser FQI-704 | Plant water supply valve | 20–90 % | P-704 stops | Base |
| TIC-HT | Heat-tracing circuit temperatures HT-701…704 (base dead legs); TT-HT1…4 (Alt) | Tracing contactor/controller | Base maintain 5 °C; Alt maintain 20 °C (A-084) | Tracing fails OFF (power loss) | Base/Alt-1/Alt-2 |
| TIC-FND | Foundation/soil interface TT-FND1 (Alt-1/Alt-2) | Fan starters | Fans ON > 70 °C, OFF < 65 °C; criterion ≤ 90 °C (A-077) | Fans fail OFF | Alt-1/Alt-2 |
| ZS-XV | Valve position XV-101/102/103, XV-1A1…XV-1D2; HV-201 bypass locked-closed position switch | — | Travel time ≤ 30 s | Fail CLOSED (XV-102 to DIVERT) | Base/Alt-1/Alt-2 |
| ESD-1 | ESD push-buttons (CCR + field), plant power loss, fire alarm | XV-101/103 close, XV-102 divert, XV-1A1…D2 close, P-201A/B (P-101A/B) stop, PV-601A/B close, FV-401 open, tracing off (Alt: only on fire) | — | All final elements to fail position | Base/Alt-1/Alt-2 |

Table: Table 9.1 — Control-loop register, condensed (01_registers/Loop_Register.csv, 26 loops; all fields including sensor, controller, alarm limits, interlocks, operator action and safe state are in Appendix E.1).

## 9.3 Operating modes and state machine

The modes required by A§14 and project instructions §13 (manual, maintenance, automatic, start-up, normal, charging, holding, discharging, shutdown, emergency) are implemented as the state machine of Table 9.2 and Figure 9.1, with permissives, transitions, timeouts and abort targets. Cleaning/regeneration is interpreted as drain-down and refill for inspection (S10).

| State | Name | Entry conditions / permissives | Exit / transitions | Timeouts | Abort → target |
|----|------------|------------------------|--------------------------|--------------|--------------|
| S0 | OFF / DE-ENERGISED | Power off or ESD latched | Power restored + ESD reset → S2 MANUAL | n/a — de-energised (UPS logs event duration) | n/a — already in fail-safe positions |
| S1 | MAINTENANCE | Supervisor permit + equipment isolated (MIB-1/2), LOTO applied | Permit closed + line-up check → S2 | Permit validity (shift) | Any ESD → S11 |
| S2 | MANUAL | Operator selection; no ESD | Operator selects AUTO and permissives true → S4 HOLD | Operator inactivity > 8 h in MANUAL with flows running → advisory | Any trip → S11 SAFE STATE |
| S3 | FIRST FILL / START-UP | Commissioning permit; vessels clean, leak-tested; PK-601, PK-704 ready; (Alt: oil from TK-703, tracing on) | Profile ≥ T_cold,set everywhere and level 88–94 % → S4 | Fill 24 h; pressurisation 2 h; heat-up per plan (72 h max) | Leak, PAHH, LAHH, heat-up rate > limit → S11 |
| S4 | AUTO – HOLD / STANDBY | AUTO selected; no active trip; PT-601 in band; N₂ available | Charge permissive → S5; discharge demand → S6; both → S7; stop request → S9 | None (indefinite); extended hold > 72 h → operator advisory | Trip → S11 |
| S5 | CHARGING | S4 + T_S101 ≥ 205 °C (Alt 295/305) for 60 s + SOC < SOC_max + LT < LAH + PT-601 in band + XV discordance clear + (Alt) TT-FND < TAHH, tracing OK | SOC ≥ SOC_max or TT-103 > T_cold + 15 K → S4; demand → S7; heat source lost (FAL-101 > 15 min) → S4 | Valve open 30 s; flow established 120 s; on-spec within 15 min else divert and → S4 | IL-01/03/04/05/14/15/16/17 → S4 (IL) or S11 (ESD) |
| S6 | DISCHARGING | S4 + demand Q̇_dem > 0 + SOC > SOC_min + FT-301 > 2.0 kg/s + suction PT OK + strainer ΔP OK + (Alt) tracing OK (TT-HT > 15 °C) | SOC ≤ SOC_min or demand = 0 → S4; charge permissive → S7; TT-302 off-spec > 60 s → S4 + user backup | Pump flow established 30 s; TT-302 ≥ 180 °C within 10 min | IL-02/07/08/09/10/12/13/16/17 → S4 or S11 |
| S6b | DISCHARGING – TURNDOWN | In S6 with demand < 30 % of rated | Demand > 35 % → S6; demand = 0 → S4 | Max continuous turndown 4 h (FV-401 heating of cold zone) then advisory | As S6 |
| S7 | SIMULTANEOUS CHARGE + DISCHARGE (part load, DBP-32) | Permissives of S5 and S6 both true | Either permissive lost → S5 or S6 | As S5/S6 | As S5/S6 |
| S9 | NORMAL SHUTDOWN | Operator request or end of season | All flows zero, valves confirmed → S4 (short) or S2 (long) | 15 min | Trip → S11 |
| S10 | DRAIN-DOWN / REFILL (maintenance; 'cleaning/regeneration' per P01) | Supervisor permit; vessel cooled to ≤ 150 °C by discharging; cold drain route X-703 ready (portable cooler) / Alt: TK-703 space | Vessel drained/refilled and leak-tested → S3 (heat-up) → S4 | Drain ≤ 48 h per vessel | Leak/overtemperature of drain → stop drain, isolate |
| S11 | EMERGENCY / SAFE STATE (ESD) | ESD push-button, IL-17 power loss, IL-16 comms loss, IL-02/12 major leak | Cause cleared + ESD reset by authorised user + walk-down → S2 MANUAL | Final elements must reach fail position ≤ 30 s (ZSC check); else ZDA alarm | n/a — terminal safe state |

Table: Table 9.2 — Operating state machine (00_admin/State_Table.csv; restart conditions, alarm handling and safe state per state are in the source file).



![Figure 9.1 — Automation state and sequence diagram (A§19; 04_drawings/Automation_State_Diagram.mmd).](figures/Automation_State_Diagram.png){width=16.5cm}


## 9.4 Alarms

The alarm philosophy follows an ISA-18.2-style structure (VERIFY): four priorities, a dead band and on-delay for every alarm, state-based suppression (charge alarms only in charging states, pump alarms masked while the pump is stopped), first-out groups and consequential-alarm suppression after a trip. Critical alarms are never suppressed; shelving is time-limited and audited. The register holds 50 alarms: 9 critical, 20 high, 18 medium and 3 low. Table 9.3 lists the critical ones.

| Tag | Set point | Deadband | Delay | Cause | Operator action | Interlock |
|---------|----------------|-----|-----|----------------------|--------------------|------------|
| TAHH-101 | 215 °C base / 315 °C Alt-1 / 320 °C Alt-2 (TT-101) | 2 K | 5 s | Heat-source outlet over-temperature | Check heat source; confirm XV-101 closed | IL-05 close XV-101/103 |
| TAHH-101P | Top TT 215 °C base / 315 °C Alt (2oo3 top nodes) | 2 K | 5 s | Overtemperature in storage top | Stop charge; investigate | IL-05 |
| PAHH-601 | 24.5 bar(a) (PT-601 + PT-101A–D 2oo4) | 0.2 bar | 2 s | N₂ PCV failure, overheating, blocked vent | Check PK-601, E-701, PV-601B | IL-03 close PV-601A, XV-101 |
| PALL-601 | 21.0 bar(a) | 0.2 bar | 5 s | Loss of cushion | Stop charging; keep discharging to cool hot zone | IL-04 close XV-101/103 |
| LAHH-101A…D | 96.5 % (LSHH-101x, independent) | 0.5 % | 5 s | Overfill / loss of ullage (min 5 %) | Confirm charge stopped, make-up stopped | IL-01 close XV-101/103, stop P-704 |
| LALL-101A…D | 82 % (LSLL-101x, independent) | 0.5 % | 5 s | Major leak | Isolate vessel; leak response | IL-02 trip P-201A/B, close XV-1x1/x2 of affected vessel |
| LALL-302 | TK-302 low-low (pump NPSH) | 2 % | 5 s | Oil loss | Leak response | IL-12 trip P-201A/B |
| XA-COM | Communications loss controller ↔ remote I/O or HMI > 2 s; heat-source interface link > 10 s | — | 2 s / 10 s | Network/IO failure | Go to local panel | IL-16: I/O failsafe → final elements to fail position; interface SP → 0 |
| XA-PWR | UPS on battery / mains loss | — | 0 s | Power failure | Follow power-loss procedure | IL-17 (ESD-1 equivalent on loss of motive power) |

Table: Table 9.3 — Priority-1 (critical) alarms (01_registers/Alarm_Interlock_Register.csv; all 50 alarms with priority, consequence, suppression and first-out group are in Appendix E.2).

## 9.5 Interlocks and cause-and-effect matrix

Table 9.4 gives the 16 interlocks. **IL-07 (low-low discharge flow)** was changed in P23b after test CT-09 failed in P22b: the C&E parser had silently dropped the qualified pump-trip mark, and the FALL-201 set point (1.5 kg/s) lay below the 20 % demand flow (1.54 kg/s), so a stuck-closed minimum-flow valve at turndown was never detected. IL-07 now trips the running pump, signals the user backup and sends the sequence to HOLD, and FALL-201 for Base is 1.9 kg/s (1.5 kg/s for the oil cases). This change is implemented and tested but **awaits user approval (OI-87)**.

| Interlock | Cause | Effects (actions marked X in the matrix) | Classification |
|------|--------------------------|----------------------------------------------|------------|
| IL-01 | LAHH-101x (LSHH) overfill | Close XV-101; Close XV-103; Interface SP → 0; Stop P-704; Sequence → HOLD | SIF-1 candidate |
| IL-02 | LALL-101x (LSLL) low-low | Close XV-101; Trip P-201A/B; Close XV-1x1/x2 (affected vessel); Sequence → SAFE STATE | SIF-2 candidate |
| IL-03 | PAHH-601 overpressure | Close XV-101; Close XV-103; Interface SP → 0; Close PV-601A; Sequence → HOLD | SIF-3 candidate |
| IL-04 | PALL-601 cushion loss | Close XV-101; Close XV-103; Interface SP → 0; Close PV-601B | SIF-5 candidate |
| IL-05 | TAHH-101 / TAHH-101P overtemperature | Close XV-101; Close XV-103; XV-102 to DIVERT; Interface SP → 0; Sequence → HOLD | SIF-4 candidate |
| IL-07 | FALL-201 or PALL-201A/B (pump protection) | Trip P-201A/B (X(running)); Open FV-401; Signal user backup; Sequence → HOLD | BPCS |
| IL-08 | YA/VAHH/TAHH-205/206/PDAHH (duty pump fault) | Trip P-201A/B (X(duty)); Start standby pump | BPCS |
| IL-09 | TALL-302 off-spec product | Trip P-201A/B; Signal user backup; Sequence → HOLD | BPCS |
| IL-10 | FALL-301 loss of user flow | Trip P-201A/B; Signal user backup; Sequence → HOLD | BPCS |
| IL-11 | AAH-704 make-up quality | Stop P-704 | BPCS |
| IL-12 | LALL-302 (Alt-2) oil low | Trip P-201A/B; Sequence → SAFE STATE | BPCS |
| IL-13 | TALL-HT (Alt) cold line | Inhibit pump start | BPCS |
| IL-14 | TAHH-FND (Alt) foundation | Close XV-101; Interface SP → 0; Inhibit charging | BPCS |
| IL-15 | ZDA-XV discordance | Sequence → HOLD | BPCS |
| IL-16 | XA-COM communications loss | Close XV-101; Close XV-103; XV-102 to DIVERT; Interface SP → 0; Trip P-201A/B (X(I/O failsafe)); Open FV-401; Close PV-601A; Close PV-601B; Sequence → SAFE STATE | BPCS I/O failsafe |
| IL-17 | XA-PWR / ESD-1 (power loss or push-button) | Close XV-101; Close XV-103; XV-102 to DIVERT; Interface SP → 0; Trip P-201A/B; Open FV-401; Close PV-601A; Close PV-601B; Stop P-704; Close XV-1x1/x2 (affected vessel); Close all XV-1A1…D2; Signal user backup; Sequence → SAFE STATE | ESD — candidate independent function |

Table: Table 9.4 — Cause-and-effect matrix written as action lists (01_registers/Cause_Effect_Matrix.csv; IL-07 includes the P23b change pending approval, OI-87).

## 9.6 HMI and records

The HMI (00_admin/HMI_Spec.md) has an overview with state of charge and active mode, equipment faceplates (vessels, pumps, E-201, cushion system), trends (stratification profiles, cushion pressure, delivered temperature, ΔP across E-201 and strainers), an alarm summary with active interlocks and first-out indication, operator guidance per state, and time-stamped cycle reports (the assignment's "batch/shift report" and "lot identity" are interpreted as the daily cycle). Access is role-based with an audit trail of set-point changes, overrides and shelving.

## 9.7 Simulated failures and control tests

The control logic is tested against a first-order plant proxy (logic verification, not process dynamics). The 25 test cases cover utility loss (power, heat tracing, N₂, communications), sensor failure (frozen, out-of-range, drift), actuator failure, pump trip, off-spec operation, level, pressure and temperature excursions and ESD (Table 9.5). In the P23b run all 25 pass (138 of 138 criteria). CT-09 now reaches the safe HOLD state (S4) 10.0 s after the condition onset, against a 20 s criterion. These results verify the logic as configured; they do not validate it against a plant, a FAT or hardware-in-the-loop testing.

| Test | Scenario | Case | Expected final state | Criteria met | Status |
|-----|----------------------------------|-----|----------------------|------|------|
| CT-01 | Loss of electrical power (mains + UPS for MCC) | Base | S11 → S0 if UPS exhausted | 10/10 | PASS |
| CT-02 | Loss of electrical power during charging | Alt-1 | S11 | 7/7 | PASS |
| CT-03 | Loss of heat tracing, cold night | Alt-1 | S4 with start inhibit | 7/7 | PASS |
| CT-04 | Loss of heat tracing, base dead leg | Base | S4 | 4/4 | PASS |
| CT-05 | Sensor frozen — TT-302 | Base | S6 (degraded) or S4 if estimate < 175 °C | 3/3 | PASS |
| CT-06 | Sensor out-of-range — LT-101B | Base | S5 | 4/4 | PASS |
| CT-07 | Sensor drift — FT-101 | Base | S4 after cycle | 3/3 | PASS |
| CT-08 | Actuator failure — XV-101 stuck open on trip | Base | S4 with ZDA active | 8/8 | PASS |
| CT-09 | Actuator failure — FV-401 stuck closed at turndown | Base | S4 | 6/6 | PASS |
| CT-10 | Pump trip — duty pump | Base | S6 on standby pump | 6/6 | PASS |
| CT-11 | Communications loss — controller ↔ remote I/O | Base | S11 | 5/5 | PASS |
| CT-12 | Communications loss — heat-source interface link | Base | S4 | 5/5 | PASS |
| CT-13 | Off-spec discharge temperature | Base | S4 | 7/7 | PASS |
| CT-14 | High level — overfill during charge | Base | S4 | 6/6 | PASS |
| CT-15 | Low level — leak from TK-101B | Base | S11 (vessel B isolated) | 6/6 | PASS |
| CT-16 | Freeze / pumpability approach (oil) | Alt-2 | S4 (start inhibited) | 5/5 | PASS |
| CT-17 | Freeze approach (base dead legs) | Base | S4 | 3/3 | PASS |
| CT-18 | Cushion overpressure (PCV fail-open on N₂) | Base | S4 | 5/5 | PASS |
| CT-19 | Loss of N₂ supply during discharge | Base | S6 or S4 | 3/3 | PASS |
| CT-20 | Strainer blockage | Alt-1 | S6 on standby | 6/6 | PASS |
| CT-21 | Vibration trip | Base | S6 | 5/5 | PASS |
| CT-22 | Loss of user flow | Base | S4 | 6/6 | PASS |
| CT-23 | Overtemperature charge supply | Base | S4 | 5/5 | PASS |
| CT-24 | Foundation overtemperature | Alt-1 | S4 | 6/6 | PASS |
| CT-25 | ESD push-button | All | S11 | 7/7 | PASS |

Table: Table 9.5 — Control-logic test results, P23b run (06_tests/Control_Test_Cases.csv; outputs/test_runs/20261125_122622/control_results.csv and summary.csv).



# 10 Utilities, environmental considerations and safety screening

## 10.1 Utilities

Table 10.1 summarises the annual utilities. The system needs no steam, fuel or refrigeration inside the boundary: heat comes from the CSP interface (about 16.6 MWh_th per cycle for Base). Electricity is small. In Base and Alt-2 the largest electrical load is not pumping but controls and instrumentation (1.5 kW assumed continuously, A-132); Base also spends about 7 MWh/yr generating N₂ for the cushion. Alt-1 is dominated by the charge-return pump P-101, which lifts the return oil to the 5 bar(g) interface.

| Utility or output (per year) | Base | Alt-1 | Alt-2 | Basis |
|--------------------------|---------|---------|---------|----------------------------------|
| Electricity, all TES loads (MWh_e) | 25.5 | 33.5 | 17.8 | Pumps, N₂ generation, controls (1.5 kW assumed, A-132), tracing, fans |
|   of which circulation pumps (MWh_e) | 3642.12 | 17574.30 | 2580.86 | W_el per cycle × 300 cycles |
| Inert gas N₂ (t) | 22.50 | 1.29 | 0.059 | Base cushion; Alt blankets |
| Instrument air (Nm³) | 12720 | 12684 | 9531 | Spring-return pneumatic actuators (A-135) |
| Demineralised water (t) | 77.3 | 0 | 0 | Base make-up with E-701 plus one vessel refill per year |
| Cooling water (m³) | 37.5 | 0 | 0 | Sample cooler only |
| Heat-transfer oil make-up (t) | 0 | 1.11 | 0.059 | Degradation 1 %/yr (A-111) plus vent loss |
| Thermal loss to ambient (MWh_th) | 172.3 | 117.9 | 113.3 | Vessels and lines, model values (lower bound) |
| Grid CO₂ of TES electricity (t) | 17.2 | 22.6 | 12.0 | Grid factor 0.675 tCO₂/MWh (SRC-21; CALC-13), sensitivity 0.71 (SRC-63) |
| Spent oil (hazardous waste, t) | 0 | 1.02 | 0.058 | Used oil under HOWM Rules 2016 (SRC-58) |
| Steam / fuel / refrigeration / solvents | 0 | 0 | 0 | Not applicable: no fired equipment or solvents inside the boundary |

Table: Table 10.1 — Annual utilities and environmental outputs (engine regression rows *-U01…U04 and *-E11; other rows 03_calcs/CALC-13_results.json).

## 10.2 Environment and waste

The main environmental output is heat loss to ambient, 172 MWh_th/yr for Base (model value; Chapter 12 suggests the real value may be 2–3.5 times higher). Other outputs are small: vented N₂ and steam through E-701 (Base), oil vapour condensed and returned (Alt-1), drains from sampling and the annual inspection refill (Base, about 69 t/yr of hot water to be cooled before discharge, RC-08), spent heat-transfer oil, which is "used oil" under the Hazardous and Other Wastes Rules 2016 (RC-09), and maintenance waste (insulation, filters). Recovery measures already in the design are the vent condenser (water and oil recovery), VFD pumping and drain-back of oil lines. The CPCB category of a storage plant attached to a host industry was not determined (RC-07, VERIFY).

## 10.3 Indian regulatory and standards checks

Section 2.3 lists the items that could change the design. None is confirmed; all 26 items in the checklist are VERIFY and need professional review. In particular, whether the Base gas-cushioned store falls under the Boilers Act 2025 or the SMPV(U) Rules 2016 (RC-01, RC-02) affects cost, approval time and possibly the choice of pressurisation. No compliance with any statute or standard is claimed.

## 10.4 Preliminary hazard screening

The screening (00_admin/Hazard_Screening.md) covers the hazards named in project instructions §14 and the technology-specific ones: overtemperature, overpressure, **vacuum**, leakage, degradation, freezing, burns, fire, loss of circulation, thermal cycling, foundation overheating, cavitation, electrical, tube rupture, asphyxiation, water hammer and loss of instrument air or communications. Table 10.2 lists the principal items. Nitrate-salt hazards are not applicable because no salt case was selected. **This is a screening, not a HAZOP**; no quantified risk assessment was performed, and relief devices are not sized (OI-41). The vacuum item (HZ-05) changed status in P23b: the earlier screening relied on the P07 cool-down result, which has been superseded.

| ID | Hazard | Case | Safeguards and status |
|------|--------------------------|-------|--------------------------------------------------|
| HZ-03 | Overpressure of the gas-cushioned vessels | Base | PIC-601 split range, PAHH-601 → SIF-3 candidate, PSV-101A–D (sizing NOT RUN, OI-41) |
| HZ-05 | Vacuum on cool-down (N₂ supply lost) | All | **New P23b finding:** Base 0.62 bar(a), Alt-1 0.16 bar(a) at 2 °C (EQ-V09). PAL/PALL-601 alarms; N₂ backup, vacuum relief or external-pressure rating to decide (OI-86) |
| HZ-06 | Hot-water leak (21 % of released hot-zone water flashes) | Base | LALL-101x → SIF-2 candidate; isolation XV-1x1/x2; personnel exclusion |
| HZ-07/11 | Hot-oil spill and fire (oil above flash and fire points) | Alt-1/2 | Bunding (≈135 m³ for Alt-1), fire-safe valves, no porous insulation at leak points, fire protection to define (RC-13) |
| HZ-08 | Medium degradation (oil cracking; water chemistry) | All | TAHH limits, sampling, vent condenser; oil analysis |
| HZ-09 | Freezing / cold oil | All | Tracing on dead legs (Base); drain-back and tracing after > 68 h outages below 11 °C (Alt) |
| HZ-10 | Thermal burns | All | Personnel-protection insulation (surface ≤ 60 °C at 49 °C calm, CON-09); guarded sample points |
| HZ-13 | Loss of circulation | All | Standby pump, IL-07 (P23b change), user-backup signal |
| HZ-14 | Thermal cycling, fatigue, ratcheting | All | Not calculated; VERIFY in detailed design (≈ 7 500 cycles; Alt-1 ratcheting R-04) |
| HZ-15 | Foundation overheating | Alt-1/2 | Foundation air cooling FC-301 must run while the store is hot (soil 119/129 °C uncooled) |
| HZ-16 | Pump dry-running / cavitation | All | PALL-201, LALL, minimum-flow line; Alt-1 restart only on warm suction (OI-83) |
| HZ-18 | E-201 tube rupture | All | Base: 23 bar(a) storage water into 15 bar(a) user side → user-side relief; Alt: water flashing in hot oil |
| HZ-19 | Asphyxiation by N₂ | Mainly Base | AAH-601 oxygen monitoring, vent routing, confined-space procedures |
| HZ-20 | Water hammer / steam pockets after cushion loss | Base | PALL-601 → IL-04, SIF-5 candidate |

Table: Table 10.2 — Preliminary hazard screening, principal items (00_admin/Hazard_Screening.md, 21 items; not a HAZOP).



# 11 CAPEX and OPEX, sensitivity and optimisation

## 11.1 Basis of estimate

Currency INR, estimate year 2026, location Jodhpur. Purchased equipment uses the Towler and Sinnott correlations (2010 US Gulf Coast, SRC-64) escalated by CEPCI 532.9 → 812.8 (2025 annual average, SRC-24/65), the location factor and the FBIL exchange rate (SRC-22) (Equation 4.18). Towler's installation factors for fluid-processing plant cover erection on all equipment and electrical, civil and structures on process equipment; piping, valves, instruments, insulation, foundations and storage media are costed bottom-up. The estimate is **AACE Class 4** (−30 % / +50 %; SRC-66), and Class 5 ranges cannot be ruled out. Exclusions: land, the solar field and heat source, the user plant, taxes and duties, owner's costs, interest during construction and decommissioning. The value of charged heat is zero (DBP-34), so LCOH is the **storage cost adder** only. These are screening estimates, not quotations.

**Location factor.** Towler's India factor 1.02 dates from 2003 data. One TK-101 vessel was costed bottom-up from 2026 Indian market rates (SRC-71), giving a market-calibrated factor of 0.30. Both are carried (DR-69, OI-54), and the conclusions are tested against both.

## 11.2 CAPEX and OPEX

Table 11.1 gives the result for the three cases; Tables 11.2 and 11.3 itemise Base. The four 25 bar(g) vessels dominate the Base cost: storage equipment alone is the largest CAPEX line, and through erection, offsites, engineering, contingency and commissioning they carry most of the FCI. Capital is about 80 % of the annualised cost in every case, and maintenance at 2 % of FCI is the largest OPEX line; electricity is a few per cent of OPEX.

| Case | FCI (INR crore), LF 1.02 | OPEX (INR lakh/yr), LF 1.02 | LCOH (INR/kWh_th), LF 1.02 | FCI, LF 0.30 | OPEX, LF 0.30 | LCOH, LF 0.30 | Specific CAPEX (INR thousand per usable kWh_th) |
|-------|---------|---------|---------|--------|--------|--------|------------|
| Base | 40.92 | 105.6 | 12.20 | 14.66 | 42.6 | 4.47 | 25.6 |
| Alt-1 | 25.98 | 78.9 | 8.01 | 17.11 | 57.6 | 5.40 | 16.2 |
| Alt-2 | 16.26 | 45.2 | 4.92 | 6.96 | 22.9 | 2.19 | 10.2 |

Table: Table 11.1 — Screening CAPEX, OPEX and levelised storage cost at the two location factors (engine regression rows *-C-*; CRF 0.1102).


| Line | CAPEX item (Base, LF 1.02) | INR crore |
|------|----------------------------------------|----------|
| C01 | storage equipment | 15.107 |
| C02 | process equipment | 2.495 |
| C03 | erection | 5.280 |
| C04 | electrical | 0.499 |
| C05 | C&I | 0.748 |
| C06 | structures | 0.499 |
| C07 | foundations | 0.127 |
| C08 | piping | 0.071 |
| C09 | valves | 0.330 |
| C10 | instruments + PLC | 0.676 |
| C11 | insulation | 0.219 |
| C12 | heat tracing | 0.006 |
| C13 | storage media | 0.006 |
| C14 | ISBL subtotal | 26.063 |
| C15 | OSBL | 2.606 |
| C16 | design & engineering | 8.599 |
| C17 | contingency | 2.867 |
| C18 | commissioning + first heat-up | 0.782 |

Table: Table 11.2 — Base CAPEX build-up by line (engine tables/capex.csv, LF 1.02 basis).


| Class | OPEX item (Base, LF 1.02) | INR lakh/yr |
|--------|----------------------------------------|----------|
| variable | electricity | 1.66 |
| variable | heat-tracing electricity | 0.00 |
| variable | demand charge | 0.39 |
| variable | DM water | 0.16 |
| variable | cooling water | 0.00 |
| variable | chemicals | 0.03 |
| variable | oil make-up | 0.00 |
| variable | waste | 0.03 |
| variable | charge heat | 0.00 |
| fixed | labour | 1.50 |
| fixed | overhead | 0.75 |
| fixed | maintenance | 81.84 |
| fixed | insurance | 16.37 |
| fixed | inspection | 2.50 |
| fixed | quality tests | 0.36 |

Table: Table 11.3 — Base OPEX by line, fixed and variable (engine tables/opex.csv, LF 1.02 basis).

## 11.3 Levelised cost and ranking

Figure 11.1 shows the deterministic LCOH at the two location factors and the M-1 uncertainty bands. **Alt-2 is cheapest at both location factors and in every M-1 sample**; Base ranks third at LF 1.02 and second at LF 0.30, because its cost is steel that scales with LF while the Alt-1 cost is dominated by about 100 t of T66 priced at Indian market rates (SRC-67). In M-1, Base is cheaper than Alt-1 in 18.6 % of samples.


![Figure 11.1 — LCOH (storage cost adder) by case: deterministic values at LF 1.02 and LF 0.30 and the M-1 P5–P95 band with P50 (06_tests/validation/p23b_M1_summary.csv; engine kpi.csv).](figures/fig_lcoh.png){width=15.5cm}


## 11.4 One-at-a-time sensitivity

Sixteen studies (S-01…S-16) were run around each anchor; the ranges, step sizes, fixed variables and constraints are in 03_calcs/Sensitivity_Plan.csv and CALC-15. Each point is evaluated with all constraints CON-01…CON-16 (thermal performance, hydraulics, equipment, safety); infeasible points are counted, not clipped. Table 11.4 and Figure 11.2 give the Base results. The studies were run in P20 on anchors that reproduce the P23b runs exactly (KPI regression 47/47, Section 12.3).

**Interpretation.** The location factor dominates (S-14). Scale and duration (S-01, S-03) move LCOH strongly but are design-basis choices, not uncertainties; the Base family has no admissible vessel set above the design duty (CON-02). Usable fraction (S-16) and availability (S-12) are the largest technical uncertainties. Pump efficiency, electricity price and insulation thickness hardly affect cost, so their choice should be made on robustness (motor margin, loss limit, surface temperature) rather than on LCOH.


![Figure 11.2 — One-at-a-time sensitivity of the Base LCOH; vertical line = anchor (20261125_054758_sensitivity/tables/tornado_all.csv).](figures/fig_tornado_base.png){width=15.5cm}



| Study | Parameter | Low (SI) | High (SI) | LCOH min | LCOH max | Infeasible points |
|------|------------|----------|----------|--------|--------|--------|
| S-01 | Q_dis | 1e+06 | 4e+06 | 10.06 | 14.18 | 9 |
| S-03 | tau_dis | 1.44e+04 | 4.32e+04 | 10.36 | 14.44 | 2 |
| S-04 | t_ins | 0.1 | 0.6 | 12.16 | 12.25 | 9 |
| S-05 | nps_dis | 2 | 6 | 12.17 | 12.32 | 2 |
| S-08 | eta_pump | 0.45 | 0.75 | 12.18 | 12.23 | 0 |
| S-09 | ELEC | 5.2 | 10 | 12.19 | 12.22 | 0 |
| S-10 | DMW | 150 | 300 | 12.20 | 12.20 | 0 |
| S-12 | AVAIL | 0.85 | 0.98 | 11.83 | 13.64 | 0 |
| S-13 | r_flow | 0.3 | 1.25 | 12.06 | 12.28 | 0 |
| S-14 | LF | 0.3 | 1.02 | 4.48 | 12.20 | 0 |
| S-15 | p_cushion | 2.15e+06 | 2.4e+06 | 12.20 | 12.20 | 11 |
| S-16 | T_ret | 403.1 | 423.1 | 12.14 | 12.27 | 2 |
| S-16 | T_cut | 448.1 | 458.1 | 12.20 | 12.20 | 0 |
| S-16 | f_use | 0.8 | 0.95 | 11.28 | 13.09 | 0 |

Table: Table 11.4 — One-at-a-time sensitivity of the Base LCOH (INR/kWh_th) over each justified range (engine 20261125_054758_sensitivity/tables/tornado_all.csv; ranges and step sizes in 03_calcs/Sensitivity_Plan.csv).

## 11.5 Multivariable uncertainty study

M-1 samples 14 cost inputs and 9 technical inputs jointly from the ranges of 01_registers/Uncertainty.csv (Latin hypercube, N = 1000 per case, with an independent N = 500 check). It was re-executed in P23b on the post-fix anchors and reproduces the P20 percentiles. Table 11.5 gives the KPI percentiles and Table 11.6 the dominant drivers. The PRCC sample-size criterion (|ΔPRCC| < 0.02 between N = 1000 and N = 500) is not met (0.09–0.13, OI-81), but the top-five ranking is identical, so the driver ranking is reliable while the PRCC magnitudes carry about ±0.1.

**Constraint feasibility.** Only 17 % (Base), 15 % (Alt-1) and 40 % (Alt-2) of samples meet every constraint (P20 table m1_violation_fraction.csv): the E-201 storage-side ΔP limit CON-15c fails in 60 % of samples in every case because the sampled E-201 ΔP range extends above the 0.5 bar allowance; for Base, the surface-temperature and loss limits CON-09/CON-10 fail in 39 % and 56 %; for Alt-1 the cold-restart NPSH limit CON-08 fails in 85 %. These are robustness warnings for the recommended operating window, not cost results.

| KPI, P5 / P50 / P95 | Base | Alt-1 | Alt-2 |
|--------------------------|------------------|------------------|------------------|
| LCOH, LF 1.02 (INR/kWh_th) | 5.32 / 9.41 / 14.50 | 5.55 / 7.72 / 10.37 | 2.53 / 4.06 / 5.93 |
| Standing loss (kW) | 13.4 / 15.7 / 18.2 | 10.6 / 12.1 / 13.5 | 9.4 / 10.6 / 11.8 |
| P-201 Δp, discharge (kPa) | 84.2 / 107.0 / 129.9 | 66.7 / 88.9 / 111.5 | 85.0 / 107.2 / 129.8 |
| Exergy efficiency (–) | 0.872 / 0.875 / 0.878 | 0.737 / 0.739 / 0.741 | 0.726 / 0.728 / 0.729 |
| Round-trip efficiency (–) | 0.9577 / 0.9613 / 0.9648 | 0.9786 / 0.9806 / 0.9826 | 0.9771 / 0.9790 / 0.9808 |
| Fraction of samples meeting every constraint | 0.167 | 0.152 | 0.400 |

Table: Table 11.5 — Multivariable study M-1: Latin hypercube, N = 1000 per case, seed 20261122, 14 cost and 9 technical inputs from Uncertainty.csv (06_tests/validation/p23b_M1_summary.csv).


| Case | KPI | Rank | Input | PRCC |
|------|----------|-----|--------------|--------|
| A | LCOH_T | 1 | LF | 0.991 |
| A | LCOH_T | 2 | OS | 0.883 |
| A | LCOH_T | 3 | DISC | 0.878 |
| A | Q_loss | 1 | k_ins_scale | 0.992 |
| A | Q_loss | 2 | T_amb | −0.974 |
| A | Q_loss | 3 | wind | 0.436 |
| A | dp_dis | 1 | dp_hx | 0.999 |
| A | dp_dis | 2 | K_scale | 0.986 |
| A | dp_dis | 3 | DISC | −0.081 |
| B | LCOH_T | 1 | LF | 0.951 |
| B | LCOH_T | 2 | OS | 0.898 |
| B | LCOH_T | 3 | T66L | 0.875 |
| B | Q_loss | 1 | k_ins_scale | 0.998 |
| B | Q_loss | 2 | T_amb | −0.975 |
| B | Q_loss | 3 | eps | 0.648 |
| B | dp_dis | 1 | dp_hx | 1.000 |
| B | dp_dis | 2 | K_scale | 0.977 |
| B | dp_dis | 3 | cp_scale | −0.906 |
| D | LCOH_T | 1 | LF | 0.990 |
| D | LCOH_T | 2 | OS | 0.899 |
| D | LCOH_T | 3 | DISC | 0.892 |
| D | Q_loss | 1 | k_ins_scale | 0.997 |
| D | Q_loss | 2 | T_amb | −0.975 |
| D | Q_loss | 3 | wind | 0.567 |
| D | dp_dis | 1 | dp_hx | 1.000 |
| D | dp_dis | 2 | K_scale | 0.979 |
| D | dp_dis | 3 | cp_scale | −0.918 |

Table: Table 11.6 — Three strongest drivers of each KPI by partial rank correlation (06_tests/validation/p23b_M1_prcc_top.csv).

## 11.6 Optimisation and recommended operating window

The constrained optimiser minimises LCOH with every constraint enforced (Table 11.7). For Base it moves from 4 to 3 vessels and to NPS 5 discharge lines; for the oil cases it thins the insulation to the 0.30 m minimum and raises the hot temperature slightly above the design supply, which no constraint yet prevents (OI-80).

| Case | Variable | Anchor | Constrained optimum | Unit |
|------|--------------|------------|--------------|----------|
| A | t_ins | 0.325 | 0.325 | m |
| A | nps_dis | 3 | 5 | NPS |
| A | nps_suc | 5 | 5 | NPS |
| A | N_ves | 4 | 3 | 1 |
| A | D_ves | 3.2 | 3.225 | m |
| A | T_hot | 483.15 | 483.15 | K |
| A | T_cold | 423.15 | 423.15 | K |
| A | p_cushion | 2.3196e+06 | 2.3196e+06 | Pa |
| A | LCOH_T | 12.201 | 11.617 | INR/kWh_th |
| B | t_ins | 0.375 | 0.3 | m |
| B | nps_dis | 3 | 3 | NPS |
| B | nps_suc | 5 | 5 | NPS |
| B | HD_bed | 1.0414 | 1.5 | 1 |
| B | T_hot | 573.15 | 580.65 | K |
| B | T_cold | 433.15 | 423.15 | K |
| B | LCOH_T | 8.0064 | 7.3168 | INR/kWh_th |
| D | t_ins | 0.4 | 0.3 | m |
| D | nps_dis | 3 | 3 | NPS |
| D | nps_suc | 5 | 5 | NPS |
| D | T_hot | 573.15 | 575.65 | K |
| D | T_cold | 433.15 | 431.9 | K |
| D | LCOH_T | 4.9198 | 4.8817 | INR/kWh_th |

Table: Table 11.7 — Constrained LCOH optimisation (block-coordinate grid then compass search, infeasible points rejected; 20261125_054758_sensitivity/tables/opt_summary.csv).

The recommended operating window (00_admin/Operating_Window_Final.md) adds engineering judgement where the optimum sits on an uncertain constraint:

| Variable | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Hot temperature | 210 °C (capped by the design pressure; OI-76) | 300 °C (optimum above the design supply, OI-80) | 300 °C |
| Cold temperature | 150 °C (user return 140 °C + 10 K) | 150–160 °C | 160 °C (E-201 cross at 150 °C) |
| Cushion / blanket | 23.2 bar(a) set point; **no operating freedom** between subcooling and relief margin (OI-76) | +5 kPa(g) | +5 kPa(g) on TK-302 |
| Storage-side flow | 0.30–1.25 × design | 0.30–1.25 × design | 0.30–1.25 × design |
| Discharge line size | NPS 4 or 5 (NPS 5 allows a 2.2 kW motor) | NPS 3 | NPS 3 |
| Insulation | 0.35 m (one step above the 0.325 m minimum, OI-82) | 0.325 m | 0.325 m |
| Vessels | 3 × 3.2–3.3 m preferred to 4 × 3.2 m (−0.58 INR/kWh_th; OI-79) | Bed H/D 1.2–1.4 | — |
| Ambient / wind | 2–46 °C, 0–10 m/s, all feasible | all feasible; restart only on warm suction (OI-83) | all feasible; foundation cooling must run |

Table: Table 11.8 — Recommended operating window (00_admin/Operating_Window_Final.md). It is not a certified operating envelope (SR-6), and the insulation entries do not yet include the heat-loss correction of OI-88.


# 12 Verification and validation

## 12.1 Definitions and evidence rules

**Verification** asks whether the implementation solves the stated equations correctly; **validation** asks whether the model represents the real system (A§23, project instructions §21). A converged solver or a clean test run is verification evidence only. Every PASS below has an executed and observed result with an evidence path (SR-9). All engine runs used GNU Octave 8.4.0; **MATLAB was never run**, and the GUI test GT-01 is therefore NOT RUN.

## 12.2 Test suite and verification matrix

The P23b run of the full suite executed 165 tests: 164 PASS, 0 FAIL and 1 NOT RUN (Table 12.1). The categories cover input validation and invalid inputs, unit conversion, property checkpoints, limiting cases (zero flow, zero loss, infinite insulation and others), expected trends, closures, benchmark regression for four cases, sensitivity reproducibility (fixed seeds), the P23b fixes and the control logic.

| Test category | Tests | PASS | FAIL | NOT RUN |
|--------------------|--------|--------|--------|--------|
| control | 25 | 25 | 0 | 0 |
| gui | 1 | 0 | 0 | 1 |
| gui-model | 12 | 12 | 0 | 0 |
| invalid input | 10 | 10 | 0 | 0 |
| layout | 29 | 29 | 0 | 0 |
| limiting | 18 | 18 | 0 | 0 |
| p20-integration | 13 | 13 | 0 | 0 |
| p20-unit | 5 | 5 | 0 | 0 |
| p23-integration | 3 | 3 | 0 | 0 |
| p23-unit | 5 | 5 | 0 | 0 |
| regression | 12 | 12 | 0 | 0 |
| unit | 27 | 27 | 0 | 0 |
| validation | 5 | 5 | 0 | 0 |
| TOTAL | 165 | 164 | 0 | 1 |

Table: Table 12.1 — Engine test suite run_tests('all'), P23b, GNU Octave 8.4.0 (outputs/test_runs/20261125_122622/summary_by_category.csv).

The verification matrix (06_tests/Verification_Matrix.csv) has 53 rows: 45 PASS, 1 FAIL, 5 NOT RUN and 2 NOT APPLICABLE. The one FAIL is the heat-loss validation (Section 12.5); the NOT RUN items are the GUI smoke test (MATLAB only), loop-ΔP validation (no data) and items that need MATLAB or external data.

Table 12.2 maps each verification check required by the assignment to its evidence.

| Check (A§23 / project instructions §21) | Evidence | Result |
|---|---|---|
| Dimensional consistency and unit conversion | Equation register dimensional check column; unit tests (27); all independent rows in SI | PASS |
| Mass-balance closure | Table 8.1; VC-M checks in every run | PASS (round-off level) |
| Energy-balance closure | Table 8.2; closure ≤ 1.6×10⁻⁸ relative | PASS |
| Entropy and exergy consistency | S_gen ≥ 0 per source; Σ sources = total; Gouy–Stodola residual | PASS |
| Pressure drop, pump power, vessel volume | Independent recomputation (Section 12.3) | PASS |
| Physical plausibility and limiting cases | 18 limiting tests; plausibility checks in validation_checks | PASS |
| Expected trends | Δp ∝ v² (slope 1.99), loss falls with insulation, faster cool-down at low ambient | PASS |
| Solver convergence | Cyclic steady state enforced; E-201 fixed point enforced to 100 Pa (P23b) | PASS |
| Start-up/shutdown, sensor and actuator failure, utility disturbances | CT-01…CT-25 (Table 9.5) | PASS (logic only) |
| Regression | Four benchmark cases, frozen expected outputs | PASS |
| GUI | GT-01 smoke test | NOT RUN (no MATLAB) |

Table: Table 12.2 — Verification checks required by the assignment and their result.

## 12.3 Benchmark cases and independent recomputation

Four reproducible cases are frozen in 06_tests/Benchmark_Cases: **A** Base design point, **B** Alt-1 design point, **C** Alt-1 boundary case (2 °C ambient, cold restart with oil at 60 °C) and **D** Alt-2 design point. In P23b all four ran to completion; the E-201 fixed point converged in two passes with changes of 0.021 Pa (A), 0.0027 Pa (B), 0.0028 Pa (C) and 0.0014 Pa (D) against the 100 Pa tolerance; all 222 benchmark rows pass and every run's own validation checks pass. A fresh-run KPI regression matched 47 of 47 headline KPIs.

An independent Python implementation (06_tests/independent/indep_caseA.py and indep_p22b.py, CoolProp properties, own integration and root finding) recomputed capacity, vessel geometry and thickness, the discharge circuit ΔP, head and power, NPSH, the E-201 rating, shell heat loss, closures, exergy totals and LCOH for Cases A and B (49 compared rows, 0 failures). Examples: P-201 Δp 91.510 kPa against the engine's 91.465 kPa; E_nom 18.4134 against 18.4134 MWh_th. The independent total heat loss reads 3.8 % high; the plane-area treatment of the heads is one identified contributor (D22-11, open). The hand calculations of P07–P15 were reproduced by the engine and compared row by row in 06_tests/P18–P20_Manual_vs_MATLAB.md.

## 12.4 Defects and their resolution

Independent verification in P22b found 18 defects or open items; P23b fixed the code defects and corrected the registers (Table 12.3). The most serious, P22b-01 (CT-09, pump protection), is described in Section 9.5. Others: the E-201 fixed point now iterates to tolerance and reports non-convergence; a missing motor-range guard was added; the saturation temperature at the cushion pressure is now computed rather than assigned; silent inner-iteration non-convergence is logged; the EQ-V09 vacuum check was implemented (and produced the finding of Section 5.5); and the equation register was corrected to show that the transient thermocline models are not implemented. Five items remain open with reasons recorded.

| Defect | Severity | Area | Status after P23b |
|--------|----------|------------------|--------------------------------------------------|
| P22b-01 | HIGH (pump protection) | Control logic / C&E | CLOSED (fixed) — IL-07 action change pending user approval (OI-87) |
| P22b-02 | MEDIUM | Model vs register | CLOSED (register corrected) — model limitation remains (Limitations §1) |
| P22b-03 | LOW | Traceability (wrong closure) | CLOSED |
| P22b-04 | LOW (was MEDIUM) | Numerical method | CLOSED |
| P22b-05 | LOW | Robustness | CLOSED |
| P22b-06 | LOW | Labelling | CLOSED |
| P22b-07 | LOW | Inner iteration reporting | CLOSED |
| P22b-08 | LOW | Mass-closure strength | OPEN (justified) |
| P22b-09 | MEDIUM | Missing implementations | CLOSED (EQ-V09 implemented; EQ-S03/U05 document-only; EQ-C02 not used) |
| P22b-10 | LOW | Flagging | CLOSED |
| P22b-11 | LOW | Status masking | CLOSED |
| P22b-12 | INFO | Symbol clash in code | CLOSED (alias) |
| D22-01 | — | Package completeness | CLOSED |
| D22-02 | MEDIUM | Traceability | CLOSED |
| D22-07 | LOW | Coverage | OPEN (justified) |
| D22-10 | MEDIUM (carried) | Sensitivity | OPEN (justified) |
| D22-11 | LOW (carried) | Heat-loss verification | OPEN (justified, OI-88) |
| D22-12 | INFO (validation) | Heat-loss validation | OPEN (validation gap) |

Table: Table 12.3 — Defects found in independent verification (P22b) and their status after P23b (06_tests/Defect_List.csv).

## 12.5 Validation

Table 12.4 classifies each quantity. Only the water property layer reaches **partial validation**: the tables the engine actually reads agree with IAPWS-IF97 within 0.081 % over the operating range. Capacity densities pass plausibility checks against published systems. **Heat loss is not validated, and the evidence contradicts the model**: applied to the Sandia 2.3 MWh thermocline tank (D 3.0 × H 6.1 m, 23 cm insulation, 340 °C; dimensions marked VERIFY), the engine's surface functions give 5.66–8.17 kW, including a floor proxy and with insulation conductivity raised by up to 50 %, against about 20 kW measured (Figure 12.1). The implied model-to-reality factor is about 2.4–3.5 (2.1–3.1 if the 15 % bridge allowance is added). It is a single tank of different size, insulation and age, so it does not fix a correction factor, but it shows that the low end of the register multiplier U-30 (×1) is not supported. Pump-circuit ΔP, E-201, cost and control have no validation data; the thermocline cannot be validated because it is not simulated.


![Figure 12.1 — Heat-loss validation against the Sandia tank: measured and authors' predicted loss (SRC-06) and the engine surface model at three insulation-conductivity multipliers (06_tests/validation/p23_sandia_engine.csv).](figures/fig_sandia_validation.png){width=15.5cm}



| Quantity | Reference data | Conditions | Metric / result | Level |
|----------------|--------------------------|------------|------------------------|--------------|
| Water ρ, h, cₚ, p_sat (engine tables) | IAPWS-IF97, independent industrial formulation | 140–225 °C, 23.2 bar(a) | max \|dev\| ρ 0.0012 %, Δh 0.078 %, cₚ 0.081 %, p_sat 0.018 % | Partial validation |
| T66 ρ, cₚ, k, μ | CoolProp INCOMP::T66 (same manufacturer data) | 27–360 °C | ρ 0.23 %, cₚ 0.39 %, k 0.20 %, μ 6.0 % | Plausibility only |
| Base energy density | Heineken Seville (SRC-14/16) | wider ΔT | 67.4 vs 84.5 kWh/m³ | Plausibility |
| Alt-2 energy density | DLR module 25.6 kWh/m³ at 40 K (SRC-09), scaled to 140 K | — | +2.8 % | Plausibility (linear scaling assumed) |
| Tank heat loss | Sandia 2.3 MWh tank: 20 kW measured, 12 kW predicted by authors (SRC-06) | 340 °C, 20 °C, 2 m/s | 5660–8167 W = 0.28–0.41 of measured | **Not validated — underpredicts** |
| Pump-circuit ΔP | No published loop data | — | Correlations agree within 1.4 % | Not validated |
| E-201 ΔP and U | No vendor rating | — | Independent re-rating +0.11 % (verification) | Not validated |
| Thermocline / stratification profile | Solar One, Heineken | — | Not simulated (two-zone model) | Not applicable |
| Cost | One bottom-up Indian vessel cost | — | Factor 3.4 on the dominant item | Not validated (Class 4) |
| Control logic | No plant, FAT or HIL data | — | Logic verified on proxy plant | Not validated |

Table: Table 12.4 — Validation evidence and classification (06_tests/Validation_Report.md; 06_tests/validation/).

## 12.6 Uncertainty in the headline results

Cost uncertainty is in Section 11.5. For the technical KPIs of Base, the independent propagation (N = 1000, inputs from Uncertainty.csv) gives a P-201 normal Δp of 81.7–105.2 kPa (P5–P95), so hydraulics and pump sizing are robust; the 4 kW motor is too small in 11 % of samples, all with pump efficiency below about 0.5. The daily loss is not robust (Table 12.5, Figure 12.2): the deterministic value sits just under the limit, its median exceeds the limit even without a correction, and with the Sandia-implied correction every sample exceeds it.

| Loss multiplier applied to the model | Daily loss P5 / P50 / P95 (% E_nom) | P(loss > 2 %/day) |
|------------------------|--------------------------|------------|
| None (model only) | 1.72 / 2.09 / 2.51 | 0.64 |
| U-30 register range ×1–3 | 2.24 / 4.13 / 6.47 | 0.978 |
| Sandia-implied ×2.1–3.5 | 4.19 / 5.76 / 7.83 | 1.000 |

Table: Table 12.5 — Propagated uncertainty of the Base daily standing loss (06_tests/independent/p23_uq_summary.csv; 06_tests/validation/p23b_loss_multiplier_variant.log).



![Figure 12.2 — Base daily standing loss: model-only and U-30-multiplied LHS samples, and the deterministic value scaled by the Sandia-implied 2.1–3.5 (06_tests/independent/p23_uq_samples.csv).](figures/fig_loss_uncertainty.png){width=15.5cm}



## 12.7 What would raise the validation level

A commissioning cool-down test of TK-101 with the profile thermocouples; measured loss data for a comparable insulated pressure vessel; a 1-D stratification/thermocline model checked against published profiles; vendor ratings for E-201, the strainer and the pumps; independent measured T66 data; budgetary quotations for TK-101 and E-201; and FAT or hardware-in-the-loop testing of the PLC logic.


# 13 Limitations

The full limitations statement is 00_admin/Limitations.md (Rev B). The points that most affect how the results should be used are:

1. **Not validated.** The model is verified against its equations and reproduced independently, but only the water properties are partially validated. Heat loss is contradicted by the one usable data point (factor 2.4–3.5 underprediction). Results must not be read as plant performance.
2. **Usable fraction is an input.** The engine is a two-zone model (EQ-T00). Stratification in the water vessels and the Alt-1 thermocline are not simulated, so f_use (0.90 / 0.69 / 0.75) is assumed, and the capacity, vessel size and cost scale with it. The Base value exceeds the single published implication (≈ 0.83).
3. **Heat loss and insulation are lower bounds.** Thermal bridges are an allowance, and workmanship, moisture and ageing are not modelled. With the Sandia-implied correction the Base store would miss the 2 %/day target.
4. **Hydraulic layout and equipment ΔP are illustrative.** Line lengths, fittings and routing are assumed (A-086). E-201 is rated by Kern/Gnielinski (±25 %) and the strainer ΔP is assumed. The Ergun equation is applied to a bimodal bed outside its established range.
5. **Mechanical design is screening only.** Thicknesses use code formula forms with secondary allowable stresses. Fatigue (≈ 7 500 cycles), nozzle loads, seismic and wind loads, PWHT and toughness, and Alt-1 ratcheting are not evaluated. Relief devices are not sized. **Vacuum on cool-down is unresolved (OI-86).** No code compliance is claimed, and the Alt-1 tank at 300 °C has no clear code route.
6. **Safety and regulation.** The hazard review is a screening, not a HAZOP. No SIL is assigned. All 26 regulatory items are unverified.
7. **Control.** The logic is tested on a proxy plant; there are no process dynamics, FAT or hardware tests. The IL-07 change awaits approval.
8. **Cost.** AACE Class 4 (−30/+50 %) or worse; the location factor alone changes LCOH by about 2.7×; one bottom-up calibration point.
9. **Software.** Executed only in GNU Octave 8.4.0; MATLAB and the GUI have never been run (OI-84). PRCC magnitudes are not converged (OI-81).
10. **Design basis.** Application, site and scale were never selected by the user (DB-2 provisional), and the charged heat is valued at zero.


# 14 Recommendations

**Technology.** On the present evidence **Alt-2 (concrete modules with T66) has the lowest cost in every scenario and sample**, while **Base (pressurised water) has the best exergy match to a 140–180 °C user, the most mature evidence and no flammable inventory**. Alt-1 has no decisive advantage. Because Alt-2's capacity rests on an assumed f_use and pilot-scale evidence, and because its technical risks (first-heating moisture damage, concrete–tube stress, foundation cooling) are not quantified, the recommendation is to **carry Base as the reference design and Alt-2 as the preferred cost alternative into the next design stage**, with a decision after vendor data and an f_use model are available.

**Before the report is finalised (gate decisions):**

1. Approve or amend the IL-07 change (OI-87).
2. Resolve vacuum on cool-down (OI-86): either an N₂ backup with a low-pressure interlock and a vacuum-relief device (preferred for Base, which is already a pressure vessel) or an external-pressure rating.
3. Decide the heat-loss basis (OI-88): adopt a correction band of about 2–3.5 and re-select insulation, revise the 2 %/day target, or obtain measured data. Revise U-30 accordingly.

**Next engineering steps:**

4. Implement a 1-D multi-node stratification model (EQ-T03) and the Schumann thermocline model (EQ-T01) so that f_use becomes a result; check them against published profiles.
5. Obtain budgetary quotations for TK-101 and E-201 and a current India location factor (OI-54); this decides the Base/Alt-1 order and the Base cost.
6. Re-optimise the Base vessel set (3 × 3.2–3.3 m, OI-79) and the design pressure that would give the cushion an operating window (OI-76).
7. Size relief and vacuum devices (OI-41) and carry out a HAZOP and LOPA before assigning any SIL.
8. Confirm the regulatory route for the gas-cushioned store (Boilers Act, SMPV(U)) and a code basis for any 300 °C atmospheric tank.
9. Run the engine and GUI in MATLAB R2020b or later (OI-84) and confirm the test suite there.

**Exergy:** keep the vent condenser E-701 (largest Base improvement per cycle) and the thicker insulation (M1); evaluate a lower Base hot temperature (M5) only together with vessel cost.

# References

Only sources in 01_registers/Source_Register.csv are cited. The access status recorded in the register is given for each, because several were seen only as search snippets or are standard references that were not opened in this project.

- **[SRC-01]** NIST (Lemmon, McLinden, Friend). *NIST Chemistry WebBook SRD 69 — water isobar 2.5 MPa and saturation table*. NIST, 2026 (accessed). https://webbook.nist.gov/cgi/fluid.cgi (IsoBar P=2.5 MPa; SatP 140–250 °C). Access status: OPENED (P05 research task).
- **[SRC-02]** IAPWS. *Releases list: R6-95(2018), R7-97(2012) IF97, R12-08 viscosity, R15-11 thermal conductivity*. IAPWS, 2026 (accessed). https://iapws.org/documents/release. Access status: OPENED (list); IF97 PDF snippet only.
- **[SRC-03]** Solutia Inc. (now Eastman). *Therminol 66 Technical Bulletin 7239146D*. Solutia, 2004. https://www.ing.unp.edu.ar/asignaturas/operaciones_fisicas_2/Versiones%20PDF/therminol_66.pdf (third-party copy). Access status: OPENED.
- **[SRC-05]** CoolProp developers (Bell et al.). *CoolProp 8.0.0 (HEOS::Water IAPWS-95; INCOMP::T66)*. coolprop.org, 2026. https://coolprop.org/fluid_properties/Incompressibles.html (search result). Access status: Library executed locally (v8.0.0); docs snippet.
- **[SRC-06]** Pacheco, Showalter, Kolb (Sandia). *Development of a Molten-Salt Thermocline Thermal Storage System for Parabolic Trough Plants*. ASME J. Sol. Energy Eng. 124:153–159, doi 10.1115/1.1464123, 2002. https://www.jkearney.com/~dwk/TES_Papers/Pacheco_Thermocline.pdf (proof copy). Access status: OPENED.
- **[SRC-07]** Brosseau et al. (Sandia). *Testing Thermocline Filler Materials and Molten-Salt HTFs… SAND2004-3207*. Sandia/OSTI, 2004. https://www.osti.gov/servlets/purl/919178. Access status: Snippet only.
- **[SRC-09]** Laing, Lehmann (DLR), Bahl (Züblin). *Concrete Storage for Solar Thermal Power Plants and Industrial Process Heat*. IRES III, Berlin, 2008. http://www.stratosolar.com/uploads/5/6/7/1/5671050/26_2008_ires_iii_concrete_storage_laing_et_al.pdf. Access status: OPENED.
- **[SRC-10]** Hoivik et al.. *Demonstration of EnergyNest thermal energy storage (TES) technology*. AIP Conf. Proc. 1850, 080011, doi 10.1063/1.4984432, 2017. https://ui.adsabs.harvard.edu/abs/2017AIPC.1850h0011H/abstract. Access status: ABSTRACT OPENED; full text NOT ACCESSED.
- **[SRC-11]** EnergyNest. *Brochure; Masdar case study*. EnergyNest, 2015–2018. https://energy-nest.com/portfolio/case-study-masdar/ (search result). Access status: Snippets.
- **[SRC-12]** MDPI Energies 10(1):33. *Experimental Study on Specific Heat of Concrete at High Temperatures…*. MDPI, doi 10.3390/en10010033, 2017. (search snippet). Access status: Snippet.
- **[SRC-14]** Solarlite GmbH. *Heineken Brewery Seville project page*. Solarlite, 2023. https://www.solarlite.de/en/project_heinekensevilla.cfm. Access status: Snippet.
- **[SRC-15]** IEA SHC Task 64 / solarthermalworld (Epp). *Technical tour to Europe's largest solar industrial heat plant; SHC Solar Update Dec 2023*. IEA SHC, 2023. https://solarthermalworld.org/news/technical-tour-to-europes-largest-solar-industrial-heat-plant-at-heineken-spain/. Access status: Snippets.
- **[SRC-16]** DLR. *Developments in Solar Heat Applications (SolarPACES)*. DLR, 2024–2025. https://www.researchgate.net/publication/397980931 (search result). Access status: Snippet.
- **[SRC-17]** Government of India. *The Boilers Act, 2025 (Act No. 12 of 2025)*. Gazette of India, 2025. https://taxguru.in/corporate-law/boilers-act-2025.html (summary); official PDF fetch failed. Access status: Snippets.
- **[SRC-19]** PESO. *SMPV(U) Rules 2016 r.2 definitions; PESO SOP*. PESO, 2016/2024. https://indiankanoon.org/doc/143409438/. Access status: Snippets.
- **[SRC-20]** API. *API 650 12th ed. errata and Addendum 2*. API, 2013–2016. https://www.api.org/~/media/files/publications/addenda-and-errata/650%20e12%20errata.pdf. Access status: Snippets.
- **[SRC-21]** CEA. *CO₂ Baseline Database user guides v20–v22*. CEA, 2024–2026. https://cea.nic.in/wp-content/uploads/baseline/2025/12/User_Guide_V_21.0.pdf. Access status: Snippets.
- **[SRC-22]** FBIL. *Reference rate*. FBIL, 2026. https://www.fbil.org.in/. Access status: Snippet.
- **[SRC-24]** Chemical Engineering magazine. *Inflationary pressures push 2025 CEPCI annual average higher than 2024*. Access Intelligence, 2026. https://www.chemengonline.com/inflationary-pressures-push-2025-cepci-annual-average-higher-than-2024/. Access status: Snippet; values NOT ACCESSED.
- **[SRC-25]** IMD (Jaipur MC). *Jodhpur (42339) climatological information 1991–2020; extremes*. IMD, 2020s. https://mausam.imd.gov.in/jaipur/mcdata/extreme_jodhpur.pdf. Access status: OPENED.
- **[SRC-28]** Jacobs R., Bruno F. (UniSA Future Industries Institute; ARENA 2019/CRD004). *Thermophysical Properties of Quartzite for High Temperature Thermal Storage*. ARENA Knowledge Bank, 2021. https://arena.gov.au/assets/2021/11/thermophysical-properties-of-quartzite-for-high-temperature-thermal-storage-report.pdf. Access status: OPENED (P05, this session).
- **[SRC-29]** CoolProp 8.0.0 (pseudo-pure air model per CoolProp documentation). *Air properties at 101.325 kPa*. CoolProp, 2026. (library executed locally). Access status: Library executed.
- **[SRC-36]** Darby R.; Hooper W.B.. *3-K method (Chem. Eng. 1999); 2-K method (Chem. Eng. 1981)*. Chem. Eng., 1999; 1981. Access status: STANDARD REFERENCE — NOT OPENED (OI-25).
- **[SRC-41]** ASME. *BPVC Section VIII Division 1, UG-27*. ASME, (edition to confirm). Access status: NOT ACCESSED — formula form to VERIFY.
- **[SRC-43]** epcland.com; IBR calculation sheet (Scribd). *ASTM A516 grades — ASME II-D Table 1A values quoted*. web, n.d.. https://epcland.com/astm-a516-steel-grades-properties/. Access status: Snippet — VERIFY.
- **[SRC-45]** Johns Manville. *MinWool-1200 Pipe Insulation data sheet (IND-401)*. JM, 2017. https://www.jm.com/content/dam/jm/global/en/industrial-insulation/industrial-mineral-wool/minwool-1200-pipe/081717-JM-IND-401-MinWool-1200-Pipe1.pdf. Access status: Search snippet of data sheet.
- **[SRC-47]** ASTM / Johns Manville blog / Mitschke (NACE paper). *ASTM C1055 — heated surfaces and contact burn injuries; 60 °C (140 °F) for 5 s industrial contact*. ASTM; JM; NACE, 2015–2020. https://jm.com/en/blog/2015/february/too-hot-to-handle. Access status: Snippets — VERIFY.
- **[SRC-52]** Hydraulic Institute data tool. *Friction loss — K-value variation table 3.B.1*. pumps.org, n.d.. https://datatool.pumps.org/fluid-flow-III/fr-loss-water. Access status: Snippet.
- **[SRC-53]** Hydraulic Institute. *ANSI/HI 9.6.1-2017 Rotodynamic Pumps — Guideline for NPSH Margin*. HI (public copy law.resource.org), 2017. https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ansi.hi.9.6.1.2017.pdf. Access status: OPENED (fetched).
- **[SRC-54]** Unattributed (energiazero.org). *Typical overall heat transfer coefficients (U-values) table*. energiazero.org PDF, n.d.. https://www.energiazero.org/cartelle/macchine/Typical-Heat-Transfer-Coefficients-1.pdf. Access status: OPENED 2026-11-21.
- **[SRC-55]** Ministry of Labour and Employment (GoI). *Notification S.O. 5321(E): commencement of the OSH Code 2020*. Gazette of India, 2025. https://labour.gov.in/sites/default/files/e-noti-osh-1.pdf. Access status: Snippet.
- **[SRC-58]** MoEFCC (rules text via casemine; Schedule I via DPCC/PPCB). *Hazardous and Other Wastes (M&TM) Rules 2016 — definitions and Schedule I*. Gazette G.S.R. 395(E), 2016. https://www.casemine.com/act/in/5f5f125f9fca195c05ccf1ab ; https://dpcc.delhi.gov.in/sites/default/files/inline-files/schedulepdf-c0ecbcb4bc2474781f45ceb2d0b51ee6.pdf ; https://ppcb.punjab.gov.in/media/documents/Annex_1HWM.pdf. Access status: Snippet.
- **[SRC-62]** Taxmann; Bar & Bench (secondary). *OSH Code 2020 complete guide; Labour Codes key highlights*. Taxmann / Bar & Bench, 2025–2026. https://www.taxmann.com/post/blog/analysis-occupational-safety-health-and-working-conditions-code-2020/ ; https://www.barandbench.com/law-firms/view-point/labour-codes-key-highlights. Access status: Snippet.
- **[SRC-63]** CarbonNeeti (secondary). *BEE emission factors 2024-2025 reference for CCTS*. carbonneeti.com, 2025. https://carbonneeti.com/blog/bee-emission-factors-2024-2025-reference. Access status: Snippet.
- **[SRC-64]** Towler G., Sinnott R.. *Chemical Engineering Design, 2nd ed., Ch. 7 Capital cost estimating (Tables 7.2, 7.4, 7.5, 7.6, 7.7)*. Butterworth-Heinemann/Elsevier, 2013. https://e-tarjome.com/storage/panel/fileuploads/2021-08-24/1629797579_E15570.pdf (third-party copy). Access status: OPENED (fetched 2026-11-21).
- **[SRC-65]** Chemical Engineering (Access Intelligence). *Economic Indicators, Sept 2024; 2023 CEPCI annual average article*. Chemical Engineering, 2024. https://www.chemengonline.com/wp-content/uploads/2024/08/19_CHE_0924_EconInd_p45.pdf. Access status: Snippet.
- **[SRC-66]** AACE International. *RP 18R-97 Cost Estimate Classification System — Process Industries, Table 1*. AACE, 2011 rev.. https://www.scribd.com/document/402425823/Cost-Estimate. Access status: Snippet.
- **[SRC-67]** IndiaMart / TradeIndia sellers. *Therminol 66 listings (₹650/L Ravi Association; ₹1,050/L Royal Lubricants); T66-equivalent ₹225/L; mineral thermic fluids ₹125–200/L*. indiamart.com; tradeindia.com, 2026. https://www.indiamart.com/proddetail/therminol-66-oil-20667319148.html ; https://www.indiamart.com/proddetail/eastman-therminol-66-2854009244588.html. Access status: Snippet.
- **[SRC-71]** IndiaMart sellers. *SA-516 Gr 70 plate, dished ends, heavy MS fabrication listings*. indiamart.com, 2024–2026. https://m.indiamart.com/dishindia/about-us.html ; https://m.indiamart.com/makson-sheet-metal. Access status: Snippet.

# Appendix A — Requirements traceability (assignment sections 1–27)

The full matrix with 686 sub-requirements is 01_registers/RTM.csv; Table A.1 is the section-level summary updated to the P23b results. Status vocabulary per project instructions §3.


| Requirement | Summary | Evidence in this report | Status | Note |
|------|----------------------------------|----------------------|--------|--------------------------|
| A§1 | Purpose: modular model, reproducible calculations, feasible operating conditions | Ch. 1, 4, 11; 05_matlab | PASS |  |
| A§2 | Design basis → flows, conditions, equipment, utilities, cost, control; base + 2 alternatives; operating window | Ch. 1, 3, 5–11; Table 11.8 | PASS | Window is not certified |
| A§3 | Boundaries, steady state, start-up/shutdown, turndown, disturbance case, hazards | Ch. 3, 9, 10 | PASS |  |
| A§4 | Engineering inputs and data; assumptions marked and tested | Ch. 1.4, 2.4; Appendix F; Ch. 11 | PASS | Application, site and scale still user decisions |
| A§5 | Governing equations and minimum balance/design equations | Ch. 4 (Eq. 4.1–4.21); Appendix B | PASS | EQ-T01–T03 not implemented |
| A§6 | Numerical algorithm incl. recycle iteration with logged residual | Section 4.11; Table 4.1; Figure 4.1 | PASS |  |
| A§7 | Material balances and closure | Ch. 3.4, 8.2; Tables 3.1, 8.1 | PASS | P22b-08 open (Alt medium closure) |
| A§8 | Energy balance, duties, utilities | Ch. 8.3; Table 8.2; Ch. 10 | PASS |  |
| A§9 | Entropy balance | Ch. 8.4; Table 8.3 | PASS |  |
| A§10 | Exergy balance, ranking, two improvement measures | Ch. 8.5–8.6; Tables 8.3–8.4 | PASS |  |
| A§11 | Equipment selection, design calculations and datasheets | Ch. 5–7; Appendix D; 03_calcs/Datasheets | PASS | Relief sizing NOT RUN (OI-41); vacuum open (OI-86) |
| A§12 | PFD and P&ID-level sketch | Figures 3.1, 3.2 | PASS |  |
| A§13 | Automation and control, loop register | Ch. 9.1–9.2; Appendix E.1 | PASS |  |
| A§14 | PLC/DCS, HMI, sequence, alarms, failure simulation, BPCS vs SIS | Ch. 9.3–9.7; Appendix E.2 | PASS | IL-07 change awaits approval (OI-87); no SIL |
| A§15 | Utilities, environment, waste, Indian regulatory checks | Ch. 10 | PASS | All regulatory items VERIFY |
| A§16 | CAPEX screening | Ch. 11.1–11.2 | PASS | Class 4; LF uncertainty |
| A§17 | OPEX screening | Ch. 11.2; Table 11.3 | PASS |  |
| A§18 | Sensitivity: ≥ 6 parameters, OAT and multivariable, constraints enforced | Ch. 11.4–11.6 | PASS | PRCC magnitudes not converged (OI-81) |
| A§19 | Process, solver and automation flowcharts | Figures 3.3, 4.1, 9.1 | PASS | Solver flowchart redrawn as built (DR-P24-01 closed) |
| A§20 | MATLAB modular architecture | Section 4.12; 05_matlab/src | PASS | Run in Octave only |
| A§21 | GUI prototype | Section 4.12; 05_matlab/gui | IN PROGRESS | Never rendered; GT-01 NOT RUN (OI-84) |
| A§22 | Variable dictionary and units | Nomenclature; Appendix C | PASS |  |
| A§23 | Verification and validation | Ch. 12 | PASS | Model classified NOT VALIDATED as a whole; heat-loss validation FAIL |
| A§24 | Python/open-source migration | Section 4.12; 09_python_migration | PASS |  |
| A§25 | Technical report structure | This report | PASS |  |
| A§26 | Final submission package | P25 | IN PROGRESS | Presentation and package audit follow this report |
| A§27 | Acceptance checklist | This report (OMML equations, symbols); P25 final audit | IN PROGRESS | Final audit in P25 |

Table: Table A.1 — Section-level requirements traceability.

# Appendix B — Equation register index

Table B.1 lists all 97 registered equations with their implementing module and the implementation status established by the P22b line-referenced audit and updated in P23b (01_registers/Equation_Register.csv; full variable definitions, units, assumptions, sources, ranges and dimensional checks are in the register).


| Eq ID | Group | Module | Status |
|--------|----------|------------------|--------------------------------------------------|
| EQ-A5.1 | Mass | material_balance.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A5.2a | Energy | energy_balance.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-A5.2b | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A5.3 | Pump | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A5.4 | Entropy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A5.5a | Exergy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A5.5b | Exergy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A5.6a | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A5.6b | Vessel | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A7.12 | Mass | validation_checks.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A8.15 | Energy | energy_balance.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-A16.17 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-A17.12 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-S01 | Storage | energy_balance.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-S02 | Storage | energy_balance.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-S03 | Storage | CALC-07 CB.2 hand calculation (not in MATLAB) | DOCUMENT-ONLY (CALC-07); not coded — P23b 2026-11-25 |
| EQ-S04 | Storage | energy_balance.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-S05 | Storage | energy_balance.m | NOT APPLICABLE — P23b 2026-11-25 |
| EQ-S06 | Storage | energy_balance.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-S07 | Storage | energy_balance.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-V01 | Vessel | material_balance.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-V02 | Vessel | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-V03 | Vessel | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-V04 | Vessel | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-V05 | Vessel | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-V06 | Vessel | equipment_sizing.m | IMPLEMENTED; T_sat computed from p_op (P23b, TS-P23-03) — P23b 2026-11-25 |
| EQ-V07 | Vessel | material_balance.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-V08 | Vessel | material_balance.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-V09 | Vessel | equipment_sizing.m | IMPLEMENTED P23b (screening); TS-P23-04 — P23b 2026-11-25 |
| EQ-V10 | Vessel | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H01 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H02 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H03 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H04 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H05 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H06 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H07 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H08 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H09 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H10 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H11 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H12 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H13 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H14 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-H15 | Hydraulics | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L01 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L02 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L03 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L04 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L05 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L06 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L07 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L08 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L09 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L10 | Heat loss | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-L11 | Heat loss | energy_balance.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-X01 | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-X02 | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-X03 | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-X04 | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-T01 | Storage model | energy_balance.m | NOT IMPLEMENTED — superseded by EQ-T00 (two-zone model) — P23b 2026-11-25 |
| EQ-T02 | Storage model | energy_balance.m | NOT IMPLEMENTED — superseded by EQ-T00 (zone approach δ) — P23b 2026-11-25 |
| EQ-T03 | Storage model | energy_balance.m | NOT IMPLEMENTED — superseded by EQ-T00 (two-zone model) — P23b 2026-11-25 |
| EQ-T04 | Storage model | energy_balance.m | NOT IMPLEMENTED AS REGISTERED — superseded by EQ-T00 (zone model, internal approach) — P23b 2026-11-25 |
| EQ-T00 | Storage model (as built) | energy_balance.m (+cycle/build.m:2-14, run_cycle.m) | IMPLEMENTED (as-built model; added to register P23b, P22b-02) — P23b 2026-11-25 |
| EQ-E01 | Entropy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-E02 | Entropy | entropy_exergy.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-E03 | Entropy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-E04 | Entropy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-E05 | Entropy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-E06 | Exergy | entropy_exergy.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-E07 | Exergy | entropy_exergy.m | NOT APPLICABLE — P23b 2026-11-25 |
| EQ-E08 | Exergy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-E09 | Exergy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-X10 | Exergy | entropy_exergy.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-C01 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-C02 | Cost | — (not in MATLAB) | NOT USED (Towler correlations EQ-C07 replace capacity scaling) — P23b 2026-11-25 |
| EQ-C03 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-C04 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-C05 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-C06 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-B01 | Storage | energy_balance.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-B02 | Gas space | material_balance.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-B03 | Heat loss | utilities_model.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-X05 | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-X06 | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-X07 | HX | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-X08 | Valve | equipment_sizing.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-U01 | Utilities | utilities_model.m | IMPLEMENTED (tag located); BODY NOT LINE-AUDITED — P23b 2026-11-25 |
| EQ-U02 | Utilities | utilities_model.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-U03 | Environment | utilities_model.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-U04 | Environment | utilities_model.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-U05 | Safety | CALC-13 §3 flash fraction (not in MATLAB) | DOCUMENT-ONLY (CALC-13); not coded — P23b 2026-11-25 |
| EQ-C07 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-C08 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-C09 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |
| EQ-C10 | Cost | economics.m | IMPLEMENTED; AUDITED P22b (line-referenced) — P23b 2026-11-25 |

Table: Table B.1 — Equation register status.

# Appendix C — Variable dictionary

Table C.1 lists every symbol and tag with its SI unit and its MATLAB variable and module.


| Symbol / tag | Meaning | SI unit | MATLAB variable | Module |
|----------|----------------------------------|------------|--------------|--------------|
| ṁ | Mass flow rate (general) | kg/s | mdot | material_balance |
| ṁ_in, ṁ_out | Mass flow into/out of control volume | kg/s | mdot_in, mdot_out | material_balance |
| ṁ_product | Product stream mass flow (S-302 side; TI-02) | kg/s | mdot_product | material_balance |
| ṁ_recycle | Recirculation R-401 | kg/s | mdot_recycle | material_balance |
| ṁ_waste | Drain/vent/degraded medium W-703, V-702 | kg/s | mdot_waste | material_balance |
| ṁᵢ | Component i mass flow (medium, N₂, make-up) | kg/s | mdot_i | material_balance |
| M, M_k | Inventory in control volume / tank k | kg | M_inv | material_balance |
| t | Time | s | t_s | energy_balance |
| τ | Residence/discharge duration (TI-18) | s | tau_s | equipment_sizing |
| εₘ | Mass-balance closure error | % | eps_mass_pct | validation_checks |
| ε_floor | Small positive floor in εₘ denominator | kg/s | eps_floor | validation_checks |
| Q̇ | Heat rate | W | Qdot_W | energy_balance |
| Q | Stored/transferred heat (energy) | J | Q_J | energy_balance |
| T, T_in, T_out | Temperature | K | T_K | property_models |
| P, p | Pressure (absolute unless noted) | Pa | P_Pa | property_models |
| ΔP | Pressure difference/loss in a flow path | Pa | dP_Pa | equipment_sizing |
| ρ | Density | kg/m**3 | rho | property_models |
| μ | Dynamic viscosity | Pa*s | mu | property_models |
| ν | Kinematic viscosity | m**2/s | nu | property_models |
| cₚ | Specific heat capacity | J/(kg*K) | cp | property_models |
| k | Thermal conductivity | W/(m*K) | k_th | property_models |
| h (specific) | Specific enthalpy | J/kg | h_spec | property_models |
| s | Specific entropy | J/(kg*K) | s_spec | property_models |
| β | Volumetric thermal expansion coefficient | 1/K | beta_vol | property_models |
| Pr | Prandtl number | dimensionless | Pr | property_models |
| A | Area | m**2 | A_m2 | equipment_sizing |
| V | Volume | m**3 | V_m3 | equipment_sizing |
| D | Diameter | m | D_m | equipment_sizing |
| H | Pump head / height | m | H_m | equipment_sizing |
| Q_v | Volumetric flow | m**3/s | Qv | equipment_sizing |
| U | Overall heat-transfer coefficient | W/(m**2*K) | U_W_m2K | equipment_sizing |
| ΔT_lm | Log-mean temperature difference | K | dTlm | equipment_sizing |
| F | LMTD correction factor | dimensionless | F_lmtd | equipment_sizing |
| η_p, η_m | Pump, motor efficiency | dimensionless | eta_pump, eta_motor | equipment_sizing |
| SF | Motor service factor | dimensionless | SF_motor | equipment_sizing |
| g | Gravitational acceleration | m/s**2 | g | input_validation |
| v | Mean flow velocity | m/s | v_ms | equipment_sizing |
| Re | Reynolds number | dimensionless | Re | equipment_sizing |
| f | Darcy friction factor | dimensionless | f_D | equipment_sizing |
| ε_r | Absolute pipe roughness | m | eps_rough | property_models |
| L | Length (pipe, bed) | m | L_m | equipment_sizing |
| K | Minor-loss coefficient | dimensionless | K_minor | equipment_sizing |
| φ (bed) | Bed void fraction ε_b | dimensionless | eps_bed | equipment_sizing |
| d_p | Particle (Sauter-mean) diameter | m | d_p | equipment_sizing |
| u_s | Superficial velocity in bed | m/s | u_sup | equipment_sizing |
| NPSH_a, NPSH_r | Net positive suction head available/required | m | NPSHa, NPSHr | equipment_sizing |
| Ṡ, Ṡ_gen | Entropy flow / generation rate | W/K | Sdot, Sgen | entropy_exergy |
| Ėx, Ė_D | Exergy rate / exergy destruction | W | Exdot, ExD | entropy_exergy |
| ex | Specific flow exergy | J/kg | ex_spec | entropy_exergy |
| T₀, P₀ | Dead-state temperature/pressure | K; Pa | T0, P0 | entropy_exergy |
| Ẇ | Work/power rate (shaft, electrical) | W | Wdot | energy_balance |
| E_cv | Energy content of control volume | J | E_cv | energy_balance |
| Ḣ | Enthalpy flow ṁh | W | Hdot | energy_balance |
| σ | Stefan–Boltzmann constant | W/(m**2*K**4) | sigma_SB | property_models |
| ε_rad | Surface emissivity | dimensionless | emis | property_models |
| h_c | Convective heat-transfer coefficient | W/(m**2*K) | h_conv | equipment_sizing |
| Nu, Ra, Gr | Nusselt, Rayleigh, Grashof numbers | dimensionless | Nu, Ra | equipment_sizing |
| α_th | Thermal diffusivity | m**2/s | alpha_th | property_models |
| R_th | Thermal resistance | K/W | R_th | equipment_sizing |
| t_w | Wall/insulation thickness | m | t_wall, t_ins | equipment_sizing |
| S_a | Allowable stress | Pa | S_allow | equipment_sizing |
| E_j | Weld joint efficiency | dimensionless | E_joint | equipment_sizing |
| f_use | Usable fraction of nominal capacity | dimensionless | f_use | energy_balance |
| ϕ_max, ϕ_min | Maximum/minimum fill fraction | dimensionless | fill_max, fill_min | equipment_sizing |
| C_x | Cost item | INR | C_* | economics |
| F_install | Installation factor | dimensionless | F_install | economics |
| CEPCI | Chemical Engineering Plant Cost Index | dimensionless | CEPCI | economics |
| i, n | Discount rate, life | 1/yr; yr | i_disc, n_life | economics |
| CRF | Capital recovery factor | 1/yr | CRF | economics |
| LCOH | Levelised cost of delivered heat | INR/J | LCOH | economics |
| PV, MV, SP | Process variable, manipulated variable, set point | tag-dependent | PV, MV, SP | control_logic |
| h_v | Volumetric fluid–solid heat-transfer coefficient | W/(m**3*K) | h_vol | energy_balance |
| a_s | Specific surface area of bed | 1/m | a_s | energy_balance |
| ΔT_sub | Subcooling margin below T_sat | K | dT_sub | input_validation |
| z | Elevation | m | z_m | equipment_sizing |
| n_g | Moles of gas in ullage | mol | n_gas | material_balance |
| R_u | Universal gas constant | J/(mol*K) | R_u | property_models |

Table: Table C.1 — Variable dictionary (A§22; 01_registers/Variable_Dictionary.csv).

# Appendix D — Equipment datasheets (engine values, P23b)

The tables below are the numerical datasheet fields computed by the engine in the P23b runs. The descriptive fields required by A§11 (materials, connections and nozzles, instrumentation, utilities, relief and safeguards, footprint, access, standard to verify, assumptions and margins, normal and upset checks) are in the P11 datasheets in 03_calcs/Datasheets; where a P11 number differs from the engine value below, the engine value governs. DS_Base_TK-101A-D was corrected in P24 for the vacuum finding (OI-86). Values are PRELIMINARY ACADEMIC SIZING, not code-compliant (SR-6).
The datasheets are Table D.1 (TK-101A-D, Base), Table D.2 (P-201A/B, Base), Table D.3 (E-201, Base), Table D.4 (E-701, Base), Table D.5 (TK-201, Alt-1), Table D.6 (P-101A/B, Alt-1), Table D.7 (P-201A/B, Alt-1), Table D.8 (E-201, Alt-1), Table D.9 (E-701, Alt-1), Table D.10 (TES-301A-D, Alt-2), Table D.11 (P-201A/B, Alt-2), Table D.12 (E-201, Alt-2).

## D.1 Base (Case A)

| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Number of vessels | 4 | - | CALC-07 CB.7 minimum steel |
| Inside diameter | 3.2 | m | A-057 D <= 4.0 m |
| Shell length (T/T) | 9.5676 | m | computed |
| Overall height | 11.1676 | m | computed |
| Volume each | 85.5259 | m3 | computed |
| Gross volume (all) | 342.103 | m3 | EQ-V03 |
| Water inventory in vessels | 277047 | kg | EQ-V02 |
| Active (swing) mass | 250661 | kg | EQ-S01 |
| Fill fraction max / min | [0.95 0.88212] | - | all hot / all cold |
| Operating pressure (ullage) | 2.31959e+06 | Pa | p_sat(T_hot + 10 K), A-053 |
| Design pressure (top) | 2.5e+06 | Pa(g) | DBP-38 placeholder |
| Bottom design pressure | 2.60054e+06 | Pa(g) | P_d + rho g H |
| Hydrostatic share at bottom | 0.038662 | - | vessel pressure (SR-4) |
| Design temperature | 503.15 | K | A-055 |
| Shell thickness incl. CA (PRELIMINARY) | 0.0374502 | m | EQ-V10 thin-wall screening |
| Head thickness incl. CA (PRELIMINARY) | 0.0370508 | m | EQ-V10 |
| Steel mass shell+heads (all) | 138934 | kg | no nozzles/skirts |
| Insulation thickness | 0.325 | m | personnel protection, loss limit |
| Standing loss at 27 °C, 5 m/s | 14872.4 | W | CALC-08 model |
| Max surface T at 46 °C | 321.26 | K | CALC-08 |

Table: Table D.1 — TK-101A-D (Base (Case A); 20261125_122622_A_379e86d7/datasheets/TK-101A-D.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Normal flow | 7.71712 | kg/s | design flow |
| Min / max flow | [2.31513 9.64639] | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | [91465.4 11588.6 140714] | Pa | circuit (line + equipment + static) |
| Head normal | 10.1594 | m |  |
| Rated head (1.10 × H_max) | 17.1926 | m | A-090 |
| Rated flow | 0.0105075 | m3/s |  |
| Shaft power at rated point | 2710.67 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 4000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 1423.8 | W | eta_m 0.90 |
| NPSHa minimum | 203.27 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 423.15 | K |  |
| Max suction / discharge velocity | [0.814013 2.37137] | m/s | limits 1.0 / 2.5 |

Table: Table D.2 — P-201A/B (Base (Case A); 20261125_122622_A_379e86d7/datasheets/P-201A_B.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Type / shells / passes | 1-2N, N = 3, Np = 4 | - | search CALC-11 |
| Duty | 2.002e+06 | W | Q_user + casing loss |
| Tubes per shell / length | [184 3.66] | - / m |  |
| Shell ID | 0.372525 | m |  |
| Installed area | 120.911 | m2 | margin 16 % |
| U service / clean | [1284.03 2968.32] | W/(m2*K) | fouling A-116 |
| LMTD / F | [17.8141 0.841535] | K / - |  |
| Storage-side ΔP | 41412.5 | Pa | budget 50 kPa (A-119) |
| Tube / shell Re | [89648.3 41810.3] | - | Gnielinski / Kern ranges |

Table: Table D.3 — E-201 (Base (Case A); 20261125_122622_A_379e86d7/datasheets/E-201.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Design duty | 25240.3 | W |  |
| U (SRC-54 lower bound) | 500 | W/(m2*K) |  |
| LMTD | 26.0175 | K |  |
| Installed area | 2.42532 | m2 |  |

Table: Table D.4 — E-701 (Base (Case A); 20261125_122622_A_379e86d7/datasheets/E-701.csv).


## D.2 Alt-1 (Case B)

| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Diameter | 7 | m | H_bed/D closest to 1 |
| Bed height | 7.28966 | m | computed |
| Shell height | 9.16904 | m | computed |
| Bed volume (incl. margin) | 280.539 | m3 | EQ-S04 |
| Filler mass | 526010 | kg | (1-eps) rho_s V |
| Oil in tank | 99278 | kg | pores + plenums |
| Oil expansion | 14.6005 | m3 | EQ-V04 |
| Floor bearing | 164336 | Pa | A-064 limit 200 kPa |
| One-foot bottom course (SCREENING) | 0.00407834 | m | outside API 650 scope (DR-55) |
| Blanket pressure | 5000 | Pa(g) | A-067 |
| Insulation thickness | 0.375 | m | economic |
| Standing loss at 27 °C, 5 m/s | 11529.3 | W | CALC-08 model |
| Soil interface T (no cooling) | 391.897 | K | EQ-L09 |

Table: Table D.5 — TK-201 (Alt-1 (Case B); 20261125_122808_B_ac4a08d5/datasheets/TK-201.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Normal flow | 7.42738 | kg/s | design flow |
| Min / max flow | [2.22822 9.28423] | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | [455164 426708 472195] | Pa | circuit (line + equipment + static) |
| Head normal | 50.781 | m |  |
| Rated head (1.10 × H_max) | 57.9492 | m | A-090 |
| Rated flow | 0.0101578 | m3/s |  |
| Shaft power at rated point | 8793.51 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 11000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 6849.58 | W | eta_m 0.90 |
| NPSHa minimum | 17.7639 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 433.15 | K |  |
| Max suction / discharge velocity | [0.786926 2.13016] | m/s | limits 1.0 / 2.5 |

Table: Table D.6 — P-101A/B (Alt-1 (Case B); 20261125_122808_B_ac4a08d5/datasheets/P-101A_B.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Normal flow | 6.30005 | kg/s | design flow |
| Min / max flow | [1.89002 7.87507] | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | [60888.7 9344.75 92387.6] | Pa | circuit (line + equipment + static) |
| Head normal | 6.79313 | m |  |
| Rated head (1.10 × H_max) | 11.3381 | m | A-090 |
| Rated flow | 0.00861605 | m3/s |  |
| Shaft power at rated point | 1459.36 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 3000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 777.214 | W | eta_m 0.90 |
| NPSHa minimum | 11.3147 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 433.15 | K |  |
| Max suction / discharge velocity | [0.667486 2.04319] | m/s | limits 1.0 / 2.5 |

Table: Table D.7 — P-201A/B (Alt-1 (Case B); 20261125_122808_B_ac4a08d5/datasheets/P-201A_B.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Type / shells / passes | 1-1, N = 2, Np = 1 | - | search CALC-11 |
| Duty | 2.003e+06 | W | Q_user + casing loss |
| Tubes per shell / length | [101 6.1] | - / m |  |
| Shell ID | 0.279886 | m |  |
| Installed area | 73.7439 | m2 | margin 15 % |
| U service / clean | [583.719 786.628] | W/(m2*K) | fouling A-116 |
| LMTD / F | [53.5937 1] | K / - |  |
| Storage-side ΔP | 27884.4 | Pa | budget 50 kPa (A-119) |
| Tube / shell Re | [54095.7 8462.72] | - | Gnielinski / Kern ranges |

Table: Table D.8 — E-201 (Alt-1 (Case B); 20261125_122808_B_ac4a08d5/datasheets/E-201.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Design duty | 1000 | W |  |
| U (SRC-54 lower bound) | 20 | W/(m2*K) |  |
| LMTD | 47.4104 | K |  |
| Installed area | 1.58193 | m2 |  |

Table: Table D.9 — E-701 (Alt-1 (Case B); 20261125_122808_B_ac4a08d5/datasheets/E-701.csv).


## D.3 Alt-2 (Case D)

| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Modules | 4 | - | ceil(V/V_module) |
| Module volume | 69.12 | m3 | A-071 |
| Storage volume | 252.71 | m3 | computed |
| Concrete mass | 560003 | kg | computed |
| Register tube length | 15011 | m | SRC-09 density |
| Oil inventory | 6.31076 | m3 | register + loop + headers |
| Expansion tank TK-302 | 2.60955 | m3 | CALC-07 C2 |
| Insulation thickness | 0.4 | m | economic |
| Standing loss at 27 °C, 5 m/s | 10144.2 | W | CALC-08 model |

Table: Table D.10 — TES-301A-D (Alt-2 (Case D); 20261125_124447_D_71d347d0/datasheets/TES-301A-D.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Normal flow | 6.30005 | kg/s | design flow |
| Min / max flow | [1.89002 7.87507] | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | [77079.2 8510.59 119112] | Pa | circuit (line + equipment + static) |
| Head normal | 8.59944 | m |  |
| Rated head (1.10 × H_max) | 14.6178 | m | A-090 |
| Rated flow | 0.00861605 | m3/s |  |
| Shaft power at rated point | 1881.5 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 3000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 983.879 | W | eta_m 0.90 |
| NPSHa minimum | 15.0192 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 433.15 | K |  |
| Max suction / discharge velocity | [0.667486 2.04319] | m/s | limits 1.0 / 2.5 |

Table: Table D.11 — P-201A/B (Alt-2 (Case D); 20261125_124447_D_71d347d0/datasheets/P-201A_B.csv).


| Item | Value | Unit | Note |
|------------------------------|----------------|----------|------------------------------|
| Type / shells / passes | 1-2N, N = 2, Np = 4 | - | search CALC-11 |
| Duty | 2.003e+06 | W | Q_user + casing loss |
| Tubes per shell / length | [276 3.66] | - / m |  |
| Shell ID | 0.452877 | m |  |
| Installed area | 120.911 | m2 | margin 16 % |
| U service / clean | [557.533 739.803] | W/(m2*K) | fouling A-116 |
| LMTD / F | [41.3285 0.83072] | K / - |  |
| Storage-side ΔP | 25736.9 | Pa | budget 50 kPa (A-119) |
| Tube / shell Re | [79183.5 6563.21] | - | Gnielinski / Kern ranges |

Table: Table D.12 — E-201 (Alt-2 (Case D); 20261125_124447_D_71d347d0/datasheets/E-201.csv).

# Appendix E — Loop, alarm and interlock registers

Table E.1 completes the loop register of Table 9.1, and Table E.2 is the full alarm and interlock register.
## E.1 Loop register (remaining fields)

| Loop | PV | Sensor / principle | MV | Controller | Alarm limits | Interlocks | Operator action | Safe-state response |
|------|------------|------------|------------|----------|------------|--------|------------|------------|
| FIC-101 | Charge flow FT-101 (kg/s) | FT-101 vortex/DP, 150 °C water | Remote flow set point to heat-source field pump (interface, outside boundary) | BPCS PID, cascade from SOC manager | FAH 11.4 kg/s; FAL 2.0 kg/s (during CHARGING) | TAHH-101 or LAHH-101x or PAHH-601 → close XV-101/XV-103 (IL-01/02/03) | Check heat-source status; confirm SOC | Charge stopped, vessels isolated from field |
| TIC-302 | User supply temperature TT-302 (°C) | TT-302 RTD in thermowell | P-201A/B speed (VFD SC-201A/B) | BPCS PID (reverse-acting on speed limits), feed-forward from FT-301 × (T_SP − TT-301) | TAL 180 °C (5 s), TALL 175 °C (60 s); TAH 190 °C | TALL-302 → stop discharge sequence, user backup (IL-09) | Check SOC, TT-201 (storage hot temperature), FT-301 | Pumps stopped, discharge circuit at rest, user notified |
| PIC-601 | Gas-cushion pressure PT-601 (bar(a)) | PT-601 pressure transmitter on gas-balance header | PV-601A (N₂ admit) / PV-601B (vent) split range | BPCS PID split range with ±0.2 bar dead band | PAL 22.4; PALL 21.0; PAH 24.0; PAHH 24.5 bar(a) (PSV set 26.0 bar(a) = 25 bar(g)) | PAHH → close PV-601A + XV-101 (IL-03); PALL → close XV-101 (stop charge) (IL-04) | Check N₂ supply (PK-601), E-701, vent path | Cushion pressure held by closed vent/admit; PSV-101A–D mechanical backup |
| PIC-601 | Blanket pressure PT-201 (Alt-1) / PT-302 (Alt-2) (kPa(g)) | Pressure transmitter | PCV-601 (self-acting N₂ regulator) + PVRV | Self-acting regulator (no BPCS PID); BPCS monitors | PAH +6.5; PAL +1.0 kPa(g) | PAL with LT falling → stop discharge? no: alarm only | Check N₂ supply | PVRV limits +7.5/−0.5 kPa(g) |
| LIC-101 | Liquid level LT-101A–D (% of shell) and total inventory (calc) | LT-101A–D guided-wave radar; inventory = Σ ρ(T-profile)·V(level) | Make-up pump P-704A/B start/stop (inventory only; level itself swings with temperature) | BPCS on/off with temperature-compensated inventory | LAH 95 %, LAHH 96.5 % (min ullage 5 %, A-053); LAL 85 %, LALL 82 % | LAHH (LSHH-101x) → close XV-101/XV-103, stop P-704 (IL-01); LALL (LSLL-101x) → trip P-201A/B, close XV-1x1/x2 of that vessel (IL-02) | Check PK-704, leaks, inventory trend | Charge stopped or vessel isolated; cushion maintained |
| LIC-201 | Oil level LT-201 (Alt-1) / LT-302 (Alt-2) | Radar | Make-up from TK-703 via P-703 (manual start) | Operator | LAH/LAL at swing limits ±10 %; LALL (TK-302) protects P-201 NPSH | LALL-302 → trip P-201A/B (IL-12) | Check leaks / TK-703 | Pumps stopped |
| FIC-401 | Pump loop flow FT-201 | FT-201 vortex/DP | FV-401 min-flow valve | BPCS PID | FAL Base 2.3 / Alt 1.9 kg/s; FALL 1.5 kg/s for 10 s | FALL-201 with pump running → trip running pump (IL-07) | Check NRV-201, valve line-up | Pump protected by recirculation; trip on dead-head |
| SIC-201 | Pump speed / run status SC-201A/B | VFD feedback | Duty/standby selection, auto-changeover | BPCS sequence | Pump trip (YA), changeover fail | Duty trip → start standby within 10 s (IL-08) | Investigate trip | Standby running or discharge stopped |
| VI-201 | Vibration VT-201A/B (mm/s RMS) | Accelerometer on bearing housing | — (monitoring) | BPCS alarm/trip | VAH 4.5; VAHH 7.1 mm/s (ISO 20816 zone boundaries — VERIFY, A-127) | VAHH → trip pump, start standby (IL-08) | Inspect pump | Standby pump |
| TI-205 | Pump bearing TE-205A/B and motor winding TE-206A/B (°C) | RTD (vendor-fitted) | — (monitoring) | BPCS alarm/trip | TAH 90 / TAHH 105 °C bearing; motor TAHH per insulation class (VERIFY) | TAHH → trip pump, start standby (IL-08) | Inspect bearing / cooling | Standby pump |
| PI-201 | Pump suction PT-201A/B; discharge PT-202 | Pressure transmitters | — (monitoring) | BPCS alarm/trip | Base PALL 15 bar(a) (vessel isolation closed); Alt PALL 0.4 bar(a) (p_v + 1.3 × NPSH3); PT-202 PAH 1.25 × shut-off | PALL suction → trip pump (IL-07) | Check XV-1x2, strainer | Pump stopped |
| PDI-201 | Strainer ΔP PDT-201A/B | DP transmitter | — | BPCS alarm | PDAH 0.25 bar; PDAHH 0.50 bar | PDAHH → change over to standby pump (IL-08) | Clean basket | Standby pump |
| PDI-202 | HX-D storage-side ΔP PDT-201 (fouling) | DP transmitter | — | BPCS alarm + trend | PDAH 1.5 × design flow-corrected | — | Plan cleaning | — |
| TI-101 | Charge inlet temperature TT-101 | RTD | XV-102 divert (on-spec → hot header; off-spec → cold header) | BPCS on/off with hysteresis | TAHH 215 °C (base: T_sat(cushion) 220 − 5 K) / 315 °C (Alt-1) / 320 °C (Alt-2) | TAHH → close XV-101/103 (IL-05) | Check heat-source outlet | Off-spec heat not admitted to hot zone |
| TI-103 | Charge return temperature TT-103 (cold-port break-through) | RTD | Charge termination (SOC max) | BPCS sequence | TAH T_cold + 20 K | — | — | HOLD |
| TI-101P | Vessel/bed temperature profiles TT-101A1…D6 (base), TT-211A1…C10 (Alt-1), TT-311A1…D6 (Alt-2) | Multipoint thermocouples | SOC/E_use calculation; thermocline position; vessel selection | BPCS calculation block | TAHH top 215 °C (base) / 315 °C (Alt) (2oo3 vote, SIS candidate SIF-4); inversion alarm (T lower node > upper + 2 K); Alt-1 radial spread > 15 K (channelling, OI-35) | TAHH → close XV-101/103 (IL-05) | Check profile | Charge stopped |
| TI-201 | HX-D storage in/out TT-201/TT-202; user return TT-301 | RTDs | QI-301 duty, performance monitoring | BPCS calculation | TAH-202 T_cold,set + 10 K (stratification degradation); TAH-301 155 °C (low user load) | — | Reduce speed / check user | — |
| FI-301 | User flow FT-301; duty QI-301 | Magnetic/vortex; calculated duty | — | BPCS calculation | FALL 2.0 kg/s with P-201 running (no heat sink) | FALL-301 → stop discharge (IL-10) | Contact user plant | Discharge stopped; PSV-301 protects blocked-in user side |
| TIC-701 | Vent condenser outlet TT-701 | RTD | — (coolant is process slip-stream) | BPCS alarm | TAH base 175 °C / Alt-1 190 °C (condenser ineffective) | — | Check coolant valve, condensate return | — |
| AI-701 | Water chemistry AT-701 (O₂, conductivity, pH) | Analysers at SC-701 | — | BPCS alarm | AAH at limits | — | Check N₂ purity (AT-601), make-up quality (AT-704) | — |
| AI-601 | N₂ purity AT-601; N₂ use FQI-601 | Analyser; totaliser | — | BPCS alarm | AAH-601 0.5 % O₂; FQAH-601 > 150 % of expected daily use (leak) | AAH-601 → block PV-601A? no — alarm only (cushion O₂ ingress risk) | Switch to cylinder backup | — |
| LIC-704 | Make-up tank T-704 level LT-704; quality AT-704; temperature TT-704; totaliser FQI-704 | DP/radar; conductivity | Tank refill valve (manual/plant supply) | BPCS on/off | LAL 20 %; AAH-704 conductivity limit | AAH-704 → block P-704 (IL-11) | Refill / check treatment | Make-up blocked |
| TIC-HT | Heat-tracing circuit temperatures HT-701…704 (base dead legs); TT-HT1…4 (Alt) | TC per circuit | Tracing power | Tracing controller (thermostatic), BPCS monitors | TAL base 3 °C, Alt 15 °C; TALL Alt 12 °C (pumpability 11 °C, SRC-03); circuit fault alarm | TALL (Alt) on a line → inhibit pump start on that circuit (IL-13) | Check breaker/circuit | Pumps inhibited; drain-back if outage > 48 h (CALC-08) |
| TIC-FND | Foundation/soil interface TT-FND1 (Alt-1/Alt-2) | TC array in foundation | Foundation cooling fans FC-201/FC-301 | BPCS on/off | TAH 85 °C; TAHH 95 °C | TAHH → inhibit charging (IL-14) | Check fans/ducts | Charging inhibited |
| ZS-XV | Valve position XV-101/102/103, XV-1A1…XV-1D2; HV-201 bypass locked-closed position switch | Limit switches ZSO/ZSC | — | BPCS discordance logic | ZDA discordance after 30 s | Discordance on XV-101/103 → charge sequence abort (IL-15) | Check actuator | Sequence abort to HOLD |
| ESD-1 | ESD push-buttons (CCR + field), plant power loss, fire alarm | Hard-wired, independent of BPCS (candidate) | All XV/PV, pumps | Hard-wired / independent logic solver (candidate — no SIL assigned) | — | Overrides BPCS | Follow ESD procedure | SAFE STATE: vessels isolated, pressurised, no flow; PSVs as last line |

Table: Table E.1 — Loop register fields not shown in Table 9.1 (01_registers/Loop_Register.csv).

## E.2 Alarm and interlock register

| Tag | Priority | Set point | Deadband | Delay | Cause | Consequence | Operator action | Interlock | Suppression | Case |
|--------|------|----------|-----|----|------------|------------|------------|--------|----------|----|
| TAHH-101 | 1-Critical | 215 °C base / 315 °C Alt-1 / 320 °C Alt-2 (TT-101) | 2 K | 5 s | Heat-source outlet over-temperature | Hot zone approaches T_sat(cushion) → flashing (base) / oil degradation (Alt) | Check heat source; confirm XV-101 closed | IL-05 close XV-101/103 | Suppressed in HOLD/DISCHARGING (XV-101 closed) | All |
| TAL-101 | 3-Medium | 205 °C base (T_hot,set − 5 K) | 2 K | 30 s | Off-spec charge supply | Degrades stratification | None (auto divert) | XV-102 to DIVERT | Active only in CHARGING | All |
| TAHH-101P | 1-Critical | Top TT 215 °C base / 315 °C Alt (2oo3 top nodes) | 2 K | 5 s | Overtemperature in storage top | Flashing/overpressure (base); oil above bulk limit 345 °C margin (Alt) | Stop charge; investigate | IL-05 | Never suppressed | All |
| TAH-101P | 3-Medium | Profile inversion (lower node > upper + 2 K) / Alt-1 radial spread > 15 K | 1 K | 300 s | Mixing, diffuser fault, channelling (OI-35) | Lower f_use | Check diffusers / reduce flow | — | Suppressed in FIRST FILL | All |
| TAH-103 | 4-Low | T_cold + 20 K (TT-103) | 2 K | 60 s | Thermocline at bottom port (store full) | Hot water returned to source | Confirm charge end | Charge sequence → HOLD | Active only in CHARGING | All |
| FAH-101 | 3-Medium | 11.4 kg/s (1.25 × design) | 0.3 kg/s | 10 s | Field pump over-delivery | Line velocity > limits | Reduce interface SP | — | Active in CHARGING | All |
| FAL-101 | 3-Medium | 2.0 kg/s | 0.2 kg/s | 120 s | Loss of charge flow (cloud, field trip — SC-08) | Charge incomplete | Check heat source | Sequence → HOLD after 15 min | Active in CHARGING | All |
| PAHH-601 | 1-Critical | 24.5 bar(a) (PT-601 + PT-101A–D 2oo4) | 0.2 bar | 2 s | N₂ PCV failure, overheating, blocked vent | Approach PSV set 26.0 bar(a) | Check PK-601, E-701, PV-601B | IL-03 close PV-601A, XV-101 | Never suppressed | Base |
| PAH-601 | 2-High | 24.0 bar(a) | 0.2 bar | 10 s | Vent not keeping up | Pressure rising toward trip | Check PV-601B / E-701 | — | — | Base |
| PAL-601 | 2-High | 22.4 bar(a) | 0.2 bar | 10 s | N₂ supply failure, leak | Subcooling margin shrinking (p_sat 210 °C = 19.1 bar) | Check PK-601, FQI-601 | — | — | Base |
| PALL-601 | 1-Critical | 21.0 bar(a) | 0.2 bar | 5 s | Loss of cushion | Flashing risk in hot zone / hot leg | Stop charging; keep discharging to cool hot zone | IL-04 close XV-101/103 | Never suppressed | Base |
| PAH/PAL-201 | 3-Medium | +6.5 / +1.0 kPa(g) (PT-201 Alt-1, PT-302 Alt-2) | 0.3 kPa | 30 s | Blanket regulator fault | PVRV lifts / air ingress | Check PCV-601, N₂ | — | — | Alt-1/Alt-2 |
| LAHH-101A…D | 1-Critical | 96.5 % (LSHH-101x, independent) | 0.5 % | 5 s | Overfill / loss of ullage (min 5 %) | Hydraulic overpressure on heating (liquid-full) | Confirm charge stopped, make-up stopped | IL-01 close XV-101/103, stop P-704 | Never suppressed | Base |
| LAH-101A…D | 2-High | 95 % (LT-101x) | 0.5 % | 30 s | High inventory | Approaching overfill | Stop make-up; check SOC | — | Suppressed in FIRST FILL (fill sequence manages level) | Base |
| LAL-101A…D | 2-High | 85 % | 0.5 % | 60 s | Inventory loss (leak, PSV pass, vent) | Cushion expands, N₂ use rises | Check leaks, FQI-601 | — | Suppressed in DRAIN-DOWN | Base |
| LALL-101A…D | 1-Critical | 82 % (LSLL-101x, independent) | 0.5 % | 5 s | Major leak | Loss of containment; pump runs vessel down | Isolate vessel; leak response | IL-02 trip P-201A/B, close XV-1x1/x2 of affected vessel | Suppressed in DRAIN-DOWN (bypass with permit) | Base |
| LALL-302 | 1-Critical | TK-302 low-low (pump NPSH) | 2 % | 5 s | Oil loss | P-201 cavitation | Leak response | IL-12 trip P-201A/B | — | Alt-2 |
| LAH/LAL-201 | 3-Medium | Alt-1 oil level ±10 % of normal swing; Alt-2 TK-302 swing limits | 1 % | 60 s | Expansion/leak | Overflow / loss of NPSH | Check | — | — | Alt-1/Alt-2 |
| TAL-302 | 2-High | 180 °C (TT-302) | 1 K | 5 s | Low SOC, HX fouling, high user load | Off-spec delivery (SC-09) | Check SOC; start user backup | — | Active in DISCHARGING | All |
| TALL-302 | 2-High | 175 °C | 1 K | 60 s | Storage depleted / control failure | Off-spec product | Confirm discharge stop | IL-09 stop discharge, signal user backup | Active in DISCHARGING | All |
| TAH-302 | 3-Medium | 190 °C | 1 K | 30 s | TIC-302 failure / low user flow | User overheating | Check TIC-302 | — | Active in DISCHARGING | All |
| FALL-301 | 2-High | 2.0 kg/s with pump running | 0.2 kg/s | 10 s | User loop stopped | No heat sink; user side blocked-in heating | Contact user | IL-10 stop discharge | Active in DISCHARGING | All |
| FAL-201 | 3-Medium | Base 2.3 kg/s; Alt-1/Alt-2 1.9 kg/s (0.30 × design flow, FT-201; P16 INC-03) | 0.2 kg/s | 5 s | Low pump flow (turndown) | Pump below min stable flow | None (FV-401 opens) | FIC-401 opens FV-401 | Active when pump running | All |
| FALL-201 | 2-High | Base 1.9 kg/s; Alt-1/Alt-2 1.5 kg/s, for 10 s (P23: Base raised from 1.5 so 20 % demand with FV-401 failed closed is detected) | 0.1 kg/s | 10 s | Dead-head / NRV stuck / XV closed / FV-401 failed closed at low demand | Pump overheating | Check line-up | IL-07 trip running pump | Active when pump running (masked 30 s at start) | All |
| PALL-201A/B | 2-High | Base 15 bar(a); Alt 0.4 bar(a) | 0.2 bar / 0.05 bar | 3 s | Suction blocked / vessel port closed | Cavitation | Check XV-1x2, strainer | IL-07 trip pump | Masked when pump stopped | All |
| PAH-202 | 3-Medium | 1.25 × shut-off head | — | 5 s | Blocked discharge | Dead-head | Check XV, NRV | — | Masked when pump stopped | All |
| PDAH-201A/B | 3-Medium | 0.25 bar | 0.02 bar | 60 s | Strainer fouling | NPSH loss (critical Alt-1) | Plan basket cleaning | — | Masked when pump stopped | All |
| PDAHH-201A/B | 2-High | 0.50 bar | 0.02 bar | 10 s | Strainer blocked | Cavitation | Clean strainer | IL-08 change over to standby | Masked when pump stopped | All |
| PDAH-201 | 4-Low | 1.5 × design HX ΔP (flow-corrected) | — | 600 s | HX-D fouling | Duty loss, higher head | Plan cleaning | — | Active in DISCHARGING | All |
| VAH-201A/B | 3-Medium | 4.5 mm/s RMS | 0.3 | 30 s | Bearing wear, cavitation | Pump damage | Inspect | — | Masked when pump stopped | All |
| VAHH-201A/B | 2-High | 7.1 mm/s RMS | 0.3 | 5 s | Severe vibration | Seal/bearing failure, leak | Inspect | IL-08 trip + standby start | Masked when pump stopped | All |
| TAHH-205/206 | 2-High | Bearing 105 °C; motor per insulation class | 2 K | 5 s | Bearing/motor overheating | Pump/motor damage | Inspect | IL-08 trip + standby start | Masked when pump stopped | All |
| YA-201A/B | 2-High | Pump trip / VFD fault | — | 0 s | Electrical trip | Discharge interruption | Reset after check | IL-08 standby start within 10 s | — | All |
| ZSO-HV-201 | 3-Medium | HV-201 (E-201 bypass, locked closed) not closed | — | 5 s | Bypass left open after maintenance | Storage water bypasses HX-D → hot water into cold zone (stratification loss) | Close and lock HV-201 | — | Masked with maintenance permit | Base |
| ZDA-XV | 2-High | Position discordance > 30 s | — | 30 s | Valve stuck / actuator failure | Sequence cannot complete; failed isolation | Local check | IL-15 sequence abort → HOLD | Masked during maintenance bypass (permit) | All |
| TAH-701 | 3-Medium | 175 °C base / 190 °C Alt-1 (TT-701) | 2 K | 60 s | Vent condenser ineffective | Steam/oil vapour vented (water/oil loss, flammable vapour Alt-1) | Check coolant, condensate | — | Active in CHARGING | Base/Alt-1 |
| LSH-701 | 2-High | KO pot V-701 high | — | 10 s | Condensate not draining | Liquid carry-over to flame arrester | Drain V-701 | — | — | Alt-1 |
| AAH-701 | 3-Medium | O₂ 0.1 mg/kg; conductivity 30 µS/cm (illustrative, VERIFY P13) | 5 % | 300 s | Air ingress / poor make-up | Corrosion | Check AT-601, AT-704 | — | — | Base |
| AAH-601 | 3-Medium | O₂ in N₂ > 0.5 % | 0.1 % | 60 s | PSA fault | O₂ ingress to cushion | Switch N₂ source | — | — | Base |
| FQAH-601 | 4-Low | Daily N₂ > 150 % of expected (≈ 110 kg) | — | end of day | Gas leak | N₂ cost, cushion loss | Leak survey | — | Evaluated at cycle end | Base |
| LAL-704 / AAH-704 | 3-Medium | T-704 20 %; conductivity limit | 2 % | 60 s | Make-up supply / quality | Cannot replace losses | Refill / check treatment | IL-11 block P-704 on AAH | — | Base |
| TAL-HT | 3-Medium | Base dead legs 3 °C; Alt 15 °C | 1 K | 300 s | Tracing failure + cold ambient | Freeze (base dead legs) / unpumpable oil (Alt) | Check circuit | — | Active when ambient < 10 °C | All |
| TALL-HT | 2-High | Alt 12 °C (pumpability 11 °C) | 1 K | 60 s | Tracing failure | Pump damage on start | Drain-back if outage > 48 h | IL-13 inhibit pump start | — | Alt-1/Alt-2 |
| XA-HT | 3-Medium | Tracing circuit fault (ground fault/open) | — | 10 s | Electrical fault | Loss of tracing | Repair | — | — | All |
| TAH-FND | 2-High | 85 °C | 2 K | 600 s | Foundation cooling insufficient | Soil drying, settlement (R-19) | Check fans | — | — | Alt-1/Alt-2 |
| TAHH-FND | 2-High | 95 °C | 2 K | 600 s | Foundation cooling failure | Structural damage | Investigate | IL-14 inhibit charging | — | Alt-1/Alt-2 |
| XA-COM | 1-Critical | Communications loss controller ↔ remote I/O or HMI > 2 s; heat-source interface link > 10 s | — | 2 s / 10 s | Network/IO failure | Loss of view/control | Go to local panel | IL-16: I/O failsafe → final elements to fail position; interface SP → 0 | Never suppressed | All |
| XA-PWR | 1-Critical | UPS on battery / mains loss | — | 0 s | Power failure | Pumps stop; actuators to fail position | Follow power-loss procedure | IL-17 (ESD-1 equivalent on loss of motive power) | Never suppressed | All |
| XA-SEN | 2-High | Bad PV: out of range (< 3.8 or > 20.5 mA), frozen (no change > 2 % in 30 min while process moving), drift (\|PV − redundant/estimate\| > 3 σ) | — | per check | Sensor failure | Wrong control action | Replace/repair; loop to MANUAL | Loop to MANUAL with last good output; inhibit auto-start depending on it | — | All |
| PSV-LIFT | 2-High | PSV-101A–D / PSV-301 / PSV-601 lift (no sensor — inferred from PAHH + LAL trend) | — | — | Overpressure | Loss of inventory to atmosphere | Investigate | Mechanical safeguard (independent of BPCS) | — | Base |

Table: Table E.2 — Alarm and interlock register, all 50 alarms (01_registers/Alarm_Interlock_Register.csv).

# Appendix F — Assumptions cited in this report

Table F.1 lists every assumption ID cited in the text, with its value from 01_registers/Assumptions.csv. All are [ASSUMED-ILLUSTRATIVE] unless the register states otherwise.


| ID | Description | Value | Unit |
|------|--------------------------------------------------|--------------------|--------|
| A-017 | Design life (DBP-22) | 25 | yr |
| A-035r | Thermocline bed porosity (supersedes A-035 = 0.30) | 0.25 (range 0.22–0.30) | – |
| A-043 | Cladding emissivity (aluminium, weathered) | 0.15 (range 0.05–0.3); galvanised 0.3 | – |
| A-045 | Commercial steel pipe roughness | 4.5e-5 | m |
| A-049 | Discharge-path thermal efficiency η_dis (storage outlet → S-302) | 0.98 | – |
| A-050 | Design margin on active inventory | 5 | % of M_act / V_bed / V_storage |
| A-051 | Usable fraction, base multi-vessel stratified water | 0.90 (0.80–0.95) | – |
| A-052 | Diffuser dead-zone fraction of vessel water | 5 | % |
| A-053 | Subcooling margin ΔT_sub (base); minimum ullage 5 % of gross at all-hot (base) / 0.5 m (Alt-1) | 10 K; 5 %; 0.5 m | K; %; m |
| A-054 | External loop inventory (piping + HX), each case | 3.0 | m³ |
| A-055 | Design temperature margin | base +20 K (230 °C); Alt +30 K (330 °C) | K |
| A-057 | Base vessel constraints: D ≤ 4.0 m (road transport), H ≤ 18 m, 2.5 ≤ H/D ≤ 4.5; 1.5 m clearance | — | m |
| A-058 | Weld joint efficiency | 0.85 (spot RT) | – |
| A-059 | Corrosion allowance | base 1.5 mm; oil service 1.0 mm | mm |
| A-061 | Thermocline usable fraction applied to T66/quartzite | 0.69 (0.60–0.80) | – |
| A-064 | Allowable soil bearing; steel/floor allowance | 200; +5 | kPa |
| A-067 | N₂ blanket pressure; P/V relief | +5; +7.5/−0.5 | kPa(g) |
| A-068 | Usable fraction, concrete store | 0.75 (0.60–0.85) | – |
| A-071 | Concrete module envelope | 12.0 × 2.4 × 2.4 | m |
| A-077 | Max soil/foundation interface temperature before active foundation cooling | 90 | °C |
| A-078 | Thermal-bridge allowance on body loss | Base 15 %; Alt-1 10 %; Alt-2 10 % | % |
| A-084 | Oil-line maintain temperature and tracing safety factor | 20 °C; ×1.2 | °C; – |
| A-085 | Freeze tracing on water dead legs/instrument legs only | — | — |
| A-086 | Hydraulic layout: line lengths, elevations, fitting counts; S-102 interface pressure 5 bar(g) for Alt-1 return | see Line_List.csv | m; bar(g) |
| A-087 | Max-flow design margin | 1.25 × normal | – |
| A-090 | TDH margin at rated (max) flow | +10 | % |
| A-091 | Entrance / exit loss coefficients | 0.5 / 1.0 | – |
| A-092 | Diffuser/distributor loss | K = 2.0 on nozzle velocity | – |
| A-093 | Suction strainer ΔP clean at normal flow (∝Q²) | 0.10 | bar |
| A-094 | Pump efficiency; motor efficiency; sizing margin on shaft power | 0.60; 0.90; 1.15 | – |
| A-099 | Motor ratings from the IEC standard series | 0.37…75 kW | kW |
| A-100 | Pump sparing | 2 × 100 % | – |
| A-101 | VFD efficiency; illustrative pump curve H₀ = 1.25 H_r, parabolic η(Q) | 0.95 | – |
| A-102 | Minimum continuous stable flow | ≈30 % of BEP | – |
| A-103 | User-side HTHW pressure; HX-D user-side ΔP | 15 bar(a); 0.30 bar | – |
| A-104 | HX-D casing loss during discharge | 2 kW base; 3 kW Alt (1–5 kW) | W |
| A-106 | Daily schedule D1/C/H1/D2/H2 (from 06:00) | 2/7/1/6/8 | h |
| A-108 | Internal solid–HTF end approach δ | Alt-1 3 K (≥1.7 K needed, CALC-10 §3); Alt-2 10 K | K |
| A-111 | Drains: base sampling; oil degradation make-up | 10 kg/cycle; 1 %/yr (0.5–5) | kg; %/yr |
| A-115 | HX-D area margin | 15 | % |
| A-116 | Fouling resistance, treated water and T66 | 0.0002 | m²K/W |
| A-119 | HX ΔP budgets: storage side (= A-088) / user side | 50 / 50 | kPa |
| A-127 | Vibration alarm/trip; water-chemistry limits | 4.5/7.1 mm/s RMS; O₂ 0.1 mg/kg, conductivity 30 µS/cm | — |
| A-132 | Controls, instruments, HMI, UPS losses and panel cooling load | 1.5 (0.8–3.0) | kW continuous |
| A-135 | Actuators pneumatic spring-return; IA bleed per modulating positioner; stroke volume; leakage | 0.3 Nm³/h; 10 L × 2/day; +20 % | — |

Table: Table F.1 — Assumptions cited.

# Appendix G — Reproduction

From `05_matlab/` in GNU Octave 8.4 or MATLAB R2020b+: `START_HERE` (adds paths and runs Case A), `results = main('A')` (or 'B', 'C', 'D'), `run_tests('all')`. Each run writes `outputs/<stamp>_<case>_<hash>/` with tables, datasheets, plot data, `results.json`, `manifest.json` and `run.log`. The independent checks are `python3 06_tests/independent/indep_caseA.py` and `indep_p22b.py` (CoolProp 8). This report is rebuilt with `python3 07_report/src/make_figures.py && python3 07_report/src/build_report.py && python3 07_report/src/crosscheck_numbers.py` (pandoc 3.1, LibreOffice, Graphviz, mermaid-cli).
