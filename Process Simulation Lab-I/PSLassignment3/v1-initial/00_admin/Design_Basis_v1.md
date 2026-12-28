# ENERGY-025 — Design Basis v1 (P03)

**Status:** v1 DRAFT for the ⛔ P03 gate. Supersedes `Design_Basis_Draft` (P02) for temperatures, medium and configuration. All other DBP values carry over from DB-2.

**Basis.** DB-2 scale, application (a) and Jodhpur are **provisional working assumptions**: you did not select them at the P02 gate. Selection logic is in `Selection_Rationale.md`; machine-readable copy in `Design_Basis_v1.csv`.

| Common to all three cases | Value |
|---|---|
| Boundary | S-101/S-102 (heat-source interface) → S-301/S-302 (user side; product = heat at ≥ T_min) |
| KPIs | `KPI_Definitions.md`, unchanged |
| Scale | Q̇_dis 2 MW_th × τ_dis 8 h = 16 MWh_th usable |
| User side | T_min 180 °C; T_ret 140 °C; ΔT_app 10 K |
| Schedule | 06:00–22:00 × 300 d; τ_hold 16 h |
| Site and ambient | Jodhpur; 2 / 27 / 46 °C; wind 5 m/s |
| Dead state | T₀ 298.15 K, P₀ 101.325 kPa |

| ID | Parameter | Symbol | Unit | BASE — C8 pressurised water | ALT-1 — C5 oil/rock thermocline | ALT-2 — C7 concrete + oil HTF | Sensitivity range | Justification / source | Provenance (SR-2) | Change vs draft |
|---|---|---|---|---|---|---|---|---|---|---|
| DBP-01 | Application | — | — | Industrial process heat | Industrial process heat | Industrial process heat | Alt: CSP power block (DR-30) | Matches assignment's Indian manufacturing/process-industry context (A§0.1); MNRE targets CST+TES for industrial heat [SP-01, SP-02] | [USER-DECISION REQUIRED] | unchanged (DB-2 provisional) |
| DBP-02 | Site | — | — | Jodhpur, Rajasthan | Jodhpur, Rajasthan | Jodhpur, Rajasthan | Alt: Bhuj (Kutch), Gujarat | High-DNI region: Rajasthan DNI 1800–2600 kWh/m²/yr [SP-05]; station normals available [SP-06]; site DNI confirmed in P05 | [USER-DECISION REQUIRED] | unchanged (DB-2 provisional) |
| DBP-03 | Rated discharge thermal power | Q̇_dis | MW_th | 2.0 | 2.0 | 2.0 | 0.25–20 | Scale ladder from SME pilot to cluster; DB-2 near the scale of an operating Indian industrial TES (20 MWh, ≤1.8 MW) [SP-11] | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-04 | Discharge (storage) duration | τ_dis | h | 8 | 8 | 8 | 4–16 | Evening + early-morning shift coverage of 06:00–22:00 plant when solar heat is unavailable (SC-03) | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-05 | Required usable energy | E_use = Q̇_dis·τ_dis | MWh_th | 16 | 16 | 16 | 1–320 | Derived from DBP-03 × DBP-04 | [CALCULATED from assumed] | unchanged (DB-2 provisional) |
| DBP-06 | Charge window (effective solar hours) | t_ch | h | 7 | 7 | 7 | 5–9 | Jodhpur clear-season sunshine ~9–10 h/day [SP-07]; 7 h effective for charging after direct-use priority | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-07 | Design storage thermal efficiency (for charge sizing) | η_st,des | – | 0.95 | 0.95 | 0.95 | 0.90–0.98 | Loss allowance; consistent with ≤2 %/day loss target over a cycle; to be computed in P08 | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-08 | Rated charge thermal power | Q̇_ch = E_use/(η_st,des·t_ch) | MW_th | 2.406 | 2.406 | 2.406 | — | Derived; the heat source must supply Q̇_ch in addition to any direct process load (boundary condition) | [CALCULATED from assumed] | unchanged (DB-2 provisional) |
| DBP-09 | Solar multiple | SM | – | n/a | n/a | n/a | — | Solar field is outside the storage boundary; enters only via the S-101 charge-power profile (Boundary_Diagram) | [USER-DECISION REQUIRED] (confirm) | unchanged (DB-2 provisional) |
| DBP-10 | Minimum delivered temperature (user side, S-302) | T_min | °C | 180 | 180 | 180 | 150–250 | Typical industrial saturated steam 3–10 bar(g) ≈ 144–184 °C and HTHW 145–180 °C [SP-04]; industrial heat demand up to 250 °C [SP-03] | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-11 | User return temperature (S-301) | T_ret | °C | 140 | 140 | 140 | 100–170 | Condensate/hot-water return; depends on user process | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-12 | Discharge HX minimum approach | ΔT_app | K | 10 | 10 | 10 | 5–20 | Typical liquid–liquid/steam-generator approach; finalised P06/P11 | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-13 | Hot storage temperature | T_hot | °C | 210 | 300 | 300 | Base 190–230; Alt 250–330 | Base: Heineken analogue 120–210 °C/25 bar [SP-16]; Alt: T66 max bulk 345 °C, kept 45 K below [SP-19] | [ASSUMED-ILLUSTRATIVE] — fixed P03 | Placeholder 300 → per option |
| DBP-14 | Cold storage temperature | T_cold | °C | 150 | 160 | 160 | Base 140–170; Alt 150–200 | ≥ T_ret + ΔT_app = 150 °C; oils have no freeze constraint near this window | [ASSUMED-ILLUSTRATIVE] — fixed P03 | Placeholder 200 → per option |
| DBP-15 | Heat-source supply temperature at S-101 | T_S101 | °C | 210 (direct: field water → hot tank) | 300 (direct oil) | 310 (oil HTF through tube register; +10 K charge approach) | — | Direct systems need no charge HX; concrete needs a driving ΔT | [ASSUMED-ILLUSTRATIVE] | Updated per option |
| DBP-16 | Plant operating schedule | — | h/d; d/yr; h/yr | 16; 300; 4800 | 16; 300; 4800 | 16; 300; 4800 | 8–24 h/d; 250–350 d/yr | Two-shift Indian SME/medium plant (06:00–22:00) | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-17 | Cycles per year | N_cyc | cycles/yr | 300 | 300 | 300 | 250–330 | One charge/discharge cycle per operating day | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-18 | Design hold time (charged, idle) | τ_hold | h | 16 | 16 | 16 | 8–40 | Overnight + non-operating-day hold; 72 h extended outage case for freeze/cool-down (SC-10) | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-19 | Cycle time | t_cycle | h | 24 | 24 | 24 | 24 (daily) | Daily solar cycle | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-20 | Availability target | A | – | 0.95 | 0.95 | 0.95 | 0.90–0.98 | Screening target; storage availability for process supply | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-21 | Planned downtime | — | d/yr | 14 | 14 | 14 | 7–30 | Annual inspection/maintenance window | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-22 | Design life | n | yr | 25 | 25 | 25 | 20–30 | Common CSP/industrial convention (e.g., 25-yr period in SolarPACES LCOE note [SP-14]) | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-23 | Turndown (min/rated discharge flow) | r_TD | – | 0.30 | 0.30 | 0.30 | 0.20–0.50 | Limited by pump minimum flow and HX control (P09/P12) | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-24 | Allowable heat loss | f_loss | % of E_nom per day | ≤2 | ≤2 | ≤2 | 0.5–5 | Larger tanks have lower surface/volume; well-insulated large salt tanks ≈1 K/day [SP-08] | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-25 | Allowable line velocity | v_max | m/s | ≤2.5 (discharge); ≤1.0 (pump suction) | ≤2.5 (discharge); ≤1.0 (pump suction) | ≤2.5 (discharge); ≤1.0 (pump suction) | 0.5–3.0 | Common liquid-line practice; to be sourced in P05 (SR-5) | [ASSUMED-ILLUSTRATIVE] — verify P05 | unchanged (DB-2 provisional) |
| DBP-26 | Allowable ΔP per circuit (friction + equipment, excl. static head) | ΔP_allow | bar | 3.0 | 3.0 | 3.0 | 1–5 | Screening limit for pump-head budgeting; sensitivity in P15 | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-27 | Design ambient — minimum | T_amb,min | °C | 2 | 2 | 2 | −2 to 8 | Below mean Jan minimum ≈9 °C [SP-07]; extreme value to be confirmed P05 | [ASSUMED-ILLUSTRATIVE] — verify P05 | unchanged (DB-2 provisional) |
| DBP-28 | Design ambient — annual mean | T_amb,mean | °C | 27 | 27 | 27 | 24–30 | Monthly normals 17.4 °C (Jan) to 34.6 °C (May) [SP-06] | [ASSUMED-ILLUSTRATIVE] — verify P05 | unchanged (DB-2 provisional) |
| DBP-29 | Design ambient — maximum | T_amb,max | °C | 46 | 46 | 46 | 42–50 | Above mean May maximum ≈41 °C [SP-07]; extreme value to be confirmed P05 | [ASSUMED-ILLUSTRATIVE] — verify P05 | unchanged (DB-2 provisional) |
| DBP-30 | Design wind speed (heat-loss case) | u_wind | m/s | 5 | 5 | 5 | 1–10 | Monthly mean ≈2.0–4.0 m/s (4.4–8.9 mph) [SP-07] | [ASSUMED-ILLUSTRATIVE] — verify P05 | unchanged (DB-2 provisional) |
| DBP-31 | Dead state | T₀; P₀ | K; kPa | 298.15; 101.325 | 298.15; 101.325 | 298.15; 101.325 | T₀ 290–310 K | Standard reference; site mean (~300 K, ~98.8 kPa at 217 m) as sensitivity | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-32 | Simultaneous charge/discharge | — | — | Allowed at part load | Allowed at part load | Allowed at part load | — | Needed during cloud transients/shift overlap (SC-04); not a rated design point | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-33 | Cost basis | — | — | INR, 2026 | INR, 2026 | INR, 2026 | — | Indian context; USD rate dated in P14 | [ASSUMED-ILLUSTRATIVE] | unchanged (DB-2 provisional) |
| DBP-34 | Value of charged heat (C_feed) | c_heat | INR/kWh_th | 0 (option a) | 0 (option a) | 0 (option a) | 0 to levelised solar-heat cost (option b) | TI-28 — user decision; solar field outside boundary | [USER-DECISION REQUIRED] | unchanged (DB-2 provisional) |
| DBP-35 | Storage configuration | — | — | Stratified pressurised-water tanks (single medium), direct charging | Single-tank dual-media thermocline, direct | Modular solid-media blocks with embedded tube HX, indirect | — | P03 selection (Selection_Rationale.md) | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-36 | Storage medium | — | — | Water (liquid, subcooled) | Therminol 66 + quartzite/silica sand (porosity 0.30 assumed) | High-temperature concrete | — | P03 | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-37 | Heat-transfer fluid (field / storage loop) | — | — | Pressurised water (Heineken-type trough field) | Therminol 66 | Therminol 66 | — | P03; T66 limits [SP-19] | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-38 | Pressure classification (P§6.4) | — | — | PRESSURISED storage: psat(210 °C) = 19.1 bar(a) (CoolProp); design ≈25 bar(g) placeholder, set in P07 | Near-atmospheric tank with N₂ blanket (T66 b.p. 359 °C > 300 °C) | Atmospheric solid store; tube register at oil-loop pressure (low) | — | Pressure class drives code family to verify (P05/P07) | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-39 | Vessel concept | — | — | Several vertical (or horizontal) cylindrical pressure vessels with stratification diffusers; count/size in P07 | One vertical flat-bottom tank with top/bottom distributors; internal insulation option against ratcheting | Stacked modules in an insulated enclosure | — | Case studies: Heineken 8 tanks/800 m³ [SP-16]; Solar One 13.3 m × 18.2 m tank [SP-18]; EnergyNest modules [SP-20] | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-40 | Pump type | — | — | Horizontal centrifugal, hot-water service; NPSH vs saturation is critical | Vertical in-tank or horizontal centrifugal thermic-fluid pump | Horizontal centrifugal thermic-fluid pump | — | Selection detailed in P09 | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-41 | Discharge HX (HX-D) type | — | — | Shell-and-tube or plate, water/water (or water/steam generator if user needs steam) | Shell-and-tube oil/water or oil-fired-style steam generator | Shell-and-tube oil/water | — | P11 | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-42 | Freeze protection | — | — | Not required at design ambient ≥2 °C; drain/insulate idle lines | Not required (T66 pumpable to −3 °C [SP-19]) | Not required | — | Freeze screened in matrix K09 | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-43 | Ullage / vent concept | — | — | Pressurisation by N₂ cushion or steam pad to keep subcooling above psat; safety valves | N₂ blanket with breather/vent condenser; oil-mist and fire protection | Enclosure vent only; HTF expansion vessel with N₂ | — | P07/P11/P13 | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |
| DBP-44 | Scale basis | — | — | DB-2 (medium plant) | DB-2 (medium plant) | DB-2 (medium plant) | DB-1 (3 MWh) and DB-3 (100 MWh) as scale bounds | DB-2 used provisionally (user did not select at P02 gate) | [ASSUMED-ILLUSTRATIVE] — P03 selection | new |

## Consistency checks (by hand; no sizing)

| Case | T_hot ≥ T_min + ΔT_app (190 °C)? | T_cold ≥ T_ret + ΔT_app (150 °C)? | Upper limit | Freeze |
|---|---|---|---|---|
| Base | 210 ✓ | 150 ✓ (no margin; sensitivity in P15) | Subcooling at 210 °C needs > 19.1 bar(a) (CoolProp) | None above 0 °C |
| Alt-1 / Alt-2 | 300 ✓ | 160 ✓ | T_hot 300 °C < T66 max bulk 345 °C | T66 pumpable to −3 °C [SP-19] |

The charge power stays 2.41 MW_th for all cases (DBP-08 unchanged; η_st,des 0.95 to be recomputed per case in P08).
