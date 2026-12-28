# CALC-13 — Utilities, Environmental Outputs and Waste

**Project:** ENERGY-025 · **Phase:** P13 · **Status:** DRAFT for review · **Engine:** `03_calcs/calc13_engine.py` → `CALC-13_results.json`; this file from `calc13_md.py`. Independent check: `independent_checks/CALC13_independent.py` (7/7 PASS). Python stands in for MATLAB `utilities_model.m`; nothing here has been run in MATLAB.

**Labels:** [CALCULATED] = from CALC-07…CALC-11 results; A-131…A-148 = [ASSUMED-ILLUSTRATIVE]; SRC-xx = sourced. Every utility figure below states its basis. No regulatory compliance is claimed (SR-6).

## 1 Objective, boundary and basis

| Item | Basis |
|---|---|
| Objective | Quantify utilities per scenario (charge, hold, discharge) and per year, peak and average demand; quantify environmental outputs and waste; list reuse/recovery options (assignment §15.1–15.15, Project §14) |
| Boundary | As CALC-10: CSP/heat-source interface (S-101) → storage → HX-D → user interface (S-301/302). Host-plant utilities (DM-water plant, cooling-water system, fire water, buildings, lighting) are outside; their draw from this system is quantified where the system creates it |
| Operating year | 300 daily cycles at the CALC-10 **design day** (annual-mean ambient) + 65 standby days at the H2 hold-loss rate (A-131, A-146). The cold day (2 °C) gives peaks only |
| Scenario mapping | charge = period C (08–15 h, 7 h); hold = H2 (22–06 h, 8 h); discharge = D2 (16–22 h, 6 h); D1 (06–08 h) and H1 (15–16 h) are also listed. Values are period averages from CALC-10 (`CALC-10_results_full.json`) |
| Base configuration | B + M4: N₂ cushion (PK-601) with vent condenser E-701 (default D-10.1). CALC-10 ran without E-701; the vent residual with E-701 is applied here by post-processing (DR-68) |
| Grid emission factor | **0.675 tCO₂/MWh**: CEA CO₂ Baseline Database v22.0, all-India weighted average, FY 2025-26; sensitivity **0.71** (v21.0, FY 2024-25) [SRC-21]. CEA publishes all-India (single grid) factors. No Rajasthan-specific factor was found in CEA material; third-party state/regional factors were not used (A-147). The CEA PDFs could not be opened (fetch failed). The values come from CEA search-result text and two secondary summaries, so the status is SNIPPET — VERIFY |

## 2 Utility demand by scenario (period-average kW)

Equation EQ-U01: P_total = P_pumps + P_N₂ + P_IA + P_controls + P_fans + P_make-up + P_tracing. Pump power is the CALC-10 electrical input (η_p 0.60, η_m 0.90, η_VFD 0.95; A-097, A-101). EQ-U02: P_N₂ = ṁ_N₂ · e_N₂, with e_N₂ = e_PSA/ρ_N₂,n + w_booster.

**Table 2.1 — Base**

| Scenario | Period | h | Pumps | N₂ supply | Instr. air | Controls | Fdn fans | Make-up | Tracing | **Total** | N₂ (kg/h) | Heat loss (kW_th) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| charge | C | 7 | 0.00 | 0.00 | 0.16 | 1.50 | 0.00 | 0.038 | 0 | **1.70** | 0.000 | 29.1 |
| hold | H2 | 8 | 0.00 | 0.14 | 0.16 | 1.50 | 0.00 | 0.000 | 0 | **1.80** | 0.443 | 10.7 |
| discharge | D2 | 6 | 1.50 | 2.57 | 0.16 | 1.50 | 0.00 | 0.000 | 0 | **5.73** | 8.036 | 20.1 |
| discharge D1 | D1 | 2 | 1.58 | 3.33 | 0.16 | 1.50 | 0.00 | 0.000 | 0 | **6.58** | 10.407 | 24.1 |
| hold H1 | H1 | 1 | 0.00 | 0.08 | 0.16 | 1.50 | 0.00 | 0.000 | 0 | **1.74** | 0.246 | 13.7 |
| **Daily cycle** | — | 24 | | | | | | | | **75.6 kWh** | | |

**Table 2.2 — Alt-1**

| Scenario | Period | h | Pumps | N₂ supply | Instr. air | Controls | Fdn fans | Make-up | Tracing | **Total** | N₂ (kg/h) | Heat loss (kW_th) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| charge | C | 7 | 7.29 | 0.00 | 0.16 | 1.50 | 0.10 | 0.000 | 0 | **9.05** | 0.000 | 21.8 |
| hold | H2 | 8 | 0.00 | 0.06 | 0.16 | 1.50 | 0.10 | 0.000 | 0 | **1.82** | 0.228 | 7.3 |
| discharge | D2 | 6 | 0.94 | 0.06 | 0.16 | 1.50 | 0.10 | 0.000 | 0 | **2.75** | 0.228 | 16.9 |
| discharge D1 | D1 | 2 | 0.96 | 0.06 | 0.16 | 1.50 | 0.10 | 0.000 | 0 | **2.78** | 0.228 | 20.7 |
| hold H1 | H1 | 1 | 0.00 | 0.06 | 0.16 | 1.50 | 0.10 | 0.000 | 0 | **1.82** | 0.228 | 9.6 |
| **Daily cycle** | — | 24 | | | | | | | | **101.8 kWh** | | |

**Table 2.3 — Alt-2**

| Scenario | Period | h | Pumps | N₂ supply | Instr. air | Controls | Fdn fans | Make-up | Tracing | **Total** | N₂ (kg/h) | Heat loss (kW_th) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| charge | C | 7 | 0.00 | 0.00 | 0.12 | 1.50 | 0.10 | 0.000 | 0 | **1.72** | 0.000 | 19.6 |
| hold | H2 | 8 | 0.00 | 0.00 | 0.12 | 1.50 | 0.10 | 0.000 | 0 | **1.72** | 0.010 | 6.4 |
| discharge | D2 | 6 | 1.07 | 0.00 | 0.12 | 1.50 | 0.10 | 0.000 | 0 | **2.79** | 0.010 | 17.3 |
| discharge D1 | D1 | 2 | 1.10 | 0.00 | 0.12 | 1.50 | 0.10 | 0.000 | 0 | **2.82** | 0.010 | 21.9 |
| hold H1 | H1 | 1 | 0.00 | 0.00 | 0.12 | 1.50 | 0.10 | 0.000 | 0 | **1.72** | 0.010 | 9.2 |
| **Daily cycle** | — | 24 | | | | | | | | **49.9 kWh** | | |

**Notes.** (1) Base: charging is by the heat-source plant's pressure (direct charging), so P-201 runs only in discharge. Alt-1: P-101 returns oil to the heat source during charge (7.3 kW average), which is why Alt-1 charge demand is highest. (2) N₂ in the base case is admitted during discharge and hold, when the cushion gas cools and contracts. It is vented during charge. (3) Heat tracing is zero in the normal cycle: oil lines take ≈68 h to cool to the pumpability limit (CALC-08). (4) "Make-up" is PK-704 pump energy with M4.

## 3 Peak and average electrical demand

| kW | Base | Alt-1 | Alt-2 | Basis |
|---|---|---|---|---|
| Highest period average | 6.58 | 9.05 | 2.82 | Table 2 |
| Coincident peak (rated running loads) | 9.83 | 12.94 | 4.84 | Base: P-201 at rated shaft/(η_m η_VFD) + PK-601 at design 15.6 kg/h + IA + controls. Alt-1: P-101 rated input (largest) + fan + tracing design + IA + controls. Alt-2: P-201 rated + fan + tracing + IA + controls |
| Connected load (incl. standby units) | 17.17 | 32.40 | 10.39 | Motor frames from CALC-09 (base 2 × 4 kW; Alt-1 2 × 11 + 2 × 3 kW; Alt-2 2 × 3 kW) + packages + tracing + fans + controls |
| Annual average | 2.91 | 3.82 | 2.04 | Annual MWh / 8 760 h |

## 4 Annual utility summary

**Table 4.1 — Electricity (MWh/yr)**

| End use | Base | Alt-1 | Alt-2 | Basis |
|---|---|---|---|---|
| Circulation/return pumps (CALC-10 × 300) | 3.642 | 17.574 | 2.580 | W_el per cycle (CALC-10) × 300 |
| N₂ supply (PSA + booster) | 7.209 | 0.329 | 0.015 | e_PSA 0.32 kWh/Nm³ (A-133, range 0.19–0.5) + base booster 0.0645 kWh/kg (CALC-11) |
| Instrument air | 1.399 | 1.395 | 1.048 | A-135 bleed and stroke model × 0.11 kWh/Nm³ (A-134) |
| Controls, instruments, HMI, UPS, panel cooling | 13.140 | 13.140 | 13.140 | 1.5 kW continuous (A-132, range 0.8–3.0) |
| Foundation cooling fans | 0.000 | 0.876 | 0.876 | 0.10 kW average, 8 760 h (A-138) |
| Heat tracing | 0.060 | 0.161 | 0.165 | Base 0.3 kW × 200 h; Alt 0.67/0.69 kW × 15 d × 24 h × 0.6 (A-137) |
| Make-up pumps (PK-704) | 0.081 | 0.000 | 0.000 | 0.1 kW (CALC-11 §5 estimate) × 2.7 h/day |
| Drain/first-fill transfer pump P-703 | 0.000 | 0.015 | 0.015 | 1.5 kW × 10 h/yr |
| Immersion heaters | 0.000 | 0.000 | 0.000 | NOT APPLICABLE: none in the design (see §4.4) |
| **Total** | 25.531 | 33.490 | 17.840 |  |
| Range: N₂ supply (MWh) | 4.87–10.45 | 0.20–0.51 | 0.01–0.02 | e_PSA range |
| Range: controls (MWh) | 7.0–26.3 | 7.0–26.3 | 7.0–26.3 | A-132 range |

**Finding.** In the base and Alt-2 cases, circulation pumping is not the main electricity use: controls, instrumentation and panel cooling (an assumed 1.5 kW running all year) are three to four times larger. In Alt-1, the charge-return pump P-101 dominates (18.4 MWh/yr). In the base case, N₂ generation (7.2 MWh/yr) is also nearly twice the pump energy (4.0 MWh/yr). P10 showed that the cushion vents its gas inventory every charge, and the PSA then has to remake that N₂. The parasitic electricity is 0.4–0.7 % of delivered heat (4 800 MWh_th/yr) in every case, so it does not decide the technology choice. It does matter for OPEX (P14). Note that the cold-side cushion option M3 is **not** a remedy here: in CALC-10, M3 raises N₂ use from 72.8 to 268.8 kg/cycle while it cuts steam venting. N₂ recovery from the PV-601B vent (RR-6) is the option to test in P15.

**Table 4.2 — Other utilities and consumables (per year)**

| Utility | Base | Alt-1 | Alt-2 | Basis / note |
|---|---|---|---|---|
| Inert gas N₂ (t/yr; Nm³/yr) | 22.5; 17,993 | 1.29; 1,029 | 0.059; 47 | CALC-10 U-601 × 300 + standby (A-136). Base peak 10.4 kg/h (D1), design 15.6 kg/h. If Alt cases use bottled N₂ instead of a small generator: ≈147 / 7 cylinders/yr at 7 Nm³ (A-148) |
| Instrument air (Nm³/h; Nm³/yr) | 1.45; 12,720 | 1.45; 12,684 | 1.09; 9,531 | Pneumatic spring-return actuators (fail-safe; D-13.1). Base: taken from the PK-601 feed-air compressor. Alt: small IA package or host header |
| Demineralised/deaerated water (t/yr) | 77.3 | 0 | 0 | Base: make-up 8.1 with E-701 (68.0 without) + inspection refill 69.3 (one vessel/yr, A-144) |
| Raw water to DM plant (m³/yr) | 96.6 | 0 | 0 | ×1.25 (A-140) |
| Cooling water (m³/yr) | 37.5 (SC-701, intermittent 0.5 m³/h) | 0 | 0 | 15 min/day sampling (A-139). E-701 is cooled by a 1 kg/s slip-stream of cold-leg storage water, not by cooling water. No foundation or equipment cooling water: foundation cooling is by air (A-138) |
| Water-conditioning chemicals (kg/yr) | 10 | 0 | 0 | Illustrative; the rate depends on a water-chemistry specification (A-141) |
| Heat-transfer oil make-up (t/yr) | 0 | 1.11 with condensate returned (4.80 if not) | 0.059 | Degradation 1 %/yr of inventory (A-111) + vent loss (CALC-10) |
| Steam / heating utility | 0 | 0 | 0 | Not applicable: the system produces hot water. Thermal input comes from the CSP/heat-source interface: 16.6/16.3/16.3 MWh_th per cycle (CALC-10) |
| Refrigeration | 0 | 0 | 0 | Not applicable |
| Fuel | 0 | 0 | 0 | Not applicable: no fired equipment inside the boundary. The user's backup boiler is outside the boundary |
| Solvents | 0 | 0 | 0 | Not applicable. Spill clean-up uses absorbents (§6) |
| Treatment utilities | DM water plant (host) | — | — | Base only |

**4.4 Items examined and found not applicable or negligible.** *Immersion heaters:* none are specified. Water cannot freeze in a heated store at Jodhpur, and T66 pours at −32 °C (PR-T06). Pumpability below 11 °C is handled by tracing and drain-back. First-fill preheating uses the heat source. *Foundation cooling water:* air cooling is assumed (A-138), following commercial CSP salt-tank practice, where air is forced through pipes in the concrete base mat [SRC-60]. Screening duty: to hold the soil interface at 90 °C, the floor flux through the 0.5 m, k 0.15 W/m·K foundation layer (A-075) is 0.3 × (230 − 90) ≈ 42 W/m². That is ≈1.6 kW over 38.5 m² (Alt-1) and ≈2.4 kW over 57.6 m² (Alt-2). With an air ΔT of 20 K, the air flow is ≈0.08–0.12 kg/s, and at an assumed 500 Pa duct ΔP and fan efficiency 0.5 the fan shaft power is ≈0.07–0.11 kW. A-138 (0.10 kW average, 0.25 kW rated) is consistent with this estimate. At the 75 °C limit (DR-67), the duty rises ≈11 %. *Fire water and wash-down:* host-plant systems. The demand depends on the fire-protection philosophy (OI-49, P14).

## 5 Environmental outputs

**Table 5.1 — Thermal losses**

| Item | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Vessel/store loss (kWh/cycle) | 275.1 | 189.4 | 171.2 |
| Piping incl. idle cool-down (kWh/cycle) | 179.4 | 141.5 | 148.8 |
| HX-D casing (kWh/cycle) | 16.0 | 24.0 | 24.0 |
| Vent latent/sensible, residual after E-701 (kWh/cycle) | 48.2 | 0.0 | 0.0 |
| **Total per cycle (kWh)** | 518.7 | 354.9 | 344.1 |
| Cold-day total (kWh/cycle) | 572.7 | 383.9 | 372.5 |
| Standby day (kWh/day) | 257 | 176 | 155 |
| **Annual thermal loss (MWh_th/yr)** | **172.3** | **117.9** | **113.3** |
| Delivered heat (MWh_th/yr) | 4,800 | 4,800 | 4,800 |
| Loss / delivered | 3.59 % | 2.46 % | 2.36 % |
| Motor/VFD losses (MWh/yr, electrical origin) | 0.53 | 2.55 | 0.37 |

EQ-U03: Q_loss,yr = N_cyc · Q_cyc + N_idle · 24 · Q̇_H2. The standby-day term holds the H2 rate for 24 h. That is conservative, because a cooling store loses heat more slowly. Without E-701, the base vent would add 166 kWh/cycle, or 49.8 MWh/yr. With E-701, about 118 kWh/cycle of it returns to the cold leg (§7).

**Table 5.2 — Emissions and off-gas (per year)**

| Output | Base | Alt-1 | Alt-2 | Nature / basis |
|---|---|---|---|---|
| CO₂ from grid electricity (t/yr) at 0.675 | 17.2 | 22.6 | 12.0 | EQ-U04: m_CO₂ = E_el · EF (SRC-21) |
| CO₂ at 0.710 (t/yr) | 18.1 | 23.8 | 12.7 | Sensitivity |
| N₂ vented (t/yr) | 21.8 | 1.16 | 0.053 | Inert, non-toxic; an asphyxiation hazard in enclosed spaces (HZ-21) |
| Water vapour vented (t/yr) | 5.1 with E-701 (65.0 without) | — | — | Plume and noise at the vent outlet; no pollutant |
| T66 vapour to atmosphere (t/yr) | 0 | 0.090 with E-701 (3.78 without) | 0.0018 (no condenser) | Organic vapour (VOC), flammable and odorous. E-701 condensation is 98 % (CALC-11) |
| Combustion emissions (SOx, NOx, PM) | 0 | 0 | 0 | No fuel is burned inside the boundary |

Avoided emissions from solar heat replacing boiler fuel are outside this phase. P14/P15 can assess them if the user names a counterfactual fuel.

**Table 5.3 — Liquid effluent and wastes (per year)**

| Stream | Base | Alt-1 | Alt-2 | Classification to verify (RC-xx) |
|---|---|---|---|---|
| Wastewater: sample-line drain W-703 (t/yr) | 3.0 | — | — | Hot conditioned water; cool before discharge to the host ETP/drain (RC-08) |
| Wastewater: vessel inspection drain (t/yr) | 69.3 (one 69 t vessel/yr) | — | — | Bulk hot water; reuse recommended (§7) |
| DM-plant reject (m³/yr, at host) | 19.3 | — | — | Host plant |
| Degraded heat-transfer oil (t/yr) | — | 1.02 (+3.69 vent condensate if not returned) | 0.058 | **Used oil** under the HOWM Rules 2016 definition, which includes heat-transfer oil; Schedule I 5.1 [SRC-58] (RC-09) |
| Oil inventory at risk in a spill (t) | — | 102.3 (bund ≥ 135 m³ at 300 °C) | 6.34 (bund ≥ 8.6 m³) | Spilled oil and contaminated soil/absorbents: Schedule I 5.2 (residues containing oil) [SRC-58] |
| Insulation in place: mineral wool / Al cladding (t) | 23.0 / 1.45 | 13.5 / 0.77 | 13.2 / 0.73 | End-of-life waste. Oil-soaked insulation (Alt) is hazardous waste |
| Insulation/cladding replacement (kg/yr) | 490 | 286 | 278 | 2 %/yr of installed mass (A-142) |
| Maintenance waste (kg/yr): strainer debris, filter elements, gaskets/packing, absorbents/rags, filler fines | 27 | 59 | 37 | A-143 (illustrative). Oil-wet items (Alt): Schedule I 5.2 / 35.1 [SRC-58] |
| Rejected product | 0 | 0 | 0 | Off-spec charge is diverted to the cold header (XV-102) and kept in the system. Nothing is rejected |
| Solid residues (Alt-1 filler fines) | — | 20 kg/yr (in strainer debris) | — | Oil-wet: 5.2 |

## 6 Spill and degraded medium

- **Base:** a hot-zone release flashes 21.2 % of the water to steam at 1 atm (EQ-U05, IAPWS-95; IF97 check 21.2 %). For one vessel (69.3 t), that is ≈14.7 t of steam. The rest is near-boiling water. The water is conditioned but not toxic, so the hazard is thermal (HZ-04). The cushion gas holds an isothermal expansion energy of ≈284 MJ across the four vessels at the largest gas volume (ideal-gas upper-bound indicator). This is stored-energy information for P14 relief and layout, not a consequence model.
- **Alt-1:** 102.3 t of T66 (99.3 t in the bed pores and plenums, plus 3 m³ outside). A bund for 110 % of the hot oil volume needs ≈135 m³ (ρ 808 kg/m³ at 300 °C, CoolProp INCOMP::T66). This assumes a tank-floor failure drains the pore oil. Degradation products (low and high boilers) are removed with the 1 %/yr purge.
- **Alt-2:** 6.34 t of oil. The concrete itself cannot spill. A tube leak inside the concrete is hard to locate and contaminates the module (HZ-05).

## 7 Reuse and recovery opportunities

| # | Opportunity | Case | Quantified effect | Status |
|---|---|---|---|---|
| RR-1 | Vent condenser E-701: condense cushion vent steam into the cold leg | Base | Recovers ≈118 kWh/cycle (≈35 MWh/yr). Make-up water falls from 68.0 to 8.1 t/yr | In design (M4) |
| RR-2 | Return E-701/V-701 oil condensate to the system after quality check | Alt-1 | Avoids 3.69 t/yr of used oil. Make-up falls to 1.11 t/yr | Recommended. The condensate is enriched in low boilers, so analyse it before returning it (OI-51) |
| RR-3 | Keep the inspection drain in a temporary tank and refill with it | Base | Saves ≈69 t/yr of DM water and the same amount of wastewater; recovers sensible heat if refilled hot | Recommended (OI-50) |
| RR-4 | Send degraded T66 to an authorised re-refiner/recycler (HOWM Rule 9 / Schedule IV route) instead of disposal | Alt-1/2 | 1.02 / 0.058 t/yr | VERIFY with RSPCB (RC-09) |
| RR-5 | Drain-back or shorter hot headers to cut idle-line cool-down | All | Idle-line cool-down is 113.7 / 84.3 / 88.3 kWh/cycle, which is 22 / 24 / 26 % of the per-cycle loss (CALC-10 Q_line_restart). That is the upper bound of the recovery | P15 |
| RR-6 | Recover N₂ vented through PV-601B during charge: low-pressure receiver and recompression, instead of venting and regenerating by PSA | Base | Upper bound 7.2 MWh/yr of PSA electricity and 21.8 t/yr of N₂, less the recompression energy. M3 is not an alternative, because it raises N₂ use (268.8 kg/cycle, CALC-10) | P15 (not designed) |
| RR-7 | Reuse the sample-cooler cooling water (closed loop) | Base | 37.5 m³/yr | Minor |
| RR-8 | Reuse undamaged insulation; send Al cladding to recycling | All | 0.7–1.4 t of Al at end of life | Normal practice |

## 8 Calculation documentation (Project §23 format)

| Field | Content |
|---|---|
| Objective / design basis | §1 |
| Governing equations | EQ-U01 demand sum; EQ-U02 N₂ electricity; EQ-U03 annual thermal loss; EQ-U04 CO₂ = E·EF; EQ-U05 flash fraction x = (h_l(T) − h_f(1 atm))/h_fg(1 atm) |
| Variables and units | P [kW], E [MWh], ṁ [kg/h], e_N₂ [kWh/kg], EF [tCO₂/MWh], Q [kWh_th], x [–] |
| Substitution (base N₂ example) | e_N₂ = 0.32/1.2506 + 0.0645 = 0.3204 kWh/kg; N₂ = 300 × 72.81 + 65 × 10.1 = 22,502 kg → 7.21 MWh/yr |
| Dimensional check | kWh/kg × kg = kWh ✓; MWh × t/MWh = t ✓; (J/kg)/(J/kg) = – ✓ |
| Reasonableness | Parasitic electricity 0.4–0.7 % of delivered heat. Thermal loss 2.4–3.6 % of delivered heat. Both are low single-digit percentages, as expected for a well-insulated daily-cycling store |
| Independent check | `independent_checks/CALC13_independent_results.md`: 7/7 PASS |
| Uncertainty | U-38 controls load; U-39 PSA energy; U-40 IA bleed; U-41 grid EF; U-42 standby-day loss model |

## 9 Limitations

- Auxiliary loads are estimates (A-132…A-138), not vendor data. The controls/panel-cooling load is the largest single electricity use and also the least certain.
- The standby-day loss is an upper bound. Restart reheating of cooled lines is booked in CALC-10 only for daily idle periods.
- Waste quantities are screening estimates. Classification under the HOWM Rules and consent conditions must be confirmed with RSPCB (Regulatory_Checklist RC-08/09).
- CALC-10 has no E-701 in the base run. The M4 residual here is a post-processing adjustment (DR-68) and must be modelled directly in MATLAB `energy_balance.m`.

## 10 Hand-off to P14 (utility quantities)

| Quantity (per year) | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Electricity (MWh) | 25.53 | 33.49 | 17.84 |
| Coincident peak (kW) | 9.8 | 12.9 | 4.8 |
| N₂ (t) | 22.502 | 1.287 | 0.059 |
| DM water (t) | 77.3 | 0 | 0 |
| Cooling water (m³) | 37.5 | 0 | 0 |
| Oil make-up (t) | 0 | 1.11 | 0.059 |
| Used oil for disposal/recycling (t) | 0 | 1.02 | 0.058 |
| Thermal loss (MWh_th) | 172.3 | 117.9 | 113.3 |
| CO₂ (t) | 17.2 | 22.6 | 12.0 |
| Insulation replacement (kg) | 490 | 286 | 278 |
| Maintenance waste (kg) | 27 | 59 | 37 |

