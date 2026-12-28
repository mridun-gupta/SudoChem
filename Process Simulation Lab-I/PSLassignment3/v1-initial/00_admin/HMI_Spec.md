# ENERGY-025 — HMI Specification (P12, Rev A)

**Status:** PRELIMINARY. The layout principles follow high-performance HMI practice (ISA-101 style, VERIFY): grey backgrounds, colour reserved for abnormal states, analog indicators with normal ranges. The display hierarchy is levels 1–4. No vendor platform is assumed. Tags per `Instrument_Index.csv` and `Loop_Register.csv`.

## 1 Display hierarchy

| Level | Display | Content |
|---|---|---|
| L1 | **Plant overview** | One page:<br>• SOC bar (%, MWh usable), state badge (S0…S11)<br>• Charge and discharge KPIs: ṁ_ch, T_S101, Q̇_dis (QI-301), T_S302 vs 180 °C<br>• Cushion pressure, total inventory<br>• Active trips with first-out, count of alarms by priority<br>• Today's cycle KPIs (η_st, E_use, pump kWh, N₂ kg) |
| L2 | **Storage unit** | TK-101A–D with level bars (LAH/LAL bands), 6-node temperature columns, thermocline position, XV-1x status, gas header (PIC-601, PV-601A/B, E-701, TT-701) |
|  | **Charge circuit** | XV-101/102/103, TT-101, FT-101, TT-103, interface status (heartbeat, remote SP) |
|  | **Discharge circuit** | P-201A/B (speed, vibration, bearing/motor T), S-201 ΔP, FV-401, FT-201, E-201 (TT-201/202/301/302, PDT-201, QI-301) |
|  | **Utilities** | PK-601 N₂ (AT-601, FQI-601), PK-704 make-up (LT/AT/FQI-704), SC-701 sample panel (AT-701), heat tracing (HT-701…704; Alt: HT-101…104 status and temperatures), Alt foundation cooling |
| L3 | **Faceplates** | One per loop and equipment item (§2) |
| L4 | **Diagnostics** | Instrument health (mA, frozen/drift flags), I/O and comms status, interlock logic view (cause-and-effect live state), sequence step view |

## 2 Faceplates
- **Loop faceplate:**
  - PV, SP, OP with engineering units and range bar;
  - mode (MAN / AUTO / CAS);
  - alarm limits with priority colour;
  - trend button and interlock-status icon;
  - "bad PV" indicator;
  - last 5 operator actions.
- **Valve faceplate (XV/PV/FV/HV):**
  - commanded vs actual position (ZSO/ZSC) and discordance timer;
  - fail position;
  - interlock holding the valve;
  - permit-based bypass status.
- **Pump faceplate (P-201A/B, P-101A/B, P-704):**
  - run/stop and duty/standby selection;
  - speed, current, vibration, bearing and motor temperature;
  - min-flow status, start permissives checklist with each item green/red;
  - run hours and starts per hour.
- **Vessel faceplate:**
  - level, inventory (t), temperature profile with inversion flag;
  - pressure and ullage volume;
  - LSHH/LSLL status (independent, read-only);
  - PSV-lift suspicion flag.
- **Sequence faceplate:**
  - current state and step, elapsed time vs timeout;
  - next permissive missing;
  - abort reason and restart counter (max 3 per day for charge auto-restart).

## 3 Trends
- **Pre-configured groups:**
  1. Storage profiles: 24 TCs + SOC, 7-day history.
  2. Cushion: PT-601, PV-601A/B, TT-701, FQI-601.
  3. Delivery: TT-302 vs SP, FT-301, QI-301, pump speed.
  4. Charge: TT-101, FT-101, TT-103.
  5. Pump health: vibration, bearing T, strainer ΔP.
  6. Alt: tracing temperatures, foundation temperature.
- **Historian:** 1 s raw data kept for 7 days, 1 min averages for 2 years (illustrative).

## 4 Alarm summary and active interlocks
- **Alarm list:** time stamp (1 ms resolution where available), priority, tag, description, value, limit, state (unack / ack / RTN / shelved / suppressed-by-state), first-out marker, operator guidance link.
- **Filters:** by area and by priority. Shelved and suppressed alarms are on separate tabs and always visible.
- **Active interlocks page:** the live cause-and-effect matrix (from `Cause_Effect_Matrix.csv`) shows which causes are active, which effects are holding, and reset readiness. ESD reset is enabled only after all causes are cleared and confirmed.

## 5 Operator guidance
Each priority 1–2 alarm links to a response card taken from the "Operator action" column of `Alarm_Interlock_Register.csv`, with:
- cause;
- consequence;
- immediate action;
- related trends;
- procedure reference.

Mode transitions show a permissive checklist. S3, S10 and the ESD reset have step-by-step guidance.

## 6 Cycle reports (assignment "batch/shift report" and "lot identity" interpreted per P01 as cycle-ID records)
- **Cycle ID format:** `CYC-YYYYMMDD-nn`, assigned at the S4→S5 transition of the first charge of the day.
- **Report generated at cycle end** (06:00), time-stamped. It contains:
  - charge energy E_ch, discharge energy E_dis and E_use;
  - η_st, η_rt;
  - pump and tracing kWh;
  - N₂ kg, make-up kg;
  - min/max T_S302 and minutes off-spec;
  - SOC min/max;
  - alarms by priority, trips, operator overrides;
  - end-of-cycle closure check result (εₘ and energy residual, per the process flowchart CLOS node).
- **Shift report:** operator log entries plus the cycle-report excerpt.
- **Export:** CSV/PDF, retained for 25 years (design life) — illustrative.

## 7 Access control and audit trail
- **Roles:**
  - Viewer: read only.
  - Operator: modes, set points within limits, acknowledge, start/stop.
  - Supervisor: shelving, maintenance permits, set points outside operator limits within engineering limits, ESD reset approval.
  - Engineer: alarm limits, tuning, logic. Changes go through management of change.
- **Audit trail** — every change is recorded with user ID, time stamp, old and new value, and reason, and the record cannot be altered. It covers:
  - set points and limits, mode changes;
  - overrides and bypasses (with permit ID and expiry);
  - shelving;
  - ESD resets;
  - logic downloads.
- **Bypasses:** the bypass list is shown on L1. A bypass on a candidate safety function raises a priority-2 alarm every shift while it remains active.
- **Network:** zoned and conduit-segregated (IEC 62443 style, VERIFY). The heat-source and user interfaces are via a DMZ gateway with heartbeat monitoring (XA-COM).
