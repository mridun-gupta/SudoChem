# Environment check record — ENERGY-025 MATLAB layer (P17)

**Date:** 2026-11-23 · **Executed by:** P17 session in the cloud workspace (Ubuntu 24.04.5 LTS, x86_64) · **Status:** observed results only. Nothing here claims a tested MATLAB release.

## 1. What was checked and what was observed

| Check | Command / method | Observed result |
|---|---|---|
| MATLAB present | `which matlab`; `/usr/local/MATLAB`, `/opt/matlab*` | **Not available** (exit 1; folders absent). No MathWorks licence in this environment |
| GNU Octave present (initial) | `which octave`, `which octave-cli` | **Not available** at start of P17 |
| Octave installable | `apt-get install octave` (Ubuntu package 8.4.0-1build5) | **Installed: GNU Octave 8.4.0** (`octave-cli --version`) |
| Graphics toolkit | `available_graphics_toolkits()` after installing `gnuplot-nox`, `fonts-dejavu-core` | gnuplot toolkit only. **Headless plotting FAILS** (`__go_axes__: ft_text_renderer: invalid bounding box`) — figures cannot be rendered here |
| `uifigure` | `uifigure()` in Octave | **Not supported in Octave** (no implementation). The GUI layer cannot be run or tested in this environment |
| Python reference stack | `python3 --version`; `CoolProp.__version__` | Python 3.13.18; **CoolProp 8.0.0**; `iapws` (IF97) installed |

## 2. Octave 8.4.0 feature probe (`/tmp/octprobe/probe.m`, `probe2.m`)

| Feature the architecture relies on | Result | Consequence for the design |
|---|---|---|
| `jsondecode` / `jsonencode` | PASS | JSON config files are usable in both MATLAB and Octave |
| Package folders (`+hydraulics/darcy.m` called as `hydraulics.darcy`) | PASS | Helper packages under `src/+name/` are allowed |
| `error('ENERGY025:mod:reason', …)` → `ME.identifier` | PASS | Error-ID scheme works in both |
| `inputParser`, `validateattributes` | PASS | Allowed for argument checking |
| `containers.Map`, `isfile`, `isfolder`, `mfilename('fullpath')` | PASS | Launcher root resolution works in both |
| `textscan`, `csvread` | PASS | CSV reading must use these (or `fopen`/`fgetl`) |
| `readtable`, `string` class | **FAIL (not implemented in Octave)** | **Engine must not use `readtable`, `table`, `string`**; use char/cellstr and the project CSV reader `+io/read_csv_table.m` |
| `tiedrank` | **FAIL (statistics package absent)** | Ranking for PRCC must be implemented in `+sens/rank_ties.m` |
| `fzero`, `fminsearch`, `ode45`, `quantile` | PASS | Allowed in engine; no Optimization or Statistics Toolbox assumed |
| `rng(seed,'twister')` | PASS | Seeded LHS is reproducible within each platform. **Cross-platform identical random streams are NOT assumed**: regression tests compare statistics with tolerances, not individual samples |
| `datestr(now, …)` | PASS | Run-folder timestamps |

## 3. Decisions taken from this record

1. **Runtime verification in this environment is possible for the calculation engine only, using GNU Octave 8.4.0.** This is **not** MATLAB. A PASS under Octave is evidence for the engine code under Octave. MATLAB results must be produced by the user (OI-17), and the verification matrix records the platform for every test.
2. **The engine (`src/`) is written to the common MATLAB/Octave subset**: structs, cell arrays, char, function handles and package functions. No `classdef`, `table`, `string`, `readtable`, toolbox functions or `uifigure` in `src/`.
3. **The GUI (`gui/`) is MATLAB-only** and will be NOT RUN here. The user runs `tests/run_tests('gui')` locally.
4. **Figure rendering is optional and isolated.** `reporting_plots.m` writes plot data to CSV first and renders only when a graphics backend is available. Rendering is NOT RUN here. The plot data are tested; images are not.
5. **Property layer uses tables generated from the same equation of state as the benchmarks** (CoolProp 8.0.0 IAPWS-95; see Data_Schema §4 and DR-80).

## 4. What the user must run locally (MATLAB)

| Item | Command | Why it cannot run here |
|---|---|---|
| Full test suite under MATLAB | `addpath('<root>/tests'); run_tests('all')` (run_tests calls START_HERE itself) | No MATLAB licence |
| GUI tests | `addpath('<root>/tests'); run_tests('gui')` | `uifigure` is MATLAB-only |
| Figure rendering | `cd <root>; START_HERE; main('A', 'Render', true)` | Headless renderer fails here |

Please record the MATLAB release (`version`), OS, and the `outputs/test_runs/<stamp>/summary.csv` file, then attach them to P22.

## 5. Property-method check (Python 3, CoolProp 8.0.0 and `iapws`, P17)

This check was run to decide whether the MATLAB property layer may use IAPWS-IF97 (XSteam) instead of the IAPWS-95 equation of state behind the frozen benchmarks.

| Comparison (liquid water, 140–215 °C, 15–25 bar) | ρ | h | s | cₚ | μ |
|---|---|---|---|---|---|
| Max relative deviation, IF97 against IAPWS-95 | 1.17e-5 | 1.76e-4 | 1.37e-4 | **8.12e-4** | 2.51e-5 |
| Max relative error of linear interpolation in a 0.5 K table (100–219 °C), against the EOS | — | — | 6.5e-7 | 7.3e-7 | 6.1e-6 |
| Additional error from linear interpolation in p | ≤ 1.3e-7 (all) | | | | |

Conclusions:
- Risk R-35 stated that IF97 deviates by "< 0.05 %". That holds for ρ, h, s and μ but **not for cₚ (0.081 %)** (DR-80).
- Tables generated from the benchmark EOS reproduce it with an interpolation error of order 1e-6 or better, far inside the frozen benchmark tolerances. Tables are therefore the primary method, and XSteam/IF97 is at most an optional cross-check (⛔ gate item G-3 revision).

## 6. P17 layout check (GNU Octave 8.4.0, 2026-11-23) — layout only, not an engine or MATLAB test

Command (run from `/tmp`, i.e. outside the project):
`octave-cli --eval "addpath('<root>/tests'); p0=path; s=run_tests('all'); strcmp(p0,path)"`

| Run folder | Result | Note |
|---|---|---|
| `outputs/test_runs/20261123_095214` | 28 PASS / 1 FAIL | L-02 FAIL: `run_tests` left the project root on the path (defect, fixed: root added only to call START_HERE, then removed; entry path restored) |
| `outputs/test_runs/20261123_095224` | 28 PASS / 1 FAIL | L-02 still FAIL before the fix was applied to run_tests |
| `outputs/test_runs/20261123_095233` | 28 PASS / 1 FAIL | L-05 FAIL: test called START_HERE from tempdir with root not on path (test defect; test now adds root only for that call) |
| `outputs/test_runs/20261123_095241` | **29 PASS / 0 FAIL** | L-01 marker; L-02 controlled path (src, tests only; root/gui/docs/tools absent); L-03 ×13 unique resolution under src; L-04 ×13 stubs raise `ENERGY025:<module>:notImplemented`; L-05 same root when called from another working directory. Entry path restored = true |

The earlier run folders are kept unchanged, in line with the never-overwrite rule.

Additional observations:
- **`which(name,'-all')` is not implemented in Octave 8.4.0.** It returns only the first match, with a warning. START_HERE and the layout test therefore scan the path folders directly (`find_on_path`).
- Shadow probe: putting a dummy `main.m` on the path ahead of `src/` produced the warning `ENERGY025:START_HERE:shadowed` ("main resolves to 2 location(s)"), as designed.
- MATLAB: **NOT RUN**, because MATLAB is unavailable. The user should repeat it locally with `addpath('<root>/tests'); run_tests('all')` and record the MATLAB release.
