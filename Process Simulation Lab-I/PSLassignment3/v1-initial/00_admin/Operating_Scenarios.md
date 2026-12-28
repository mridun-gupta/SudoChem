# ENERGY-025 — Operating Scenarios DRAFT v0.1 (P02)

**Basis.** Application (a) industrial process heat, recommended base DB-2 (Q̇_dis = 2 MW_th, τ_dis = 8 h, E_use = 16 MWh_th), plant operating 06:00–22:00 for 300 days a year (`Design_Basis_Draft.md`). All durations and limits are `[ASSUMED-ILLUSTRATIVE]`.

The scenarios are **configuration-neutral**:
- "hot inventory / cold inventory" means two tanks, or the hot and cold zones of a thermocline/packed bed;
- "medium" means the storage fluid or solid selected in P03.

Freeze/solidification and degradation limits are written symbolically (T_freeze + ΔT_margin; T_max,medium) until P03/P05 fix them.

**Typical day (DB-2).**

| Time | What happens |
|---|---|
| 06:00–08:00 | Storage discharges (morning shift start) |
| 08:00–16:00 | Solar heat meets the process directly (outside the boundary); surplus charges storage over an effective ~7 h window |
| 16:00–22:00 | Storage discharges |
| 22:00–06:00 | Hold, with partial inventory |

Total discharge = 2 h + 6 h = 8 h = τ_dis.

**State variables used throughout:**
- M_hot, M_cold [kg] — inventory in each tank or zone;
- T_hot, T_cold [K] — tank/zone temperatures;
- L_hot, L_cold [m or %] — levels;
- ṁ_ch, ṁ_dis [kg/s] — charge and discharge flows;
- T_S302 [K] — delivered temperature;
- P_ull [Pa] — ullage pressure;
- ΔP_circuit [Pa] — circuit pressure drop;
- Q̇_loss [W] — heat loss;
- T_trace [K] — heat-tracing temperatures;
- E_stored [J] — stored energy.

| ID | Scenario (A§3 / P§8 ref) | Entry conditions | Exit conditions | Key state variables | Typical duration | Constraints |
|---|---|---|---|---|---|---|
| SC-01 | **Charging** — normal operation (A§3.2, P§8.1) | Heat source available: T_S101 ≥ T_hot,set and Q̇_avail > direct process load. Cold inventory above its minimum level. Charge permissives true (P12) | Hot inventory at maximum level/energy (E_stored = E_nom), **or** solar input lost (→ SC-08 if sudden), **or** end of charge window | ṁ_ch, T_S101, T_hot, L_hot↑, L_cold↓, E_stored↑, ΔP_charge | ≈7 h/day (t_ch) | T_hot ≤ T_max,medium; ṁ_ch ≤ rated (Q̇_ch = 2.41 MW_th for DB-2); line velocity ≤ v_max; L_hot ≤ L_max (incl. thermal expansion) |
| SC-02 | **Holding / storage** (P§8.2) | No charge or discharge demand; at least one tank holds inventory | A charge or discharge demand starts; **or** T_cold approaches T_freeze + ΔT_margin (→ tracing/heater action); **or** hold time exceeds τ_hold | T_hot(t), T_cold(t) decay, Q̇_loss, P_ull, T_trace | ≤16 h design (τ_hold); 72 h extended case | Daily loss ≤ 2 % of E_nom (DBP-24); T_cold ≥ T_freeze + ΔT_margin; ullage pressure/vacuum within vent limits during cooling |
| SC-03 | **Discharging** — normal operation (A§3.2, P§8.3) | Process demand Q̇_dem > direct solar supply. Hot inventory above its minimum level. User return available at S-301 | Hot inventory at minimum level (heel), **or** T_S302 < T_min (off-spec → SC-09), **or** demand ends | ṁ_dis, T_S302, T_hot, L_hot↓, L_cold↑, Q̇_dis, ΔP_discharge | 8 h/day (2 h morning + 6 h evening) | T_S302 ≥ T_min (180 °C placeholder); Q̇_dis ≤ 2 MW_th; pump NPSH/submergence above heel level; ΔP ≤ ΔP_allow (3 bar, excl. static) |
| SC-04 | **Simultaneous charge/discharge** (as applicable) | Partial solar availability while the process draws from storage (cloud passage, shift-start overlap) | Either flow stops | ṁ_ch, ṁ_dis, net dE_stored/dt | Minutes to hours | Both circuits within flow/velocity limits; level control in both tanks; for a thermocline, preserve stratification (P03) |
| SC-05 | **Standby / idle** (P§8.4) | Inventory near minimum; no solar availability expected (night, monsoon cloud, non-operating day) | Next charge or discharge permissive | T_cold, T_trace, heater duty | Hours to days | Minimum temperature maintained by heat tracing/immersion heaters; minimum recirculation if required by the medium |
| SC-06 | **First fill and start-up** (A§3.3) — commissioning / after a full drain | Tanks, piping and HX inspected; heat tracing and preheat available; medium delivered | Full inventory at ≥ T_cold in the cold tank; loops filled and circulating | Medium phase/temperature, preheat rate of tank/piping, M_cold, outgassing/venting | Days (one-off) | If the medium is solid at ambient (e.g., salts): melt in a dedicated melting system and preheat the tank wall before filling. For organic oils: control moisture boil-off and vent non-condensables. Limit metal heat-up rate (thermal stress, P07) |
| SC-07 | **Daily start-up and normal shutdown** (A§3.3–3.4) | Start-up: from SC-05 with permissives (tracing OK, levels OK, pumps available). Shutdown: end of operating day or planned maintenance | Start-up → SC-01 or SC-03. Shutdown → SC-02 or SC-05; for maintenance, drain the relevant lines into tanks (drain-back) | Pump state, valve line-up, line temperatures, drain status | Start-up ~0.5 h; shutdown ~0.5 h | Pumps not started below minimum line temperature. Lines drained or traced to avoid freezing. Minimum-flow recirculation (R-401) during ramp |
| SC-08 | **Disturbance D-1: loss of charge flow / cloud transient** (A§3.6) | During SC-01, Q̇_avail drops (cloud) or the heat-source pump trips; T_S101 falls | Solar input recovers (→ SC-01) or the charge window ends (→ SC-02/SC-03) | T_S101(t), ṁ_ch, T_hot (mixing risk) | Minutes to ~1 h | Divert below-spec charge flow (T_S101 < T_hot,set − ΔT) to the cold inventory via R-401 so it doesn't degrade the hot inventory. Limit thermal shock to the HX/tank |
| SC-09 | **Disturbance D-2: demand step / off-spec delivery** (A§3.6) | Process demand steps (e.g., +50 % or −70 %), or T_S302 < T_min | Demand stabilises; T_S302 back in band | Q̇_dem(t), ṁ_dis, T_S302, valve position | Minutes | Discharge control holds T_S302 ≥ T_min within the turndown range (30–100 %); outside it, alarm and hand over to the plant's backup boiler (outside the boundary) |
| SC-10 | **Utility failure: loss of electrical power** (P§8.5) | Grid supply lost: pumps stop (loss of circulation), heat tracing stops, instrumentation runs on UPS | Power restored and restart permissives met (→ SC-07 start-up) | Line and tank temperatures vs time, T_freeze margin, P_ull, valve fail positions | Design: 8 h outage; extended 72 h freeze case | Valves move to defined fail-safe positions (P12). Lines that can freeze drain back by gravity to the tanks. Tanks keep T > T_freeze + ΔT_margin for the outage (insulation/thermal inertia, P08). No pressure/vacuum excursion beyond vent capacity. Restart only after confirming lines are thawed |
| SC-11 | **Turndown** (A§3.5) | Process demand between r_TD·Q̇_dis and Q̇_dis | Demand outside the band | ṁ_dis at minimum, pump minimum flow, HX control | Hours | r_TD = 0.30 (DBP-23); pump minimum-flow protection via R-401 or VFD; laminar/transition flow checked at minimum ṁ (P09) |
| SC-12 | **Emergency shutdown** (A§14.8) | High-high temperature, high-high/low-low level, leak/fire detection, or manual ESD | Hazard cleared, reset authorised | Trip states, isolation valves | — | Defined safe state: stop pumps, isolate the charge source, keep inventories contained. BPCS vs independent safety functions distinguished; no SIL assigned (A§14.29–30) |
| SC-13 | **Maintenance / drain-down / thaw** (TI-29; adapted "cleaning/regeneration") | Planned maintenance or recovery after a freeze event | Equipment returned to service; lines refilled | Inventory location, line temperature, isolation status | Days (annual, DBP-21 = 14 d) | Inventory consolidated into one tank or a drain tank. Isolation boundaries per P&ID. Controlled re-melt/re-heat of frozen sections |

## Coverage of the required scenarios (P02 acceptance)

| Required | Scenario(s) |
|---|---|
| Normal operation | SC-01, SC-02, SC-03 |
| Start-up | SC-06, SC-07 |
| Shutdown | SC-07, SC-12 |
| Turndown | SC-11 |
| ≥1 disturbance | SC-08, SC-09 |
| Utility failure | SC-10 |
| Charging / holding / discharging / standby | SC-01 / SC-02 / SC-03 / SC-05 |
| Simultaneous charge/discharge | SC-04 |

## Notes for later phases
- SC-10 and SC-02 (72 h) drive the insulation and freeze-margin calculations (P08) and the drain-back geometry (P09/P11).
- SC-08 (diversion of off-spec charge) needs R-401 to exist on the PFD (P11) and a temperature permissive in the control logic (P12).
- SC-11 sets the minimum-flow hydraulics case (P09), and SC-03 at the hot-tank heel sets the NPSH/submergence case.
