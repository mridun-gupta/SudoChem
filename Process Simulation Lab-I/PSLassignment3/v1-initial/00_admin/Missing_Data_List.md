# ENERGY-025 — Missing-Data List v0.1 (P01)

**Finding.** The assignment gives **no numerical design values and no configuration choices**. It names the categories of input it needs (§4) and the equations to use (§5–§8, §16–§17), but every value below is missing.

The only contextual facts stated are:
- **sector:** Energy and Renewable Industrial Systems;
- **context:** India, manufacturing/process industry;
- **subject:** CSP thermal storage, with emphasis on the storage vessel and pressure drop;
- **nature:** preliminary academic exercise, not a certified design.

**Rules.**
- No value is proposed in P01 (SR-1; prompt constraint).
- "Proposed handling" says *how and when* each gap closes. Values are proposed in P02/P03 as `[ASSUMED-ILLUSTRATIVE]`, sourced in P05, or decided by you at a gate.
- Blocking: **B** = blocks the next gate. **L** = needed later.

| MD | Parameter | Symbol [unit] | What the assignment says | Needed by (RTM) | Proposed handling | Resolve at | Blocking |
|---|---|---|---|---|---|---|---|
| MD-01 | Application: industrial process heat vs CSP power block vs other | — | Not stated. "Indian manufacturing/process-industry context" vs "CSP" (DR-30) | A§2.1, A§3.1, P§6.1.2 | Compare options and recommend | P02 gate (user) | B |
| MD-02 | Site (state/location), regulatory jurisdiction | — | "Indian … context" only | A§0.1, A§15.16, A§16.12 | Propose a high-DNI Indian location; confirm climate data in P05 | P02 gate | B |
| MD-03 | Rated discharge thermal power | Q̇_dis [W] | §4 "design throughput" — no value or basis (DR-28) | A§4.1, A§2.2 | Illustrative options at 2–3 scales | P02 gate | B |
| MD-04 | Charge power / charging window / solar multiple | Q̇_ch [W], t_ch [s] | Not stated | A§4.1, P§6.1.1 | Derive from charge window and duration | P02 | B |
| MD-05 | Storage (discharge) duration; hold time | τ_dis, τ_hold [s] | §4 "residence time" — no value (TI-18) | A§4.21, A§5.6b | Illustrative options | P02 gate | B |
| MD-06 | Hot storage temperature | T_hot [K] | §4 "operating temperature" — no value | A§4.17 | Tied to medium window | P03 | B |
| MD-07 | Cold storage temperature | T_cold [K] | As above | A§4.17 | Tied to freeze margin and application | P03 | B |
| MD-08 | Minimum delivered temperature and delivery conditions at the discharge interface | T_min [K] | §4 "target product specification" — none (TI-03) | A§4.9, A§18.14 | Depends on application | P02 | B |
| MD-09 | Storage medium and HTF identity and composition | x_i [–] | Not stated; P§5 forbids assuming | A§4.3, A§5.20, A§6.1 | Technology/medium screening | P03 gate | B |
| MD-10 | Thermophysical properties ρ(T), cp(T), μ(T), k(T) | SI | §4 lists categories only | A§4.4–4.6 | Literature/databases | P03 (screening) → P05 | B (screening) |
| MD-11 | Phase and stability data: freezing/liquidus, upper stability limit, vapour pressure, impurity limits, moisture of as-received medium | [K], [Pa], [mass frac] | §4 "phase/property data", "purity", "moisture" (TI-05/06/13) | A§4.7, A§4.8, A§4.11 | Literature | P03 → P05 | B (screening) |
| MD-12 | Storage configuration and number of tanks | — | Not stated | A§2.9, P§5.3 | Screening; base + 2 alternatives | P03 gate | B |
| MD-13 | Filler particle size and porosity (packed-bed/thermocline only) | d_p [m], ε_bed [–] | §4 "particle size" (TI-08) | A§4.13, P§6.3.19 | Only if that alternative is chosen | P03/P05 | L |
| MD-14 | Cycle time / cycles per day | t_cycle [s] | §4 "cycle time" — no value | A§4.23 | Illustrative (e.g., daily) | P02 | B |
| MD-15 | Annual operating hours | h/yr | §4 "operating hours" — no value | A§4.2 | Illustrative | P02 | B |
| MD-16 | Cycles per year and design life | N_cyc, [yr] | Not stated | P§6.1.1, P§6.4.2 | Illustrative | P02 | L |
| MD-17 | Availability, equipment availability, sparing philosophy | [–] | §4 "equipment availability" — no value | A§4.37 | Illustrative | P02 | L |
| MD-18 | Downtime (planned/unplanned) | [h/yr] | §4 "downtime" — no value | A§4.25, A§17.9 | Illustrative | P02 | L |
| MD-19 | Charge-availability and demand time profiles; simultaneous charge/discharge required? | profiles | Not stated | A§3.2–3.6, P§8 | Illustrative profiles | P02 | B |
| MD-20 | Turndown ratio | [–] | §4 "turndown" — no value | A§3.5, A§4.24, A§11.6 | Illustrative | P02 | B |
| MD-21 | Required usable energy (derived or specified) | E_use [J] | Not stated | P§6.2.5 | = Q̇_dis × τ_dis / η, computed in P07 | P02/P07 | L |
| MD-22 | Allowable heat loss | [%/day] or [K/day] | Not stated | P§6.1.1, P§6.7 | Illustrative target | P02 | L |
| MD-23 | Target storage / round-trip efficiency | η_st [–] | §4 "yield/recovery", "energy performance" (DR-27) | A§4.10, A§4.16 | Illustrative target | P02 gate | L |
| MD-24 | Other energy-performance targets (delivered-T band, exergy efficiency) | — | §4 "energy performance" | A§4.16 | Illustrative | P02 | L |
| MD-25 | Interface equipment: charge/discharge HX type and U ranges | U [W·m⁻²·K⁻¹] | Not stated | A§5.2b, A§5.6a, A§11.16 | Depends on application; U from literature | P02/P05 | L |
| MD-26 | Operating pressure: ullage/blanket concept and pressure | P_ull [Pa] | §4 "operating pressure" — no value | A§4.18, P§6.4.1 | Concept in P03; value P07 | P03 | L |
| MD-27 | Design temperature and pressure margins | ΔT_des, P_des | §4 "design temperature/pressure" — no value | A§4.19–4.20 | Standards-based margins (to verify) | P05/P07 | L |
| MD-28 | Allowable pressure drop per circuit; velocity limits | ΔP_allow [Pa], v_max [m·s⁻¹] | §4 "allowable pressure drop" — no value | A§4.22, P§6.5 | Sourced velocity guidance; illustrative ΔP | P02/P05 | L |
| MD-29 | Piping layout: lengths, elevations, fittings, valves; tank elevation; plot plan | L [m], Δz [m] | Not stated | P§6.5.1–2 | `[ASSUMED-ILLUSTRATIVE]` layout with isometric sketch | P09 | L |
| MD-30 | Pump efficiency, motor efficiency, NPSHr, service factor | η_p, η_m, SF [–], NPSHr [m] | §5 names them; no values | A§5.3, A§5.22 | Sourced typical ranges; no vendor curves | P05/P09 | L |
| MD-31 | Materials of construction and compatibility | — | §4 "materials compatibility" — none | A§4.34, A§11.1 | Literature | P05 | L |
| MD-32 | Corrosion allowance and fouling factors | c [m], R_f [m²·K·W⁻¹] | §4 "corrosion/fouling assumptions" — none | A§4.35, A§11.4 | Literature/standards | P05 | L |
| MD-33 | Insulation material, k(T), cladding emissivity, personnel-protection surface-temperature limit | k [W·m⁻¹·K⁻¹], ε_rad | Not stated | P§6.7 | Literature | P05 | L |
| MD-34 | Design ambient: min/mean/max dry-bulb, wind speed | T_amb [K], u_wind [m·s⁻¹] | Not stated | P§6.7, A§10.1 | Climate database for the site | P05 | L |
| MD-35 | Dead state T₀, P₀ | [K], [Pa] | §10 "define dead-state T₀"; P₀ from P§7 (DR-43) | A§5.24, A§10.1, P§7.5 | From site ambient; declared | P02/P06 | L |
| MD-36 | Foundation data: soil bearing pressure, seismic zone, wind load | [Pa], zone | Not stated | P§6.3.17 | Illustrative/screening (Indian seismic zoning to verify) | P07 | L |
| MD-37 | Freeze-protection philosophy (heat tracing vs drain-back) and heater types | — | Not stated | P§6.7, A§8.8 | Concept in P03; sizing P08 | P03 | L |
| MD-38 | Control set points, alarm limits, timeouts (basis) | — | §13 table has no values | A§13.13–17, A§14.17 | Derived from operating window | P12 | L |
| MD-39 | Electricity tariff (state, industrial category, year) | INR/kWh | §4 lists the tariff category only | A§4.28 | Sourced state tariff order | P05 | L |
| MD-40 | Other tariffs: water, compressed air, inert gas, waste disposal; steam/fuel/cooling if used | INR/unit | §4 lists categories only | A§4.26–4.33 | Sourced or illustrative | P05 | L |
| MD-41 | Utility limits: electrical supply capacity, inert-gas and air availability, cooling water | — | §4 "utility limits" — none | A§4.36 | Illustrative | P02/P13 | L |
| MD-42 | Equipment cost basis: correlations, CEPCI, location factor, installation factors | — | §16 names the items; no data | A§16.1–16.15 | Literature cost correlations (screening grade) | P05/P14 | L |
| MD-43 | Storage-medium price and degradation/make-up rate | INR/kg, [%/yr] | Not stated | P§15.2 | Literature | P05 | L |
| MD-44 | Grid CO₂ emission factor | kg CO₂/kWh | Not stated | A§15.12 | Official Indian source (CEA database, to access in P05) | P05 | L |
| MD-45 | Currency, estimate year, INR/USD rate and date | — | §16 "state currency, estimate year" — not given (DR-38) | A§16.10–11 | INR, 2026 proposed | P04/P14 | L |
| MD-46 | Value of charged heat (C_feed basis) | INR/kWh_th | §17 C_feed (TI-28) | A§17.1 | User decision (a/b/c) | P02 gate | L |
| MD-47 | Labour rates and staffing, maintenance %, insurance % | — | §17 names the items only | A§17.3, A§17.5 | Literature/illustrative | P05/P14 | L |
| MD-48 | Discount rate, project life, contingency %, escalation | [–], [yr] | §16 "contingency"; no values | A§16.9, P§15.3 | Illustrative, sensitivity-tested | P14 | L |
| MD-49 | Numerical tolerances: closure ε, solver tolerances, maximum iterations | [–] | §6 "stated residual tolerance", §7 ε — no values (DR-10) | A§6.3, A§7.12 | Propose in P06 | P06 gate | L |
| MD-50 | Uncertainty ranges for all key inputs | — | §4 "uncertainty ranges" — none | A§4.38, A§18.1 | Built up in P02–P05 | P05/P15 | L |

**Blocking for the P02 gate:** MD-01–MD-08, MD-14, MD-15, MD-19, MD-20.
**Blocking for the P03 gate:** MD-09–MD-12 (screening-level property data only).


## P02 disposition (2026-11-21)

Each item now has a proposed value/range (see `Design_Basis_Draft.md`, IDs DBP-xx) or an owning phase. "PROPOSED" values are `[ASSUMED-ILLUSTRATIVE]` and await the P02 gate.

| MD | P02 status |
|---|---|
| MD-01 | PROPOSED: (a) industrial process heat — DBP-01 [USER-DECISION REQUIRED] |
| MD-02 | PROPOSED: Jodhpur, Rajasthan; alt. Bhuj, Gujarat — DBP-02 [USER-DECISION REQUIRED] |
| MD-03 | PROPOSED: 0.5 / 2 / 10 MW_th — DBP-03 |
| MD-04 | PROPOSED: t_ch = 7 h; Q̇_ch derived 0.451 / 2.406 / 15.04 MW_th; SM outside boundary — DBP-06/08/09 |
| MD-05 | PROPOSED: τ_dis 6 / 8 / 10 h; τ_hold 16 h (72 h extended) — DBP-04/18 |
| MD-06 | PLACEHOLDER 300 °C (250–400) — DBP-13; finalise P03 |
| MD-07 | PLACEHOLDER 200 °C (150–240) — DBP-14; finalise P03 |
| MD-08 | PROPOSED: T_min 180 °C, T_ret 140 °C — DBP-10/11 |
| MD-09 | OPEN → P03 (medium screening) |
| MD-10 | OPEN → P03 screening, P05 verified |
| MD-11 | OPEN → P03/P05 |
| MD-12 | OPEN → P03 |
| MD-13 | OPEN, conditional → P03/P05 |
| MD-14 | PROPOSED: 24 h daily cycle — DBP-19 |
| MD-15 | PROPOSED: 4800 h/yr — DBP-16 |
| MD-16 | PROPOSED: 300 cycles/yr, 25 yr — DBP-17/22 |
| MD-17 | PROPOSED: A = 0.95 — DBP-20; sparing → P09/P11 |
| MD-18 | PROPOSED: 14 d/yr planned — DBP-21; unplanned via A |
| MD-19 | PROPOSED: typical-day schedule (Operating_Scenarios.md), T_S101 310 °C, part-load simultaneous operation — DBP-15/32; hourly profiles → P05 with climate data |
| MD-20 | PROPOSED: r_TD = 0.30 — DBP-23 |
| MD-21 | PROPOSED: 3 / 16 / 100 MWh_th — DBP-05 |
| MD-22 | PROPOSED: ≤3 / ≤2 / ≤1.5 %/day — DBP-24 |
| MD-23 | PARTIAL: η_st,des = 0.95 for sizing (DBP-07); performance targets → P15 |
| MD-24 | PARTIAL: T_min band 150–250 °C; no exergy target (reported KPI only) |
| MD-25 | PARTIAL: ΔT_app 10 K (DBP-12); HX type and U → P05/P11 |
| MD-26 | OPEN → P03 (vent/blanket concept), P07 (value) |
| MD-27 | OPEN → P05/P07 |
| MD-28 | PROPOSED: v_max ≤2.5 m/s (≤1.0 suction), ΔP_allow 3 bar — DBP-25/26; verify P05 |
| MD-29 | OPEN → P09 (illustrative layout) |
| MD-30 | OPEN → P05/P09 |
| MD-31 | OPEN → P05 |
| MD-32 | OPEN → P05 |
| MD-33 | OPEN → P05 |
| MD-34 | PROPOSED: 2 / 27 / 46 °C; wind 5 m/s — DBP-27..30; verify P05 |
| MD-35 | PROPOSED: 298.15 K, 101.325 kPa — DBP-31 |
| MD-36 | OPEN → P07 |
| MD-37 | OPEN → P03 (concept), P08 (sizing) |
| MD-38 | OPEN → P12 |
| MD-39 | OPEN → P05 (Rajasthan, industrial) |
| MD-40 | OPEN → P05 |
| MD-41 | ASSUMED unconstrained grid/gas supply (Assumptions A-032); capacity check → P13 |
| MD-42 | OPEN → P05/P14 |
| MD-43 | OPEN → P05 |
| MD-44 | OPEN → P05 |
| MD-45 | PROPOSED: INR, 2026 — DBP-33 |
| MD-46 | PROPOSED: option (a) zero — DBP-34 [USER-DECISION REQUIRED] |
| MD-47 | OPEN → P05/P14 |
| MD-48 | OPEN → P14 |
| MD-49 | OPEN → P06 |
| MD-50 | PARTIAL: ranges given per DBP in Design_Basis_Draft; completed P05/P15 |

Counts: PROPOSED 20, PLACEHOLDER 2, PARTIAL 4, ASSUMED 1, OPEN 23 (each with an owning phase). Total 50.
