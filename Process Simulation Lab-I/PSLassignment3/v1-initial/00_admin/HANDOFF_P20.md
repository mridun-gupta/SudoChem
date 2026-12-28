# HANDOFF — P20: main, START_HERE, reporting_plots, sensitivity_optimisation; full sensitivity plan; final operating window

| Item | Value |
|---|---|
| Phase / prompt | Phase 3, P20 |
| Date | 2026-11-25 |
| Runtime | GNU Octave 8.4.0 (MATLAB/Octave common subset). **MATLAB NOT RUN** (OI-70). |
| Single-command launch | `addpath('<root>/05_matlab'); START_HERE` was run from `/tmp`. It ran `main('A')` and printed the output folder. Console: `06_tests/logs/P20_START_HERE_A_console_20261125_050949.log`. |
| Case runs | `05_matlab/outputs/20261125_050949_A_379e86d7`, `…_050949_B_ac4a08d5`, `…_052233_C_19f65f83`, `…_051307_D_71d347d0`. Status COMPLETE_WITH_WARNINGS: the only warning is the concrete-cp extrapolation flag, U-10r. Validation PASS: A 60/60, B 64/64, C 64/64, D 56/56. Results are bit-identical to the P19 chain. |
| Sensitivity plan | `05_matlab/outputs/20261125_054758_sensitivity/` covers S-01…S-16, M-1 (N 1000 and an independent N 500), M-2 (RS-1…3), OPT, WINDOW and TIER2. About 10 000 evaluated points. Resumable blocks, with superseded files kept. |
| Tests | `run_tests('P20')` run **20261125_071555: 47/47 PASS**. `run_tests('all')` run **20261125_054845: 136/144 PASS**: CT-09 (known, OI-72) and 7 P20 tests that failed only because of test order (DR-104, fixed and re-run). |
| Gate | None. P17 defaults stay applied. |
| Handoff item | **Outputs and APIs for GUI and report** (§4, §5). |

## 1. What was built

| Item | Content |
|---|---|
| `src/main.m` | Runs the §6 order: validate → properties → capacity/storage sizing → heat loss → hydraulics (A-088 allowance) → cycle 1 → E-201 → hydraulics (computed ΔP) → cycle 2 → E-201 → aux → datasheets → material balance → entropy/exergy → utilities → economics → optional studies → validation → outputs. Logs every stage as `timestamp \| LEVEL \| module \| message`, including per-pass cycle convergence, steps at it_max, energy closure and the E-201 ΔP fixed-point change. The run folder is new for every run (`_2`, `_3` … on a stamp collision). `manifest.json` records status `COMPLETE \| COMPLETE_WITH_WARNINGS \| FAILED:<id>`. Errors are logged and rethrown. |
| `START_HERE.m` | Resolves the root from `mfilename('fullpath')` and the marker, and sets a controlled path. Called with no output argument it runs `main('A')`, or the case given by `'Case'`, and prints the output folder. `ctx = START_HERE()` only bootstraps. A copy of the folder elsewhere bootstraps and runs from its own root (MA-05). |
| `src/reporting_plots.m` | For a run: 10 report tables (CSV with a units row), datasheets (`.md` and `.csv`), plot data for cool-down, system curves, Sankey, Grassmann and heat loss by surface, and `results.json`. For a sensitivity run: tornado, OAT curves, 2-D grids and contours, M-1 histograms, PRCC bars and optimiser histories, plus tables of percentiles, PRCC, violation fractions, ranking, convergence, RSM fits, optimum, active constraints, robustness, operating window and tier-2. With `Render` the engine tries to draw. If it cannot, it issues `renderUnavailable` and marks figures NOT RUN. XLSX uses MATLAB writecell where available. |
| `src/sensitivity_optimisation.m` + `+sens` (19 functions) | OAT for every plan study; M-1 LHS + PRCC with its own Park–Miller generator (seed 20261122); M-2 grids with quadratic fits; constrained optimisation; operating window; tier-2 full-chain check. Every point carries CON-01…16 margins, and infeasible points are kept. |
| Engine hooks (inert in `main`) | `sz.sens` (flow ratio, μ/ρ/K multipliers, forced NPS, E-201 ΔP, forced insulation); `force_geometry` / `HD_force`; `economics` `QOverride` / `Vals`; `cost_model` quantity `NMOD` (DR-102). |
| Tools | `tools/make_sens_config.py` → `config/sensitivity_config.json`; `tools/p20_run_plan.m` (blocks OAT, M-1, M-2, OPT, TIER2, FIX…, FINAL); `tools/render_plotdata.py` (matplotlib, off-engine figures); `tools/csv_to_xlsx.py`; `03_calcs/p20_compare.py`. |
| Tests | `tests/test_p20.m`: TS-RNG-01 (minstd check value 399268537), TS-LHS-01, TS-RK-01, TS-PRCC-01, MA-01…05, TS-EV-01…03, TS-CON-01/02, TS-OAT-01, TS-M1-01, TS-OPT-01, TS-REP-01. `run_tests` has sets `P20`, `P20-fast` and `full`, and writes `summary_by_category.csv`. Layout test L-06 now covers all 13 modules. |

### Solver choice

`fmincon` is not available (exist = 0 under Octave 8.4; `sqp` is Octave-only), and the decision vector is mixed-integer (NPS, vessel count). The optimiser is therefore a documented block-coordinate grid search followed by a compass search with a feasibility filter (DR-96). Insulation thickness stays on a 25 mm grid (A-185).

### Rendering

The Octave graphics stack in this workspace fails (`ft_text_renderer`, DR-101). Plot data are always written. The figures in each `figures/` folder were drawn by `tools/render_plotdata.py`: 190 for the plan and 6–7 per case. `render_log.csv` in each folder says so.

## 2. Key results

### 2.1 Anchors (Towler LF 1.02 / calibrated LF)

| Case | LCOH, INR/kWh_th (Towler / calibrated LF) |
|---|---|
| Base | 12.20 / 4.47 |
| Alt-1 | 8.01 / 5.40 |
| Alt-2 | 4.92 / 2.19 |

These are identical to P15.

### 2.2 M-1 (N 1000, 14 cost + 9 technical inputs)

| Case | LCOH P5 / P50 / P95 (INR/kWh_th) |
|---|---|
| Base | 5.32 / 9.41 / 14.50 |
| Alt-1 | 5.55 / 7.72 / 10.37 |
| Alt-2 | 2.53 / 4.06 / 5.93 |

- Alt-2 is cheapest in 100 % of samples. Base beats Alt-1 in 18.6 % of samples (P15: 18.8 %).
- Top drivers: LF, OS, DISC, MAINT, DE, plus T66L for Alt-1.
- The PRCC sample-size criterion (|Δ| < 0.02) is **not met** (0.09–0.13), although the top-5 ranking is identical (V-20.06 FAIL, OI-81).

### 2.3 Constraint findings

| Finding | Detail |
|---|---|
| Base N₂ cushion has zero design freedom | CON-04 (≥ 10 K subcooling) and CON-16 (PAHH/PSV margin) meet at 23.20 bar(a). Every S-15 value is infeasible (OI-76). |
| Insulation at the cost optimum sits on CON-09/10 | Under the k_ins/ambient/wind uncertainty, 35–67 % of samples violate them. The recommendation is one 25 mm step more (OI-82). |
| Alt-1 P-201 cold restart | NPSH margin < 1 m in 85 % of M-1 samples (OI-83). |
| E-201 design ΔP in M-1 | Exceeded in 60 % of samples. This follows from the sampled 0.3–0.8 bar range. |
| Base power / duration | No admissible vessel geometry below 1.25 MW / 5 h. Fill (CON-02) or suction velocity (CON-06) fails above 2.0 MW / 8 h. |

### 2.4 Optimiser (LCOH, Towler LF)

| Case | LCOH before → after (INR/kWh_th) | Main changes | Active constraints / note |
|---|---|---|---|
| Base | 12.20 → 11.62 | 3 vessels × 3.225 m; discharge NPS 5 | H/D limit, CON-09/10, T_hot capped by CON-04/16 |
| Alt-1 | 8.01 → 7.32 | H/D 1.5; T_hot 307.5 °C; T_cold 150 °C; t_ins 0.30 m | T_hot above the design charge supply (OI-80) |
| Alt-2 | 4.92 → 4.88 | T_hot 302.5 °C; T_cold 158.75 °C; t_ins 0.30 m | — |

Shadow prices are in `opt_active_constraints.csv`.

### 2.5 Tier-2 surrogate check

5 of 6 points are within tolerance. The failing point is Base at T_hot 200 °C: LCOH −2.7 %, because the surrogate does not redesign E-201 (DR-103).

### 2.6 Operating window

The final window is in `00_admin/Operating_Window_Final.md`. Turndown of 30–125 % of design flow is confirmed for all cases. The N₂ cushion window collapses to its set point.

## 3. Comparison with the P15 preliminary trends

The full table is `03_calcs/P20_vs_P15_trends.csv`.

| Study | P15 | P20 | Explanation |
|---|---|---|---|
| S-04 minimum feasible t_ins | 325 / 300 / 300 mm | same | Same correlations. P20 adds the robustness finding (OI-82). |
| S-04 cost-optimal t_ins | = minimum | = minimum | Insulation capital outweighs the heat value at CHEAT. |
| S-05 discharge NPS | NPS 3 (pipe capex + pumping TAC) | Base NPS 5 (−0.034 INR/kWh_th), Alt-1 4, Alt-2 3 | P20 costs the pump and motor with IEC size steps; the smaller Δp drops the P-201 motor from 4 to 2.2 kW. |
| S-05 Δp at NPS 3 | 91.47 / 60.89 / 77.08 kPa | identical | — |
| S-07 heat loss, 2 °C / 46 °C | 16.15 / 13.78 kW | 16.13 / 13.76 kW | P20 uses the 4 m/s grid point instead of 5 m/s. Wind effect ±1.05 % vs ±1.6 %: the spread definition differs (0–10 m/s at 26 °C). |
| M-1 P50 | 9.65 / 7.69 / 4.10 | 9.41 / 7.72 / 4.06 | Technical inputs added, N doubled, LF on the same range. Ranking unchanged. |
| New in P20 | — | Pressure window (S-15), geometry (S-11), T window (S-02), flow ratio (S-13), cold-restart NPSH, LHS feasibility fractions | These P15 items were plan-only. |

## 4. APIs for the GUI (P21)

- **Run a case.** `results = main(case, 'Ctx', ctx, 'Write', true|false, 'Render', false, 'LogLevel', 'WARN')`.
  - Tabs read `results.cfg`, `results.sz` (`vessel`, `storage`, `thermal`, `net.segs`, `pumps`, `pumps_cold`, `syscurve`, `hx`, `aux`, `datasheets`), `results.eb`, `results.mb.streams`, `results.ex`, `results.ut`, `results.ec.towler` and `results.ec.calibrated`, and `results.vr.checks`.
  - Status and warnings come from `results.meta.status`, `results.meta.warnings` and `results.meta.convergence`.
  - A full run takes 2.5–12 min, so the GUI needs a busy indicator or must load a finished run folder.
- **Load a finished run.** `anchor.mat`, `results.json`, `tables/*.csv` and `plotdata/*.csv`. Every CSV has a header row and a units row.
- **Sensitivity tab.** `anc = sens.anchor(runFolder, ctx)`, then `[m, ~, con, info] = sens.evaluate(anc, ovr)` at about 0.2 s per point. `ovr` keys and units are in the `sens.evaluate` header. Constraint margins come back in `con`. Whole studies: `sensitivity_optimisation('S-04', anc, 'OutDir', d)`.
- **Assumed-data warnings.** `results.vrep.assumed` (n × 4: path, value, unit, source), from the ASSUMED-ILLUSTRATIVE fields.
- **Datasheet export.** `results.sz.datasheets` or the files in `datasheets/`.

## 5. Outputs for the report (P24)

| Report content | Source |
|---|---|
| Per case | `tables/*` and `figures/*` in the four run folders |
| Sensitivity chapter | `20261125_054758_sensitivity/tables/*` and `figures/*`: tornado, OAT, contour RS-1…3, M-1 histogram, PRCC, optimiser history |
| Operating window | `00_admin/Operating_Window_Final.md` |
| P15 comparison | `03_calcs/P20_vs_P15_trends.csv` |
| Verification | `06_tests/P20_Manual_vs_MATLAB.md` |

## 6. Limitations (stated, not hidden)

1. **Surrogate.** Sensitivity points come from the steady surrogate around the anchors (A-183). Tier-2 shows about 3 % LCOH error when the storage window moves, because E-201 is not redesigned. Power and duration points are not checkable by the full chain (A-187, OI-77).
2. **Cost gaps.** Economics are NOT AVAILABLE for points that select NPS 2.5 or 6, because the cost model has no price rows for them (OI-78). These points are blank, not extrapolated.
3. **Effects not modelled.** Concrete conductivity (S-06, Alt-2) and the dependence of the usable fraction on the cut-off are not modelled; the usable-fraction range is swept instead.
4. **MATLAB NOT RUN.** Engine figure rendering and XLSX are NOT RUN under Octave.
5. **Open findings.** OI-72 (CT-09) is still open.

## 7. Files changed

- `src`: `main.m`, `sensitivity_optimisation.m`, `reporting_plots.m`, `+sens/*` (new), `equipment_sizing.m`, `economics.m`, `+hydraulics/{build_network,fluid,seg_dp}.m`, `+vessel/size_storage.m`.
- `START_HERE.m`; `energy025_project.json` (model_version 0.20-P20).
- `config/sensitivity_config.json`; `config/cost_model.json` (NMOD).
- `tools/*`; `tests/test_p20.m`, `run_tests.m`, `test_layout.m`.
- Docs: `Software_Architecture.md` v1.3 §17; `Data_Schema.md` v1.3 §12.
- Registers (pre_P20 copies kept): RTM, Verification V-20.01…10, Open_Issues OI-76…83, Assumptions A-183…187, Discrepancy DR-96…104, Test_Matrix Status_P20, Change_Log, Phase_Handoff_Index, Deliverables_Checklist.
- Aborted or superseded output folders are kept with `ABORTED.txt` or `superseded_*`.

**Next (P21): GUI.** It must call the APIs in §4 and must not present surrogate points as validated results.
