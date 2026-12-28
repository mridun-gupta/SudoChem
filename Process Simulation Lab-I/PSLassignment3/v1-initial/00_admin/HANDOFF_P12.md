# HANDOFF P12 — Control and Automation Design

**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P12_acceptance_check.txt` — 3/3 criteria PASS.
**Basis:** P11 decisions were not returned, so the defaults were applied (base E-201 = 3 shells; relief sizing in P14; P&ID for the base critical loop only). All set points are [ASSUMED-ILLUSTRATIVE] (A-127…A-130). **No SIL assigned; no certified safety system claimed.**

## 1. Deliverables
| Item | File |
|---|---|
| Control philosophy: all modes, incl. first fill, simultaneous, turndown, drain-down/refill as §14 "cleaning/regeneration" | `00_admin/Control_Philosophy.md` |
| Loop register: 26 loops, all 13 fields, mapped to the §13 template rows FIC-101/TIC-101/PIC-101/LIC-101/ESD | `01_registers/Loop_Register.csv` |
| Alarm and interlock register: 50 alarms; priority, set point, dead band, delay, suppression, first-out group | `01_registers/Alarm_Interlock_Register.csv` |
| Cause-and-effect matrix (16 interlocks × 17 effects) | `01_registers/Cause_Effect_Matrix.csv` |
| State machine: 12 states, 29 transitions | `00_admin/State_Table.csv`, `04_drawings/Automation_State_Diagram.mmd/.svg/.pdf` |
| HMI specification | `00_admin/HMI_Spec.md` |
| Failure test cases CT-01…CT-25 (CSV + JSON for `control_logic.m`) | `06_tests/Control_Test_Cases.csv/.json` |
| Generator and acceptance checks | `05_matlab/p12_build.py`, `00_admin/P12_acceptance_check.txt` |

## 2. Key design choices
- **Delivered temperature (TIC-302)** is controlled by pump speed through the VFD, with feed-forward from user load. There is no throttling valve.
- **Cushion pressure (PIC-601)** is split range between PV-601A (N₂ admit) and PV-601B (vent), set at 23.20 ± 0.2 bar(a).
  - Trips: PAHH at 24.5 bar(a); PALL at 21.0 bar(a) stops charging only.
  - Below the vessel PSVs at 26.0 bar(a).
- **Level control (LIC-101)** works on temperature-compensated inventory, not raw level, because level in liquid-full vessels swings with temperature. Make-up (P-704) is controlled on inventory.
- **Independent level trips:** LSHH/LSLL-101A–D are separate from LT-101x.
- **Charge** is admitted only when on-spec (≥ 205 °C for 60 s); otherwise XV-102 diverts it to the cold header. Charging ends when TT-103 rises 15 K above the cold-zone temperature or SOC reaches its maximum.
- **Alarm flood control:**
  - state-based suppression;
  - six first-out groups;
  - consequential-alarm suppression after trips;
  - critical alarms are never suppressed.
- **BPCS vs safety functions:** SIF-1 overfill, SIF-2 low-low level, SIF-3 overpressure, SIF-4 overtemperature, SIF-5 cushion loss and ESD-1 are listed as **candidates** with independent sensors. They need a formal risk assessment (OI-44).

## 3. For P19 (MATLAB `control_logic.m`) and P22 (verification)
- `Control_Test_Cases.json` gives each case's initial state, signals, injected fault, expected detection (tag and delay), action, final safe state, pass criteria and maximum time.
- `State_Table.csv` and `Cause_Effect_Matrix.csv` are the executable specification for the state machine and interlocks.
- Test status: **NOT RUN** (V-12.04). Executing the tests requires the MATLAB implementation.

## 4. Open issues raised
- **OI-43:** interface agreement with the heat-source plant (remote set point, heartbeat, divert on trip) and with the user plant (backup boiler signal).
- **OI-44:** formal risk assessment to decide SIL needs.
- **OI-45:** alarm rationalisation.

## 5. Decisions requested (defaults apply if no answer)
| # | Decision | Default |
|---|---|---|
| D-12.1 | Delivered-temperature set point 182 °C (2 K above T_min) | Accept |
| D-12.2 | Low cushion pressure (PALL) stops charging only; discharging continues to cool the hot zone | Accept |
| D-12.3 | ESD closes all vessel port valves (vessels keep their own gas space and PSV) | Accept |
