# ENERGY-025 — Final Audit (P26)

⛔ **GATE: final user review before submission. This package is NOT ready to submit as complete.** The reasons are in §1.

> **P26b note (packaging session).** This audit was written in a session that did not have the original workspace. The submission ZIP was later built from the original workspace merged with the P22–P26 files. Read `00_admin/Package_Note_P26b.md` for what that changes: D22-01 and most PKG-01 items are now present in the package. The report DOCX/PDF and the deck export are **not** in it.

| Item | Value |
|---|---|
| Date | 2026-11-25 |
| Auditor basis | The project documents (Claude Project "PSLassignment3": 175 text docs; no binary files), plus files produced in sessions P22–P26 |
| Outcome | **7 of the 9 assignment §27 checks are evidenced. One (equations) is evidenced in the Word file but not seen in Word itself. One (MATLAB/GUI/validation) is only partly evidenced.** The submission package from this session is **partial**: the authoritative ZIP must be built in the original workspace, which holds the full tree. |

## 1 Blocking items (must be resolved or accepted before submission)

| ID | Item | Effect |
|---|---|---|
| **D22-01** | The project copy of `05_matlab/` lacks `tests/`, `config/`, `data/`, all `+packages`, `gui/+ui` and `+guictl`, and the `outputs/` run folders | The engine cannot be run or regression-tested. The README instructions cannot be reproduced from the project alone. |
| **PKG-01** | Not in the project, but cited by registers and handoffs: `01_registers/RTM.csv` (686 rows, v1.3+), `02_data/raw/` and `processed/`, `03_calcs/*_results.json`, `CALC-14_CAPEX_OPEX.xlsx`, `03_calcs/figures/`, `Datasheets/DS_*.md` and `.xlsx`, drawing `.svg`/`.pdf` exports, `06_tests/stream_tables/`, `04_drawings/Boundary_Diagram` (only .mmd/.svg present) | They cannot be packaged or checked here. **Run `make_submission.py` in the original workspace** to package them with checksums. |
| OI-72 | CT-09 control test FAIL | Open safety-logic defect |
| D22-04/06/08 | Fixes prepared (`05_matlab/patches/P23_fixes.patch`), not applied, not tested | — |
| OI-84 | GUI never rendered (MATLAB unavailable) | A§21 BLOCKED |

## 2 Assignment §27 acceptance checklist

| # | Check (verbatim) | Status | Evidence |
|---|---|---|---|
| 1 | Process boundary, design basis and assumptions are explicit. | **PASS** | Report §1.1, §3.1, Fig. 3.1 (boundary on the PFD); Design_Basis_v1.md/.csv; Assumptions.csv (A-IDs); `[ASSUMED-ILLUSTRATIVE]` labels throughout |
| 2 | Equations are editable Word Equation objects and symbols are defined. | **PASS** (not opened in MS Word) | `07_report/number_crosscheck.log`: 136 `m:oMath` (28 display), no equation images. They render in LibreOffice with libreoffice-math. The file passes the OOXML schema validator. Symbol and abbreviation list at the front of the report. |
| 3 | Material, energy, entropy and exergy balances and closure are reported. | **PASS** | Report Table 3.1, §8.1 (ε_m ≤ 2.0 × 10⁻⁸ %, energy ≤ 2.6 × 10⁻⁴ kWh/cycle, Ṡ_gen ≥ 0, Gouy–Stodola), Table 8.1; CALC-10_Balances.md. *These closures come from the CALC-10 Python engine and the P18 Octave reproduction; neither was rerun after D22-01.* |
| 4 | Detailed equipment sizing, calculation trail and datasheets are complete. | **PASS** (one finding) | CALC-07/08/09/11 (15-step documentation); Report Ch. 5–7 with substitutions; Datasheets_P11_all.md (28 datasheets × 25 fields); P22 independent check 58/58. **CA-01**: P-201 datasheet field 5 still reads "Rated 37.8 m³/h × 18.8 m" (pre-P16). Field 13 and the report use the P16 values (H_r 17.19 m, P_shaft 2.71 kW). Correct the datasheet. |
| 5 | Sensors, actuators, control loops, HMI, alarms, interlocks and failure responses are documented. | **PASS** (one defect) | Loop_Register.csv (26), Instrument_Index.csv (148 tags), Alarm_Interlock_Register.csv (50), Cause_Effect_Matrix.csv (16 IL), State_Table.csv, HMI_Spec.md, Control_Test_Cases.csv (25). CT-09 FAIL is open (OI-72). |
| 6 | Utilities, waste and screening CAPEX/OPEX are quantified. | **PASS** | CALC-13 (electricity 25.5 MWh/yr, N₂ 22.5 t/yr, losses 172 MWh/yr, CO₂ 17.2 t/yr for Base); CALC-14 (FCI, OPEX, LCOH for 3 cases and 2 LFs); Report §9.2, §9.4 |
| 7 | At least six sensitivity variables and multiple scenarios are analysed. | **PASS** | 16 OAT studies S-01…S-16, M-1 LHS (23 inputs, N = 1000), M-2 surfaces, constrained optimisation (CALC-15, HANDOFF_P20, Operating_Window_Final). PRCC convergence criterion not met (OI-81). |
| 8 | MATLAB architecture, GUI, validation and Python migration are addressed. | **PARTIAL** | Architecture: 13 modules present with headers; Software_Architecture.md. GUI: code present, **never run** (OI-84). Validation: Validation_Report.md classifies honestly, model **not validated**. Migration: Migration_Note.md, all 13 modules mapped. |
| 9 | No unsupported claim of regulatory compliance, vendor endorsement or certified safety design is made. | **PASS** | Text search of the report, deck, README and Limitations (§4.3 below): every occurrence of "compliance", "certif", "SIL", "HAZOP", "ASME", "vendor" is negated or labelled VERIFY/screening. No vendor model numbers (SR-8). |

## 3 Deliverables checklist (assignment §26 + Project Instructions §25, 22 items)

**Status codes.**
- **E** = exists and opened in this audit.
- **P** = in the project but not opened in P26.
- **W** = exists only in the original workspace, not in the project.

| # | Deliverable | Location | Status | Consistent with report |
|---|---|---|---|---|
| 1 | Editable Word report and PDF | `07_report/ENERGY025_Report.docx`, `.pdf` | **E** (opened in LibreOffice; 29 pp.; schema-valid) | — (is the report) |
| 2 | MATLAB source code and project folder | `05_matlab/src/*.m` (13), `START_HERE.m`, `gui/energy025_app.m` | **P**, partial (**D22-01**: packages, tests, config absent) | Header STATUS lines agree (Octave only) |
| 3 | Input data and property data | `06_tests/Benchmark_Cases/Case_A…D_inputs.json` (E); `05_matlab/config`, `data`, `02_data/processed` (**W**) | Partial | Case_A values match report (P22) |
| 4 | README and run instructions | `05_matlab/README.md` | **E** | Yes; states D22-01 and unverified MATLAB |
| 5 | GUI prototype | `05_matlab/gui/energy025_app.m`, checklist | **P**; never run | Report §10.1 / Limitations say so |
| 6 | Example input and output cases | Case JSONs + `expected_outputs.csv` (P); run folders `outputs/…` (**W**) | Partial | Benchmarks = report headline sources |
| 7 | Results tables and plots | Report tables; `07_report/figures/*.png` (10) (E); engine `plotdata`/figures (**W**) | Partial | Yes (cross-check 0 mismatches) |
| 8 | PFD | `04_drawings/PFD_Base.dot` (P); rendered in report Fig. 3.1 (E); Alt-1/Alt-2 PFDs (**W**) | Partial | Stream values = Table 3.1 |
| 9 | P&ID-level sketch | `04_drawings/PID_Sketch_Base.dot` (P); report Fig. 3.2 (E) | **E** | Yes |
| 10 | Equipment datasheets | `03_calcs/Datasheets/Datasheets_P11_all.md` (P) | **P** | **CA-01** (P-201 rated head) |
| 11 | Control-loop register | `01_registers/Loop_Register.csv` | **P** (read in P24) | Yes (report Table 9.1 extract) |
| 12 | Alarm and interlock matrix | `Alarm_Interlock_Register.csv`, `Cause_Effect_Matrix.csv` | **P** | Yes (report App. C) |
| 13 | Automation sequence diagram | `04_drawings/Automation_State_Diagram.mmd`; report Fig. 9.1 | **E** | Yes |
| 14 | Material and energy balance tables | `03_calcs/CALC-10_Balances.md` (P); `stream_tables/*.csv` (**W**) | Partial | Yes |
| 15 | Entropy and exergy results | CALC-10 §7–9 (P); report §8.2 | **E/P** | Yes |
| 16 | Utility summary | `03_calcs/CALC-13_Utilities_Environment.md` | **P** | Yes (A-U01…U04) |
| 17 | CAPEX and OPEX model | `CALC-14_CAPEX_OPEX.md`, `calc14_model.py` (P); `.xlsx` (**W**) | Partial | Yes (P22 re-derivation) |
| 18 | Sensitivity and optimisation results | CALC-15, Operating_Window_Final.md (P); `outputs/…_sensitivity/` (**W**) | Partial | Yes |
| 19 | Verification matrix and test cases | `06_tests/Verification_Matrix.csv`, `Defect_List.csv`, `Benchmark_Cases/`, `Control_Test_Cases.csv`, `independent/` | **E** | Yes |
| 20 | Limitations statement | `00_admin/Limitations.md` | **E** | Yes (report Ch. 11) |
| 21 | Python migration note | `09_python_migration/Migration_Note.md` | **E** | Yes |
| 22 | Short presentation | Claude Slides deck [chat link removed]; sources `08_presentation/` | **E** | Yes (`deck_number_check.log`: 0 not found) |

**Registers (Project §26).** Of the 21 registers, 20 are in the project or the session. **The RTM (686 rows) is missing (W).** A section-level closing RTM, `01_registers/RTM_Final_P26.csv` (A§1–A§27, final status and evidence), was produced. It must be merged with the full RTM in the workspace.

## 4 Consistency audit

### 4.1 Numbers

| Comparison | Result | Evidence |
|---|---|---|
| Report ↔ frozen benchmarks / result CSVs | 126 values + 16 derivations, **0 mismatches** | number_crosscheck.log |
| Deck ↔ report | 168 tokens, **0 absent** | deck_number_check.log |
| Independent model ↔ benchmarks | 58/58 within tolerance | indep_caseA_results.csv |
| Datasheet ↔ report | **CA-01** (above). Other P-201 values in the datasheet (Δp 91 kPa, head 10.2 m, 2.71 kW, 4 kW, NPSHa ≥ 202 m) agree. | Datasheets_P11_all.md |
| PFD stream values ↔ report Table 3.1 | Identical (same CALC-10 source) | PFD_Base.dot |

### 4.2 Tags, stream IDs and units

**Tags.** Every tag used in the report appears in the PFD, P&ID, Loop_Register or Cause_Effect_Matrix: TK-101A–D, E-201, P-201A/B, S-201A/B, PK-601, PK-704, E-701, SC-701, XV-101/102/103, PV-601A/B, FV-401, HV-201, PSV-101A–D, PSV-301, FIC-101, TIC-302, PIC-601, LIC-101, FIC-401, TI-101, ESD-1, IL-01…IL-17. This was a manual check. P11 also ran an automated tag check (Tag_Consistency_Check.txt, PASS).

**Stream IDs.** S-101/102/103/104/201/202/301/302, U-601, V-702, M-704, W-703, E-501 and L-701a/b are consistent between the PFD and the report.

**Units.** The report uses SI with bar(a) / kPa / MWh / ₹ as declared in the symbol list. The vessel pressure (bar(a)) is kept separate from pump Δp (kPa), as SR-4 requires.

**Discrepancies found:**
- **DR-P24-01**: the solver flowchart drawing order differs from `main.m`.
- **D22-03**: the E_use/E_del labels in `expected_outputs.csv` still need renaming (OI-P23-02).

### 4.3 Claims scan (SR-6, SR-8)

The report, deck, README, Limitations and Migration_Note were searched for "complian", "certif", "SIL ", "HAZOP", "approved", "vendor" and "validated".

Every hit is in one of these forms:
- a negation ("not … certified", "No SIL is assigned", "not a HAZOP", "not validated");
- a VERIFY or screening label;
- the validation classification table.

Result (`00_admin/Claims_Scan_P26.log`, 39 hits, each reviewed): **no unsupported claim was found.**

## 5 Clean-up (step 5)

Only clearly redundant generated files were removed:

| Removed | Reason |
|---|---|
| `07_report/pv/` (page preview JPEGs from P24 rendering checks) | Scratch renders, regenerable with `pdftoppm` |
| `/tmp/lo/*` (LibreOffice test export) | Scratch, outside the package |

**Nothing was removed from the Claude Project.** Superseded but historical files (e.g. `Operating_Window_Draft.md`, `Validation_Plan.md` v0.1, `01_registers/Verification_Matrix.csv` P04 template, pre-P16 copies) are kept as the record, as each is marked superseded.

## 6 Final test-status statement

| Suite | PASS | FAIL | BLOCKED | NOT RUN | N/A | Note |
|---|---|---|---|---|---|---|
| Verification matrix (V-22.01…V-23.08) | 24 | 2 | 10 | 3 | 1 | **FAIL:** D22-04 convergence; V-23.02 heat-loss validation. **BLOCKED:** engine absent. **NOT RUN:** GUI, Cases B/C independent, loop-data validation. |
| Independent Case A recomputation (P22, rerun P23) | 58 | 0 | — | — | — | 2 INFO rows |
| Report number cross-check (P24) | 142 | 0 | — | — | — | — |
| Deck number check (P25) | 168 | 0 | — | — | — | Presence check |
| Engine suites P18/P20/P21 (Octave) | 62 / 47 / 41 *claimed* | 0 / 0 / 0 *claimed* | — | GT-01 | — | **Prior claims, not re-observed** (D22-01) |
| Control tests CT-01…25 (Octave) | 24 *claimed* | **1 (CT-09)** | — | — | — | Not re-observed |
| MATLAB (any) | — | — | — | **all** | — | Never run |

**Remaining limitations.** These are summarised from `00_admin/Limitations.md`:
- the model is not validated, and heat loss is probably underpredicted by 2.3–3.8×;
- f_use is an input;
- screening-level mechanical and safety work only (no HAZOP, SIL, relief or fatigue);
- the cost estimate is Class 4–5, and the location factor swings LCOH by about 2.7×;
- Octave only, with the GUI untested.

## 7 Package

**Session package.** `ENERGY025_Submission.zip` with `MANIFEST.txt` and `SHA256SUMS.txt` was built by `make_submission.py` from this session's working tree. That tree holds the P22–P26 outputs, the report (docx/pdf/figures/sources), the deck sources, the README and the migration note.

**Archive integrity.** The archive passed a CRC test, a full re-extraction and a per-file SHA-256 comparison (results in §7.1).

> **This ZIP is not the complete submission.** It lacks the P01–P21 files, which live in the Project and in the original workspace. To build the authoritative package, copy `make_submission.py` into the complete `ENERGY025/` workspace folder and run:
>
> ```
> python3 make_submission.py
> ```
>
> The script writes the ZIP, MANIFEST and SHA256SUMS, then re-extracts the archive and verifies every checksum.

### 7.1 Integrity result (this session)

The integrity result is recorded in `Final_Audit_zip_check.log`, delivered beside the ZIP. It is outside the archive, because a log written during packaging cannot be inside the checksummed set.
