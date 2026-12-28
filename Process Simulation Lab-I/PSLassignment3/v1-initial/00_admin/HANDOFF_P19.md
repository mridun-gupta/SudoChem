# HANDOFF — P19: equipment_sizing, utilities_model, economics, control_logic, validation_checks

| Item | Value |
|---|---|
| Phase / prompt | Phase 3, P19 |
| Date | 2026-11-25 |
| Runtime | GNU Octave 8.4.0 (MATLAB/Octave common subset). **MATLAB NOT RUN** (not available, OI-70). |
| Logged runs | P19 set `20261125_035209` — **92/93 PASS**, 1 FAIL (CT-09, a control-design finding). P18 set re-run `20261125_033442` — **62/62 PASS**. |
| Benchmarks | **222/222** expected_outputs.csv rows (Cases A–D) within the frozen P16 tolerances through the full chain with the **computed** equipment interface (152 rows owned by the P19 modules + the 70 P18 rows). Largest share of tolerance used: 23 % (C-H-P201-cold-dp-Tn). |
| Gate | None in P19. The P17 gate was not answered; the P17/P18 defaults stay applied. |
| Status of the handoff item | **Engine ready for orchestration** (`main.m`, P20), with the open findings below. |

## 1. What was built

### 1.1 Modules (headers per the P17 template; layout test L-06 PASS for all 10 implemented modules)

| Module | What it does | Reproduces |
|---|---|---|
| `equipment_sizing.m` | Staged: `storage` → `heatloss` → `hydraulics` → `hx` → `aux` → `datasheets`. Vessel inventory, volumes, fill fractions, geometry search, bottom pressure P_d + ρgH and hydrostatic share, thin-wall thickness labelled **PRELIMINARY** (Base), one-foot screening (Alt-1), modules/expansion tank (Alt-2). Heat loss with converged surface temperature (fzero, residual ≤ 1e-8), insulation selection (personnel protection / loss limit / economic), lumped cool-down ODE (ode45), loss tables for the cycle. Hydraulic network with line sizing, segment ΔP (Darcy–Weisbach, 3-K fittings), friction with regime flags, equipment ΔP (diffusers, Ergun bed, tube register, E-201, strainer), static terms, system curves; pumps (head, rated head, shaft power, IEC motor incl. cold restart, electrical input, NPSHa). E-201 by ε-NTU with Gnielinski/Kern and a geometry search, off-design ratings; vent condenser screening, E-701, PK-601, PK-704, heat tracing, FV-401 Kv. Datasheet structs. | CALC-07, CALC-08, CALC-09 + P16 consistent engine, CALC-10 vent-condenser screening, CALC-11 |
| `utilities_model.m` | Electricity (pumps, N₂ supply, instrument air, controls, fans, tracing, make-up/transfer pumps), N₂, instrument air, water/DM, CW — per scenario and annually; peak demand; thermal losses, CO₂, vent/off-gas, consumables, wastes. | CALC-13 |
| `economics.m` | CALC-14 item for item: C1–C18, FCI, V1–V9, F1–F6, OPEX, CRF, ACC, TAC, LCOH, specific CAPEX; Towler LF 1.02 and market-calibrated LF; inputs/correlations/equipment from `config/cost_model.json` with source IDs. | CALC-14 |
| `control_logic.m` | Discrete-time state machine (S0–S11), permissives, transitions, timeouts via alarm delays, interlocks from the C&E matrix, alarms with set point/deadband/delay/suppression, fail-safe final elements, lumped plant proxy, fault-injection harness for **all 25** cases of `Control_Test_Cases.csv`, time-stamped event/alarm logs. | Control_Philosophy, State_Table, C&E, Alarm register |
| `validation_checks.m` | Structured PASS/FAIL report: mass/energy closure, Ṡ_gen ≥ 0 per source, Gouy–Stodola, result bounds (`config/result_bounds.csv`), velocity/ΔP/NPSH/motor/fill/subcooling/bearing/touch-temperature limits, correlation ranges, convergence (cycle, surface solution, E-201 U iteration, HX-D ΔP fixed point), optional benchmark comparison. | A§21 |

Helper packages: `+vessel`, `+thermal`, `+hydraulics`, `+hx`, `+auxeq`, `+cost`, `+ctl`; `+io/read_model` (parameter objects → SI with provenance list), `+io/read_text_csv`. No GUI code in any of them.

### 1.2 Data (generated, never retyped by hand)

`config/equipment_basis.json`, `hydraulic_network.json`, `utilities_basis.json`, `cost_model.json` (tools/make_p19_config.py); `config/control_config.json` (tools/make_control_config.py, from the registers); `config/result_bounds.csv`; `config/benchmark_map.csv` (+152 rows, tools/make_p19_benchmark_map.py); new property tables (air at site pressure, insulation k, T66 SRC-03 rows, T66 INCOMP low-T viscosity; water cp/μ/k).

### 1.3 Tests (`05_matlab/tests`)

| File | Tests | Result (run 20261125_035209) |
|---|---|---|
| test_p19_units | UT-ES-01…11, UT-CO-01/02, UT-CL-01 | 14/14 PASS |
| test_p19_limiting | LT-01, LT-02a/b/c, LT-06…LT-12, LT-16 (LT-10 was NOT RUN before) | 12/12 PASS |
| test_p19_regression | RG-A…D-P19 (all benchmark rows), RG-A…D-P19-FX (computed interface vs P18 fixture) | 8/8 PASS |
| test_p19_control | CT-01…CT-25 (expected vs actual) | 24/25 PASS; **CT-09 FAIL** |
| test_p19_validation | UT-VC-01-A…D, UT-VC-02 (corrupted result detected) | 5/5 PASS |
| test_layout | L-01…L-06 | 29/29 PASS |

`run_tests('P19')` (≈ 50 min, four full chains with two cycle passes each) or `run_tests('P19-fast')` (≈ 6 min, no full chains).

## 2. Evidence

- Console logs: `06_tests/logs/P19_console_20261125_035209.log`, `P18_console_20261125_033442.log`.
- Per-row CSVs in `06_tests/logs/20261125_035209_*`: `regression_p19_<c>`, `fixture_vs_computed_<c>`, `validation_<c>`, `control_results` (every criterion, expected vs actual), `control_events` (120 time-stamped events), `summary`.
- `06_tests/P19_Manual_vs_MATLAB.md`: benchmark summary, the rows closest to their tolerance, **16/16 independent hand checks PASS** (thickness, bottom pressure, M_act, Re/Colebrook/Δp on L-201 with CoolProp, pump power, rated head, surface heat balance, E-201 U·A·F·LMTD vs ε-NTU, CRF, LCOH, utilities sum, cool-down, Ergun, P-101 power), fixture comparison, control table, validation summary.
- `03_calcs/Datasheets/P19_engine_datasheets.md`: datasheet structs from the engine (Cases A–D).

## 3. Results worth noting

1. **Computed interface replaces the fixture (OI-69 closed).** Max relative difference against the P18 fixture 4.6e-4 (rounded CALC-09 field Δp and CoolProp air in the fixture). The E/R/K rows of P18 still pass with the computed interface.
2. **HX-D ΔP coupling converges in one pass.** Storage-side ΔP pass 1 → pass 2: A 41.412 → 41.413 kPa, B 27.884 → 27.884, C 27.917 → 27.917, D 25.737 → 25.737 kPa; E-201 selection unchanged.
3. **validation_checks verdict PASS for A–D** (56–64 checks each, no error- or warning-severity FAIL). Cold-restart transitional segments (Alt) are reported as a flagged warning only.
4. **CT-09 FAIL — a real gap in the control design, not a code defect.** At 20 % turndown with FV-401 stuck closed, the pump flow (≈ 1.54 kg/s) stays above FALL-201 (1.5 kg/s): FAL-201 alarms but nothing trips, and the pump runs indefinitely below its 30 % minimum continuous flow. In addition the C&E row IL-07 has no pump trip, unlike the alarm register and CT-09 (DR-90). Options are in OI-72/OI-73.
5. **CT-19 (N₂ supply lost during discharge) PASS with 2.48 bar margin over p_sat(210 °C)**, because the cushion carries saturated steam (p = p_sat + p_N₂). The margin would be smaller with a colder gas space; see DR-93.
6. **CT-18**: with the PIC-601 split-range output forced to 100 % the pressure reached 24.50 bar(a) at PAHH and peaked at 24.50 bar(a) after IL-03 (< 25.0 bar); PAH came 45 min after the fault at the 15.6 kg/h supply rate — the operator window is wide.

## 4. Deviations from the Python reference (documented, all inside tolerance)

DR-86 Alt-1 liquid-surface elevation computed (not typed 8.67 m); DR-87 T66 Δh computed 323.936 kJ/kg (not rounded 323.9); DR-88 HEATUP/INSPHEAT property source (memo items × C_heat = 0); DR-89 T66 p_v held at 380 Pa below 149 °C (as CALC-09, conservative); DR-95 CALC-14 typed quantities kept static. Control: DR-90 (IL-07), DR-91 (derived IL-16b for the heat-source heartbeat), DR-92 (time-to-safe-state reference), DR-93 (CT-19 interpretation), DR-94 (test-ID mapping).

## 5. Limits of this evidence (SR-1, SR-5, SR-6)

- Everything above ran under GNU Octave 8.4.0. **MATLAB NOT RUN** (V-19.09, OI-70).
- Verification only. Reproducing the Python engine, hand checks and limiting cases do not validate the model against a plant; no plant data exist (P§21).
- Vessel thicknesses are **preliminary thin-wall screening** values; the Alt-1 one-foot value is outside any tank standard's scope at 300 °C. No ASME / IS / API compliance or certification is claimed.
- The control proxy is a logic test bed with illustrative lags and stroke times (A-175…A-182, OI-75). Timing margins in CT results depend on them. Candidate SIS functions are tested as logic only; no SIL is assigned.
- Correlation-range flags are reported, not hidden: transitional pipe flow at 60 °C cold restart (Alt), Kern ±25 % (U-37), Towler size ranges (all inside for the base selection).

## 6. Registers updated (pre_P19 copies kept)

RTM (A§20.6–20.9, A§20.11 IN PROGRESS with Octave evidence; 214 module-mapped rows annotated) · Verification_Matrix V-19.01…09 · Open_Issues: OI-62 and OI-69 closed, OI-70 extended, **new OI-72…75** · Assumptions A-175…A-182 · Discrepancy DR-86…95 · Change_Log · Phase_Handoff_Index · Test_Matrix (Status_P19) · Software_Architecture v1.2 §16 · Data_Schema v1.2 §11.

## 7. For P20 (orchestration)

1. `main.m`: move `tests/+tf/run_chain.m` into `main` (sequence and HX-D fixed point as Software_Architecture §16.2), plus run folder, logging and plot data.
2. `sensitivity_optimisation.m`: the engine accepts a pre-loaded basis (`equipment_sizing(cfg, props, 'storage', struct('EB',…,'HN',…,'prov',…))`) and `economics(..., 'Sel', …)` for low/base/high; link the CALC-14 static quantities (DR-95) when sizes change.
3. Decide OI-72/OI-73 (CT-09) and OI-74 (C&E row for the heat-source heartbeat); regenerate `control_config.json` and re-run the control set.
4. User: run `run_tests('P19-fast')` and `run_tests('P19')` in MATLAB and return the summaries (OI-70).
