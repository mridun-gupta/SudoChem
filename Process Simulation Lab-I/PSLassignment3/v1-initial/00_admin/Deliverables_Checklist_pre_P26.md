# ENERGY-025 — Deliverables Checklist v0.1 (P04)

Union of assignment §26 (26 atomic items, A§26.1–26.26), Project Instructions §25 (22 items, P§25.1–22, plus P§25.23 final checklist) and the three A§19 flowcharts (DR-05).

Status uses SR-9. "Exists / opens / consistent" is checked in P26.

| D-ID | Deliverable | Assignment ref | Project ref | Target path | Producing prompt | Status |
|---|---|---|---|---|---|---|
| D-01 | Editable Word report | A§26.1 | P§25.1 | `07_report/ENERGY025_Report.docx` | P24 | NOT STARTED |
| D-02 | PDF report | A§26.2 | P§25.1 | `07_report/ENERGY025_Report.pdf` | P24 | NOT STARTED |
| D-03 | Referenced data and calculation trail | A§26.3 | (P§24, P§23) | `03_calcs/`, `01_registers/Calc_Register.csv`, `01_registers/Source_Register.csv` | P05–P16 | IN PROGRESS (registers structured) |
| D-04 | MATLAB source code and project folder | A§26.4 | P§25.2 | `05_matlab/` | P17–P20 | IN PROGRESS (P17 layout, architecture, schema; engine not implemented) |
| D-05 | Input data and property data | A§26.5 | P§25.3 | `02_data/raw`, `02_data/processed`, `05_matlab/data/` | P05, P18 | NOT STARTED |
| D-06 | README | A§26.6 | P§25.4 | `05_matlab/README.md` | P25 | NOT STARTED |
| D-07 | Reproducible run instructions | A§26.7 | P§25.4 | `05_matlab/README.md`, `05_matlab/START_HERE.m` | P20, P25 | IN PROGRESS (P20: START_HERE single-command launch verified under Octave; README in P25) |
| D-08 | GUI prototype | A§26.8 | P§25.5 | `05_matlab/gui/` | P21 | IN PROGRESS (P21: gui/energy025_app.m + presenter tested under Octave; GUI NOT RUN — MATLAB needed, OI-84) |
| D-09 | Example input (and example output cases) | A§26.9 | P§25.6 | `06_tests/Benchmark_Cases/`, `05_matlab/config/` | P16, P20 | IN PROGRESS (P20: example output cases A–D in 05_matlab/outputs/20261125_050949_A_379e86d7, 20261125_050949_B_ac4a08d5, 20261125_052233_C_19f65f83, 20261125_051307_D_71d347d0) |
| D-10 | Result tables | A§26.10 | P§25.7 | `05_matlab/outputs/<run>/tables/` | P20 | IN PROGRESS (P20: tables/*.csv + tables.xlsx per run and per sensitivity plan) |
| D-11 | Plots | A§26.11 | P§25.7 | `05_matlab/outputs/<run>/figures/`, `07_report/figures/` | P20, P24 | IN PROGRESS (P20: plotdata/*.csv; figures rendered off-engine by tools/render_plotdata.py; engine render NOT RUN) |
| D-12 | PFD | A§26.12 | P§25.8 | `04_drawings/PFD.drawio` (+ .svg, .pdf) | P11 | NOT STARTED (boundary diagram exists) |
| D-13 | P&ID-level sketch | A§26.13 | P§25.9 | `04_drawings/PID_Sketch.*` | P11 | NOT STARTED |
| D-14 | Equipment datasheets | A§26.14 | P§25.10 | `03_calcs/Datasheets/` | P11 | NOT STARTED |
| D-15 | Control-loop register | A§26.15 | P§25.11 | `01_registers/Loop_Register.csv` | P12 | IN PROGRESS (structure only) |
| D-16 | Alarm/interlock matrix | A§26.16 | P§25.12 | `01_registers/Alarm_Interlock_Register.csv`, `Cause_Effect_Matrix.csv` | P12 | IN PROGRESS (structure only) |
| D-17 | Automation sequence diagram | A§26.17, A§19.3 | P§25.13 | `04_drawings/Automation_State_Diagram.*` | P12 | NOT STARTED |
| D-18 | Material and energy balance tables | A§26.18 | P§25.14 | `03_calcs/CALC-10_Balances.md`, `01_registers/Stream_Register.csv` | P10 | IN PROGRESS (stream IDs seeded) |
| D-19 | Entropy and exergy results | (A§26.18 "balance tables") | P§25.15 | `03_calcs/CALC-10_Balances.md` | P10 | NOT STARTED |
| D-20 | Utility summary | A§26.19 | P§25.16 | `03_calcs/CALC-13_Utilities_Environment.md` | P13 | NOT STARTED |
| D-21 | CAPEX and OPEX model | A§26.20 | P§25.17 | `03_calcs/CALC-14_CAPEX_OPEX.xlsx` + `.md` | P14 | NOT STARTED |
| D-22 | Sensitivity and optimisation results | A§26.21 | P§25.18 | `03_calcs/CALC-15_*`, `05_matlab/outputs/` | P15, P20 | IN PROGRESS (P20: 05_matlab/outputs/20261125_054758_sensitivity; 00_admin/Operating_Window_Final.md) |
| D-23 | Verification matrix | A§26.22 | P§25.19 | `01_registers/Verification_Matrix.csv` | P22 | IN PROGRESS (structure only) |
| D-24 | Test cases | A§26.23 | P§25.19 | `06_tests/` | P16, P22 | NOT STARTED |
| D-25 | Limitations statement | A§26.24 | P§25.20 | `00_admin/Limitations.md` | P23 | NOT STARTED |
| D-26 | Python migration note | A§26.25 | P§25.21 | `09_python_migration/Migration_Note.md` | P25 | NOT STARTED |
| D-27 | Short presentation | A§26.26 | P§25.22 | `08_presentation/` | P25 | NOT STARTED |
| D-28 | Process flowchart | A§19.1 | (DR-05 union) | `04_drawings/Process_Flowchart.*` | P11 | NOT STARTED |
| D-29 | Numerical solver / calculation flowchart | A§19.2 | (DR-05 union) | `04_drawings/Solver_Flowchart.mmd` | P06 | IN PROGRESS (v1.0 as-built order, P17) |
| D-30 | Final package ZIP + MANIFEST + SHA256SUMS | — | P§25.23 | `ENERGY025_Submission.zip` | P26 | NOT STARTED |

**Coverage.** A§26.1–26.26 → D-01…D-27 (all 26). P§25.1–25.22 → D-01…D-27 (all 22). A§19.1–19.3 → D-28, D-29, D-17. Final checklist → D-30.

Every row has a target path and a producing prompt.
