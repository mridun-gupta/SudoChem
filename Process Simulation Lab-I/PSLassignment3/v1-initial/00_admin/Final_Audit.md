# ENERGY-025 — Final Audit (P26)

Revision P26, 2026-11-25. This audit supersedes the earlier P26a audit, kept as `Final_Audit_P26a_superseded.md`. That audit was written at 10:51 UTC, before the P23b fixes, the P24 report and P25. Its blocking items no longer apply:
- D22-01 (tree incomplete) is closed;
- the P23 patch has been applied (P23b);
- CT-09 now passes;
- the report `.docx`/`.pdf` exist.

⛔ **GATE — final user review before submission.** The package is complete and verified. It still carries **open user decisions**, listed in §1, which only the user can close.

> **What this is.** A preliminary academic engineering design exercise (SR-6). It is not a certified plant design. It is not a code-compliant vessel, piping or safety design, and no regulatory compliance or vendor endorsement is claimed. The model is **verified** against its stated equations and **not validated** as a whole against physical data. It was run under GNU Octave 8.4.0. **MATLAB was never run, and the GUI was never rendered.**

**Audit evidence.** All files are in `00_admin/audit/`:

| File | Content |
|---|---|
| `p26_rtm_close.py` | Closes the RTM and writes `01_registers/RTM_Final.csv` |
| `p26_checks.py` | Produces the three logs below |
| `deliverables_check.log` | 22 items; every one of the 930 files under the deliverable folders opened with a format reader |
| `consistency_check.log` | 27 checks, 0 issues |
| `claims_scan.log` | 101 hits, all reviewed |
| `cleanup.log` | What was removed or renamed |

The ZIP integrity log, `ENERGY025_Submission_verify.log`, sits beside the archive.

## 1 Items for the user at this gate

| # | Item | Why it is still open | Where |
|---|---|---|---|
| G-1 | **IL-07 action change** (Signal user backup plus Sequence → HOLD; FALL-201 set at 1.9 kg/s) | Implemented and tested in P23b (CT-09 passes), but the change in safety logic needs your approval | OI-87; report §9.5 |
| G-2 | **Base vessel vacuum on cool-down.** With N₂ lost, the vessel falls to 0.62 bar(a) at 2 °C | A design choice is needed: design for vacuum, add a vacuum breaker, or rely on assured N₂ supply | OI-86; report §5.5; DS TK-101 |
| G-3 | **Heat loss is a lower bound.** The model gives 28–41 % of the measured Sandia tank loss | Choose whether to apply a calibration multiplier or keep the lower bound and state it as such | OI-88/U-30, D22-11/12; report §12.5 |
| G-4 | **f_use (Alt-2 usable fraction) is an input** | Decide whether to model it or keep it as a stated assumption. It affects the Alt-2 cost advantage | Limitations; report §14 |
| G-5 | **25 template terms proposed NOT APPLICABLE**, and about 90 ADAPTED interpretations (e.g. product = delivered heat, lot identity = cycle ID) | Proposed in P01 (Template_Interpretation.md). Your approval was never recorded (OI-04…11, DR-45). The RTM closes them as proposed and flags each one | `RTM_Final.csv` "Flag" column |
| G-6 | Earlier gates (P01–P17, P23) | User decisions were not recorded; defaults were applied and logged | `Phase_Handoff_Index.md` |

## 2 Assignment §27 acceptance checklist (nine checks, verbatim)

| # | Check | Status | Evidence | Flag |
|---|---|---|---|---|
| 1 | Process boundary, design basis and assumptions are explicit. | **PASS** | Report §1.4, §3.1, Fig. 3.1 (boundary on the PFD), App. F; `Design_Basis_v1.md/.csv`; `Assumptions.csv`; `[ASSUMED-ILLUSTRATIVE]` labels throughout | — |
| 2 | Equations are editable Word Equation objects and symbols are defined. | **PASS** | `ENERGY025_Report.docx`: 21 display OMML equations, numbered (4.1)–(4.21), with no equation images (`number_crosscheck.log` §B). Symbols are defined in the Nomenclature, App. C and `Variable_Dictionary.csv` | Checked in the XML and rendered with LibreOffice; **not opened in Microsoft Word** |
| 3 | Material, energy, entropy and exergy balances and closure are reported. | **PASS** | Report Ch. 8 (closures in §8.2–8.3; Ṡ_gen ≥ 0; Gouy–Stodola residual); engine tables `stream_table.csv`, `energy_balance.csv`, `exergy_by_source.csv` for A–D; `validation_checks` 244/244 PASS | — |
| 4 | Detailed equipment sizing, calculation trail and datasheets are complete. | **PASS** | Report Ch. 5–7 and App. D; CALC-07/08/09/11 (15-step format); 28 datasheets plus engine datasheets; independent recomputation 58/58 and 49/49 | CA-01 (stale P-201 rated head in the P11 datasheet) **fixed in P26**. Mechanical design is screening only |
| 5 | Sensors, actuators, control loops, HMI, alarms, interlocks and failure responses are documented. | **PASS** | Loop_Register (26), Instrument_Index (148), Alarm register (50), Cause_Effect_Matrix (16 IL), State_Table, HMI_Spec, Control_Test_Cases CT-01…25 (25/25 PASS in Octave) | IL-07 change awaits approval (G-1). No SIL assigned |
| 6 | Utilities, waste and screening CAPEX/OPEX are quantified. | **PASS** | Report Ch. 10–11; CALC-13; CALC-14 `.xlsx`; engine `capex.csv`/`opex.csv` | Class 4–5 screening estimate, not a quotation |
| 7 | At least six sensitivity variables and multiple scenarios are analysed. | **PASS** | 16 OAT studies, M-1 LHS (23 inputs, N = 1000), M-2 surfaces, constrained optimisation; Base vs Alt-1 vs Alt-2, plus the Case C cold day (report §11.4–11.6) | PRCC convergence criterion not met (OI-81); ranking stable |
| 8 | MATLAB architecture, GUI, validation and Python migration are addressed. | **PASS (flagged)** | 13 modules with full headers, layered architecture (report §4.12); 165 tests; GUI source plus presenter tests GM-01…12; `Validation_Report.md`; `Migration_Note.md` plus a ported module (12/12) | **"Addressed", not completed:** MATLAB never run; GUI never rendered (OI-84); model **not validated**; heat-loss validation FAIL (V-23.02) |
| 9 | No unsupported claim of regulatory compliance, vendor endorsement or certified safety design is made. | **PASS** | `claims_scan.log`: 101 hits across the report, deck (HTML and .pptx incl. notes), README, Limitations, Migration_Note, datasheets, control, hazard and regulatory files and Validation_Report. 95 carry a negation, VERIFY or screening qualifier in the same sentence. The other 6 were reviewed by hand (§4.4): none is a claim | — |

## 3 RTM closure and deliverables

### 3.1 RTM (closed)

`01_registers/RTM_Final.csv` holds all 686 requirements (451 from the assignment, 235 from the Project Instructions). Each row has:
- a final status;
- evidence paths, every one checked to exist by the script;
- a flag column;
- the basis of the status.

| Final status | Rows | Note |
|---|---|---|
| PASS | 653 | 186 rows across all statuses carry a flag (a limitation, an ADAPTED template term, or "screening only") |
| NOT APPLICABLE | 29 | 25 are template proposals **awaiting your approval** (G-5). The others: P§6.2.3/6.2.4 (no latent store selected), A§23.10 (no textbook example used; hand calculations stand in), A§23.12 (no vendor information) |
| NOT RUN | 4 | A§21.14 (plots inside the GUI) and P§19.5–19.7 (run/reset buttons, status messages). They need a rendered GUI, and MATLAB was unavailable |
| FAIL / BLOCKED | 0 | The heat-loss validation FAIL is a test result (V-23.02), not an unmet requirement. The comparison A§23.11 was done; its outcome is flagged |

`RTM.csv` (the working register) is unchanged. `RTM_Final_P26a_superseded.csv` (section level only) is kept.

### 3.2 Deliverables checklist (22 items) and registers

`00_admin/Deliverables_Checklist.md` v1.0 lists D-01…D-30. **All 22 Project items and all 26 assignment items exist, open with a format-specific reader and are consistent with the report.**

All 21 Project §26 registers exist and open:
- charter;
- RTM;
- design basis;
- technology selection;
- source register;
- property register;
- assumptions;
- uncertainty;
- equation register;
- calculation register;
- equipment register;
- stream register;
- loop register;
- alarm/interlock register;
- software architecture;
- verification plan (`Verification_Matrix.csv`);
- validation plan/report;
- risk register;
- open issues;
- deliverables checklist;
- handoffs P01–P25 (`Phase_Handoff_Index.md`, P22–P26 rows added).

## 4 Consistency audit

### 4.1 Numbers

| Comparison | Result | Evidence |
|---|---|---|
| Report vs engine results and registers | 1283 numbers, **0 mismatches** | `07_report/number_crosscheck.log` |
| Presentation vs report | 68/68 ledger numbers and 123 numeric tokens, **0 mismatches**; the .pptx holds all 68 | `08_presentation/deck_crosscheck.log` |
| Fresh Case A run (P25) vs reference run | 21/21 KPIs identical | consistency_check.log |
| P11 datasheets vs engine and report | TK-101 342.1 m³, vacuum 0.62 bar(a), E-201 120.9 m² all agree. **CA-01 found and fixed:** the P-201 rated head read 18.8 m (pre-P16) and is now 17.19 m, in the `.md` files and the `.xlsx` | `03_calcs/Datasheets/pre_P26/` holds the old copies |
| Python port vs engine | 12/12 within 1e-6 | `06_tests/logs/P25_python_port_hydraulics_20261125_141610.log` |

### 4.2 Tags and stream IDs

| Check | Result |
|---|---|
| Loop IDs (26) | All appear in the report |
| Interlock IDs | Report = Cause_Effect_Matrix (16). **CA-02 (minor, no change):** IL-06 was never assigned, a numbering gap since P12. "IL-01…IL-17" therefore denotes 16 interlocks, and the report's Table 9.4 lists all 16 |
| PFD_Base streams | 13 stream IDs in `Stream_Register`; 7 line tags in `Line_List` |
| Report and engine stream tables | S-xxx IDs exist in `Stream_Register` |
| P&ID sketch | All 33 tags exist in the registers |
| Report equipment tags | All exist in `Equipment_Register`. P-704A/B is inside package PK-704; V-601 is inside PK-601 |

### 4.3 Units and drawings

**Units.**
- The report body uses SI with bar(a)/kPa/MWh/₹ as declared.
- The only non-SI unit, "140 °F", is in a cited reference title (SRC-47).
- Vessel pressure (bar(a)) is kept separate from line and equipment Δp (kPa), as SR-4 requires (§6.8).

**Drawings.**
- **Finding:** `Solver_Flowchart.svg/.pdf` and `Process_Flowchart.svg/.pdf` were older than their P24 `.mmd` sources, though the report PNGs were current.
- **Fix:** both were re-exported in P26.
- All seven drawing exports are now at least as new as their sources.

### 4.4 Claims scan (manual review of the 6 hits without a qualifier)

| Hit | Assessment |
|---|---|
| Report abbreviation table "SIL" | A definition, not a claim |
| Limitations: "A validated transient stratification model… heat loss calibrated by measurement" | A list of work **needed** for detailed design |
| Limitations: "HAZOP, LOPA/SIL assessment, an independent SIS design…" | The same list of needed work |
| Migration_Note: "Matplotlib licence (PSF-based, OSI-approved)" | A licence classification |
| Hazard_Screening: "inputs to a later formal HAZOP (OI-53)" | A statement that no HAZOP has been done |
| Regulatory_Checklist: "If the vessels are inside the Rules: licensing, design approval…" | A conditional requirement to verify, not a claim |

**Result: no unsupported claim of compliance, endorsement, certification or validation.**

## 5 Clean-up (`00_admin/audit/cleanup.log`, with the SHA-256 of every removed file)

**Removed** (clearly redundant generated files):
- `07_report/src/-`: a stray 10 kB OOXML file from a P24 build test, referenced nowhere.
- Three aborted sensitivity runs: `05_matlab/outputs/20261125_053446/053522/053628_sensitivity_tier2`. Each is self-labelled "ABORTED … do not use" and referenced nowhere.
- `__pycache__` folders.

**Renamed as superseded** (kept, SR-8):
- Final_Audit (P26a);
- Package_Note (P26b);
- RTM_Final_P26;
- the old `make_submission.py`.

A pre-P26 copy of the Deliverables Checklist was kept.

**Kept:**
- all raw data and sources;
- all pre_Pxx register versions;
- all run folders that any document cites.

## 6 Final test-status statement

| Suite (runtime) | PASS | FAIL | NOT RUN | N/A | Reasons and evidence |
|---|---|---|---|---|---|
| `run_tests('all')`, P23b (Octave 8.4.0) | 164 | 0 | 1 | — | GT-01 needs MATLAB (uifigure). `06_tests/logs/P23b_run_tests_all_20261125_122622.log` |
| ↳ control fault-injection CT-01…25 | 25 | 0 | — | — | Included in the 165. CT-09 passes after P23b |
| ↳ benchmark regression rows, Cases A–D | 222 | 0 | — | — | A 63, B 67, C 33, D 59 |
| ↳ validation_checks, Cases A–D | 244 | 0 | — | — | A 60, B 64, C 64, D 56 |
| Re-runs after P25-01 (Octave) | 68 | 0 | — | — | layout 29/29 from both working folders; P20-fast 34/34; p23-unit 5/5. The full suite was **not** re-run after this harness-only fix |
| README check before the fix (P25) | 33 | **1** | — | — | L-02 failed when started from `05_matlab` (P25-01). **Fixed and re-run**, see the row above |
| Independent Python, Case A (`indep_caseA.py`, P25 rerun) | 58 | 0 | — | 2 INFO | `06_tests/logs/P25_indep_caseA_20261125_141209.log` |
| Independent Python, A/B/C (`indep_p22b.py`, P25 rerun) | 49 | 0 | — | 15 INFO | `06_tests/logs/P25_indep_p22b_20261125_141209.log` |
| Python port vs engine | 12 | 0 | — | — | P25 |
| Report and deck number cross-checks | 1283 + 68 | 0 | — | — | P24, P25 |
| Verification matrix (53 rows) | 45 | **1** | 5 | 2 | See the breakdown below |
| Defect list (19) | 14 closed | — | — | — | 5 open with justification: P22b-08 (Alt inventory change from boundary flows), D22-07 (B/C heat loss and costs not independently recomputed), D22-10 (PRCC, OI-81), D22-11 (heads as plane walls, +3.8 %), D22-12 (validation gap) |
| **MATLAB (any release)** | — | — | **all** | — | Never available. Every engine result comes from Octave |

**Verification matrix breakdown.**
- **FAIL: V-23.02.** This is the heat-loss validation: the engine gives 28–41 % of the measured Sandia tank loss.
- **NOT RUN (5):**
  - V-22.29: GUI smoke test GT-01, no MATLAB.
  - V-23.03 and V-23b.08: no published ΔP dataset exists for this layout.
  - V-23b.07: the Prieto operating conditions were not accessed.
  - V-23b.10: line audit of the 11 tag-only equation rows.
- **N/A (2):** V-23.04 and V-23b.09, the thermocline profile; there is no thermocline model.

**Remaining limitations** (full text in `00_admin/Limitations.md` and report Ch. 13):
- **Not validated.** Heat loss is a lower bound, probably underpredicted by a factor of about 2.4–3.6.
- Pipe Δp is not compared with plant data.
- There is no transient stratification or thermocline model (two-zone store).
- The f_use of Alt-2 is an input.
- Mechanical and safety work is screening only: no code design, relief sizing, fatigue or nozzle-load analysis, HAZOP, LOPA or SIL.
- Costs are a Class 4–5 screening estimate; the location factor moves LCOH by about 2.7×.
- Layout (lengths, fittings, elevations) is ASSUMED-ILLUSTRATIVE.
- The work runs on Octave only: MATLAB was never run and the GUI was never rendered.
- The regulatory items (26) are all VERIFY.

## 7 Package

**What was built.**
- `ENERGY025_Submission.zip` contains the whole `ENERGY025/` tree, excluding `__pycache__` only.
- `MANIFEST.txt` lists every file: path, bytes, SHA-256 and its deliverable group.
- `SHA256SUMS.txt` is in `sha256sum -c` format.
- Both files are inside the archive and also beside it.

**How it was built and checked.** `00_admin/audit/p26_package.py`:
1. builds the archive;
2. runs a CRC test (`testzip`);
3. re-extracts to a fresh folder;
4. compares the file count and every SHA-256 against the manifest;
5. runs `sha256sum -c` on the extracted tree;
6. writes the listing.

**Integrity result.** Recorded in `ENERGY025_Submission_verify.log` beside the archive. It cannot sit inside the checksummed archive.

**Not in the archive.** The Claude Slides deck is a hosted artifact: [chat link removed]. The same content is in the archive as `08_presentation/ENERGY025_Presentation.pptx` and `08_presentation/deck/`.

**To re-verify after download:**

```
unzip ENERGY025_Submission.zip && cd ENERGY025 && sha256sum -c SHA256SUMS.txt
```
