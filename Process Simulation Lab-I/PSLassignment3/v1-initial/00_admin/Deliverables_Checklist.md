# ENERGY-025 — Deliverables Checklist v1.0 (P26, final)

Supersedes v0.1 (P04), kept as `Deliverables_Checklist_pre_P26.md`. This checklist covers:
- assignment §26 (A§26.1–26.26);
- Project Instructions §25 (P§25.1–22);
- the three A§19 flowcharts (DR-05);
- the package itself (P§25.23).

**How each status was established.**
- **Exists / opens** was checked on 2026-11-25 by `00_admin/audit/p26_checks.py`. Each file was opened with a reader for its format: python-docx, openpyxl and python-pptx for Office files; pdfinfo and pdftotext for PDFs; CSV and JSON parsers; an XML parser for SVG. The log is `00_admin/audit/deliverables_check.log`.
- **Consistent with report** was established in two ways:
  - from the cross-check logs: `07_report/number_crosscheck.log` (1283 numbers, 0 mismatches) and `08_presentation/deck_crosscheck.log` (0 mismatches);
  - from the consistency audit (`00_admin/audit/consistency_check.log`, 0 issues).

Status values follow SR-9.

| D-ID | Deliverable | A§ / P§ | Location in the package | Exists / opens | Consistent with report | Status |
|---|---|---|---|---|---|---|
| D-01 | Editable Word report | A§26.1 / P§25.1 | `07_report/ENERGY025_Report.docx` | Yes; 478 paragraphs, 64 tables, 21 OMML equations, 13 figures | Is the report | PASS |
| D-02 | PDF report | A§26.2 / P§25.1 | `07_report/ENERGY025_Report.pdf` | Yes; 83 pages, text layer | Exported from D-01 | PASS |
| D-03 | Referenced data and calculation trail | A§26.3 | `03_calcs/CALC-07…15`, `01_registers/Calc_Register.csv`, `01_registers/Source_Register.csv`, `07_report/number_ledger.csv` | Yes | All 39 cited SRC IDs, 48 A IDs and 97 EQ IDs are in their registers (number_crosscheck.log §D) | PASS |
| D-04 | MATLAB source code and project folder | A§26.4 / P§25.2 | `05_matlab/` (13 modules plus 12 helper packages, `tests/`, `config/`, `data/`, `START_HERE.m`) | Yes; all 13 module headers carry the 8 required fields | Engine runs quoted by the report (P23b A–D) | PASS — Octave 8.4.0 only; MATLAB NOT RUN |
| D-05 | Input data and property data | A§26.5 / P§25.3 | `05_matlab/config/`, `05_matlab/data/tables/`, `02_data/raw/`, `02_data/processed/` | Yes; the 16 tables match the SHA-256 values in `data/manifest.csv` | Yes | PASS |
| D-06 | README | A§26.6 / P§25.4 | `05_matlab/README.md` | Yes | Yes | PASS |
| D-07 | Reproducible run instructions | A§26.7 / P§25.4 | `05_matlab/README.md`, `START_HERE.m` | Re-executed in P25. Case A reproduced all 21 KPIs exactly. P20-fast gave 34/34 after fix P25-01 | — | PASS (Octave) |
| D-08 | GUI prototype | A§26.8 / P§25.5 | `05_matlab/gui/` | Yes (source) | — | PASS as delivered source. **Never rendered** (GT-01 NOT RUN, OI-84) |
| D-09 | Example input and output cases | A§26.9 / P§25.6 | `06_tests/Benchmark_Cases/`, `05_matlab/config/case_A…D.json`, `05_matlab/outputs/20261125_122622_A…`, `_122808_B…`, `_123630_C…`, `_124447_D…` | Yes | The report quotes these runs | PASS |
| D-10 | Result tables | A§26.10 / P§25.7 | `05_matlab/outputs/<run>/tables/*.csv` | Yes | Yes (ledger) | PASS |
| D-11 | Plots | A§26.11 / P§25.7 | `07_report/figures/` (with `figure_sources.csv`), `03_calcs/figures/`, `<run>/plotdata/` | Yes | Every report figure has a source row | PASS |
| D-12 | PFD | A§26.12 / P§25.8 | `04_drawings/PFD_Base`, `PFD_Alt1`, `PFD_Alt2` (.dot source, .svg, .pdf) | Yes | Stream and line IDs match the registers | PASS |
| D-13 | P&ID-level sketch | A§26.13 / P§25.9 | `04_drawings/PID_Sketch_Base` (.dot, .svg, .pdf) | Yes | All 33 tags are in the registers | PASS |
| D-14 | Equipment datasheets | A§26.14 / P§25.10 | `03_calcs/Datasheets/` (28 DS files, `Datasheets_P11_all.md`, `.xlsx`); engine datasheets under `<run>/datasheets/` | Yes | **CA-01 fixed in P26.** The P-201 rated head now reads 17.19 m, as the engine and report give; the pre-P26 copies are in `pre_P26/` | PASS |
| D-15 | Control-loop register | A§26.15 / P§25.11 | `01_registers/Loop_Register.csv` | Yes; 26 loops | Matches report Table 9.1 and App. E.1 | PASS |
| D-16 | Alarm/interlock matrix | A§26.16 / P§25.12 | `01_registers/Alarm_Interlock_Register.csv`, `Cause_Effect_Matrix.csv` | Yes; 50 alarms, 16 interlocks | Matches §9.4–9.5. IL-06 was never assigned (CA-02) | PASS |
| D-17 | Automation sequence diagram | A§26.17, A§19.3 / P§25.13 | `04_drawings/Automation_State_Diagram` (.mmd, .svg, .pdf), `00_admin/State_Table.csv` | Yes | Report Fig. 9.1 | PASS |
| D-18 | Material and energy balance tables | A§26.18 / P§25.14 | `<run A>/tables/stream_table.csv`, `energy_balance.csv`, `03_calcs/CALC-10_Balances.md`, `03_calcs/stream_tables/` | Yes | Report Ch. 8 | PASS |
| D-19 | Entropy and exergy results | A§26.18 / P§25.15 | `<run>/tables/exergy_by_source.csv`, CALC-10 | Yes | Report §8.4–8.6 | PASS |
| D-20 | Utility summary | A§26.19 / P§25.16 | `03_calcs/CALC-13_Utilities_Environment.md`, `CALC-13_results.json` | Yes | Report §10.1 | PASS |
| D-21 | CAPEX and OPEX model | A§26.20 / P§25.17 | `03_calcs/CALC-14_CAPEX_OPEX.xlsx` and `.md`, `05_matlab/config/cost_model.json`, `<run>/tables/capex.csv`, `opex.csv` | Yes | Report Ch. 11 | PASS — screening estimate, not a quotation |
| D-22 | Sensitivity and optimisation results | A§26.21 / P§25.18 | `05_matlab/outputs/20261125_054758_sensitivity/`, `06_tests/validation/p23b_M1_summary.csv`, `00_admin/Operating_Window_Final.md` | Yes | Report §11.4–11.6 | PASS — PRCC criterion not met (OI-81) |
| D-23 | Verification matrix | A§26.22 / P§25.19 | `06_tests/Verification_Matrix.csv`, `Verification_Report.md` | Yes; 53 rows | Report Ch. 12 | PASS |
| D-24 | Test cases | A§26.23 / P§25.19 | `06_tests/Benchmark_Cases/` (222 rows), `Control_Test_Cases.csv` (25), `05_matlab/tests/`, `06_tests/independent/` | Yes | Yes | PASS |
| D-25 | Limitations statement | A§26.24 / P§25.20 | `00_admin/Limitations.md` | Yes | Report Ch. 13 | PASS |
| D-26 | Python migration note | A§26.25 / P§25.21 | `09_python_migration/Migration_Note.md`, plus a ported module and its test | Yes; the port matches the engine 12/12 | — | PASS |
| D-27 | Short presentation | A§26.26 / P§25.22 | `08_presentation/ENERGY025_Presentation.pptx` (12 slides); Claude Slides artifact [chat link removed] (sources in `08_presentation/deck/`) | Yes | deck_crosscheck: 68/68 numbers, 0 mismatches | PASS |
| D-28 | Process flowchart | A§19.1 | `04_drawings/Process_Flowchart` (.mmd, .svg, .pdf) | Yes; the SVG and PDF were re-exported in P26 from the P24 source | Report Fig. 3.3 | PASS |
| D-29 | Numerical solver / calculation flowchart | A§19.2 | `04_drawings/Solver_Flowchart` (.mmd v1.1, .svg, .pdf) | Yes; re-exported in P26 | Report Fig. 4.1; as-built `main.m` order | PASS |
| D-30 | Final package with MANIFEST and SHA256SUMS | P§25.23 | `ENERGY025_Submission.zip`, `MANIFEST.txt`, `SHA256SUMS.txt` | See `Final_Audit.md` §7 | — | See §7 |

**Coverage.**
- A§26.1–26.26 map to D-01…D-27.
- P§25.1–25.22 map to D-01…D-27.
- A§19.1–19.3 map to D-28, D-29 and D-17.
- The package maps to D-30.
