# CALC-10 — Stream Tables and Cycle Balances (Mass, Energy, Entropy, Exergy)

**Project:** ENERGY-025 · **Phase:** P10 · **Status:** DRAFT for review · **Basis:** Design_Basis_v1 (DB-2, provisional), CALC-07/08/09 results, Line_List.csv · **Engine:** `calc10_engine.py` + `calc10_props.py` (model), `calc10_run.py` (balances), `calc10_report.py` (tables, figures), `calc10_md.py` (this file). Python stands in for the hand calculation and the later MATLAB `material_balance.m`, `energy_balance.m` and `entropy_exergy.m`. Nothing here has been run in MATLAB.

**Provenance labels:** [SOURCED] property data with source ID · [CALCULATED] model output · [ASSUMED-ILLUSTRATIVE] values with an A-number. Every number in this file is a screening-level result for an illustrative design basis. Nothing here is plant or vendor data.

## 1 Scope, boundary and control volumes

The boundary is the one in `04_drawings/Boundary_Diagram` (heat-source interface S-101/S-102 → storage → HX-D → user interface S-301/S-302). The base case and both alternatives use **identical boundaries, product and schedule**: 2.000 MW_th delivered to pressurised hot water, 140 → 180 °C, for 8 h a day (16.000 MWh_th/day). Four control volumes are used:

| CV | Contents | Boundary temperature for heat | Used for |
|---|---|---|---|
| CV-T Storage | Vessel(s) / bed / concrete modules, gas space, TK-302 (Alt-2), insulation | outer insulation surface → ambient T_amb = 27 °C (DBP-28) | per-tank mass, energy, entropy closure |
| CV-L Lines + pumps | Line_List lines of the charge and discharge circuits, P-201, P-101 (Alt-1), drives | ambient | piping loss, friction, pump/drive dissipation |
| CV-X HX-D | storage side + user side + casing | ambient | finite-ΔT destruction |
| CV-V Vent valve | throttling of the vented gas from tank pressure to P₀ | adiabatic | vent throttling destruction |
| Overall | CV-T + CV-L + CV-X + CV-V | ambient | plant balances, KPIs |

**Stream IDs** (Stream_Register.csv) — every stream crossing the boundary or connecting major equipment:

| ID | Stream | Base | Alt-1 | Alt-2 |
|---|---|---|---|---|
| S-101 / S-102 | Charge supply / return at the heat-source interface | water 210 °C / ≈149 °C | T66 300 °C / ≈165 °C | T66 310 °C / ≈170 °C |
| S-103 / S-104 | Charge flow entering / leaving the store | water | T66 | T66 (tube register) |
| S-201 / S-202 | Hot medium to HX-D / cooled medium back to the store (after P-201) | water | T66 | T66 |
| S-301 / S-302 | User return / product (HTHW, 15 bar(a), A-103) | water 140 / 180 °C | same | same |
| R-401 | Min-flow recirculation | 0 at rated duty | 0 | 0 |
| E-501 / E-502 | Pump electricity / heat-tracing electricity | P-201 | P-201 + P-101 | P-201 |
| U-601 | N₂ to the gas space | cushion, 23.2 bar(a) | blanket, +5 kPa(g) | TK-302 blanket |
| L-701a…d | Heat to ambient: vessel, piping, HX-D casing, motors/VFDs | ✓ | ✓ | ✓ |
| V-702 | Vent gas after the vent valve (N₂ + vapour) | N₂ + steam | N₂ + T66 vapour | N₂ + T66 vapour (trace) |
| W-703 / M-704 | Drain (sampling, degraded medium) / medium make-up | water | T66 | T66 |

Not present in this design: wastewater other than W-703 sampling, off-gas other than V-702, recycle other than R-401, and solid residues in normal operation. Maintenance waste (strainer debris, spent filter elements, insulation/cladding repairs, filler fines in Alt-1) is **not quantified** (no data); it goes to P13 as a qualitative item (OI-37).

## 2 Model and method

**2.1 Daily cycle** [ASSUMED-ILLUSTRATIVE, Operating_Scenarios.md]: t = 0 at 06:00. D1 discharge 06–08 (2 h) · C charge 08–15 (7 h, DBP-06) · H1 hold 15–16 · D2 discharge 16–22 (6 h) · H2 hold 22–06 (8 h). The scenarios in the stream tables are: **charge = C, hold = H2, discharge = D2**. The daily cycle is the sum of all five periods.

**2.2 Storage model.** Each store is two well-mixed zones (hot and cold) with temperature-dependent properties. Base: real water masses move between the zones (direct charging). Alt-1/Alt-2: the storage material (filler + pore oil; concrete + steel + oil hold-up) is a composite with h_m(T) = Σwᵢhᵢ(T). The oil passes through it, and material is converted between the zones at the rate fixed by the oil energy flow. The material formed is at the inflow temperature minus an internal approach δ: **δ = 3 K for Alt-1** (§3) and **δ = 10 K for Alt-2** (DBP-15, A-108). The two-zone model has ideal stratification. Thermocline/stratification degradation is added separately as a parametric EQ-E05 term (§8.4); f_use from CALC-07 still governs sizing.

**2.3 Gas space.** The vessel is rigid at constant gas pressure, so dU = dH for the CV. The gas phase is in equilibrium with the liquid surface: N₂ plus saturated vapour at the gas temperature (Dalton). Base: water vapour at p_sat(T_h) under the 23.20 bar(a) cushion (CALC-07). Alt-1: T66 vapour at p_v(T_h) under the +5 kPa(g) blanket. Alt-2: TK-302 at 150 °C. Under pressure control, N₂ is admitted (U-601, dry, 25 °C) when the gas inventory must rise and vented with the current gas composition (V-702) when it must fall. Evaporation and condensation at the surface are internal. Vapour enthalpy: IAPWS-95 for water. For T66, h_v = h_l + Δh_vap, with Δh_vap ≈ 221 kJ/kg from Trouton's rule (A-112, rule of thumb, not sourced data).

**2.4 Lines, pumps, HX-D.** Line heat loss q′(T) uses the CALC-08 surface model (EQ-L01…L11) with the Line_List NPS, lengths and branch counts (225 m base, 131 m Alt-1, 135 m Alt-2) and 75 mm insulation. **Idle-line cooling:** a liquid-full idle line cools exponentially toward ambient (lumped fluid + steel). The lost heat is recovered from the flow at restart and booked in the following flow period. Pumps: Δp(ṁ) = Δp_n(ṁ/ṁ_n)² from CALC-09, P = ṁΔp/(ρη_pη_mη_VFD) with η 0.60/0.90/0.95 (A-097, A-101). All shaft work is dissipated in the fluid. Motor and VFD losses go to ambient. P-101 (Alt-1) delivers 495 kPa to S-102, which leaves as mechanical energy. HX-D: user 140 → 180 °C fixed. Storage-side outlet is fixed at 150 °C (base, Alt-2) or 160 °C (Alt-1); casing loss 2/3 kW (A-104); user-side Δp 0.3 bar (A-103).

**2.5 Liquids and pressure.** Water: IAPWS-95 at the vessel pressure (zones, loop) or at 15 bar(a) (user). Oil: incompressible, h = ∫cₚdT from T₀ plus v(p − P₀) at the boundary streams. Pressure energy at S-101/S-102 above the reference pressure is carried as mechanical (flow) work. The EQ-E02 β-term is neglected for the oil; its effect on s is below 0.1 % of ∫cₚ/T dT for Δp ≤ 5 bar.

**2.6 Numerical method.** Explicit time stepping, Δt = 60 s (1 440 steps per cycle). Zone enthalpy is updated exactly. Zone temperature comes from inverse property tables (0.02 K grid). The coupled hot-zone/gas update is solved by fixed-point iteration (tolerance 1×10⁻⁸ kg and 1×10⁻⁹ K, at most 30 iterations). The base case had **17 of 1 440 steps** at the iteration cap. These occur when the vent/admission branch switches; the state at which the gas was evaluated is then kept, so mass stays exact and the energy error is negligible (§6). The **cyclic steady state** is solved by fixed-point iteration on the charge flow (secant-type update from the hot-inventory mismatch) and repeated cycles until |ΔM_h|/M < 10⁻⁸, |ΔT| < 10⁻⁵ K and the make-up rate is converged. The start inventory is then shifted so that the minimum hot inventory equals the reserve ½(1 − f_use)M (+ ½ dead zone for the base). **Convergence is a numerical result, not evidence of physical validity** (Project §17).

**2.7 Sign conventions and closure definitions.** Q̇ is positive into the CV; Ẇ is positive when done by the CV (A§8.15, EQ-A8.15). Entropy: Ṡ_gen = ΔS_cv + ΣṠ_out − ΣṠ_in − ΣQ/T_b ≥ 0 (EQ-A5.4, EQ-E01). Exergy: Ė_D = T₀Ṡ_gen (Gouy–Stodola). Dead state **T₀ = 298.15 K, P₀ = 101.325 kPa** (DBP-31). Each substance is referred to its own pure dead state: liquid water, liquid T66, solids, pure N₂ at T₀, P₀. Mass closure εₘ = 100(Σṁ_in − Σṁ_out − dM/dt)/max(Σṁ_in, ε_floor) (EQ-A7.12), with ε_floor = 1 kg per period (A-114, DR-10). Energy residual = ΣE_in − ΣE_out − ΔE_cv.

**2.8 New assumptions (registered A-103…A-114)**

| ID | Assumption | Value | Label |
|---|---|---|---|
| A-103 | User-side HTHW pressure; HX-D user-side ΔP | 15 bar(a); 0.30 bar | [ASSUMED-ILLUSTRATIVE] |
| A-104 | HX-D casing loss during discharge | 2 kW base; 3 kW Alt (range 1–5 kW; P11) | [ASSUMED-ILLUSTRATIVE] |
| A-105 | Zone loss split: shell ∝ zone capacity fraction; top head/roof hot; bottom head/floor cold (Alt-2 ends ½/½) | — | [ASSUMED-ILLUSTRATIVE] |
| A-106 | Daily schedule D1/C/H1/D2/H2 | 2/7/1/6/8 h | [ASSUMED-ILLUSTRATIVE] |
| A-107 | Gas-space temperature | T_h (base, Alt-1); 150 °C TK-302 (Alt-2) | [ASSUMED-ILLUSTRATIVE] |
| A-108 | Internal solid–HTF approach δ | Alt-1 3 K (§3); Alt-2 10 K | [ASSUMED-ILLUSTRATIVE] |
| A-109 | Alt-2 charge outlet = T_c + δ; discharge inlet 150 °C (HX-D outlet) | 170 °C / 150 °C | [ASSUMED-ILLUSTRATIVE] |
| A-110 | Make-up temperature | 25 °C | [ASSUMED-ILLUSTRATIVE] |
| A-111 | Drains: base sampling 10 kg/cycle; oil degradation make-up 1 %/yr of inventory | range 0.5–5 %/yr | [ASSUMED-ILLUSTRATIVE] |
| A-112 | T66 enthalpy of vaporisation (Trouton's rule, 88 J/mol·K × T_b) | ≈221 kJ/kg | [ASSUMED-ILLUSTRATIVE] |
| A-113 | EQ-E05 add-on: fraction of the transition zone fully mixed per cycle | f_mix = 1.0 (range 0.25–1.0) | [ASSUMED-ILLUSTRATIVE] |
| A-114 | ε_floor in EQ-A7.12 | 1 kg per period | [ASSUMED-ILLUSTRATIVE] |

## 3 Second-law feasibility of the solid–HTF exchange (pinch check)

A two-zone thermocline with **zero** end approach is only possible if the oil and the bed have the same cₚ(T) shape. They do not: T66 cₚ rises 26 % from 160 to 300 °C (SRC-03), while the quartzite-dominated composite rises about 14 %. The composite-curve check (oil vs. material, counterflow, 2 001 points) gives the minimum internal temperature difference:

| Case | End approach δ (K) | Charge: min(T_oil − T_mat) (K) | Discharge: min(T_mat − T_oil) (K) at T_oil (°C) | Feasible |
|---|---|---|---|---|
| Alt-1 | 0 K | 0.00 | -1.72 at 229.6 | **no — S_gen < 0** |
| Alt-1 | 1 K | 1.00 | -0.69 at 229.0 | **no — S_gen < 0** |
| Alt-1 | 2 K | 2.00 | 0.33 at 228.5 | yes |
| Alt-1 | 3 K | 3.00 | 1.35 at 228.0 | yes |
| Alt-1 | 5 K | 5.00 | 3.40 at 227.0 | yes |
| Alt-2 | 10 K | 10.00 | 7.88 at 219.3 | yes |

**Result:** for Alt-1 a zero approach violates the second law in discharge (internal pinch −1.7 K near 229 °C). The minimum feasible end approach is ≈1.7 K. **δ = 3 K is adopted (A-108)**, which leaves a 1.35 K internal margin. The independent check confirms the sign with entropic mean temperatures (§11, item 11). Consequences: the Alt-1 outlet during discharge is ≈296 °C rather than 300 °C, and the cold zone settles at ≈162 °C. The real thermocline outlet profile also degrades (f_use = 0.69, CALC-07). Alt-2 with δ = 10 K is feasible: minimum internal difference 7.9 K.

## 4 Stream tables

Full tables with every Project §9 field (ID, description, phase/state, composition, ṁ, T, P, ρ, energy, entropy and exergy flow) are in `03_calcs/stream_tables/Streams_<case>_<charge|hold|discharge>.csv`. Cycle totals are in `Streams_<case>_daily_cycle.csv`. Rates are period averages. Energy and entropy flows are relative to the dead state (ṁ(h − h₀), ṁ(s − s₀)). Pressures are CALC-09 segment ΔP allocated by line length, for reporting only. The balances use h(T) at the reference pressure plus explicit flow work (§2.5).

**Table 4.1a — Base, charge scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| S-101 | liquid, subcooled 10.5 K | water (IAPWS-95) | 8.8643 | 210.00 | 2,341.2 | 853.06 | 7,028.25 | 18.2305 | 1,592.82 |
| S-103 | liquid, subcooled 10.3 K | water (IAPWS-95) | 8.8643 | 209.74 | 2,319.6 | 853.38 | 7,017.43 | 18.2086 | 1,588.55 |
| S-104 | liquid, subcooled 70.6 K | water (IAPWS-95) | 8.8643 | 149.37 | 2,319.6 | 918.64 | 4,659.96 | 12.9965 | 785.05 |
| S-102 | liquid, subcooled 70.8 K | water (IAPWS-95) | 8.8643 | 149.20 | 2,319.6 | 918.80 | 4,653.34 | 12.9808 | 783.10 |
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| V-702 | gas, y_vap = 0.822 (mole) | N₂ 72.82 kg + H₂O vapour 216.72 kg | 0.0115 | 167.09 | 101.3 | — | 23.70 | 0.0664 | 3.91 |
| M-704 | liquid | water (IAPWS-95) | 0.0026 | 25.00 | 2,319.6 | 998.05 | 0.01 | -0.0000 | 0.01 |
| W-703 | liquid | water (IAPWS-95) | 0.0001 | 149.49 | 101.3 | 918.53 | 0.06 | 0.0002 | 0.01 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 11.70 | 0.0390 | 0.08 |
| L-701b | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 17.44 | 0.0581 | 0.12 |

**Table 4.1b — Base, hold scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| U-601 | gas | N₂ | 0.0001 | 25.00 | 2,319.6 | 26.30 | -0.00 | -0.0001 | 0.03 |
| M-704 | liquid | water (IAPWS-95) | 0.0026 | 25.00 | 2,319.6 | 998.05 | 0.01 | -0.0000 | 0.01 |
| W-703 | liquid | water (IAPWS-95) | 0.0001 | 149.69 | 101.3 | 918.34 | 0.06 | 0.0002 | 0.01 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 10.73 | 0.0357 | 0.07 |

**Table 4.1c — Base, discharge scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| S-201 | liquid, subcooled 10.7 K | water (IAPWS-95) | 7.7129 | 208.91 | 2,302.9 | 854.41 | 6,077.08 | 15.7836 | 1,371.19 |
| S-202 | liquid, subcooled 70.0 K | water (IAPWS-95) | 7.7129 | 149.97 | 2,319.6 | 918.09 | 4,074.31 | 11.3548 | 688.87 |
| S-301 | liquid, subcooled 58.3 K | water (IAPWS-95) | 11.5337 | 140.00 | 1,500.0 | 926.75 | 5,593.62 | 15.8108 | 879.63 |
| S-302 | liquid, subcooled 17.3 K | water (IAPWS-95) | 11.5337 | 180.00 | 1,470.0 | 887.33 | 7,593.24 | 20.4304 | 1,501.91 |
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| U-601 | gas | N₂ | 0.0022 | 25.00 | 2,319.6 | 26.30 | -0.01 | -0.0021 | 0.62 |
| M-704 | liquid | water (IAPWS-95) | 0.0026 | 25.00 | 2,319.6 | 998.05 | 0.01 | -0.0000 | 0.01 |
| W-703 | liquid | water (IAPWS-95) | 0.0001 | 149.14 | 101.3 | 918.85 | 0.06 | 0.0002 | 0.01 |
| E-501 | electricity | — | 0 | — | — | — | 1.50 | 0.0000 | 1.50 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 12.21 | 0.0407 | 0.08 |
| L-701b | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 5.66 | 0.0189 | 0.04 |
| L-701c | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 2.00 | 0.0067 | 0.01 |
| L-701d | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 0.22 | 0.0007 | 0.00 |

**Table 4.2a — Alt-1, charge scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| S-101 | liquid (p_v = 31.0 kPa) | Therminol 66 | 7.4735 | 300.00 | 213.3 | 808.27 | 4,239.74 | 9.8128 | 1,314.05 |
| S-103 | liquid (p_v = 30.8 kPa) | Therminol 66 | 7.4735 | 299.62 | 106.3 | 808.59 | 4,231.37 | 9.7999 | 1,309.52 |
| S-104 | liquid (p_v = 0.7 kPa) | Therminol 66 | 7.4735 | 165.29 | 106.3 | 910.15 | 1,908.47 | 5.2003 | 358.02 |
| S-102 | liquid (p_v = 0.7 kPa) | Therminol 66 | 7.4735 | 165.15 | 601.3 | 910.25 | 1,910.45 | 5.1955 | 361.42 |
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| V-702 | gas, y_vap = 0.266 (mole) | N₂ 3.87 kg + T66 vapour 12.60 kg | 0.0007 | 295.80 | 101.3 | — | 0.43 | 0.0010 | 0.15 |
| M-704 | liquid | Therminol 66 | 0.0002 | 25.00 | 106.3 | 1004.34 | -0.00 | -0.0000 | -0.00 |
| W-703 | liquid | Therminol 66 | 0.0000 | 162.38 | 101.3 | 912.27 | 0.01 | 0.0000 | 0.00 |
| E-501 | electricity | — | 0 | — | — | — | 7.29 | 0.0000 | 7.29 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 8.08 | 0.0269 | 0.05 |
| L-701b | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 12.63 | 0.0421 | 0.08 |
| L-701d | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 1.06 | 0.0035 | 0.01 |

**Table 4.2b — Alt-1, hold scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| U-601 | gas | N₂ | 0.0000 | 25.00 | 106.3 | 1.20 | -0.00 | -0.0000 | 0.00 |
| M-704 | liquid | Therminol 66 | 0.0002 | 25.00 | 106.3 | 1004.34 | -0.00 | -0.0000 | -0.00 |
| W-703 | liquid | Therminol 66 | 0.0000 | 162.53 | 101.3 | 912.16 | 0.01 | 0.0000 | 0.00 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 7.32 | 0.0244 | 0.05 |

**Table 4.2c — Alt-1, discharge scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| S-201 | liquid (p_v = 26.3 kPa) | Therminol 66 | 6.5905 | 292.63 | 98.7 | 814.29 | 3,613.81 | 8.4354 | 1,098.79 |
| S-202 | liquid (p_v = 0.6 kPa) | Therminol 66 | 6.5905 | 159.92 | 106.3 | 914.05 | 1,610.13 | 4.4186 | 292.71 |
| S-301 | liquid, subcooled 58.3 K | water (IAPWS-95) | 11.5337 | 140.00 | 1,500.0 | 926.75 | 5,593.62 | 15.8108 | 879.63 |
| S-302 | liquid, subcooled 17.3 K | water (IAPWS-95) | 11.5337 | 180.00 | 1,470.0 | 887.33 | 7,593.24 | 20.4304 | 1,501.91 |
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| U-601 | gas | N₂ | 0.0001 | 25.00 | 106.3 | 1.20 | -0.00 | -0.0000 | 0.00 |
| M-704 | liquid | Therminol 66 | 0.0002 | 25.00 | 106.3 | 1004.34 | -0.00 | -0.0000 | -0.00 |
| W-703 | liquid | Therminol 66 | 0.0000 | 162.15 | 101.3 | 912.44 | 0.01 | 0.0000 | 0.00 |
| E-501 | electricity | — | 0 | — | — | — | 0.94 | 0.0000 | 0.94 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 8.47 | 0.0282 | 0.06 |
| L-701b | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 5.29 | 0.0176 | 0.04 |
| L-701c | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 3.00 | 0.0100 | 0.02 |
| L-701d | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 0.14 | 0.0005 | 0.00 |

**Table 4.3a — Alt-2, charge scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| S-101 | liquid (p_v = 38.4 kPa) | Therminol 66 | 7.0740 | 310.00 | 355.3 | 800.17 | 4,196.00 | 9.6054 | 1,332.14 |
| S-103 | liquid (p_v = 38.0 kPa) | Therminol 66 | 7.0740 | 309.55 | 336.4 | 800.53 | 4,187.22 | 9.5911 | 1,327.62 |
| S-104 | liquid (p_v = 0.8 kPa) | Therminol 66 | 7.0740 | 169.35 | 318.9 | 907.20 | 1,866.07 | 5.0576 | 358.14 |
| S-102 | liquid (p_v = 0.8 kPa) | Therminol 66 | 7.0740 | 169.11 | 300.0 | 907.37 | 1,862.62 | 5.0498 | 357.02 |
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| V-702 | gas, y_vap = 0.004 (mole) | N₂ 0.18 kg + T66 vapour 0.01 kg | 0.0000 | 150.00 | 101.3 | — | 0.00 | 0.0000 | 0.00 |
| M-704 | liquid | Therminol 66 | 0.0000 | 25.00 | 106.3 | 1004.34 | -0.00 | -0.0000 | -0.00 |
| W-703 | liquid | Therminol 66 | 0.0000 | 159.44 | 101.3 | 914.36 | 0.00 | 0.0000 | 0.00 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 7.36 | 0.0245 | 0.05 |
| L-701b | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 12.24 | 0.0408 | 0.08 |

**Table 4.3b — Alt-2, hold scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| U-601 | gas | N₂ | 0.0000 | 25.00 | 106.3 | 1.20 | -0.00 | -0.0000 | 0.00 |
| M-704 | liquid | Therminol 66 | 0.0000 | 25.00 | 106.3 | 1004.34 | -0.00 | -0.0000 | -0.00 |
| W-703 | liquid | Therminol 66 | 0.0000 | 159.63 | 101.3 | 914.24 | 0.00 | 0.0000 | 0.00 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 6.44 | 0.0215 | 0.04 |

**Table 4.3c — Alt-2, discharge scenario**

| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |
|---|---|---|---|---|---|---|---|---|---|
| S-201 | liquid (p_v = 23.9 kPa) | Therminol 66 | 6.3804 | 288.55 | 118.7 | 817.48 | 3,432.82 | 8.0498 | 1,032.76 |
| S-202 | liquid (p_v = 0.4 kPa) | Therminol 66 | 6.3804 | 149.91 | 126.3 | 920.42 | 1,429.10 | 3.9748 | 244.02 |
| S-301 | liquid, subcooled 58.3 K | water (IAPWS-95) | 11.5337 | 140.00 | 1,500.0 | 926.75 | 5,593.62 | 15.8108 | 879.63 |
| S-302 | liquid, subcooled 17.3 K | water (IAPWS-95) | 11.5337 | 180.00 | 1,470.0 | 887.33 | 7,593.24 | 20.4304 | 1,501.91 |
| R-401 | no flow at rated duty (opens at < 30 % flow) |  | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| U-601 | gas | N₂ | 0.0000 | 25.00 | 106.3 | 1.20 | -0.00 | -0.0000 | 0.00 |
| M-704 | liquid | Therminol 66 | 0.0000 | 25.00 | 106.3 | 1004.34 | -0.00 | -0.0000 | -0.00 |
| W-703 | liquid | Therminol 66 | 0.0000 | 159.21 | 101.3 | 914.50 | 0.00 | 0.0000 | 0.00 |
| E-501 | electricity | — | 0 | — | — | — | 1.07 | 0.0000 | 1.07 |
| E-502 | electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C) | — | 0 | — | — | — | 0.00 | 0.0000 | 0.00 |
| L-701a | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 7.83 | 0.0261 | 0.05 |
| L-701b | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 6.28 | 0.0209 | 0.04 |
| L-701c | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 3.00 | 0.0100 | 0.02 |
| L-701d | heat to ambient at T_b = 27 °C | — | 0 | 27.00 | — | — | 0.15 | 0.0005 | 0.00 |

**Table 4.4 — daily cycle totals (per cycle)**

| Stream | Base m (kg) | Base E (kWh) | Base X (kWh) | Alt-1 m (kg) | Alt-1 E (kWh) | Alt-1 X (kWh) | Alt-2 m (kg) | Alt-2 E (kWh) | Alt-2 X (kWh) |
|---|---|---|---|---|---|---|---|---|---|
| S-101 | 223,379.0 | 49,197.8 | 11,149.80 | 188,332.0 | 29,678.2 | 9,198.38 | 178,264.0 | 29,372.0 | 9,324.95 |
| S-103 | 223,379.0 | 49,122.0 | 11,119.80 | 188,332.0 | 29,619.6 | 9,166.66 | 178,264.0 | 29,310.5 | 9,293.33 |
| S-104 | 223,379.0 | 32,619.7 | 5,495.36 | 188,332.0 | 13,359.3 | 2,506.13 | 178,264.0 | 13,062.5 | 2,507.01 |
| S-102 | 223,379.0 | 32,573.4 | 5,481.73 | 188,332.0 | 13,373.2 | 2,529.91 | 178,264.0 | 13,038.3 | 2,499.12 |
| S-201 | 223,162.0 | 48,768.1 | 10,992.20 | 190,188.0 | 28,936.5 | 8,792.76 | 184,154.0 | 27,487.3 | 8,263.72 |
| S-202 | 223,162.0 | 32,740.9 | 5,535.08 | 190,188.0 | 12,903.2 | 2,345.22 | 184,154.0 | 11,453.5 | 1,955.16 |
| S-301 | 332,171.0 | 44,749.0 | 7,037.07 | 332,171.0 | 44,749.0 | 7,037.07 | 332,171.0 | 44,749.0 | 7,037.07 |
| S-302 | 332,171.0 | 60,745.9 | 12,015.30 | 332,171.0 | 60,745.9 | 12,015.30 | 332,171.0 | 60,745.9 | 12,015.30 |
| R-401 | 0.0 | 0.0 | 0.00 | 0.0 | 0.0 | 0.00 | 0.0 | 0.0 | 0.00 |
| U-601 | 72.8 | -0.1 | 5.60 | 3.9 | -0.0 | 0.00 | 0.2 | -0.0 | 0.00 |
| V-702 | 289.5 | 165.9 | 27.35 | 16.5 | 3.0 | 1.02 | 0.2 | 0.0 | 0.00 |
| M-704 | 226.7 | 0.1 | 0.14 | 16.0 | -0.0 | -0.00 | 0.2 | -0.0 | -0.00 |
| W-703 | 10.0 | 1.5 | 0.25 | 3.4 | 0.2 | 0.04 | 0.2 | 0.0 | 0.00 |
| E-501 | 0.0 | 12.1 | 12.14 | 0.0 | 58.6 | 58.58 | 0.0 | 8.6 | 8.60 |
| E-502 | 0.0 | 0.0 | 0.00 | 0.0 | 0.0 | 0.00 | 0.0 | 0.0 | 0.00 |
| L-701a | 0.0 | 275.1 | 1.83 | 0.0 | 189.4 | 1.26 | 0.0 | 171.2 | 1.14 |
| L-701b | 0.0 | 179.4 | 1.20 | 0.0 | 141.5 | 0.94 | 0.0 | 148.8 | 0.99 |
| L-701c | 0.0 | 16.0 | 0.11 | 0.0 | 24.0 | 0.16 | 0.0 | 24.0 | 0.16 |
| L-701d | 0.0 | 1.8 | 0.01 | 0.0 | 8.5 | 0.06 | 0.0 | 1.2 | 0.01 |

## 5 Mass balances (per tank and overall; EQ-A5.1, EQ-A7.12)

Components: base — water (liquid + vapour) and N₂. Alt — T66 (liquid in pores/register + vapour) and N₂. Solids are constant. dM/dt comes from the zone and gas states at the period ends, not from the flows.

**Base**

| Period | Σin tank (kg) | Σout tank (kg) | ΔM tank (kg) | εₘ tank (%) | εₘ medium (%) | εₘ N₂ (%) | ΔM N₂ (kg) | Σin overall (kg) | εₘ overall (%) |
|---|---|---|---|---|---|---|---|---|---|
| D1 | 56,604.32 | 56,565.45 | 38.874 | -1.8e-13 | -1.4e-13 | -1.2e-10 | 20.814 | 83,082.6 | -1.2e-13 |
| C | 223,445.29 | 223,671.62 | -226.327 | -3.1e-09 | -2.3e-09 | -1.9e-04 | -72.818 | 223,445.3 | -3.1e-09 |
| H1 | 9.69 | 0.42 | 9.276 | 1.4e-08 | 1.1e-08 | 3.2e-08 | 0.246 | 9.7 | 1.4e-08 |
| D2 | 166,702.73 | 166,600.34 | 102.398 | -1.7e-12 | -1.2e-12 | -1.5e-09 | 48.219 | 249,233.4 | -1.1e-12 |
| H2 | 79.11 | 3.33 | 75.780 | -2.0e-08 | -1.6e-08 | -1.2e-07 | 3.540 | 79.1 | -2.0e-08 |
| **Cycle** | 446,841.2 | 446,841.2 | 0.0000 | -1.6e-09 | — | -2.6e-06 | 0.0000 | 555,850 | -1.3e-09 |

**Alt-1**

| Period | Σin tank (kg) | Σout tank (kg) | ΔM tank (kg) | εₘ tank (%) | εₘ medium (%) | εₘ N₂ (%) | ΔM N₂ (kg) | Σin overall (kg) | εₘ overall (%) |
|---|---|---|---|---|---|---|---|---|---|
| D1 | 47,835.92 | 47,833.92 | 2.007 | -9.7e-15 | -6.2e-15 | 0.0e+00 | 0.957 | 83,045.1 | 3.2e-15 |
| C | 188,337.14 | 188,349.93 | -12.793 | 1.1e-14 | 3.7e-15 | 0.0e+00 | -3.871 | 188,337.1 | 1.1e-14 |
| H1 | 0.67 | 0.14 | 0.533 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 0.008 | 0.7 | 0.0e+00 |
| D2 | 142,361.28 | 142,355.30 | 5.973 | 1.8e-14 | 9.0e-15 | 0.0e+00 | 2.824 | 249,135.4 | 1.0e-14 |
| H2 | 5.41 | 1.13 | 4.280 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 0.082 | 5.4 | 0.0e+00 |
| **Cycle** | 378,540.4 | 378,540.4 | -0.0000 | 1.4e-14 | — | 0.0e+00 | -0.0000 | 520,524 | 2.1e-14 |

**Alt-2**

| Period | Σin tank (kg) | Σout tank (kg) | ΔM tank (kg) | εₘ tank (%) | εₘ medium (%) | εₘ N₂ (%) | ΔM N₂ (kg) | Σin overall (kg) | εₘ overall (%) |
|---|---|---|---|---|---|---|---|---|---|
| D1 | 46,336.83 | 46,336.78 | 0.045 | -3.9e-15 | -1.0e-14 | 0.0e+00 | 0.044 | 83,042.9 | -2.2e-15 |
| C | 178,263.82 | 178,264.01 | -0.181 | 6.8e-16 | 6.6e-15 | 0.0e+00 | -0.177 | 178,263.8 | 6.8e-16 |
| H1 | 0.01 | 0.01 | 0.000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 0.000 | 0.0 | 0.0e+00 |
| D2 | 137,816.97 | 137,816.83 | 0.134 | -3.4e-15 | -1.0e-14 | 0.0e+00 | 0.132 | 249,128.7 | -1.9e-15 |
| H2 | 0.07 | 0.06 | 0.003 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 0.001 | 0.1 | 0.0e+00 |
| **Cycle** | 362,417.7 | 362,417.7 | -0.0000 | -3.3e-15 | — | 0.0e+00 | -0.0000 | 510,436 | -2.4e-15 |

**Interpretation.** All |εₘ| values are ≤ 2×10⁻⁴ % and meet the Model_Formulation criterion |εₘ| ≤ 0.01 %. Two notes:
1. For the oil cases, closure is close to exact by construction: the oil inventory is a bookkeeping counter of make-up, drain and evaporation. For the base case, the water closure is a real test. It tests the evaporation, vent and make-up bookkeeping against the zone and gas states. An earlier engine version failed this test (1.3 kg/cycle water and 2.4 kg/cycle N₂ unaccounted, from an inconsistent gas-state iteration). That was fixed before these results; see the Change_Log.
2. The cycle ΔM is not exactly zero because the periodic solution is converged to 10⁻⁸ relative, not to machine precision.

**Component flows per cycle (design case)**

| Item | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| N₂ admitted = vented (kg/cycle) | 72.8 | 3.87 | 0.177 |
| Vapour vented (kg/cycle) | 216.7 steam | 12.60 T66 | 0.0059 T66 |
| Medium make-up M-704 (kg/cycle) | 226.7 | 16.00 | 0.198 |
| Drain W-703 (kg/cycle) | 10.0 | 3.40 | 0.192 |
| Annual make-up at 300 cycles (t/yr) | 68.0 treated water | 4.80 T66 | 0.059 T66 |
| Annual N₂ (t/yr) | 21.8 at 23 bar | 1.16 | 0.053 |

## 6 Energy balances (EQ-A8.15)

**Base — per period (kWh)**

| Period | Tank: ΣE_in | ΣE_out (incl. loss) | ΔE_cv | residual | Overall: ΣE_in | ΣE_out | residual |
|---|---|---|---|---|---|---|---|
| D1 | 9,945.9 | 13,988.0 | -4,042.15 | 3.0e-09 | 13,613.0 | 17,655.1 | 1.4e-09 |
| C | 55,634.3 | 39,390.9 | 16,243.36 | -2.6e-04 | 55,710.0 | 39,466.6 | -2.6e-04 |
| H1 | 0.3 | 13.7 | -13.44 | 5.4e-08 | 0.3 | 13.7 | 5.4e-08 |
| D2 | 29,307.0 | 41,411.0 | -12,103.92 | -5.4e-08 | 40,837.2 | 52,941.1 | -5.4e-08 |
| H2 | 2.5 | 86.4 | -83.85 | -2.3e-07 | 2.5 | 86.4 | -2.3e-07 |

**Alt-1 — per period (kWh)**

| Period | Tank: ΣE_in | ΣE_out (incl. loss) | ΔE_cv | residual | Overall: ΣE_in | ΣE_out | residual |
|---|---|---|---|---|---|---|---|
| D1 | 3,242.5 | 7,281.2 | -4,038.74 | 8.3e-07 | 13,609.5 | 17,648.2 | 8.3e-07 |
| C | 29,619.6 | 13,419.3 | 16,200.29 | 8.2e-07 | 29,729.2 | 13,528.9 | 8.2e-07 |
| H1 | 0.0 | 9.6 | -9.62 | -6.5e-06 | 0.0 | 9.6 | -6.5e-06 |
| D2 | 9,661.0 | 21,754.3 | -12,093.32 | -7.3e-06 | 40,828.3 | 52,921.6 | -7.3e-06 |
| H2 | 0.0 | 58.6 | -58.62 | 1.1e-06 | 0.0 | 58.6 | 1.1e-06 |

**Alt-2 — per period (kWh)**

| Period | Tank: ΣE_in | ΣE_out (incl. loss) | ΔE_cv | residual | Overall: ΣE_in | ΣE_out | residual |
|---|---|---|---|---|---|---|---|
| D1 | 2,878.9 | 6,919.6 | -4,040.77 | -2.8e-06 | 13,609.7 | 17,650.5 | -2.9e-06 |
| C | 29,310.5 | 13,114.1 | 16,196.45 | -6.1e-11 | 29,372.0 | 13,175.5 | -5.1e-11 |
| H1 | 0.0 | 9.2 | -9.21 | 9.1e-11 | 0.0 | 9.2 | 9.1e-11 |
| D2 | 8,574.6 | 20,669.5 | -12,094.92 | -1.0e-05 | 40,828.9 | 52,923.8 | -1.0e-05 |
| H2 | 0.0 | 51.5 | -51.54 | -1.5e-05 | 0.0 | 51.5 | -1.5e-05 |

Absolute enthalpies are on the IAPWS-95 (water) or T₀-referenced (oil) basis, so the large in/out totals cancel. The residuals are what matter. The largest residual is 2.6×10⁻⁴ kWh in a period against about 16 600 kWh charged (1.5×10⁻⁸ relative), so the criterion (≤ 0.1 %) is met. These residuals verify the implementation and bookkeeping only. They do not validate the physics (Project §21).

**Daily energy balance (overall boundary, kWh/cycle)**

| Term | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Charge energy E_ch = S-101 − S-102 (incl. field flow work) | 16,624.4 | 16,305.0 | 16,333.7 |
| Electricity E-501 (pumps) | 12.1 | 58.6 | 8.6 |
| Delivered to user E_use (S-302 − S-301) | 16,000.0 | 16,000.0 | 16,000.0 |
| Storage-side discharge E_dis (S-201 − S-202) | 16,027.3 | 16,033.3 | 16,033.8 |
| L-701a vessel heat loss | 275.1 | 189.4 | 171.2 |
| L-701b piping heat loss | 179.4 | 141.5 | 148.8 |
|   of which idle-line cool-down (restart) | 113.7 | 84.2 | 88.3 |
| L-701c HX-D casing | 16.0 | 24.0 | 24.0 |
| L-701d motors + VFDs | 1.8 | 8.5 | 1.2 |
| V-702 vent gas energy (rel. T₀) | 165.9 | 3.0 | 0.0 |
| **η_st = E_dis/E_ch** | 0.9641 | 0.9833 | 0.9816 |
| **η_rt = E_use/E_ch** (E_aux,th = 0: no tracing at mean ambient) | 0.9624 | 0.9813 | 0.9796 |
| η_HXD = E_use/E_dis | 0.9983 | 0.9979 | 0.9979 |
| Charge flow (kg/s) vs CALC-09 design | 8.864 vs 9.098 | 7.474 vs 7.428 | 7.074 vs 7.428 |
| Average charge power over 7 h (MW_th) vs DBP-08 2.406 | 2.375 | 2.329 | 2.333 |

**Findings (energy).**

1. **Base cushion venting is a major loss.** The base gas space is not 'N₂' but N₂ plus steam at p_sat(T_h) ≈ 19 bar under the 23.2 bar(a) cushion, so 82 mol % of the vented gas is steam. Venting under pressure control discharges 217 kg of steam and 73 kg of N₂ per cycle. That carries 166 kWh/cycle, about 60 % of the vessel heat loss, and requires 68 t/yr of treated make-up water. CALC-07 CB.6 assumed pure N₂ at the full 23.2 bar and estimated 372 kg N₂ per cycle with no steam. That figure overstates N₂ by about 5× and omits the steam loss entirely (**DR-61**).

2. **Piping losses are comparable to vessel losses** (179 vs 275 kWh/cycle in the base case). 59–63 % of the piping loss is idle-line cool-down: the lines stay liquid-full through 8 h (discharge) and 17 h (charge) idle periods. CALC-08 used a 120 m placeholder at steady flow. The Line_List has 225 m in the base case (four branches), so P13 must use these CALC-10 values (**DR-62**). Mitigation (drain-back, shorter hot headers, insulation of idle legs) is assessed in M1 and in P15.

3. **η_st = 0.964 (base) and ≈0.98 (Alt)** against the design allowance η_st,des = 0.95 (DBP-07). Charge flows vs CALC-09 design: base −2.6 %, Alt-2 −4.8 %, Alt-1 +0.6 % (the 3 K cold-end approach raises the return temperature). All are well inside the 1.25 × max-flow margin (A-087). The discharge-path efficiency assumed in CALC-07 (η_dis = 0.98, A-049) is conservative: the computed E_use/E_dis is ≈0.998 because the hot discharge leg is short and the HX-D casing loss is small (A-104).

4. **Pump work is negligible in the energy balance** (0.08 % base; 0.4 % Alt-1, dominated by P-101 pumping return oil to 5 bar(g)). With throttling instead of a VFD (M2), more electricity becomes heat in the fluid, so the charge energy falls slightly. That is not a saving: it substitutes electricity for heat (§9).

## 7 Entropy balances

Sign convention: EQ-A5.4/EQ-E01, heat positive into the CV at its boundary temperature. Losses are evaluated at the outer insulation boundary (T_amb), so S_gen includes generation inside the insulation. **Balance** values come from states and flows. **Constructive** values are the sum of the source terms computed independently each step (EQ-E03 heat transfer, EQ-E04 friction, mixing, solid–HTF exchange, N₂ heating, vent throttling).

**Base — per period (kJ/K)**

| Period | S_gen tank (balance) | S_gen tank (constructive) | Δ % | S_gen overall (balance) | S_gen overall (constructive) | Δ % | min source term |
|---|---|---|---|---|---|---|---|
| D1 | 94.50 | 94.45 | -0.049 | 1,623.23 | 1,623.18 | -0.003 | 0.0e+00 |
| C | 353.15 | 353.10 | -0.015 | 1,238.54 | 1,238.49 | -0.004 | 0.0e+00 |
| H1 | 62.47 | 62.47 | +0.000 | 62.47 | 62.47 | +0.000 | 0.0e+00 |
| D2 | 349.35 | 349.21 | -0.039 | 4,892.84 | 4,892.70 | -0.003 | 0.0e+00 |
| H2 | 356.30 | 356.30 | +0.001 | 356.30 | 356.30 | +0.001 | 0.0e+00 |

**Alt-1 — per period (kJ/K)**

| Period | S_gen tank (balance) | S_gen tank (constructive) | Δ % | S_gen overall (balance) | S_gen overall (constructive) | Δ % | min source term |
|---|---|---|---|---|---|---|---|
| D1 | 181.55 | 180.78 | -0.427 | 4,706.35 | 4,705.57 | -0.016 | 0.0e+00 |
| C | 1,227.12 | 1,227.07 | -0.004 | 1,931.65 | 1,931.60 | -0.003 | 0.0e+00 |
| H1 | 51.19 | 51.26 | +0.130 | 51.19 | 51.26 | +0.130 | 0.0e+00 |
| D2 | 605.93 | 603.50 | -0.401 | 14,102.64 | 14,100.21 | -0.017 | 0.0e+00 |
| H2 | 282.03 | 282.62 | +0.210 | 282.03 | 282.62 | +0.210 | 0.0e+00 |

**Alt-2 — per period (kJ/K)**

| Period | S_gen tank (balance) | S_gen tank (constructive) | Δ % | S_gen overall (balance) | S_gen overall (constructive) | Δ % | min source term |
|---|---|---|---|---|---|---|---|
| D1 | 566.71 | 566.71 | -0.000 | 4,691.49 | 4,691.49 | -0.000 | 0.0e+00 |
| C | 2,878.38 | 2,878.38 | +0.000 | 3,348.50 | 3,348.50 | +0.000 | 0.0e+00 |
| H1 | 50.52 | 50.52 | +0.000 | 50.52 | 50.52 | +0.000 | 0.0e+00 |
| D2 | 1,769.40 | 1,769.40 | -0.000 | 14,047.30 | 14,047.30 | -0.000 | 0.0e+00 |
| H2 | 246.78 | 246.78 | +0.000 | 246.78 | 246.78 | +0.000 | 0.0e+00 |

**Result: Ṡ_gen ≥ 0 for every source, period and configuration** (smallest source term ≥ 0; the zero entries are sources inactive in that period). The constructive and balance totals agree within 0.43 % per period (Alt-1 discharge, tank CV) and 0.11 % per cycle. The residual is the O(Δt) error of explicit stepping on the mixing and exchange terms. It is largest for Alt-1 discharge, where conversion rate and zone temperature are evaluated at the start of each step.

**Cycle entropy generation by source (kJ/K per cycle)**

| Source | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| HX-D (finite ΔT, casing loss, user-side friction) | 5,729.37 | 17,692.52 | 16,015.06 |
| Storage internal (inflow mixing, solid–HTF exchange, N₂ heating) | 96.20 | 1,403.53 | 4,653.37 |
| Storage heat loss (through insulation) | 1,119.33 | 941.69 | 858.42 |
| Piping heat loss incl. idle restart | 738.20 | 709.57 | 761.12 |
| Vent valve throttling | 369.48 | 0.08 | 0.00 |
| Friction + pump internal | 99.43 | 222.00 | 81.65 |
| Motor + VFD losses | 21.11 | 101.88 | 14.96 |
| **Total (constructive)** | 8,173.1 | 21,071.3 | 22,384.6 |
| Total (overall balance) | 8,173.4 | 21,073.9 | 22,384.6 |

## 8 Exergy balances

Reference environment: T₀ = 298.15 K, P₀ = 101.325 kPa (DBP-31). Physical exergy only (EQ-E06). Chemical exergy is NOT APPLICABLE for the media: there is no composition change. One exception is disclosed: vented N₂ mixes with air, and its mixing exergy relative to pure N₂ at P₀ appears as a negative component of the V-702 physical exergy. The simplified constant-cₚ form EQ-E07 is **not used**: T66 cₚ varies 64 % over [T₀, 300 °C], which violates its condition (i). Water uses IAPWS-95 states.

**8.1 Exergy destruction ranking (kWh per cycle; Ė_D = T₀Ṡ_gen)**

| Rank (base) | Source | Base | % of base Ex_D | Alt-1 | Alt-2 |
|---|---|---|---|---|---|
| 1 | HX-D (finite ΔT, casing loss, user-side friction) | 474.50 | 70.1 | 1,465.28 | 1,326.36 |
| 2 | Storage heat loss (through insulation) | 92.70 | 13.7 | 77.99 | 71.09 |
| 3 | Piping heat loss incl. idle restart | 61.14 | 9.0 | 58.77 | 63.04 |
| 4 | Vent valve throttling | 30.60 | 4.5 | 0.01 | 0.00 |
| 5 | Friction + pump internal | 8.24 | 1.2 | 18.39 | 6.76 |
| 6 | Storage internal (inflow mixing, solid–HTF exchange, N₂ heating) | 7.97 | 1.2 | 116.24 | 385.39 |
| 7 | Motor + VFD losses | 1.75 | 0.3 | 8.44 | 1.24 |
| **Total Ex_D** | | **676.9** | 100 | **1,745.1** | **1,853.9** |
| Stratification add-on, EQ-E05 (parametric, §8.4) | | 19.7 | — | 166.0 | not applicable |

**8.2 Exergy accounts and efficiencies (kWh per cycle)**

| Term | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Ex_ch, net charge exergy (S-101 − S-102, incl. flow work) | 5,668.03 | 6,668.47 | 6,825.82 |
| W_el, electricity | 12.14 | 58.58 | 8.60 |
| Ex of N₂ supplied (U-601) | 5.60 | 0.00 | 0.00 |
| Ex of make-up (M-704) | 0.14 | -0.00 | -0.00 |
| Ex_use, product (S-302 − S-301) | 4,978.24 | 4,978.24 | 4,978.24 |
| Lost with heat at T_amb (L-701) | 3.15 | 2.42 | 2.30 |
| Lost with vent gas (V-702, at P₀) | 27.35 | 1.02 | 0.00 |
| Lost with drain (W-703) | 0.25 | 0.04 | 0.00 |
| Ex_D total (T₀Ṡ_gen, constructive) | 676.89 | 1,745.11 | 1,853.88 |
| Ex_D from the exergy balance | 676.91 | 1,745.32 | 1,853.88 |
| **η_ex (KPI) = Ex_use/(Ex_ch + W_el)** | **87.64 %** | **74.00 %** | **72.84 %** |
| η_ex incl. N₂ and make-up exergy | 87.55 % | 74.00 % | 72.84 % |
| η_ex at T₀ = 300.15 K (sensitivity) | 87.47 % | 73.61 % | 72.44 % |

Gouy–Stodola consistency: the exergy-balance Ex_D equals T₀ × the entropy-balance S_gen to rounding (identity check). The constructive sum agrees with it within 0.013 % (Alt-1; base 0.003 %, Alt-2 < 0.001 %). The cycle ΔX_cv is about 0: the start and end states are the same.

**8.3 Interpretation.**

- **HX-D dominates in all three cases** (70 % of base Ex_D; 84 % Alt-1; 72 % Alt-2). This is a temperature-window mismatch, not an HX-sizing issue. The product is 140 → 180 °C water. The base store swings 210 → 150 °C, with a 30 K hot-end difference. The oil stores swing about 296 → 160 °C, with a hot-end difference above 100 K. **The alternatives' higher storage temperature is destroyed in HX-D.** It buys smaller storage mass per MWh but no thermodynamic value for this product. That advantage would only materialise for a user needing ≥ 250 °C (DR-30, alternative application).

- **Second for the alternatives: storage internal exchange.** For Alt-2 this is the δ = 10 K concrete–tube approach (385 kWh/cycle, 21 % of Ex_D). It is the concrete's intrinsic exergy penalty: low conductivity needs a driving ΔT. For Alt-1 it is the 3 K bed approach. For the base it is only inflow mixing and N₂ heating (8 kWh).

- **Heat losses (vessel + piping)** are similar in absolute terms for all three (134–154 kWh/cycle): 23 % of base Ex_D but only 7–8 % for the alternatives, where HX-D dwarfs them.

- **Base vent valve:** 31 kWh destroyed by throttling the 23 bar steam/N₂ mixture, plus 27 kWh carried out with the vent gas. Together they equal 9 % of base Ex_D: an avoidable consequence of the pressurisation concept (M3/M4).

- **η_ex: base 87.6 % vs Alt-1 74.0 % and Alt-2 72.8 %.** The ranking is robust to the dead-state temperature: T₀ = 300.15 K lowers η_ex by 0.2 (base) to 0.4 (Alt) points. Because all three deliver the same product exergy, the alternatives need 17–20 % more charge exergy from the heat source. This matters if the solar field's exergy cost is charged (DBP-34 option b).

**8.4 Stratification / thermocline degradation (EQ-E05 add-on).** The two-zone model is ideally stratified. As a parametric estimate, the transition-zone mass (1 − f_use)·M is taken to mix fully once per cycle (f_mix = 1.0, A-113): base 25.1 t of water between 208.8 and 149.5 °C gives Ex_D = 19.7 kWh/cycle (2.9 % of base Ex_D). Alt-1: 194 t of bed composite gives 166 kWh/cycle, which would rank **second** in Alt-1 after HX-D, ahead of the bed exchange and the heat losses. Interpretation: this bounds the order of magnitude. It is **not** added to the closure tables because the two-zone ODE does not carry the corresponding entropy outflow. A resolved 1-D thermocline model (P17/MATLAB) is needed to replace it (OI-36).

## 9 Measures to reduce exergy destruction (quantified)

| Measure | Case | ΔEx_D (kWh/cycle) | ΔE_ch (kWh/cycle) | ΔW_el (kWh/cycle) | Δη_ex (points) | Other effect |
|---|---|---|---|---|---|---|
| **M1** Insulation +100 mm on vessels/modules, +50 mm on lines (125 mm) | Base | -32.5 | -103.2 | -0.13 | 0.52 | losses −15 to −23 %; CAPEX in P14 (CALC-08 economic thickness was lower) |
| **M1** Insulation +100 mm on vessels/modules, +50 mm on lines (125 mm) | Alt-1 | -24.1 | -63.6 | -0.22 | 0.27 | losses −15 to −23 %; CAPEX in P14 (CALC-08 economic thickness was lower) |
| **M1** Insulation +100 mm on vessels/modules, +50 mm on lines (125 mm) | Alt-2 | -22.1 | -57.4 | -0.06 | 0.24 | losses −15 to −23 %; CAPEX in P14 (CALC-08 economic thickness was lower) |
| **M2** VFD instead of throttling (shown as the *penalty* of throttling vs the adopted VFD) | Base | 4.0 | -5.6 | 5.65 | -0.06 | throttling converts more electricity to heat; P09 recommendation confirmed |
| **M2** VFD instead of throttling (shown as the *penalty* of throttling vs the adopted VFD) | Alt-1 | 3.4 | -4.8 | 4.98 | -0.04 | throttling converts more electricity to heat; P09 recommendation confirmed |
| **M2** VFD instead of throttling (shown as the *penalty* of throttling vs the adopted VFD) | Alt-2 | 3.2 | -4.6 | 4.72 | -0.03 | throttling converts more electricity to heat; P09 recommendation confirmed |
| **M3** Pressurisation cushion moved to the cold side (gas at T_c; e.g. an N₂ cushion vessel on the cold header) | Base | -4.0 | -122.2 | -0.26 | 0.66 | steam vented 217 → 46 kg/cycle; make-up −51 t/yr; **N₂ use ×3.7** (81 t/yr) |
| **M4** Vent condenser cooled by the cold leg (screening, not re-simulated) | Base | ≈ −53 (vent share) | ≈ −118 | — | — | condenser at 160 °C returns 200 of 217 kg steam/cycle to the cold zone |
| **M4** Vent condenser (oil vapour) | Alt-1 | ≈ −1.0 | ≈ −1.7 | — | — | recovers 12.3 of 12.6 kg T66/cycle (≈3.7 t/yr); **required anyway for flammable-vapour control** |

**M5 Temperature-window matching (screening, HX-D only, per MWh delivered).** HX-D exergy destruction depends on how closely the storage-side swing matches the user's 140 → 180 °C:

| Storage-side swing | HX-D Ex_D (kWh per MWh delivered) | Water swing mass (t per MWh) |
|---|---|---|
| Base 210→150 (design) | 30.2 | 13.6 |
| Base 200→150 | 23.0 | 16.4 |
| Base 190→150 | 15.6 | 20.6 |
| Oil 296→160 (Alt-1 design) | 93.0 | — |
| Oil 250→160 | 64.7 | — |
| Oil 220→160 | 44.7 | — |

Lowering the base hot temperature from 210 to 190 °C halves HX-D destruction (30 → 16 kWh/MWh). It needs 51 % more water inventory and vessel volume, and it leaves only the 10 K minimum approach (DBP-12) at the hot end. For the oil alternatives, a 300 → 220 °C top temperature would cut HX-D destruction by about half but would remove their only advantage (compactness). The trade-off between exergy and CAPEX is a P15 optimisation variable. It is reported here, not decided.

**Ranking of measures by exergy benefit per cycle (base):** M4 vent condenser (≈ 54 kWh of destruction plus vent-gas exergy; also ≈ 118 kWh energy and ≈ 60 t/yr water) > M1 insulation (≈ 32 kWh) > M3 cold-side cushion (≈ 4 kWh net: the 79 % cut in steam venting is offset by 3.7× higher N₂ use) ≈ M2 (≈ 4 kWh, already adopted). M5 has the largest theoretical potential (≈ 230 kWh/cycle at 190 °C) but the highest CAPEX penalty. **Recommended for P11/P15:** a vent condenser on the base cushion vent (M4) as the primary fix. Evaluate a cold-side cushion vessel (M3) in P11 on water/energy vs N₂ cost. A vent condenser is mandatory for Alt-1. Insulation thickness goes to P15 with these loss values.

## 10 Discrepancies, findings and handoffs

| ID | Finding | Affects | Action |
|---|---|---|---|
| DR-61 | CALC-07 CB.6 N₂ estimate (372 kg/cycle, pure N₂ at 23.2 bar) ignores water vapour in the cushion. Equilibrium gas is 82 mol % steam: 73 kg N₂ + 217 kg steam per cycle, 166 kWh/cycle energy loss, 68 t/yr make-up | CALC-07 §CB.6, OI-29, P13 utilities, P11 vent system | Revise OI-29: cold-side cushion vessel + vent condenser (M3/M4). Update utilities with CALC-10 values |
| DR-62 | CALC-08 piping loss used 120 m at steady flow (5.7–8.6 kW). Line_List lengths plus idle-line cool-down give 142–179 kWh/cycle (5.9–7.5 kW average), 59–63 % of it from idle cool-down | P13 utilities, P15 | Use CALC-10 values; assess drain-back/keep-warm in P15 |
| DR-63 | CALC-07 CA1.5 Alt-1 oil vapour = ΔV·y·ρ_vap double-counts y (ρ_vap is already at p_v). Corrected: ΔV·ρ_vap(p_v). Corrected CALC-07 design bound ≈ 24 kg/cycle (14.6 m³ × 1.64 kg/m³). CALC-10 dynamic result: 12.6 kg/cycle (3.8 t/yr; smaller swing than design) vs CALC-07 7.0 kg/cycle | CALC-07 CA1.5, P13, safety screening | Correct in CALC-07 rev; vent condenser required |
| DR-64 | Ideal (δ = 0) thermocline exchange is infeasible for T66/quartzite (§3); δ ≥ 1.7 K needed. Alt-1 delivers ≈296 °C, cold zone ≈162 °C | Alt-1 HX-D design (P11), f_use model | A-108 δ = 3 K; resolve with a 1-D model (OI-36) |
| DR-65 | Alt-2 charge return 170 °C and discharge inlet 150 °C (A-109) differ by 10 K from Line_List T_nom (160 °C) | CALC-09 (hydraulics insensitive: segment-T sensitivity < 1 %, CALC-09 §7) | Accept; align at P11 |

**Handoff values for P11/P13/P14/P15** (design case, mean ambient; cold-day values in brackets, T_amb = 2 °C):

| Quantity | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Pump electricity (kWh/day) | 12.14 [12.20] | 58.58 [58.63] | 8.60 [8.62] |
| Charge energy (MWh/day) | 16.62 [16.68] | 16.31 [16.33] | 16.33 [16.36] |
| Vessel loss (kWh/day) | 275.09 [307.21] | 189.39 [205.67] | 171.22 [186.68] |
| Piping loss (kWh/day) | 179.36 [201.25] | 141.49 [154.19] | 148.84 [161.77] |
| N₂ (kg/day) | 72.82 [73.82] | 3.87 [3.88] | 0.18 [0.18] |
| Make-up medium (kg/day) | 226.72 | 16.00 | 0.20 |
| Heat-tracing electricity | 0 (dead legs only, not modelled) | 0 in the normal cycle; design load 0.61 kW for outages (CALC-08) | same as Alt-1 |

## 11 Verification summary and acceptance criteria

| Check | Criterion | Result | Status |
|---|---|---|---|
| Mass closure, every tank/period/case | |εₘ| ≤ 0.01 % | max |εₘ| = 2.0e-08 % | PASS |
| Energy closure, every CV/period/case | residual ≤ 0.1 % of E_ch | max 2.6e-04 kWh (≤ 1.6×10⁻⁸ relative) | PASS |
| Ṡ_gen ≥ 0 for every source and period | ≥ 0 | min source term 0.0e+00 J/K | PASS |
| Constructive vs balance S_gen | ≤ 1 % per period | ≤ 0.42 % per period; ≤ 0.11 % per cycle | PASS |
| Gouy–Stodola (exergy-balance Ex_D vs T₀S_gen) | identity ≤ 1e-6 relative | agrees to rounding | PASS |
| Exergy destruction ranked | ranking table | §8.1 + figure P10_exergy_ranking.png | PASS |
| ≥ 2 measures quantified | ≥ 2 | M1, M2, M3 simulated; M4, M5 screening | PASS |
| Both alternatives on identical boundary/product/schedule | same | yes (§1) | PASS |
| Independent check (base discharge + daily cycle) | per item tolerance | 9 of 11 items PASS. The two first-pass vent estimates FAIL by 26–27 %: the hand method missed N₂ venting caused by the rise of p_sat(T_h) at constant volume. The revised hand method PASSES (0.2 %, 3.8 %). Engine unchanged | PASS (with recorded FAIL→revised) |
| Validation against measured data | — | none available for these configurations | NOT RUN |

Independent check results (`independent_checks/CALC10_independent_results.md`):


| # | Item | Hand / independent | Engine | Δ % | Tolerance % | Status | Method |
|---|---|---|---|---|---|---|---|
| 1 | Product exergy X_use (kWh/cycle) | 4,978.243 | 4,978.242 | -0.00 | ±0.5 | PASS | hand: ṁ_u[(Δh) − T₀Δs]·8 h − user-side flow work |
| 2 | HX-D exergy destruction (kWh/cycle) | 471.873 | 474.504 | +0.56 | ±2.0 | PASS | hand: steady HX at mean inlet T, 8 h |
| 3 | Discharge storage flow (kg/s, normal) | 7.780 | 7.713 | -0.86 | ±1.0 | PASS | engine D2 average 7.7129 kg/s (Stream_Register) |
| 4 | Steam vented per cycle (kg) — first-pass (volume swing only) | 170.930 | 216.708 | +26.78 | ±3.0 | FAIL | ΔV = swing 223.3 t × (1/ρ_h − 1/ρ_c) = 18.23 m³ × ρ_g,sat |
| 5 | N₂ vented per cycle (kg) — first-pass (volume swing only) | 57.931 | 72.814 | +25.69 | ±3.0 | FAIL | ΔV × ρ_N₂(T_h, p − p_sat) |
| 6 | N₂ vented per cycle (kg) — revised (volume + T_h effect) | 72.667 | 72.814 | +0.20 | ±5.0 | PASS | N₂ in gas space at start minus end of charge (pressure-controlled) |
| 7 | Steam vented per cycle (kg) — revised | 208.707 | 216.708 | +3.83 | ±5.0 | PASS | vented N₂ × mean vapour/N₂ mass ratio of the gas space |
| 8 | Storage heat loss (kWh/cycle) | 294.363 | 275.089 | -6.55 | ±10.0 | PASS | linear-in-ΔT scaling of CALC-08 all-hot loss; crude hot share |
| 9 | Charge energy E_ch (kWh/cycle) | 16,623.452 | 16,623.405 | -0.00 | ±0.2 | PASS | hand first-law sum: E_use − W_user + losses + vent (209 °C) + drain − W_el |
| 10 | Stratification add-on Ex_D (kWh/cycle) | 19.875 | 19.666 | -1.05 | ±3.0 | PASS | constant cₚ = 4.45 kJ/kg·K vs IAPWS in engine |

**Item 11 — Alt-1 δ = 0 feasibility (independent of the pinch routine):** entropic mean temperature of oil T̄_o = 502.50 K, of the bed composite T̄_m = 501.35 K over 160–300 °C. Discharge with zero approach at both ends gives S_gen per J = 1/T̄_o − 1/T̄_m = -4.576e-06 J/K per J → NEGATIVE: infeasible, confirms the engine pinch result.


## 12 Limitations

- Two-zone, well-mixed stores: no thermocline resolution. Stratification degradation is a parametric add-on (A-113) and f_use is still the CALC-07 assumption. A 1-D model is required (OI-36).
- Gas space assumed in phase equilibrium (saturated vapour): this is an upper bound for vapour venting. Mass-transfer-limited humidity would reduce it. The direction of the base finding is robust; its size is uncertain by perhaps a factor of 2.
- T66 latent heat by Trouton's rule (A-112), not manufacturer data. It affects only the Alt-1 vent energy (< 1 kWh/cycle).
- Pump curves are illustrative (P09): η constant at 0.60, quadratic system curves including the small static terms. HX-D is modelled by fixed outlet temperatures, not UA (P11).
- Losses use CALC-08 correlations at 5 m/s wind and the zone-split rule A-105. Idle-line cool-down uses a lumped model. HX-D idle cool-down is not modelled separately (inside the A-104 range).
- Stream pressures in the tables are allocated from CALC-09 segment ΔP for reporting. Balances use the flow-work formulation (§2.5).
- The schedule, user temperatures, HX approach and all A-numbers are [ASSUMED-ILLUSTRATIVE]. Results are screening-level and not validated against plant data.

**Figures:** `figures/P10_cycle_states.png` (zone temperatures, state of charge, gas space), `figures/P10_grassmann.png` (exergy flow diagrams), `figures/P10_exergy_ranking.png` (Ex_D by source), `figures/P10_measures.png` (M1–M3).
