# Software architecture and open-source tools (ENERGY-025, statement Sections 20 and 24)

## Delivered implementation: Python only

The program is written entirely in Python (package `cspstore`: NumPy, SciPy, Matplotlib, openpyxl; PySide6 for the GUI).
No MATLAB or other licensed software is needed. Section 20 of the statement lists the modules of a modular program;
each one is a Python module with the same name and job:

| Module named in Section 20 | Python module | Content |
|---|---|---|
| input_validation | `cspstore/input_validation.py` | load_case, ranges, switches, to_si, InputError |
| property_models | `cspstore/property_models.py` | solar salt and Hitec XL (Zavoico / Coastal Chemical correlations), air, h(T,P), s(T), ex, Colebrook / Churchill / Haaland |
| material_balance | `cspstore/material_balance.py` + `cspstore/model.py` | salt inventory, tank levels, design-day mass balance, cyclic steady state (Wegstein) |
| energy_balance | `cspstore/energy_balance.py` | daily energy balance, unit balances at the design point, stream table, closure |
| entropy_exergy | `cspstore/entropy_exergy.py` | S_gen and exergy destruction per unit, Gouy–Stodola check, improvement options |
| equipment_sizing | `cspstore/equipment_sizing.py` + `cspstore/hydraulics.py` | tanks (API 650 one-foot method, foundation, heat loss), pipes, receiver, pumps, PV-102, heaters, datasheets |
| utilities_model | `cspstore/utilities_model.py` | parasitic electricity, heat tracing, tank heaters, foundation cooling, nitrogen, waste |
| control_logic | `cspstore/control_logic.py` | loop and alarm registers, cause and effect, 14-state sequencer, 7 dynamic scenarios |
| economics | `cspstore/economics.py` | Class 5 CAPEX, OPEX, CRF, LCOS, Monte Carlo |
| sensitivity_optimisation | `cspstore/sensitivity_optimisation.py` | 16 OAT studies, tornado, T_hot × H_liq window, constrained 1-D optimisation |
| validation_checks | `cspstore/validation_checks.py` | V1–V8 independent checks (42 rows) |
| reporting_plots | `cspstore/reporting_plots.py` + `cspstore/report_data.py` | every figure; results.json / results.xlsx / stream_table.csv |
| main | `main.py` + `cspstore/model.py` (run_case) | entry point: GUI, --headless, --all |
| (extra) | `cspstore/thermocline.py` | Alternative A: Schumann 1-D thermocline with quartzite filler |
| GUI | `gui/main_window.py` | PySide6, 13 pages covering the ten tabs of Section 21 |

## Separation of concerns (Section 20)

- data: `data/property_database.json` (value, unit, range, source, status), `data/default_case.json`, `data/data_sheet.csv`
- model and solver: `cspstore/` (no GUI imports; SI inside)
- GUI: `gui/` (no equations; calls `run_case` and reads `results/results.json`)
- reporting: `cspstore/report_data.py` writes results.json / results.xlsx / stream_table.csv; `cspstore/reporting_plots.py`
  draws every figure used by both the GUI and the report; `report/build_report.py` builds the Word report.

## Open-source tools considered (Section 24)

| Tool | Used? | Why |
|---|---|---|
| NumPy / SciPy / Matplotlib | yes | arrays, Brent root finding, bounded scalar minimisation, Spearman correlation, figures |
| openpyxl | yes | results.xlsx export |
| pandas | no | not needed: tables are lists written with csv / openpyxl |
| CoolProp 8.1 (MIT) | validation only | INCOMP::NaK solar-salt properties (V1) and air (V2); optional: without it the rows are COMPARE, never PASS |
| fluids / ht (MIT) | no | the friction-factor and convection correlations are short enough to write and test directly |
| SAM (NREL), OpenModelica | no | a full plant model was not needed; SAM would be a useful future cross-check of the annual yield |

Licence and data limitations: the solar-salt correlations (Zavoico 2001, pp. 21-23), the Hitec XL 300 degC values
(Kearney et al. 2003, Table 2), the pipe dimensions (ASME B36.10M) and the Crane TP-410 fitting relations were checked
against the source documents on 16 Dec 2026; the steel allowable stresses stay PROVISIONAL (ASME II-D Table 1A rows not
checked) and the insulation data ASSUMED.
All costs and prices are ASSUMED (Class 5).

## Units, tests and outputs preserved

- SI inside every function; conversion only in `input_validation.to_si` and in the output tables.
- 23 pytest tests (`tests/test_engine.py`), the 6-s.f. hand calculation (`verification/`, 41 quantities, 14 steps),
  46 validation checks (40 PASS, 6 COMPARE, 0 FAIL), GUI layout audit (778 page/tab views, 0 findings).
- Outputs are identical whichever entry point is used (GUI or `main.py`) because both call `run_case`.
