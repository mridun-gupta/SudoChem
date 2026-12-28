# ENERGY-025 — Package note (P26b, submission build)

| Item | Value |
|---|---|
| Date | 2026-11-25 |
| Built by | `make_submission.py` (unchanged from P26) |
| Source tree | Original workspace (P01–P21, full `05_matlab/` tree) **merged with** the P22–P26 text files restored from the Claude Project |

## 1 What this changes relative to Final_Audit.md (P26)

| P26 blocking item | Status in this package |
|---|---|
| **D22-01**: `05_matlab/` lacks `tests/`, `config/`, `data/`, `+packages`, `gui/+ui`, `gui/+guictl`, `outputs/` | **Packaged.** All are present: 12 helper packages under `src/`, `tests/` (29 files), `config/` (15), `data/` (17), `gui/+guictl` (17), `gui/+ui`, and `outputs/` run folders. **The engine was NOT re-run in P26b.** The P18–P21 results are still prior Octave claims, not re-observed. |
| **PKG-01**: `RTM.csv`, `02_data/raw` and `processed`, `03_calcs/*_results.json`, `CALC-14_CAPEX_OPEX.xlsx`, `03_calcs/figures/`, `Datasheets/DS_*`, drawing `.svg`/`.pdf` exports | **Packaged.** They include `01_registers/RTM.csv` (686 rows), 32 datasheet files, the CALC-07…14 result JSONs, the CAPEX/OPEX workbook, and the PFD (Base, Alt-1, Alt-2), P&ID and flowchart SVG/PDF exports. `06_tests/stream_tables/` does not exist in the workspace under that name. |
| OI-72 (CT-09), D22-04/06/08 (patch not applied), OI-84 (GUI never rendered) | **Unchanged — still open.** |

## 2 Not in this package (cannot be regenerated here)

| Item | Reason |
|---|---|
| `07_report/ENERGY025_Report.docx` and `.pdf` | Binary files produced in the P24 session. They were never uploaded to the Project. The build input `07_report/src/report_template.md` and `reference.docx` are also absent, so `build_report.py` cannot rebuild them. |
| `07_report/number_crosscheck.log`, `08_presentation/deck_number_check.log`, `00_admin/Claims_Scan_P26.log` | Produced in P24–P26 sessions; not in the Project. |
| Report drawing PNGs (Fig. 3.1–3.3, 4.1, 9.1) | Not re-rendered. The source drawings and their SVG/PDF exports are in `04_drawings/`. The redrawn as-built solver flowchart (DR-P24-01) exists only in the P24 report. |
| PowerPoint/PDF of the deck | The deck is a Claude Slides artifact ([chat link removed]). Export it from there. |

**To complete the submission**, add the report `.docx` and `.pdf` from the P24 session, or export them from wherever they were saved, into `07_report/`. Then re-run `python3 make_submission.py`.

## 3 Re-executed in P26b (observed)

| Check | Result | Evidence |
|---|---|---|
| `06_tests/independent/indep_caseA.py` | 60 checks: **58 PASS, 0 FAIL, 2 INFO** (same as P22/P23) | `06_tests/logs/P26_rerun_indep_caseA_*.log`; `indep_caseA_results.csv` regenerated |
| `06_tests/independent/p23_validation_uq.py` | Same as P23: P(loss > 2 %/day) 0.639 model only and 0.978 with U-30; P(4 kW motor insufficient) 0.106; property max deviations ρ 0.0012 %, cₚ 0.0812 % | `06_tests/logs/P26_rerun_validation_uq_*.log`; `p23_*.csv` regenerated, including `p23_uq_samples.csv` (previously absent) |
| `07_report/src/headline_sources.csv` vs `expected_outputs.csv` | 72 of 72 rows identical (closes the HANDOFF_P24 note 1 spot-check) | This note |
| `07_report/src/make_figures.py`, chart part only | 5 charts regenerated in `07_report/figures/` | Drawings skipped (see §2) |
| `08_presentation/make_deck.py` | 11 slide source files regenerated in `08_presentation/deck/project/` | — |

Runtime: Python 3.13.18, CoolProp **8.0.0** (P22/P23 used 8.1.0), NumPy 2.5.3. The P22 and P23 logs were kept under their original names. The independent results differ from P23 only in the 12th significant figure.

## 4 Housekeeping

- The earlier phase ZIPs (`ENERGY025_P13…P16.zip`) were moved out of the tree before packaging. Their contents are already in the tree, so including them would only duplicate files.
- `00_admin/Final_Audit.md` is the P26 text, with one pointer note added at the top.
