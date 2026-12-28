# HANDOFF P04 — Phase 1 Consolidation

**Date:** 2026-11-21 | **Status:** COMPLETE — ⛔ **PHASE 1 REVIEW GATE. Phase 2 (P05) must not start until you approve.**

## 1. What was done
- **P03 decisions:** placeholders were empty again. P04 consolidates on the recommended **provisional** selection: base C8 pressurised water, Alt-1 C5 oil–rock thermocline, Alt-2 C7 concrete. Basis: DB-2, Jodhpur, process heat.
- **`00_admin/Phase1_Handoff.md`** contains all 13 items of Project Instructions §29, in order.
- **RTM v0.4:** an "Owning prompt" column was added for every one of the 686 rows. Backups v0.1–v0.3 are kept.
- **Registers:** all 21 Project §26 registers now exist (2 created in P04 with content, the rest seeded or empty-structured).
- **Deliverables checklist:** 30 rows (union of A§26, P§25 and the A§19 flowcharts), each with a target path and producing prompt.
- No engineering calculation or code was produced (constraint). Python was used only for bookkeeping and acceptance checks.

## 2. Registers (Project Instructions §26)

| # | Register | File | State |
|---|---|---|---|
| 1 | Project charter | `00_admin/Project_Charter.md` | Complete (v0.1) |
| 2 | RTM | `01_registers/RTM.csv` (+ `RTM.md` P02 render) | v0.4 — **upload to Project** |
| 3 | Design basis | `00_admin/Design_Basis_v1.md/.csv` | Provisional |
| 4 | Technology selection matrix | `01_registers/Technology_Selection_Matrix.csv` | Complete |
| 5 | Source register | `01_registers/Source_Register.csv` | Seeded SP-01…SP-29, all PRELIMINARY — NOT VERIFIED |
| 6 | Property-data register | `01_registers/Property_Register.csv` | Empty-structured (P05) |
| 7 | Assumptions | `01_registers/Assumptions.csv` | A-001…A-040 |
| 8 | Uncertainty | `01_registers/Uncertainty.csv` | U-01…U-20 |
| 9 | Equation register | `01_registers/Equation_Register.csv` | Empty-structured (P06) |
| 10 | Calculation register | `01_registers/Calc_Register.csv` | 25 planned calcs, NOT STARTED |
| 11 | Equipment register | `01_registers/Equipment_Register.csv` | Empty-structured (P07/P11) |
| 12 | Stream register | `01_registers/Stream_Register.csv` | 16 stream IDs seeded, no values |
| 13 | Control-loop register | `01_registers/Loop_Register.csv` | Empty-structured (P12) |
| 14 | Alarm & interlock register | `01_registers/Alarm_Interlock_Register.csv` | Empty-structured (P12) |
| 15 | Software architecture | `05_matlab/docs/Software_Architecture.md` | Structure only (P17) |
| 16 | Verification plan / matrix | `01_registers/Verification_Matrix.csv` | Empty-structured (P22) |
| 17 | Validation plan | `01_registers/Validation_Plan.md` | v0.1 |
| 18 | Risk register | `01_registers/Risk.csv` | R-01…R-16 |
| 19 | Open-issues register | `01_registers/Open_Issues.csv` | OI-01…OI-20, all with owners |
| 20 | Deliverables checklist | `00_admin/Deliverables_Checklist.md` | 30 rows |
| 21 | Phase handoff records | `00_admin/Phase_Handoff_Index.md` + `HANDOFF_P01…P04.md` | Current |
| (+) | Discrepancy register | `01_registers/Discrepancy_Register.md` | DR-01…DR-51 |

## 3. Acceptance criteria (P04) — log in `00_admin/P04_acceptance_check.txt`

| Criterion | Result |
|---|---|
| All 13 items present | PASS |
| Every RTM item has an owning prompt | PASS (686/686) |
| Every deliverable has a target path and producing prompt | PASS (30/30). The first run reported FAIL because the checker counted the header row and a `|` character in the D-12 path; both fixed and re-run, see log |
| Open issues have owners | PASS (20/20) |

## 4. ⛔ Decisions required at the Phase 1 gate
In priority order (`Open_Issues.csv`):
1. **OI-01** Approve process heat / DB-2 / Jodhpur, or give your own basis.
2. **OI-02** Approve base C8, Alt-1 C5, Alt-2 C7, or swap base and Alt-1, or use C3 instead of C7.
3. **OI-03** Confirm the user return temperature (140 °C).
4. **OI-04 to OI-11** Template N/A approvals; GUI tabs; DR-06, DR-07/22, DR-10, DR-12/13, DR-18/46; charged-heat value.
5. **OI-18** Upload `RTM.csv` (v0.4) to the Project.

Reply "approve all recommended" to accept every recommendation in one step, or list changes.

## 5. What P05 needs
- Phase 1 approval plus decisions.
- The Project registers (Source, Property, Assumptions, Uncertainty, Open Issues) and `RTM.csv`.
- P05 executes research plan R1–R16 (Phase1_Handoff §7), prioritising unsourced properties, the pressure-vessel/regulatory scope (base), and the tank-standard scope at 300 °C (Alt-1).
