# ENERGY-025 — Python and open-source migration note

Revision P25 (2026-11-25). This note replaces the earlier P25 draft. That draft's §6 assumed the MATLAB sources were absent (D22-01) and that the engine used Churchill friction; neither is true of the P23b tree.

## 1 Principle

Port the engine, not the GUI. The MATLAB engine (`05_matlab/src`) is already headless, and the GUI reaches it only through a presenter layer (`gui/+guictl`). A Python engine can therefore sit behind any front end.

Carry these over unchanged:
- the equations (Equation_Register IDs);
- SI units internally;
- the JSON case and basis files in `05_matlab/config/`;
- the property tables in `05_matlab/data/tables/`;
- the run-folder layout;
- the benchmark tolerances.

Add a dependency only when the physics needs it (SR-1).

## 2 Library decision

Versions are those installed and used in this workspace (`06_tests/logs/P25_coolprop_coverage_20261125_141350.log`).

| Library (version checked) | Use in the port | Decision |
|---|---|---|
| **NumPy** 2.5.3 | Arrays, table interpolation, cycle state vectors, LHS sampling | **Use** |
| **SciPy** 1.18.1 | `optimize.brentq` (MATLAB `fzero`), `integrate`, `stats.rankdata` (PRCC) | **Use**, only where MATLAB uses the equivalent built-in |
| **pandas** 3.0.5 | Reading `bounds.csv`, `expected_outputs.csv` and registers; writing report tables | **Use** for I/O only. The calculations need only NumPy, as the demonstration port shows (§6) |
| **Matplotlib** 3.11.2 | Figures from `plotdata/*.csv`. Already used off-engine by `05_matlab/tools/render_plotdata.py` and `07_report/src/make_figures.py` | **Use** |
| **CoolProp** 8.0.0 | Generating the property tables (`tools/make_tables.py` already does this); optional live cross-check | **Use for table generation and cross-checks, not at run time.** Coverage is checked in §3 |
| **Cantera** | Chemical kinetics, equilibrium, reacting flow | **Do not add.** Nothing reacts or changes composition in any of the three concepts. The N₂ cushion and steam are pure-fluid states, which CoolProp already covers. Cantera would add a large compiled dependency for no equation the model uses |
| **BioSTEAM** | Bioprocess flowsheets, unit operations and techno-economics | **Do not add.** It has no models for pressurised hot-water storage vessels, thermocline tanks or concrete stores. Its costing would replace the project's documented Towler/CEPCI model (`cost_model.json`) with a different basis, which would break comparability with the report |
| **DWSIM** | GUI-driven process simulator (.NET) | **Do not add.** It cannot represent stratified or packed-bed storage. It would also replace transparent, unit-tested equations with a black-box flowsheet that the 165 tests and the benchmark file cannot check. Its .NET runtime adds a platform dependency |
| pint (units) | Unit-aware quantities | **Not needed.** Units are converted once at input (`+units/to_si`) and SI is used throughout; a units-table test (§5) protects this |

**Licences.** These are read from the installed package metadata (log above). They must be re-checked against each package's licence file when the port is packaged.

| Package | Licence (as declared) | Effect on redistribution |
|---|---|---|
| NumPy | BSD-3-Clause; the wheel also bundles 0BSD, MIT, Zlib and CC0-1.0 components | Permissive |
| SciPy | BSD (OSI classifier) | Permissive |
| pandas | BSD 3-Clause | Permissive |
| Matplotlib | Matplotlib licence (PSF-based, OSI-approved) | Permissive |
| CoolProp | MIT | Permissive. Cite Bell et al. (2014) when its data are used, as the project already does (SRC-01/05) |

All are compatible with academic redistribution of the model source. None is copyleft. Not checked: Cantera (BSD-3), BioSTEAM (NCSA/MIT) and DWSIM (GPL-3). They are not added, so their licences do not apply; DWSIM's GPL-3 would be a further reason not to link it.

## 3 Does CoolProp's incompressible library cover the selected media? (checked, not assumed)

The checks were run on 2026-11-25 with CoolProp 8.0.0. Script: `09_python_migration/checks/coolprop_coverage_check.py`. Log: `06_tests/logs/P25_coolprop_coverage_20261125_141350.log`.

**Base case — water.** This is not an incompressible fluid; it uses `HEOS::Water` (IAPWS-95).
- **Covered.** It is the project's own property basis (SRC-01/05). `tools/make_tables.py` generated `water_liquid.csv` from it.
- ρ(150 °C, 23.2 bar) is 918.053 kg/m³ from HEOS and 918.051 kg/m³ from IF97.
- **Recommendation:** keep the table, so results are reproducible against the frozen benchmarks.

**Alt-1/Alt-2 — Therminol 66.**
- `INCOMP::T66` is listed in `incompressible_list_pure`, which holds 74 fluids.
- Range: T_min 273.15 K, T_max 653.15 K (0–380 °C).
- Values at 1 atm:

  | Property | CoolProp | SRC-03 | Deviation |
  |---|---|---|---|
  | ρ(160 °C) | 913.73 kg/m³ | 914 | −0.03 % |
  | cₚ(300 °C) | 2569.6 J/(kg·K) | — | — |
  | μ(160 °C) | 1.2593 mPa·s | 1.335 | **−5.7 %** |
  | μ(60 °C) | 12.15 mPa·s | — | — |
  | k(300 °C) | 0.0946 W/(m·K) | — | — |
  | p_sat(300 °C) | 30.72 kPa | 31.03 (ln p–1/T interpolation) | −1.0 % |

- **Covered, with caveats:**
  - The CoolProp fit is built from the same manufacturer data as SRC-03, so it is **not an independent source**.
  - Its viscosity differs by −5.7 % at 160 °C (U-21).
  - The engine already uses it only below 149 °C, where SRC-03 has no rows, and flags it there (`+hydraulics/fluid.m`, ±6 %).
- **Recommendation:**
  - Keep the SRC-03 table as the reference.
  - Keep the CoolProp low-T viscosity table (`t66_mu_incomp.csv`) as now.

**Alt-1 — quartzite filler.**
- `Quartzite` is not listed, and `INCOMP::Quartzite` fails to initialise.
- **Not covered.**
- **Recommendation:** port the SRC-28 cₚ(T) correlation and constants as they are in `property_models.m`.

**Alt-2 — concrete.**
- `Concrete` is not listed, and `INCOMP::Concrete` fails to initialise.
- **Not covered.**
- **Recommendation:** port the linear cₚ (1026–1181 J/(kg·K), SRC-13) and the constants.

**Nitrogen (cushion) and air (convection).**
- `HEOS::Nitrogen` and `Air` (pseudo-pure) are available.
- **Covered.**
- **Recommendation:** keep the tables (`n2.csv`, `air_site.csv`).

**Mineral-wool insulation k(T).**
- This is not a fluid.
- **Not covered.**
- **Recommendation:** port the SRC-45 table.

None of `Sand`, `Basalt`, `Granite`, `SolarSalt` or `HITEC` is in the pure incompressible list either. This matters only if the technology selection were reopened.

**Conclusion.** CoolProp covers the two fluids (water, T66) but not the solid storage media. The port should keep the project's tables and correlations as the run-time property basis. CoolProp stays a build-time and cross-check tool, as it is now.

## 4 Module-by-module mapping (all 13 required modules, plus bootstrap and helpers)

| # | MATLAB module (helpers) | Python module | Libraries | Notes |
|---|---|---|---|---|
| 1 | `input_validation.m` (`+units`, `+io`) | `energy025/input_validation.py` | `json`, `hashlib`, pandas (`bounds.csv`) | Same schema, unit table, provenance tags, SHA-256 manifest check. Error IDs become one exception class `Energy025Error(id, msg)` carrying the same IDs (e.g. `ENERGY025:input_validation:phaseViolation`) |
| 2 | `property_models.m` (`+ptab`) | `energy025/properties.py` | NumPy | Same uniform-grid linear, bilinear (T, p − p_sat) and ln y–1/x interpolation, and the same out-of-range errors. The water part is already ported (`WaterTable` in §6) |
| 3 | `material_balance.m` | `energy025/material_balance.py` | NumPy | EQ-A5.1, V01, V07, V08, B02, A7.12. The closure definition ε_m is unchanged |
| 4 | `energy_balance.m` (`+cycle`) | `energy025/energy_balance.py`, `energy025/cycle/` | NumPy | The same fixed-step explicit cycle to cyclic steady state, with the same tolerances and gas-iteration limit. Not `scipy.integrate.solve_ivp`: a different integrator would not reproduce the benchmarks |
| 5 | `entropy_exergy.m` | `energy025/entropy_exergy.py` | NumPy, SciPy (`brentq` for the vent throttle) | Sign convention, `negativeSgen` guard and Gouy–Stodola residual unchanged; dead state T₀ = 290 K, P₀ = 1 atm |
| 6 | `equipment_sizing.m` (`+vessel`, `+thermal`, `+hydraulics`, `+hx`, `+auxeq`) | `energy025/sizing/{vessel,thermal,hydraulics,hx,aux}.py` | NumPy, SciPy (`brentq`) | Stages: storage, heat loss, hydraulics, HX, auxiliaries, datasheets. P23b guards (`:motorRange`, T_sat check) carried over. **`+hydraulics` water service ported and tested in P25 (§6)** |
| 7 | `utilities_model.m` | `energy025/utilities.py` | NumPy | EQ-U01…U05, B03 |
| 8 | `control_logic.m` (`+ctl`) | `energy025/control/` | Standard library only | Discrete-time state machine, alarms with deadband and delay, interlocks from `control_config.json`. CT-01…CT-25 become pytest cases with the same IDs |
| 9 | `economics.m` (`+cost`) | `energy025/economics.py` | NumPy | Towler correlations, CEPCI escalation, Lang-factor cases, CRF, LCOH. `cost_model.json` unchanged |
| 10 | `sensitivity_optimisation.m` (`+sens`) | `energy025/sensitivity.py` | NumPy, SciPy (`stats.rankdata`) | Keep the Park–Miller generator (seed 20261122, check value 399268537), so LHS samples are bit-identical with Octave. Optimiser: the same grid plus compass search (no `scipy.optimize.minimize`) |
| 11 | `validation_checks.m` | `energy025/validation_checks.py` | pandas | Benchmark comparison with the rel/abs/exact tolerances of `expected_outputs.csv`; result-bound checks from `result_bounds.csv` |
| 12 | `reporting_plots.m` | `energy025/reporting.py` | pandas, Matplotlib | Same run-folder layout, CSVs with a units row, `results.json`, `manifest.json`, datasheets |
| 13 | `main.m` | `energy025/main.py`, CLI `python -m energy025 A` | — | Same stages, options (`MaxPasses` = 6, `HxTol` = 100 Pa, `Strict`) and status values, including `COMPLETE_NOT_CONVERGED` |
| — | `START_HERE.m` | `energy025/__init__.py` (root discovery) | `pathlib` | Root from `energy025_project.json`, never from the working folder |
| — | `tests/run_tests.m`, `+tf` | `tests/` with pytest | pytest (test-time only) | One pytest function per test ID; categories become pytest markers |
| — | GUI (`gui/+guictl`, `+ui`) | Not ported | — | A future front end would call the same presenter functions |

## 5 How units, tests and outputs are preserved

**Units.**
- SI is used internally: K, Pa (absolute unless named `_g`), kg, m, s, J, W.
- Conversion happens only at input, through the `+units/to_si` table carried over verbatim, and in report tables.
- The demonstration port follows this rule. It reads `p_ref_water` in bar a and `dp_strainer` in bar, converts both to Pa once in `load_base`, and works in SI after that.

**Tests.**
- Every `tests/test_*.m` case maps to a pytest function with the same ID (UT-, LT-, RG-, CT-, TS-, MA-).
- The regression tests read `06_tests/Benchmark_Cases/expected_outputs.csv` and the case JSON files unchanged. The Python engine therefore passes or fails against the **same frozen numbers** as Octave.
- During the transition, each ported module is also compared with a reference Octave run at a tighter tolerance (1e-6 relative), as in §6. This separates porting errors from model changes.

**Outputs.**
- The run-folder layout, file names and CSV schemas follow `05_matlab/docs/Data_Schema.md`.
- So `07_report/src/build_report.py`, `crosscheck_numbers.py` and the GUI presenter can read either engine's output.

**Acceptance for a full port:**
- all A–D benchmark rows within tolerance;
- CT-01…25 with the same PASS/FAIL as Octave;
- fixed-seed M-1 samples identical;
- `crosscheck_numbers.py` reporting 0 mismatches against a report rebuilt from the Python outputs.

## 6 Demonstration port: `+hydraulics` (water service) with its test

**What was ported.** `09_python_migration/energy025_port/hydraulics.py` is a line-by-line port of these files in `05_matlab/src/+hydraulics/`:

| MATLAB file | Python function |
|---|---|
| `friction.m` | `friction` |
| `kfit.m` | `kfit` |
| `pipe_dims.m` | `pipe_dims` |
| `eval_rule.m` | `eval_rule` |
| `seg_dp.m` | `seg_dp` |
| `build_network.m` (Base) | `build_network_base` |
| `circuit.m` (case `Base\|P-201`) | `circuit_base_p201` |
| `pump_power.m` | `pump_power` |
| water branch of `fluid.m` and `property_models.m` `water_state` | `WaterTable` |

The port reads `hydraulic_network.json`, `equipment_basis.json` and `water_liquid.csv` directly from `05_matlab`. Its only dependency is NumPy.

The friction routine is the engine's:
- 64/Re below 2300;
- Churchill, flagged, for 2300–4000;
- Colebrook by Newton iteration above 4000, with Haaland as a check.

**Not ported (yet):**
- the T66 oil branch of `fluid.m`;
- the Ergun bed (Alt-1);
- the tube register (Alt-2);
- `pv.m` (NPSH);
- `elevations.m` for Alt-1/2.

**Inputs from other modules.** In the engine, `hydraulics` receives five values from other modules. The test reads them from the reference run instead of recomputing them, so it tests this module alone:
- design discharge flow 7.717116 kg/s (`pumps.csv`);
- E-201 storage-side ΔP 41.4125 kPa (`results.json`);
- N = 4 vessels and p_op = 2.31959 MPa (TK-101 datasheet);
- z_top_b (network file).

**Test.** `test_hydraulics_port.py` compares the port with the P23b Case A engine run `outputs/20261125_122622_A_379e86d7` and with its regression rows. The tolerance is 1e-6 relative.

| ID | Quantity | Python | Engine | Rel. error |
|---|---|---|---|---|
| PT-01 | P-201 line friction + minor, normal flow | 36.1235851 kPa | 36.1235851 kPa | 1.6e-10 |
| PT-02 | P-201 equipment ΔP, normal | 51.782698 kPa | 51.7826773 kPa | 4.0e-07 |
| PT-03 | P-201 static, normal | 3.55912694 kPa | 3.55912674 kPa | 5.6e-08 |
| PT-04 | P-201 circuit Δp, normal | 91.4654101 kPa | 91.4653892 kPa | 2.3e-07 |
| PT-05 | P-201 circuit Δp, min flow (0.30×) | 11.5886467 kPa | 11.5886446 kPa | 1.8e-07 |
| PT-06 | P-201 circuit Δp, max flow (1.25×) | 140.714355 kPa | 140.714322 kPa | 2.3e-07 |
| PT-07, PT-08 | Max suction / discharge velocity at 1.25× | 0.814013 / 2.371373 m/s | same | < 1e-10 |
| PT-09…12 | Line sizing L-201, L-202, L-203, R-401: selected NPS and velocity | NPS 3, 5, 3, 2 | NPS 3, 5, 3, 2 | < 3e-10 |

**Result: 12 checks, 12 PASS, 0 FAIL.** Evidence:
- `06_tests/logs/P25_python_port_hydraulics_20261125_140911.log`
- `energy025_port/port_test_results.csv`

**Reading the residuals:**
- **Line friction** agrees to 1.6e-10. The friction, 3-K fitting and table-interpolation code is therefore reproduced to floating-point precision.
- **Equipment ΔP** has the largest residual, 4.0e-7. It comes from the E-201 ΔP input, which the run stores in `results.json` to about 7 significant figures. It is not a porting difference.

All P-201 lines are turbulent (Re 4.2 × 10⁵ to 9.9 × 10⁵), so the Colebrook branch is exercised. The laminar and transitional branches are ported but not exercised by this case.

**Run:**

```
cd 09_python_migration/energy025_port && python3 test_hydraulics_port.py   # exit code 0 = all PASS
```

**Other existing Python evidence:**
- **`06_tests/independent/indep_caseA.py`** is an equation-level re-implementation of storage and vessel sizing, P-201 hydraulics, heat loss and cost metrics. It calls CoolProp directly. It was re-run in P25 (60 checks: 58 PASS, 0 FAIL, 2 INFO). It checks the *model*; the port in this section checks the *translation*.
- **`06_tests/independent/indep_p22b.py`** checks the E-201 rating and Alt-1 bed and circuit. It was re-run in P25 against the P23b A/B/C runs (64 checks: 49 PASS, 0 FAIL, 15 INFO).

**Next modules to port, in order:**
1. The rest of `+hydraulics`: the oil branch, Ergun, register, NPSH. The RG-B/C/D H-rows give the targets.
2. `property_models`.
3. `+vessel`.

These are the project's central topics, and they carry the most benchmark rows.
