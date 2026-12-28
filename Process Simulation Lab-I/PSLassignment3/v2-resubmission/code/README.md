# ENERGY-025 CSP Thermal Storage: storage vessel and pressure drop (v1.0.1)

Design and screening model of the direct two-tank molten-salt storage of a solar power tower: cold tank T-101, hot tank T-201, cold pumps P-101 up the
140 m tower to the external receiver R-1, PV-102 drag valve in the downcomer, hot pumps P-201 to the steam generator
E-401, tank heaters, heat tracing and the cooled foundation. Design-day simulation with a cyclic steady state,
hydraulics of every segment, tank and foundation design, mass / energy / entropy / exergy balances, control and alarm
registers, a start-up/shutdown sequence, dynamic upset simulations, Class 5 economics and sensitivity.
Python engine `cspstore`, PySide6 desktop GUI, unit tests, an independent 6-significant-figure hand calculation and a
click-to-run installer `pre_run.py`.

## Flowsheet (default case)

T-101 cold tank (290 °C) → P-101 (2 + 1 long-shaft pumps) → riser 140 m → V-101 inlet vessel → R-1 receiver
(2 paths × 9 panels × 52 tubes, 300 MW_th design) → 565 °C → downcomer → PV-102 drag valve → T-201 hot tank (565 °C)
→ P-201 (2 + 1) → E-401 steam generator (120 MW_th, the storage boundary) → return to T-101.
XV-103 diverts off-spec or start-up salt to T-101. Solar salt 60 wt% NaNO3 / 40 wt% KNO3.

Default results: 960 MWh_th usable (8 h at 120 MW_th); salt 10 252 t (8 287 t cycled); two tanks of 24.69 m diameter
and 12.8 m shell height (bottom course 41.0 mm SS347H hot, 26.0 mm carbon steel cold); tank and line losses 7.95 and
4.47 MWh/d (0.83 % of capacity per day); P-101 1762 kW at 189.7 m head, P-201 158 kW; PV-102 22.4 bar (934 kW
dissipated, required Kv about 416 m3/h); thermal efficiency 0.9941, exergy efficiency 0.9496; parasitic 7.66 kWh_e/MWh_th;
CAPEX 3321 M INR (Class 5); LCOS 1.523 INR/kWh_th. Alternatives: A thermocline 1.562, B Hitec XL 250/480 °C 2.151 INR/kWh_th.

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
python main.py --all                 # full study: base, Alt A, Alt B, turndown, winter day, validation, 7 dynamic
                                     # scenarios, 16 OAT studies, window grid, optimisation, 4000-sample Monte Carlo (about 3 min)
python main.py --all --quick         # the same without sensitivity (about 35 s)
python -m pytest -q tests
python verification/manual_calculation.py && python verification/manual_vs_software.py
python verification/gui_layout_check.py   # offscreen GUI layout check at 5 display scales, 2 text sizes, shrinking window
python verification/figure_text_check.py  # overlapping or clipped text in every report figure
python report/build_report.py              # Word + PDF report from results/ (needs pandoc and LibreOffice)
```

## Folders

| Path | Content |
|---|---|
| `cspstore/` | engine (no GUI code), one Python module per module named in Section 20 of the statement (see `docs/architecture.md`) |
| `gui/` | PySide6 window: Dashboard, Design basis, Operating conditions, Streams, Balances, Equipment, Utilities, Economics, Automation, Sensitivity, Verification, Data and sources, Reports and log |
| `data/` | `property_database.json`, `default_case.json` (every input with unit, status, note, range), `data_sheet.csv` |
| `tests/` | regression, closure, limiting-case, failure-path, input-validation, sequence and dynamics tests |
| `verification/` | hand calculation (6 s.f., no engine import), hand vs software, GUI layout and figure text checkers |
| `results/` | written by the engine: results.json, results.xlsx, stream_table.csv, fig_*.png |
| `report/` | `build_report.py` builds the CPS-60-format report from results.json |
| `docs/` | architecture and open-source tool note, GUI screenshots and layout-audit evidence |

## Status

- RUN AND CHECKED (Linux, Python 3.13): 23 unit tests, hand vs software (41 quantities within 1e-4), 46 validation
  checks (40 PASS, 6 COMPARE, 0 FAIL), mass / energy / exergy closure below 1e-11, GUI layout audit (0 findings in 778
  views), figure text check, fresh-install pre_run.
- Pure Python: no MATLAB or other licensed software is needed.
- NOT TESTED: Windows and macOS double-click start.
- ASSUMED: all prices and cost factors, insulation and foundation data, pump efficiencies, strainer and header K values,
  the design-day weather and the dynamic-model parameters. See data/data_sheet.csv.
- References checked against the source PDFs on 16 Dec 2026 (see CHANGELOG.md): fittings follow Crane TP-410 K = n f_T;
  solar salt per Zavoico p. 21-23 (correlations valid 300-600 degC; crystallisation onset 238 degC, solid 221 degC);
  Hitec XL per Kearney et al. 2003 Table 2.
- PROVISIONAL: steel allowable stresses (ASME II-D Table 1A rows not yet checked).
- Code scope: API 650 Annex M covers <= 260 degC only; the 565 degC hot tank is a screening design and needs its own
  high-temperature design basis. PV-102 must be selected from vendor Kv/Cv data.
- Preliminary (screening) design: not for construction. No SIL, code compliance or vendor endorsement is claimed.
