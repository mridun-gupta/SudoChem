# ENERGY-008 Green Methanol: utility integration and energy KPIs (v1.0.0)

Steady-state and dynamic screening model of a 100 t/d green-methanol plant: captured CO2 plus PEM-electrolyser hydrogen, a boiling-water
methanol reactor loop, let-down and distillation, the steam, cooling-water and power systems, mass / energy /
entropy / exergy balances, control and alarm registers, a start-up/shutdown sequence, dynamic upset simulations,
Class 5 economics and sensitivity. Python engine `gmeoh`, PySide6 desktop GUI, unit tests, an independent
6-significant-figure hand calculation and a click-to-run installer `pre_run.py`.

## Flowsheet (default case)

CO2 (99.5 %, 1.2 bar, 40 °C) → K-101 (4 stages, intercooled) → M-201 ← K-102 ← EL-101 PEM electrolyser (H2 at 30 bar)
→ E-201 feed-effluent exchanger → R-201 boiling-water reactor (250 °C, 75 bar, equilibrium at 260 °C with SRK)
→ E-201 → E-202 cooler → V-201 HP separator (40 °C) → K-201 recycle, 1 % purge
→ V-202 let-down drum (1.5 bar) → E-301 → T-301 column (1.2 bar, McCabe–Thiele, R = 1.3 R_min) → methanol 99.9 wt %.
Steam: R-201 raises MP steam (33.4 bar) in D-401; LP steam (3.5 bar) drives the reboiler; the shortfall is imported.

Default results: 100 t/d methanol (99.90 wt %); 1.420 t CO2/t and 0.1952 t H2/t; per-pass CO2 conversion 0.324,
overall 0.966; electricity 10.99 MWh/t (process 257 kWh/t); net steam −0.494 t/t (import); cooling water 505 m³/t;
power-to-methanol efficiency 0.490 (LHV), exergy efficiency 0.550 (19.1 MW destroyed, 88 % in the electrolyser);
CAPEX 5510 M INR (electrolyser 84 %); LCOM 89.8 INR/kg (1057 USD/t) against a 32 INR/kg market price.

## How to run

- **Windows:** unzip, keep the folders, double-click `run_windows.bat`. (NOT TESTED on Windows yet.)
- **Linux / macOS:** `sh run_mac_linux.sh` or `python3 pre_run.py`. (Tested on Linux; macOS NOT TESTED.)

`pre_run.py` (standard library only) checks Python ≥ 3.9 and pip, the project files, creates a private `.venv`,
installs the requirements (first time: about 100 MB for PySide6), runs the unit tests and the hand-calculation
comparison, then starts the GUI. Options: `--check-only`, `--no-venv`, `--skip-tests`, `--headless`.
If Qt cannot start it falls back to `--headless`.

```
python main.py                       # GUI (13 pages)
python main.py --headless            # default case, prints the KPIs, writes results/headless_case.json
python main.py --headless --case my_case.json --out out/
python main.py --all                 # full study: base, 3 alternatives, validation, 7 dynamic scenarios,
                                     # 14 OAT studies, P x T window, optimisation, 4000-sample Monte Carlo (about 7 min)
python main.py --all --quick         # the same without sensitivity (about 30 s)
python -m pytest -q tests
python verification/manual_calculation.py && python verification/manual_vs_software.py
python verification/gui_layout_check.py   # offscreen GUI layout check at 5 display scales
```

## Folders

| Path | Content |
|---|---|
| `gmeoh/` | engine (no GUI code), one Python module per module named in Section 20 of the statement (see `docs/architecture.md`) |
| `gui/` | PySide6 window: Dashboard, Design basis, Operating conditions, Streams, Balances, Equipment, Utilities, Economics, Automation, Sensitivity, Verification, Data and sources, Reports and log |
| `data/` | `property_database.json`, `default_case.json` (every input with unit, status, note, range), `data_sheet.csv` |
| `tests/` | regression, closure, limiting-case, failure-path, input-validation, sequence and dynamics tests |
| `verification/` | hand calculation (6 s.f., no engine import), hand vs software, GUI layout checker |
| `results/` | written by the engine: results.json, results.xlsx, stream_table.csv, fig_*.png |
| `report/` | `build_report.py` builds the CPS-60-format report from results.json |
| `docs/` | architecture and open-source tool note, GUI screenshots and layout-audit evidence |

## Status

- RUN AND CHECKED (Linux, Python 3.13): unit tests, hand vs software (50 quantities within 1e-4), 54 validation checks
  (42 PASS, 12 COMPARE, 0 FAIL), mass / element / energy closure below 1e-10, GUI layout audit, fresh-install pre_run.
- Pure Python: no MATLAB or other licensed software is needed.
- NOT TESTED: Windows and macOS double-click start.
- ASSUMED: all prices and cost factors, heat-transfer coefficients, efficiencies, the loop volume and dynamics
  parameters, Henry constants and Szargut exergies (transcribed from memory). See data/data_sheet.csv.
- Preliminary (screening) design: not for construction. No SIL, regulatory compliance or vendor endorsement is claimed.
