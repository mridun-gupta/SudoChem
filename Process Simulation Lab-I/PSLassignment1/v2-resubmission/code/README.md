# CPS-22 NRTL–SRK High-Pressure Separator (v1.0.0)

Hybrid γ–φ simulation of a high-pressure flash separation. NRTL describes the liquid, the SRK equation of state the
vapour (with the saturated-liquid fugacity coefficient and the Poynting factor). Python engine `hpsep`,
PySide6 desktop GUI, unit tests, an independent 6-significant-figure hand calculation and a click-to-run
installer `pre_run.py`.

## Flowsheet (default case)

S1 feed 500 kmol/h, 35 °C, 1.8 bar, methanol/ethanol/water 0.005/0.28/0.715 (mol/mol)
→ P-101 pump to 10.5 bar → E-101 heater (MP steam 15 bar(a), ΔP 0.5 bar)
→ V-101 vertical flash drum at 10 bar(a), temperature found so that 80 % of the ethanol leaves in the vapour
→ E-102 total condenser (9.8 bar, bubble-point liquid; cooling water 30 → 40 °C).

Default result (model M4): T = 162.19 °C, β = 0.5639, y(EtOH) = 0.3972, x(EtOH) = 0.1284,
Q(E-101) = 4409.45 kW (8.151 t/h steam), Q(E-102) = 2768.86 kW, V-101 0.8 m × 3.6 m.

## Property models (select on page 2 of the GUI)

| Code | Model |
|---|---|
| M1 RAOULT | ideal liquid + ideal gas |
| M2 MRAOULT | NRTL + ideal gas (modified Raoult) |
| M3 GPHI_V | NRTL + SRK vapour fugacity only |
| M4 GPHI_FULL | NRTL + SRK, φ^sat and Poynting (default) |
| M5 SRK_EOS | SRK for both phases, k_ij = 0 |

## How to run

- **Windows:** unzip, keep the folders, double-click `run_windows.bat`. (NOT TESTED on Windows yet.)
- **Linux / macOS:** `bash run_mac_linux.sh` or `python3 pre_run.py`. (Tested on Linux; macOS NOT TESTED.)

`pre_run.py` (standard library only) checks Python ≥ 3.9 and pip, the project files, creates a private
`.venv`, installs the requirements (first time: about 100 MB for PySide6), runs the 17 unit tests and the
hand-calculation comparison, then starts the GUI. Options: `--check-only`, `--no-venv`, `--skip-tests`,
`--headless` (solve the default case without a window). If Qt cannot start it falls back to `--headless`.

Other entry points:

```
python main.py                 # GUI
python main.py --headless      # default case, prints results, writes results/headless_case.json
python main.py --headless --case my_case.json --out out/
python main.py --all           # full study: results.json, results.xlsx, stream table, all figures (about 4 min)
python -m pytest -q tests
python verification/manual_calculation.py && python verification/manual_vs_software.py
```

## Folders

| Path | Content |
|---|---|
| `hpsep/` | engine (no GUI code): properties, nrtl, srk, equilibrium, process, design, economics, sensitivity, validation, figures, report_data |
| `gui/` | PySide6 window, 11 pages; `figure_fit.py` keeps plots inside their panels |
| `data/` | `property_database.json` (every constant with unit, range, source, status), `default_case.json`, `data_sheet.csv`, measured VLE (Cristino et al. 2013) |
| `tests/` | 17 regression and physics tests |
| `verification/` | hand calculation (6 s.f.), hand vs software, offscreen GUI layout checker |
| `results/` | written by the engine: results.json, results.xlsx, stream_table.csv, fig_*.png |
| `report/` | `build_report.py` builds the CPS-60 report from results.json |
| `docs/` | GUI screenshots and the layout audit |

## Status

- RUN AND CHECKED (Linux, Python 3.13): 17 tests pass; hand vs software 65/65 within 1e-4;
  model M4 vs 76 measured ethanol–water points: AARD(P) 1.61 %, AAD(y) 0.022 (PASS);
  NRTL/SRK blocks equal to the `thermo` library within 1.5e-7, full flash within 0.5 %;
  vapour pressures within 0.84 % of reference equations of state (CoolProp);
  offscreen GUI layout check: 0 overlap/clipping findings; fresh-folder `pre_run.py --headless`.
- FAIL (explained, not tuned): methanol heating duty +4.4 % and methanol vapour Z +11 % vs CoolProp
  (association, which SRK cannot describe; methanol is 0.5 % of the feed).
- ASSUMED: U values, Souders–Brown K, pump efficiency, Turton cost constants, CEPCI, all prices (INR).
- NOT TESTED: Windows, macOS.
- Preliminary academic design, not for construction.
