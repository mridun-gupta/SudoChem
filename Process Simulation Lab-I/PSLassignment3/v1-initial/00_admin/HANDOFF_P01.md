# HANDOFF P01 — Requirements and Source Audit (Phase 1)

**Date:** 2026-11-21 | **Prompt:** P01 | **Status:** COMPLETE — waiting at ⛔ GATE for user review

## 1. What was done
- Read the full assignment `ENERGY_025_Assignment_J24IMT624.docx` with `project_read` (title block + §1–§27). Also read the Project Instructions, `Universal_Engineering_Master_Prompt.txt` and `claude/ENERGY025_Phase_Prompts.md`.
- Checked which files exist (evidence, not assumption):
  - **Project docs (3):** `ENERGY_025_Assignment_J24IMT624.docx`, `Universal_Engineering_Master_Prompt.txt`, `claude/ENERGY025_Phase_Prompts.md`. No file uploads in the Project.
  - **Session attachments (1):** the P01 prompt text. No other file exists.
- Split the assignment into **451 atomic requirements** (`A§0.1`–`A§27.9`) and the Project Instructions into **235 Project-only requirements** (`P§2.1`–`P§29.1`). Total: **686 RTM rows**, all with the 10 Project §3 fields, plus `Origin` and `Cross-ref` columns.
- Wrote a 64-row template-interpretation table, 44 discrepancy/ambiguity rows and a 50-item missing-data list.
- Ran an automated coverage check (`check.py`, 50+ checks). All passed. Section 5 below lists what was checked.
- No technology, medium or design value was selected. No research, calculation or code was started. Equations are reproduced verbatim; notation and typographical issues are logged in DR-07/08/10/12/13/14/15 instead of being corrected.

## 2. Files produced
| Path | Content |
|---|---|
| `01_registers/RTM.csv` | Master RTM, 686 rows, 12 columns (UTF-8) |
| `01_registers/RTM.md` | Readable version: per-section count table + per-section tables |
| `01_registers/Discrepancy_Register.md` | DR-01 … DR-44 |
| `00_admin/Template_Interpretation.md` | TI-01 … TI-56 (64 rows incl. a–f splits) |
| `00_admin/Missing_Data_List.md` | MD-01 … MD-50 |
| `00_admin/HANDOFF_P01.md` | This file |

The four Markdown registers and this handoff are saved to the Project under `ENERGY025/…` (same relative paths). **`RTM.csv` and `RTM.md` (~185–200 KB each) were not written to the Project from this session.** They are sent to you as files: upload `RTM.csv` into the Project (path `ENERGY025/01_registers/RTM.csv`), or attach it to P02.

## 3. Coverage — requirements per section
| § | 0* | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A§ rows | 4 | 9 | 10 | 10 | 42 | 27 | 7 | 12 | 15 | 7 | 6 | 48 | 17 | 17 | 30 | 16 | 17 | 12 | 16 | 10 | 17 | 16 | 8 | 19 | 14 | 10 | 26 | 9 |

\*§0 = title-block text before §1 (Indian context, traceable data, labelled assumptions, not a certified design).

P§ rows by Project section: §2 1, §3 4, §4 8, §5 5, §6 77, §7 7, §8 8, §9 3, §10 2, §11 2, §12 3, §13 3, §14 4, §15 4, §16 3, §17 3, §18 3, §19 10, §20 3, §21 4, §22 5, §23 2, §24 7, §25 23, §26 22, §27 3, §28 15, §29 1.

## 4. Decisions made
None on design. Structural conventions adopted (open to correction):
- ID scheme: A§5.1–5.6 = the six §5 equation lines in order, with a/b for two-equation lines.
- Status vocabulary = union (DR-17).

## 5. Acceptance criteria (P01)
| Criterion | Result | Evidence |
|---|---|---|
| Every §1–§27 has ≥1 requirement; counts reported | PASS | Table in section 3; `RTM.md` coverage table |
| All six §5 equations (9 equation strings) verbatim | PASS | A§5.1, 5.2a/b, 5.3, 5.4, 5.5a/b, 5.6a/b; string-matched by `check.py` |
| §7 εₘ, §8 energy balance, §16 CAPEX, §17 OPEX verbatim | PASS | A§7.12, A§8.15, A§16.17, A§17.12 |
| All 13 MATLAB files | PASS | A§20.1–20.13 |
| All GUI tabs (union = 13) | PASS | A§21.2–21.11 + P§19.1–19.4; DR-01 |
| All §26 items | PASS | A§26.1–26.26 (atomic) + P§25.1–25.22 |
| All nine §27 checks (as phase acceptance criteria) | PASS | A§27.1–27.9 |
| §13 loop rows; §14 bullets; §19 flowcharts; §22 rows; §25 sections | PASS | A§13.13–17; A§14.1–30; A§19.1–3; A§22.1–8; A§25.1–10 |
| Every step-5 template term classified with justification | PASS | `Template_Interpretation.md` (all 26 listed terms + 38 more) |
| No requirement silently removed or merged | PASS | NOT APPLICABLE proposals stay as NOT STARTED rows; overlaps cross-referenced, not merged |

## 6. Assumptions added
None numeric. All template readings in `Template_Interpretation.md` are **proposals**.

## 7. Open issues carried forward
- 14 discrepancies need your decision (section 8).
- 50 missing-data items; 12 block the P02 gate and 4 block the P03 gate.
- Execution environment (MATLAB/Octave) unknown (DR-40).

## 8. ⛔ User decisions required before P02
1. **Template interpretations:** confirm the core readings — product (TI-02), quality (TI-03), yield (TI-04), residence time (TI-18), lot identity (TI-31), recycle (TI-20).
2. **NOT APPLICABLE approvals** (18 terms → the RTM rows flagged *Proposed NOT APPLICABLE*): conversion, sterility, separation, drying, membrane flux, crystallisation, electrochemical conversion, solvent/catalyst, by-product credit, pH, conductivity, turbidity, DO, condensers, reboilers, dryers, reactors/stacks, packaging, and the product/online parts of moisture.
3. **Feedstock-cost basis** (TI-28: a / b / c) and the medium-decomposition treatment (TI-12).
4. **GUI tab union** of 13 tabs (DR-01).
5. **Discrepancies:**
   - DR-06 (algorithm order)
   - DR-07 + DR-22 (exergy/entropy accumulation)
   - DR-10 (εₘ conditioning)
   - DR-12 / DR-13 (extended CAPEX/OPEX equations)
   - DR-18, DR-27, DR-28, DR-29, DR-30 (application, targets, throughput basis — feed into P02)
   - DR-02 / DR-40 (GUI approach, environment — confirm at P17)
6. Any **N** rows in the discrepancy register you object to.

## 9. What P02 needs
- Already in the Project: `Discrepancy_Register.md`, `Template_Interpretation.md`, `Missing_Data_List.md`, this handoff. **Upload or attach `RTM.csv`** (not yet in the Project).
- Paste your decisions from section 8 into P02's "User decisions" line.
- P02 resolves MD-01–MD-08, MD-14, MD-15, MD-19, MD-20 as illustrative options for your choice.
