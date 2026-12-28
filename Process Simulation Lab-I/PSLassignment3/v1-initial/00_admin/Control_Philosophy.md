# ENERGY-025 — Control and Automation Philosophy (P12, Rev A)

**Status:** PRELIMINARY, academic design for a PLC/DCS/SCADA-compatible system. All set points are [ASSUMED-ILLUSTRATIVE] values derived from CALC-07…CALC-11 as stated in `01_registers/Loop_Register.csv` and `Alarm_Interlock_Register.csv`. **No safety integrity level (SIL) is assigned and no certified safety system is claimed** (SR-6). No vendor products are named (SR-8).

**Registers and drawings (single source: `05_matlab/p12_build.py`):**
- Loops, alarms, interlocks: `Loop_Register.csv` (26 loops), `Alarm_Interlock_Register.csv` (50 alarms), `Cause_Effect_Matrix.csv` (16 interlocks)
- State machine: `00_admin/State_Table.csv` (12 states) and `04_drawings/Automation_State_Diagram.mmd/.svg/.pdf`
- Tests: `06_tests/Control_Test_Cases.csv/.json` (25 cases)
- Instrument list: `Instrument_Index.csv` (148 tags, each with a loop)

The base case (pressurised water, TK-101A–D) is described in full. Alt-1/Alt-2 differences are given in §9.

## 1 Architecture and layers of protection

| Layer | Function | Implementation (preliminary) |
|---|---|---|
| L1 Process design | Cold-leg pumps (NPSH margin > 100 m), N₂ cushion at p_sat(220 °C), 5 % min ullage, design 25 bar(g)/230 °C | CALC-07/09 |
| L2 BPCS | Regulatory control, sequences, alarms, IL-01…IL-16 interlocks | PLC or DCS controller with redundant power; remote I/O with configured fail-safe values; SCADA/HMI server |
| L3 Alarms + operator response | ISA-18.2-style philosophy (VERIFY): priorities 1–4, state-based suppression, first-out | §6 |
| L4 Candidate independent safety functions | SIF-1 overfill, SIF-2 low-low level, SIF-3 overpressure, SIF-4 overtemperature, SIF-5 cushion loss, ESD-1 | Separate sensors (LSHH/LSLL, PT-101A–D 2oo4, top TT 2oo3) and separate logic. **Candidates only:** need a formal risk assessment (HAZOP/LOPA, P14 and later). No SIL assumed |
| L5 Mechanical | PSV-101A–D (25 bar(g)), PSV-301, PSV-601; Alt: PVRV-201/302, emergency vents, flame arrester | Sizing NOT RUN (P14, OI-41) |
| L6 Mitigation | Bunding (Alt oil), fire protection, personnel protection insulation | P14 |

**Principles:**
- **Fail-safe final elements:**
  - Charge isolation XV-101/103 fail closed; divert valve XV-102 fails to DIVERT.
  - N₂ admit/vent valves PV-601A/B fail closed.
  - Min-flow valve FV-401 fails open.
  - Pumps stop on loss of power or I/O.
- **BPCS/SIS separation:**
  - No candidate safety function uses a BPCS sensor as its only sensor.
  - BPCS loops and SIF candidates do not share a final element without a separate de-energise path.
  - The table in §8 lists which function uses which sensor and final element.
- **Interface to the heat source** (outside the boundary):
  - FIC-101 sends a remote flow set point, and a heartbeat is exchanged with the heat source.
  - The heat-source plant must divert or stop by its own logic when XV-101 closes or the heartbeat is lost. This needs an interface agreement (OI-43).
- **Interface to the user plant:** a "storage available / off-spec / backup required" signal and FT-301/TT-301 values.

## 2 Operating modes (narrative)

States refer to `State_Table.csv`. Mode selection (MANUAL / AUTO / MAINTENANCE) is separate from process state.

**Manual (S2).** The operator positions valves and starts pumps from faceplates. All interlocks and trips stay active. Interlock bypass needs a maintenance permit (S1). Used for commissioning steps, troubleshooting and recovery after ESD reset.

**Maintenance (S1, and drain-down S10).** Under a supervisor permit, the equipment is isolated at its maintenance isolation boundary (MIB-1 pump, MIB-2 E-201, vessel XV-1x1/x2), with double block and bleed on 23 bar hot water. Loops of the isolated equipment are forced to MANUAL, and their alarms are shelved under the permit ID with expiry. The rest of the plant can stay in AUTO HOLD. With four vessels, one can be maintained while three (75 %) remain available.

**Automatic (S4–S7).** A cycle manager chooses CHARGING, DISCHARGING or SIMULTANEOUS from:
- heat-source availability (T_S101, interface signal);
- user demand;
- state of charge (SOC).

SOC = Σ M_i h(T_i) over the 6-point profiles, minus the energy of the cold inventory at T_cold, normalised to E_nom. SOC_max and SOC_min correspond to the hot-zone reserve limits of CALC-10: hot inventory between 7 % and 88 % of capacity in the base case.

**First fill and start-up (S3):**
1. Clean and leak-test the vessels.
2. Fill with deaerated treated water from PK-704 or a temporary fill skid to 85 %.
3. Purge and pressurise with N₂ to 23.2 bar(a).
4. Heat up through the charge loop at ≤ 20 K/h (A-128), with the off-spec divert XV-102 in auto.

Stratification alarms are suppressed during fill. S3 ends when every profile node is ≥ T_cold,set and the level is 88–94 %. For Alt-1 the oil comes from TK-703 with tracing on. For Alt-2 the first concrete heat-up is stepwise to release moisture (PR-C04).

**Charging (S5).**
- **Permissives:**
  - T_S101 ≥ 205 °C for 60 s;
  - SOC < SOC_max;
  - all LT-101x < LAH;
  - PT-601 in band;
  - no valve discordance.
- **Sequence:**
  1. Open XV-103, then XV-101 (each confirmed by limit switch within 30 s).
  2. Ramp the FIC-101 set point to the interface within 2 min; flow must be established within 120 s.
- XV-102 diverts any supply below 205 °C to the cold header (SC-08). If off-spec persists for 15 min, the sequence returns to HOLD.
- **Termination:**
  - TT-103 > T_cold + 15 K (the thermocline has reached the bottom diffuser), or SOC ≥ SOC_max;
  - or heat source lost (FAL-101 for 15 min).
- **During charge:** PIC-601 vents through E-701 as the inventory expands and the steam partial pressure rises (CALC-10). Without E-701 that would vent ≈ 217 kg steam/day.

**Holding / standby (S4).** Pumps are off, XV-101/103 closed, vessel ports open. PIC-601 admits N₂ on cool-down (≈ 0.25–0.45 kg/h). Tracing is thermostatic. Extended hold beyond 72 h produces an operator advisory; per CALC-08 the base cools ≈ 3 K in 72 h, so there is no freeze risk.

**Discharging (S6).**
- **Permissives:**
  - demand > 0;
  - SOC > SOC_min;
  - user flow FT-301 > 2 kg/s;
  - suction pressure and strainer ΔP OK.
- **Sequence:**
  1. Select the duty pump (weekly rotation).
  2. If the casing is cold, warm up through the bypass for 5 min.
  3. Start at 30 % speed, then put TIC-302 in AUTO at SP 182 °C, controlling P-201 speed. There is no throttling valve (VFD selected in P09/P10).
- FIC-401 opens FV-401 below 0.30 × design flow: 2.3 kg/s (Base), 1.9 kg/s (Alt-1/Alt-2) (P16 INC-03).
- Auto-changeover to the standby pump within 10 s on trip, vibration, bearing temperature or strainer blockage.

**Turndown (S6b).** Below 30 % demand, speed is held at the minimum and FV-401 recirculates. Continuous turndown is limited to 4 h (advisory) because recirculated, pump-heated water returns to the cold zone.

**Simultaneous operation (S7, part load only, DBP-32).** Both sequences run; the charge set point is limited so the net flow into the hot zone is ≥ 0. Both circuits are never at rated flow together.

**Normal shutdown (S9).** Stop the charge, ramp the pump to 30 % and stop it, close XV-101/103, and keep the plant pressurised and traced. Return to S4 for a short stop or S2 for a long stop.

**Emergency (S11).** Triggered by ESD push-buttons, loss of power or motive power (IL-17), loss of I/O communications (IL-16), or a major leak (IL-02). All final elements go to their fail position. The plant stays pressurised by its own cushion and isolated at the vessel ports, with PSVs as the last line. Reset is manual only, after cause identification and a walk-down, and leads to MANUAL. Auto-restart is not permitted.

**Drain-down / refill (S10) — §14 "cleaning/regeneration" interpreted per P01.**
1. Under permit, cool the vessel by discharging to ≤ 150 °C.
2. Isolate it (XV-1x1/x2).
3. Depressurise via PV-601B at ≤ 1 bar/h (A-128).
4. Drain through SC-701/X-703 and a portable cooler at ≤ 60 °C.
5. Refill and return through S3.

For Alt cases, drain-back to TK-703 replaces the cooler route and is also the response to long outages.

## 3 Control loops (summary; full fields in Loop_Register.csv)

| Assignment §13 template row | Implemented as | Key set points |
|---|---|---|
| FIC-101 feed/throughput | **FIC-101** charge flow (interface set point); **FIC-401** pump min-flow; **SIC-201** duty/standby | 2.7–11.4 kg/s; min flow 2.3 kg/s (Base) / 1.9 kg/s (Alt) |
| TIC-101 temperature | **TIC-302** delivered temperature → pump speed; **TI-101** charge on-spec divert; **TI-103** charge end; **TI-101P** profiles/SOC; **TIC-HT** tracing; **TIC-FND** foundation fans (Alt) | 182 °C; 205 °C divert; T_cold + 15 K end |
| PIC-101 pressure | **PIC-601** cushion split range (base); blanket regulator monitoring (Alt) | 23.20 bar(a) ± 0.2 |
| LIC-101 level | **LIC-101** inventory/make-up (base); **LIC-201** oil level (Alt); **LIC-704** make-up tank | 88–94 % normal |
| ESD / SIS | **ESD-1** + candidate SIF-1…SIF-5 | §8 |
| (pump/equipment protection) | VI-201, TI-205, PI-201, PDI-201, PDI-202, FI-301, TIC-701, AI-701/601, ZS-XV | per register |

Control actions:
- **TIC-302:** delivered temperature is controlled by storage-side flow, with feed-forward from user flow × (SP − TT-301). Speed is limited to 30–100 %.
- **PIC-601:** split range with a ±0.2 bar dead band, so admit and vent never open together.
- **LIC-101:** level in a liquid-full vessel swings with temperature, so LIC-101 controls temperature-compensated inventory, not raw level. The make-up pump starts when inventory falls 50 kg below set.

## 4 Interlocks (summary; Cause_Effect_Matrix.csv)

| IL | Cause | Main effect |
|---|---|---|
| IL-01 | LSHH-101x overfill | Close XV-101/103, stop make-up, interface SP → 0 |
| IL-02 | LSLL-101x low-low | Trip pumps, isolate affected vessel → SAFE STATE |
| IL-03 | PAHH-601 | Close PV-601A and XV-101/103 |
| IL-04 | PALL-601 | Stop charging; continue discharging (cools hot zone) |
| IL-05 | TAHH-101 / top TAHH | Stop charging, divert |
| IL-07 | FALL-201 / PALL-201 | Trip running pump; FV-401 open; signal user backup; sequence → HOLD (P23b, OI-87) |
| IL-08 | Pump fault (trip, vibration, bearing/motor temperature, strainer ΔP) | Standby pump start |
| IL-09 | TALL-302 | Stop discharge; user backup |
| IL-10 | FALL-301 | Stop discharge; user backup |
| IL-11 | Make-up quality | Block P-704 |
| IL-12 | LALL-302 (Alt-2) | Trip pumps |
| IL-13 | TALL-HT (Alt) | Inhibit pump start |
| IL-14 | TAHH-FND (Alt) | Inhibit charging |
| IL-15 | Valve discordance | Sequence → HOLD |
| IL-16 | Comms loss | I/O fail-safe → SAFE STATE |
| IL-17 | Power loss / ESD | All to fail position |

## 5 Failure responses (test-ready)

`06_tests/Control_Test_Cases.csv` (CT-01…CT-25) defines, for each case:
- initial state and signals;
- injected fault;
- expected detection (tag and delay);
- action;
- final safe state;
- pass criteria;
- maximum time.

The cases cover:
- power loss (2);
- tracing loss (2);
- sensor failures: frozen, out-of-range, drift;
- actuator failures: stuck XV, stuck FV, pump trip;
- communications loss (I/O, interface);
- off-spec discharge;
- high and low level;
- freeze approach (oil, water dead legs);
- overpressure;
- N₂ loss;
- strainer blockage, vibration, loss of user flow;
- overtemperature;
- foundation overtemperature;
- ESD.

The JSON copy is the input format for `control_logic.m` unit tests (P19) and the P22 verification run.

**Sensor-failure handling (generic):**
- **Out-of-range:** < 3.8 or > 20.5 mA.
- **Frozen:** < 2 % change in 30 min while related variables move.
- **Drift:**
  - deviation > 3 σ from a redundant or estimated value;
  - or failure of the end-of-cycle mass/energy closure (CALC-10 method).

On any of these the loop goes to MANUAL with its last good output, auto-starts that depend on it are inhibited, and an alarm is raised. Independent trip sensors (LSHH/LSLL, PT-101A–D votes) keep working.

## 6 Alarm philosophy

- **Priorities:**
  - 1-Critical: immediate action, trip imminent or occurred.
  - 2-High: action within minutes.
  - 3-Medium: action within the shift.
  - 4-Low: advisory.
- Each alarm has a dead band and an on-delay (register).
- **Flood prevention:**
  - **State-based suppression:** charge alarms are inactive outside S5/S7, discharge alarms outside S6/S6b/S7, pump alarms masked while the pump is stopped, and stratification alarms suppressed in S3. Alarms of drained or isolated equipment are shelved with a permit in S1/S10.
  - **First-out groups:** FO-CH charge, FO-P pressure, FO-L level, FO-D delivery, FO-PU pump, FO-HT tracing. The first alarm in a group latches as first-out and consequential alarms are flagged.
  - **Consequential-alarm suppression after a trip:** for example, after IL-17 the pump low-flow alarms are suppressed.
- **Never suppressed:** critical alarms (TAHH-101/101P, PAHH-601, PALL-601, LAHH/LALL-101x, XA-COM, XA-PWR).
- **Shelving:** time-limited (≤ 1 shift), with reason and user ID in the audit trail.
- Performance targets (illustrative, for later rationalisation): ≤ 1 standing alarm per 10 min in steady operation. Alarm rationalisation is deferred to detailed design.

## 7 HMI

See `00_admin/HMI_Spec.md`.

## 8 BPCS vs candidate independent safety functions (no SIL assigned)

| ID | Hazard | Sensor (independent of BPCS loop sensor) | Final element | BPCS counterpart (not credited) |
|---|---|---|---|---|
| SIF-1 | Vessel overfill → hydraulic overpressure on heating | LSHH-101A–D (vibrating fork/DP switch) | XV-101/103 de-energise | LIC-101 / LAH (LT-101x) |
| SIF-2 | Major leak / loss of containment | LSLL-101A–D | P-201 motor contactor, XV-1x1/x2 | LAL |
| SIF-3 | Cushion overpressure (N₂ regulator failure, overheating) | PT-101A–D 2oo4 | PV-601A, XV-101 | PIC-601 / PAH (PT-601) |
| SIF-4 | Overtemperature → flashing (base) / oil above bulk limit (Alt) | Top TT 2oo3 (separate elements from the SOC profile) | XV-101/103, XV-102 | TI-101 / TAL-101 divert |
| SIF-5 | Cushion loss → flashing in hot zone / hot leg | PT-101A–D 2oo4 low | XV-101/103 | PAL (PT-601) |
| ESD-1 | Fire, major release, operator demand | Push-buttons, fire detection, power loss | All final elements (de-energise to trip) | — |
| (Alt) | Flammable vapour release / tube rupture in oil/water HX-D (R-23) | To define in P14 | — | TAH-701 |

These are **candidates** for a future formal risk assessment (HAZOP → LOPA → SIL determination per IEC 61508/61511, VERIFY). Until then they are implemented as separate hard-wired or independent-logic functions with no claimed risk reduction.

## 9 Alt-1 / Alt-2 differences

- **Pressure:** atmospheric tanks. Blanket pressure is held by a self-acting PCV-601 with PVRV-201/302, so there is no split-range PIC.
- **Pump protection:** strainer and suction alarms are tighter because NPSHa is only 7.5 m for Alt-1 P-201.
- **Charge (Alt-1):** P-101A/B returns oil to the source at 5 bar(g); FIC-101 can trim P-101 speed.
- **Heat tracing:** TIC-HT must keep oil lines ≥ 20 °C; TALL-HT inhibits pump start (IL-13); drain-back to TK-703 for outages > 48 h.
- **Foundation:** cooling fans on TIC-FND; TAHH-FND inhibits charging (IL-14).
- **Vent (Alt-1):** E-701/V-701/FA-701 with TAH-701 and LSH-701, because the vapour is flammable.
- **Alt-2 level:** TK-302 low-low level protects pump NPSH (IL-12).
- **Profiles:** TT-211 strings (Alt-1, channelling detection) and TT-311 embedded TCs (Alt-2) feed SOC.

## 10 Assumptions

- **A-127:** vibration limits 4.5/7.1 mm/s (ISO 20816 zone boundaries, VERIFY); water-chemistry limits O₂ 0.1 mg/kg and conductivity 30 µS/cm (illustrative, VERIFY P13).
- **A-128:** heat-up ≤ 20 K/h; depressurisation ≤ 1 bar/h (thermal-stress screening values, VERIFY with the vessel designer).
- **A-129:** all alarm set points derived from the design values cited per row.
- **A-130:** heat-source plant diverts on interface trip (OI-43).


> **P23b note (2026-11-25).** FALL-201 Base set point raised from 1.5 to 1.9 kg/s, between the 20 % demand flow (1.54 kg/s) and the minimum continuous flow FAL-201 (2.3 kg/s), so a failed-closed FV-401 at low demand is detected. The C&E parser in `tools/make_control_config.py` had dropped the `X(running)` pump-trip mark of IL-07; fixed. IL-07 now also signals the user backup and moves the sequence to HOLD (pending approval, OI-87).
