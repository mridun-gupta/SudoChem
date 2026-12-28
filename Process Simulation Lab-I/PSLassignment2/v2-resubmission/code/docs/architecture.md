# Software architecture and open-source tools (ENERGY-008, statement Sections 20 and 24)

## Delivered implementation: Python only

The program is written entirely in Python (package `gmeoh`: NumPy, SciPy, Matplotlib, openpyxl; PySide6 for the GUI).
No MATLAB or other licensed software is needed. Section 20 of the statement lists the modules of a modular program;
each one is a Python module with the same name and job:

| Module named in Section 20 | Python module | Content |
|---|---|---|
| input_validation | `gmeoh/input_validation.py` | load_case, to_si, InputError |
| property_models | `gmeoh/property_models.py` | NASA-7, SRK, NRTL + Henry, steam |
| material_balance | `gmeoh/material_balance.py` + `gmeoh/unit_ops.py` | flash, reactor, column, element balances |
| energy_balance | `gmeoh/energy_balance.py` | duties, work, closure |
| entropy_exergy | `gmeoh/entropy_exergy.py` | S_gen, exergy destruction by unit |
| equipment_sizing | `gmeoh/equipment_sizing.py` | reactor, vessels, column, exchangers, datasheets |
| utilities_model | `gmeoh/utilities_model.py` | electrolyser, steam system, cooling water, pumps |
| control_logic | `gmeoh/control_logic.py` | loop/alarm registers, C&E, sequencer, dynamic scenarios |
| economics | `gmeoh/economics.py` | CAPEX, OPEX, LCOM |
| sensitivity_optimisation | `gmeoh/sensitivity_optimisation.py` | tornado, grid, optimum, Monte Carlo |
| validation_checks | `gmeoh/validation_checks.py` | independent checks |
| reporting_plots | `gmeoh/reporting_plots.py` + `gmeoh/report_data.py` | figures, results.json/xlsx |
| main | `main.py` + `gmeoh/model.py` (run_case) | entry point |
| GUI | `gui/main_window.py` | PySide6, 13 pages |

## Separation of concerns (Section 20)

- data: `data/property_database.json` (value, unit, range, source, status), `data/default_case.json`, `data/data_sheet.csv`
- model and solver: `gmeoh/` (no GUI imports; SI inside)
- GUI: `gui/` (no equations; calls `run_case`)
- reporting: `gmeoh/report_data.py` writes results.json / results.xlsx / stream_table.csv; `gmeoh/reporting_plots.py`
  draws every figure used by both the GUI and the report; `report/build_report.py` builds the Word report.

## Open-source tools considered (Section 24)

| Tool | Used? | Why |
|---|---|---|
| NumPy / SciPy / Matplotlib | yes | arrays, root finding (Brent, Powell hybrid), optimisation, figures |
| pandas | no | not needed: tables are lists of dicts written with csv / openpyxl |
| CoolProp 8.1 (MIT) | validation only | reference EOS for CO2, H2, water, methanol (Z, density, Psat) |
| thermo 0.6 (MIT) | validation only | independent Peng–Robinson flash of the separator feed |
| Cantera 3.2 (BSD) | data source | GRI-Mech 3.0 NASA-7 coefficients transcribed into property_database.json |
| BioSTEAM / DWSIM | no | heavier dependency; a second flowsheet simulator would be a useful future cross-check |

Licence and data limitations: NASA-7 data are from GRI-Mech 3.0 (public); the ChemSep NRTL parameters are distributed
with ChemSep Lite (free licence, attribution); Henry constants (Sander 2015) and Szargut standard exergies were
transcribed from memory and are marked UNVERIFIED / ASSUMED in the database; all costs and prices are ASSUMED.

## Units, tests and outputs preserved

- SI inside every function; conversion only in `input_validation.to_si` and in the output tables.
- 19 pytest tests (`tests/test_engine.py`), the 6-s.f. hand calculation (`verification/`), 54 validation checks.
- Outputs are identical whichever entry point is used (GUI or `main.py`) because both call `run_case`.
