# HANDOFF — P24 (Rev B): Technical report

| Item | Value |
|---|---|
| Date | 2026-11-25 |
| Revision | **Rev B.** Supersedes Rev A, which was written before the engine package was restored and before the P23b fixes. Rev A's template is not reused. |
| Deliverables | `07_report/ENERGY025_Report.docx`; `07_report/ENERGY025_Report.pdf` (83 pages, exported from the DOCX); `07_report/figures/` (15 PNG + `figure_sources.csv`); `07_report/number_ledger.csv`; `07_report/number_crosscheck.log`; `07_report/ENERGY025_Report.md` (generated source); `07_report/src/` (build library, chapter generators, figure script, reference.docx builder, DOCX repair, cross-check) |
| Rebuild | From `ENERGY025/`: `python3 07_report/src/make_figures.py && python3 07_report/src/build_report.py && python3 07_report/src/crosscheck_numbers.py`. Needs pandoc 3.1, LibreOffice with `libreoffice-math` (installed in this session), Graphviz, mermaid-cli and CoolProp. |
| Results basis | Engine runs `20261125_122622_A_379e86d7`, `_122808_B_ac4a08d5`, `_123630_C_19f65f83`, `_124447_D_71d347d0`; test run `20261125_122622`; sensitivity `20261125_054758_sensitivity` (P20; its anchors reproduce the P23b runs exactly); M-1 re-run `20261125_125144_sensitivity`; `06_tests/validation/`, `06_tests/independent/`. GNU Octave 8.4.0. **MATLAB NOT RUN.** |

## Gate status

The P23 gate decisions (OI-87, OI-86, OI-88/U-30, f_use modelling) were not answered before this phase. The report presents them as **open**: Section 1.3, Chapters 5, 9, 12, 13 and 14. It does not present any of them as decided. Once you decide, the affected text and the RTM rows need a short revision (Section 1.3, 5.5, 9.5, 11.6, 14).

## Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| All §25 / project §24 sections present | **PASS** | Ch. 1 executive summary and design basis; Ch. 2 literature, standards, provenance; Ch. 3 process, PFD, P&ID, stream table, process flowchart; Ch. 4 equations, assumptions, numerical method, software; Ch. 5 storage vessel (major chapter); Ch. 6 pressure drop and pumping (major chapter); Ch. 7 equipment and datasheets; Ch. 8 balances; Ch. 9 automation, loops, sequence, alarms, C&E, tests; Ch. 10 utilities, environment, safety; Ch. 11 CAPEX/OPEX, sensitivity, optimisation, operating window; Ch. 12 V&V; Ch. 13 limitations; Ch. 14 recommendations; References; Appendices A (RTM A§1–27), B (equation register), C (variable dictionary), D (datasheets), E (loop and alarm registers), F (assumptions cited), G (reproduction). Abbreviations and nomenclature precede Ch. 1. |
| Equations are editable Word objects (OMML) | **PASS** | `word/document.xml`: **21 `m:oMath`** elements, all display equations (`m:oMathPara`), numbered (4.1)–(4.21) inside the equation; no equation is an image (the 13 embedded images are all figures). Worked substitutions are typed in text. |
| Three A§19 flowcharts | **PASS** | Fig. 3.3 process flowchart; Fig. 4.1 solver flowchart (redrawn as built, v1.1; **closes DR-P24-01**); Fig. 9.1 automation state/sequence diagram. Also Fig. 3.1 PFD and Fig. 3.2 P&ID sketch. |
| Every number from a results file or calc package; cross-check run | **PASS — 0 mismatches** | `number_crosscheck.log`: 1 283 ledger entries (283 engine regression values, 666 CSV cells, 79 calc-package JSON values, 36 log/manifest values, 62 counts, 157 derived expressions). Each was re-read from its source by an independent parser, re-formatted and found in the DOCX text. 64 distinct decimal literals in the body are not ledger-generated; they are design-basis inputs, assumption values, register text copied into tables (alarm set points, loop ranges) and section numbers, and are listed in the log for spot-checking. |
| Figures and tables referenced; numbering consistent | **PASS** | 13 figures and 60 tables, each captioned once and cited in the text; no reference points to a missing figure or table. |
| Sources only from Source_Register | **PASS** | 39 SRC-IDs cited, all in the register; the reference list shows each source's access status. All 48 assumption IDs, 5 uncertainty IDs, 97 equation IDs and 17 open-issue IDs cited exist in their registers. |
| Both files open and render | **PASS (Word itself not available)** | DOCX passes OOXML schema validation (docx skill `validate.py`). LibreOffice renders it to the PDF; pages were inspected as images. **Microsoft Word was not available.** |
| No filler | Met | 83 pages: about 42 of body, 41 of appendices. The appendices hold the registers and datasheets the assignment asks to be submitted. |

## Errors found and fixed while writing (not engineering changes)

1. **E-201 share of pump duty.** First build printed 45 277 % (Pa divided by kPa). The ledger check passed because it re-evaluates the same expression. Found on page inspection; corrected to 45 %. **Lesson:** the cross-check proves traceability, not that a derived expression is physically right.
2. **OPEX table overwritten** by the optimisation table (same variable name). Caught by the cross-check (values not in the DOCX).
3. **Minus sign in exponents** replaced by the typographic minus. Caught by the cross-check.
4. **Validation_Report §4.1** said constraint infeasibility came mainly from CON-09/10. The source table shows CON-15c fails in 60 % of samples in every case. Corrected there and stated correctly in Ch. 11.
5. **Stale datasheet and flowchart.** DS_Base_TK-101A-D and the process flowchart still said "no vacuum (3.81 bar(a))" from P07. Both were updated to the P23b result (OI-86 open).

## Caveats for the final audit (P25)

1. **Equation spacing in the PDF.** LibreOffice ignores spaces inside OMML, so in the PDF the equation numbers sit close to the equations. Em spaces were inserted; Word is expected to space them normally, but this was not checked in Word.
2. **Rotated drawings.** The PFD and P&ID are wide drawings, placed rotated 90° on portrait pages. The source drawings in `04_drawings/` are the editable originals.
3. **Static contents list.** Headless LibreOffice leaves a Word TOC field empty, so a static list is used. A Word TOC can be inserted after opening the file in Word.
4. **Sensitivity results** come from the P20 run. They are valid for P23b because the anchors reproduce exactly (KPI regression 47/47) and the M-1 re-run reproduces P20. They were not re-run in P23b.
5. **Not re-validated by this phase.** No new engineering results; P24 only reports P07–P23b results.

## For P25 (presentation and final audit)

- Headline numbers for slides: Table 1.1 of the report, or `number_ledger.csv`.
- Still open: OI-87, OI-86, OI-88/U-30, the f_use model, OI-41 (relief sizing), OI-84 (MATLAB/GUI run), OI-79, OI-76, OI-54.
- RTM: Appendix A of the report holds the section-level statuses updated to P23b (A§21, A§26, A§27 IN PROGRESS). `RTM_Final_P26.csv` from the earlier sequence is now stale and should be regenerated from Appendix A at the final audit.
