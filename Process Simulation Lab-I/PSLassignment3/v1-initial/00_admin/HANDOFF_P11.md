# HANDOFF P11 — Equipment, Datasheets, PFD, P&ID Sketch, Process Flowchart

**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P11_acceptance_check.txt` — 3/3 criteria PASS.
**Basis:** P10 decisions were not returned, so the defaults were applied: base pressurisation = N₂ cushion + vent condenser E-701 (M4); δ = 3 K for Alt-1; ε_floor 1 kg; M5 carried to P15. All new values A-115…A-126 are [ASSUMED-ILLUSTRATIVE]. No vendor model numbers. No code compliance claimed.

## 1. Deliverables
| Item | File(s) |
|---|---|
| Equipment register (57 rows, each linked to a datasheet, calc and drawing) | `01_registers/Equipment_Register.csv` |
| Datasheets: 28 (Base 11, Alt-1 9, Alt-2 8), 25 union fields each | `03_calcs/Datasheets/DS_*.md`, `Datasheets_P11.xlsx` |
| HX, vent condensers, pump update, utility packages, Kv | `03_calcs/CALC-11_Equipment_Design.md`, `CALC-11_results.json` |
| PFDs (boundary, stream IDs, stream summary box) | `04_drawings/PFD_Base`, `PFD_Alt1`, `PFD_Alt2` (.dot/.svg/.pdf) |
| P&ID-level sketch, base critical loop | `04_drawings/PID_Sketch_Base` (.dot/.svg/.pdf) |
| §19 process flowchart | `04_drawings/Process_Flowchart` (.mmd/.svg/.pdf) |
| Instrument index for P12 (136 tags; 67 base) | `01_registers/Instrument_Index.csv` |
| Automatic tag/stream consistency check | `04_drawings/Tag_Consistency_Check.txt` — OVERALL PASS |

## 2. Discharge heat exchanger E-201 (preliminary)
| | Base (water/water) | Alt-1 (T66/water) | Alt-2 (T66/water) |
|---|---|---|---|
| Arrangement | **3 shells in series, 1-4** (temperature cross: one shell infeasible, two give F = 0.45) | 2 × 1-1 single-pass (counterflow) | 2 shells, 1-4 |
| ΔT_lm,cf / F | 17.8 K / 0.842 | 53.6 K / 1.0 | 41.3 K / 0.831 |
| U fouled (sourced range, SRC-54) | 1 284 W/m²K (800–1 500) | 584 (350–700) | 558 (350–700) |
| Area required / installed | 104 / 121 m² | 64 / 74 m² | 105 / 121 m² |
| ΔP storage / user side | 41 / 34 kPa | 28 / 4.5 kPa | 26 / 27 kPa |

The storage-side ΔP is within the 0.5 bar allowance used in P09, so **OI-34 is closed**. Pump heads fall slightly and the P09 motors stay valid. The base temperature cross (OI-40) makes a counterflow plate-type unit worth a vendor check at 27 bar(g)/230 °C.

## 3. Findings
1. **Base E-201 needs three shells** because the user window (140→180 °C) overlaps the storage window (210→150 °C) with a 10 K cold-end approach.
2. **E-701 vent condenser (base)** is small: 2.4 m², about 25 kW design, cooled by a slip-stream of the cold charge return. Make-up water falls from 227 to about 27 kg/day.
3. **N₂ package PK-601:** design 15.6 kg/h at ≥26 bar(a). The receiver must stay ≤0.9 m³ to keep it outside SMPV(U), which needs checking (DR-57).
4. **Oil cases** need a drain/first-fill tank TK-703, heat tracing (0.67–0.69 kW design), a flame-arrested vent system (Alt-1), and foundation cooling. Tube rupture in the oil/water HX-D is a new risk (R-23).
5. **Drawings checked automatically against registers.** The first run failed on generic tags and datasheet/index mismatches; this was fixed and recorded in the Change_Log.

## 4. For P12 (automation)
- Instrument list: `Instrument_Index.csv`, with "Loop (P12)" left open.
- Key control functions already implied by the design:
  - TIC-302 → SC-201A/B: user supply temperature by pump speed, no throttling valve.
  - PIC-601 split range between PV-601A (admit) and PV-601B (vent).
  - FIC-401 → FV-401: pump minimum flow.
  - XV-101/102/103: charge isolation and off-spec divert.
  - LSHH/LSLL-101A–D: independent level trips.
- Fail positions:
  - fail-closed: XV, PV-601A, PV-601B;
  - fail-open: FV-401.

## 5. Decisions requested (defaults apply if no answer)
| # | Decision | Default |
|---|---|---|
| D-11.1 | Base E-201: 3 shells in series, or pursue a plate-type option with vendors (OI-40) | 3 shells (preliminary) |
| D-11.2 | Relief sizing deferred to P14 (OI-41) | Yes |
| D-11.3 | P&ID sketch for the base critical loop only; Alt instruments listed, not drawn | Yes |
