# ENERGY-025 — Design Basis DRAFT v0.1 (P02)

**Status:** DRAFT for the ⛔ P02 gate. Every value is `[ASSUMED-ILLUSTRATIVE]`, `[CALCULATED from assumed]` or `[USER-DECISION REQUIRED]` unless a source is given. Sources are **screening-level** (SP-xx below), found by web search in P02 and to be verified in P05. Nothing here is plant or vendor data (SR-1, SR-2).

**Not decided here:** storage medium, HTF and configuration (P03), and any equipment size (P07+). Temperatures are placeholders tied to the medium window.

**P01 gate decisions:** none received (the "User decisions" line was left as `<paste here>`). P02 therefore proceeds on the P01 *proposed* resolutions — TI table, DR "N" rows, 13-tab GUI union — as **provisional**. They are re-listed for confirmation in `HANDOFF_P02.md`.

---

## 1. Application context (instruction 1) — `[USER-DECISION REQUIRED]`

| | (a) Industrial process heat (Indian manufacturing/process plant) | (b) Storage for a CSP power block | (c) Other credible options |
|---|---|---|---|
| **What storage serves** | Process steam or hot fluid for dairy, food, textiles, pharma, chemicals; MNRE lists these as CST target sectors [SP-01] | Heat for a steam-Rankine power block after sunset | Industrial waste-heat or electrically charged "heat batteries" (e.g., a 20 MWh unit at Tata Steel, Jamshedpur, up to ~500 °C [SP-11]); PV + heat pump up to ~90 °C [SP-02]; CSP-driven cooling/desalination |
| **Delivery temperature** | ~100–250 °C. Typical saturated steam is 3–10 bar(g) (≈144–184 °C) and high-temperature hot water 145–180 °C [SP-04]. Indian industrial fuel-oil heat demand is quoted at up to 250 °C [SP-03] | Live steam for the turbine. Storage typically runs 290–565 °C with Solar Salt [SP-09], or 292/384 °C in indirect trough plants (Andasol) [SP-13] | Varies; often not solar-concentrated |
| **Typical scale in India** | Small-to-medium. The UNDP-GEF CSH programme supported CST for 100–300 °C process/cooking applications [SP-03]. MNRE estimates the industrial CST potential at ≈6.45 GW_th [SP-01] and funds CST+TES pilots up to ₹20 million each [SP-12]. A comparable operating industrial TES is 20 MWh at ≤1.8 MW discharge [SP-11] | Few plants. The national 1 MW_e research facility at Gwalpahari uses Therminol VP-1 in its trough field [SP-15]. Commercial-scale references are ~1 GWh_th (Andasol: 1,010 MWh_th, 7.5 h [SP-13]) | Pilot to commercial |
| **Implications for medium/HTF (for P03, not decided here)** | Storage window ≈150–400 °C. Synthetic oils cover 12–400 °C, but VP-1 boils at 257 °C, so ullage pressurisation/blanketing is needed above that, and its 124 °C flash point raises fire concerns [SP-10]. Solar Salt starts solidifying at ≈238 °C (fully solid at 223 °C) and is normally used at 290–565 °C [SP-09], so it is a **poor match** for a ~200 °C cold tank. Low-melting salts, pressurised water, packed-bed/concrete and PCM must be screened in P03 | Solar Salt two-tank is mature at this scale [SP-09, SP-13] | Ceramic/solid media; not "CSP thermal storage" in the assignment's sense |
| **Fit with assignment** | **Strong.** Matches the "Indian manufacturing/process-industry context" (A§0.1). "Product = delivered heat at ≥ T_min" (TI-02) is natural | Partial. Power generation is not a manufacturing process. The power block would sit outside the boundary, and the product would be heat to the steam generator | Weak (not CSP, or too low in temperature) |

**Recommendation: (a) industrial process heat** `[USER-DECISION REQUIRED]`. Reasons:
- it is the only option consistent with both the title (CSP thermal storage) and the brief (Indian manufacturing/process industry);
- it creates a real technology question for P03 (medium below the Solar Salt window), which makes the base vs alternatives comparison meaningful;
- the scale stays where Indian deployment actually is.

**Trade-off:** less published operating data than for power-block Solar Salt tanks, which matters for P23 validation. If you prefer (b), DBP-10–15 change to the 290–565 °C window and the scale ladder moves up roughly 10–100×.

## 2. System boundary (instruction 2)

See `04_drawings/Boundary_Diagram.mmd` / `.svg`.

**Inside the boundary**
- Charge interface: a charge heat exchanger if the system is indirect; a direct connection if the HTF is the storage medium.
- Storage vessel(s): hot/cold tanks, single thermocline tank or packed bed (P03).
- Charge/discharge pumps, piping, valves, strainers.
- Recirculation/bypass/off-spec diversion lines.
- Discharge heat exchanger (proposed inside the boundary).
- Heat tracing, vent/blanket system, drains, spill containment, and the instrumentation/control system.

**Outside the boundary — enters as boundary conditions**

| Outside item | Enters the model as |
|---|---|
| Solar field / receiver, its optics and pumps | S-101 supply temperature and available charge-power profile Q̇_avail(t); S-102 return conditions |
| Direct solar-to-process heat (bypassing storage) | Not modelled. Only the residual demand served by storage matters |
| Process user / plant steam or hot-fluid system | Demand profile Q̇_dem(t), T_min and return temperature T_ret at S-301/S-302 |
| Electricity grid, inert-gas/air supply | Unlimited supply at tariff; capacity limits checked (MD-41) |
| Ambient | T_amb(t), wind, dead state (T₀, P₀) |

**Product (TI-02):** heat delivered on the user side at S-302 with T ≥ T_min, for τ_dis at Q̇_dis.

## 3. Design-basis parameter table (instruction 3)

Three candidate bases, all with application (a) at Jodhpur. The machine-readable copy is `Design_Basis_Draft.csv`; assumptions are mirrored in `01_registers/Assumptions.csv` (A-001…A-032).

| ID | Parameter | Symbol | Unit | DB-1 (small SME pilot) | DB-2 (medium plant) — RECOMMENDED | DB-3 (large/cluster) | Sensitivity range | Justification / source | Provenance (SR-2) | Missing-data ref |
|---|---|---|---|---|---|---|---|---|---|---|
| DBP-01 | Application | — | — | Industrial process heat | Industrial process heat | Industrial process heat | Alt: CSP power block (DR-30) | Matches assignment's Indian manufacturing/process-industry context (A§0.1); MNRE targets CST+TES for industrial heat [SP-01, SP-02] | [USER-DECISION REQUIRED] | MD-01 |
| DBP-02 | Site | — | — | Jodhpur, Rajasthan (26.30°N, 73.02°E, 217 m) | Jodhpur, Rajasthan | Jodhpur, Rajasthan | Alt: Bhuj (Kutch), Gujarat | High-DNI region: Rajasthan DNI 1800–2600 kWh/m²/yr [SP-05]; station normals available [SP-06]; site DNI confirmed in P05 | [USER-DECISION REQUIRED] | MD-02 |
| DBP-03 | Rated discharge thermal power | Q̇_dis | MW_th | 0.5 | 2.0 | 10.0 | 0.25–20 | Scale ladder from SME pilot to cluster; DB-2 near the scale of an operating Indian industrial TES (20 MWh, ≤1.8 MW) [SP-11] | [ASSUMED-ILLUSTRATIVE] | MD-03 |
| DBP-04 | Discharge (storage) duration | τ_dis | h | 6 | 8 | 10 | 4–16 | Evening + early-morning shift coverage of 06:00–22:00 plant when solar heat is unavailable (SC-03) | [ASSUMED-ILLUSTRATIVE] | MD-05 |
| DBP-05 | Required usable energy | E_use = Q̇_dis·τ_dis | MWh_th | 3 | 16 | 100 | 1–320 | Derived from DBP-03 × DBP-04 | [CALCULATED from assumed] | MD-21 |
| DBP-06 | Charge window (effective solar hours) | t_ch | h | 7 | 7 | 7 | 5–9 | Jodhpur clear-season sunshine ~9–10 h/day [SP-07]; 7 h effective for charging after direct-use priority | [ASSUMED-ILLUSTRATIVE] | MD-04 |
| DBP-07 | Design storage thermal efficiency (for charge sizing) | η_st,des | – | 0.95 | 0.95 | 0.95 | 0.90–0.98 | Loss allowance; consistent with ≤2 %/day loss target over a cycle; to be computed in P08 | [ASSUMED-ILLUSTRATIVE] | MD-23 |
| DBP-08 | Rated charge thermal power | Q̇_ch = E_use/(η_st,des·t_ch) | MW_th | 0.451 | 2.406 | 15.04 | — | Derived; the heat source must supply Q̇_ch in addition to any direct process load (boundary condition) | [CALCULATED from assumed] | MD-04 |
| DBP-09 | Solar multiple | SM | – | n/a (outside boundary) | n/a | n/a | — | Solar field is outside the storage boundary; enters only via the S-101 charge-power profile (Boundary_Diagram) | [USER-DECISION REQUIRED] (confirm) | MD-04 |
| DBP-10 | Minimum delivered temperature (user side, S-302) | T_min | °C | 180 | 180 | 180 | 150–250 | Typical industrial saturated steam 3–10 bar(g) ≈ 144–184 °C and HTHW 145–180 °C [SP-04]; industrial heat demand up to 250 °C [SP-03] | [ASSUMED-ILLUSTRATIVE] | MD-08 |
| DBP-11 | User return temperature (S-301) | T_ret | °C | 140 | 140 | 140 | 100–170 | Condensate/hot-water return; depends on user process | [ASSUMED-ILLUSTRATIVE] | MD-08 |
| DBP-12 | Discharge HX minimum approach | ΔT_app | K | 10 | 10 | 10 | 5–20 | Typical liquid–liquid/steam-generator approach; finalised P06/P11 | [ASSUMED-ILLUSTRATIVE] | MD-25 |
| DBP-13 | Hot storage temperature (PLACEHOLDER) | T_hot | °C | 300 | 300 | 300 | 250–400 | Must be ≥ T_min + ΔT_app; upper end set by medium stability (P03). Trough/LFR CST range 60–400 °C [SP-02] | [ASSUMED-ILLUSTRATIVE] — finalised P03 | MD-06 |
| DBP-14 | Cold storage temperature (PLACEHOLDER) | T_cold | °C | 200 | 200 | 200 | 150–240 | Must be ≥ T_ret + ΔT_app and ≥ freezing point + margin of the medium (P03) | [ASSUMED-ILLUSTRATIVE] — finalised P03 | MD-07 |
| DBP-15 | Heat-source supply temperature at S-101 | T_S101 | °C | 310 | 310 | 310 | 260–410 | T_hot + 10 K charge approach (zero if direct system) | [ASSUMED-ILLUSTRATIVE] | MD-19 |
| DBP-16 | Plant operating schedule | — | h/d; d/yr; h/yr | 16; 300; 4800 | 16; 300; 4800 | 16; 300; 4800 | 8–24 h/d; 250–350 d/yr | Two-shift Indian SME/medium plant (06:00–22:00) | [ASSUMED-ILLUSTRATIVE] | MD-15 |
| DBP-17 | Cycles per year | N_cyc | cycles/yr | 300 | 300 | 300 | 250–330 | One charge/discharge cycle per operating day | [ASSUMED-ILLUSTRATIVE] | MD-16 |
| DBP-18 | Design hold time (charged, idle) | τ_hold | h | 16 | 16 | 16 | 8–40 | Overnight + non-operating-day hold; 72 h extended outage case for freeze/cool-down (SC-10) | [ASSUMED-ILLUSTRATIVE] | MD-05 |
| DBP-19 | Cycle time | t_cycle | h | 24 | 24 | 24 | 24 (daily) | Daily solar cycle | [ASSUMED-ILLUSTRATIVE] | MD-14 |
| DBP-20 | Availability target | A | – | 0.95 | 0.95 | 0.95 | 0.90–0.98 | Screening target; storage availability for process supply | [ASSUMED-ILLUSTRATIVE] | MD-17 |
| DBP-21 | Planned downtime | — | d/yr | 14 | 14 | 14 | 7–30 | Annual inspection/maintenance window | [ASSUMED-ILLUSTRATIVE] | MD-18 |
| DBP-22 | Design life | n | yr | 25 | 25 | 25 | 20–30 | Common CSP/industrial convention (e.g., 25-yr period in SolarPACES LCOE note [SP-14]) | [ASSUMED-ILLUSTRATIVE] | MD-16 |
| DBP-23 | Turndown (min/rated discharge flow) | r_TD | – | 0.30 | 0.30 | 0.30 | 0.20–0.50 | Limited by pump minimum flow and HX control (P09/P12) | [ASSUMED-ILLUSTRATIVE] | MD-20 |
| DBP-24 | Allowable heat loss | f_loss | % of E_nom per day | ≤3 | ≤2 | ≤1.5 | 0.5–5 | Larger tanks have lower surface/volume; well-insulated large salt tanks ≈1 K/day [SP-08] | [ASSUMED-ILLUSTRATIVE] | MD-22 |
| DBP-25 | Allowable line velocity | v_max | m/s | ≤2.5 (discharge); ≤1.0 (pump suction) | same | same | 0.5–3.0 | Common liquid-line practice; to be sourced in P05 (SR-5) | [ASSUMED-ILLUSTRATIVE] — verify P05 | MD-28 |
| DBP-26 | Allowable ΔP per circuit (friction + equipment, excl. static head) | ΔP_allow | bar | 3.0 | 3.0 | 3.0 | 1–5 | Screening limit for pump-head budgeting; sensitivity in P15 | [ASSUMED-ILLUSTRATIVE] | MD-28 |
| DBP-27 | Design ambient — minimum | T_amb,min | °C | 2 | 2 | 2 | −2 to 8 | Below mean Jan minimum ≈9 °C [SP-07]; extreme value to be confirmed P05 | [ASSUMED-ILLUSTRATIVE] — verify P05 | MD-34 |
| DBP-28 | Design ambient — annual mean | T_amb,mean | °C | 27 | 27 | 27 | 24–30 | Monthly normals 17.4 °C (Jan) to 34.6 °C (May) [SP-06] | [ASSUMED-ILLUSTRATIVE] — verify P05 | MD-34 |
| DBP-29 | Design ambient — maximum | T_amb,max | °C | 46 | 46 | 46 | 42–50 | Above mean May maximum ≈41 °C [SP-07]; extreme value to be confirmed P05 | [ASSUMED-ILLUSTRATIVE] — verify P05 | MD-34 |
| DBP-30 | Design wind speed (heat-loss case) | u_wind | m/s | 5 | 5 | 5 | 1–10 | Monthly mean ≈2.0–4.0 m/s (4.4–8.9 mph) [SP-07] | [ASSUMED-ILLUSTRATIVE] — verify P05 | MD-34 |
| DBP-31 | Dead state | T₀; P₀ | K; kPa | 298.15; 101.325 | 298.15; 101.325 | 298.15; 101.325 | T₀ 290–310 K | Standard reference; site mean (~300 K, ~98.8 kPa at 217 m) as sensitivity | [ASSUMED-ILLUSTRATIVE] | MD-35 |
| DBP-32 | Simultaneous charge/discharge | — | — | Allowed at part load | Allowed at part load | Allowed at part load | — | Needed during cloud transients/shift overlap (SC-04); not a rated design point | [ASSUMED-ILLUSTRATIVE] | MD-19 |
| DBP-33 | Cost basis | — | — | INR, 2026 | INR, 2026 | INR, 2026 | — | Indian context; USD rate dated in P14 | [ASSUMED-ILLUSTRATIVE] | MD-45 |
| DBP-34 | Value of charged heat (C_feed) | c_heat | INR/kWh_th | 0 (option a) | 0 (option a) | 0 (option a) | 0 to levelised solar-heat cost (option b) | TI-28 — user decision; solar field outside boundary | [USER-DECISION REQUIRED] | MD-46 |

**Consistency checks (by hand, no sizing):**
- E_use = Q̇_dis·τ_dis → 0.5×6 = 3; 2×8 = 16; 10×10 = 100 MWh_th.
- Q̇_ch = E_use/(0.95×7 h) → 0.451, 2.406, 15.04 MW_th.
- Temperature ordering for every base: T_hot (300) ≥ T_min + ΔT_app (190); T_cold (200) ≥ T_ret + ΔT_app (150); T_S101 (310) > T_hot.
- Whether T_cold clears the medium's freezing margin is a P03 kill criterion.

## 4. Candidate bases and recommendation (instruction 4)

| | DB-1 small SME pilot | **DB-2 medium plant (recommended)** | DB-3 large / cluster |
|---|---|---|---|
| Q̇_dis × τ_dis | 0.5 MW_th × 6 h = 3 MWh_th | **2 MW_th × 8 h = 16 MWh_th** | 10 MW_th × 10 h = 100 MWh_th |
| Typical user | Single dairy/textile unit, one evening shift | Medium food/textile/pharma plant, 06:00–22:00 two-shift operation | Large chemical plant or shared cluster supply |
| Scale evidence | Within the MNRE pilot-funding envelope (≤ ₹20 M support) [SP-12] | Same order as the operating 20 MWh / ≤1.8 MW industrial TES at Tata Steel [SP-11] | Order of 1/10 of a commercial CSP storage system (Andasol, 1,010 MWh_th) [SP-13] |
| Strengths | Simple, cheap | Realistic for India and large enough for meaningful vessel and pressure-drop engineering (multi-tank options, pump selection) | Economies of scale |
| Weaknesses | High surface/volume → losses dominate; small pipes make ΔP trivial | — | Beyond current Indian process-heat practice; less defensible as "illustrative" |

**Recommend DB-2** `[USER-DECISION REQUIRED]`. DB-1 and DB-3 stay as sensitivity bounds on scale (Q̇_dis 0.25–20 MW_th) for P15.

## 5. Missing-data disposition after P02

Every MD item from P01 now has either a proposed value/range or an owner phase. The full disposition table is appended to `00_admin/Missing_Data_List.md`. Items still open belong to later phases by design: medium properties (P03/P05), costs (P05/P14), set points (P12), tolerances (P06).

## 6. Preliminary sources used in P02 (screening only — SR-1)

| Source ID | Description (preliminary, verify in P05) |
|---|---|
| SP-01 | MNRE, Concentrated Solar Thermal web page (CST technologies, industrial potential 6.45 GWth) — mnre.gov.in |
| SP-02 | SolarQuarter (2026-09-09), MNRE RE-RTD call for CST + TES for industrial green heat — temperature ranges per technology |
| SP-03 | Solarthermalworld (UNDP-GEF CSH project interview) — industrial heat up to 250 °C; CST for 100–300 °C |
| SP-04 | Thermax dairy/food processing pages — typical steam 3–10 bar(g), high-temperature hot water 145–180 °C |
| SP-05 | TERI/Dalmia DPR (Bap, Jodhpur), via Scribd — DNI over Rajasthan 1800–2600 kWh/m²/yr |
| SP-06 | JMA/WMO monthly normals, Jodhpur station 42339 (26.30°N, 73.02°E, 217 m) |
| SP-07 | weather2travel / climate-zone (1991–2020 normals) — Jodhpur mean min/max, monthly mean wind |
| SP-08 | Prieto et al., J. Energy Storage (2024) — well-insulated molten-salt tanks ≈1 K/day loss |
| SP-09 | DLR Energies 18:6308 / Fraunhofer ISE / DLR report 2022-04 — Solar Salt solidification 223–238 °C, use 290–565 °C |
| SP-10 | Eastman Therminol VP-1 product data — 12–400 °C, normal boiling 257 °C, flash point 124 °C |
| SP-11 | Kraftblock/Tata Steel (2025–26 news) — 20 MWh industrial TES, ≤1.8 MW discharge, Jamshedpur |
| SP-12 | Constructionworld / SolarQuarter — MNRE support up to ₹20 million per CST+TES pilot |
| SP-13 | Andasol (SolarPACES/NREL, Wikipedia) — 2-tank indirect, 7.5 h, 1010 MWh_th, 292/384 °C |
| SP-14 | SolarPACES/NREL Dhursar page — LCOE note uses 25-year period |
| SP-15 | SolarPACES/NREL "National Solar Thermal Power Facility" page — IIT Bombay 1 MW, Gurgaon, trough field with Therminol VP-1 |

These were found by web search in P02 and only the search-result text was read. Each must be opened and verified, and moved into `Source_Register.csv`, in P05. No DOI is claimed.
