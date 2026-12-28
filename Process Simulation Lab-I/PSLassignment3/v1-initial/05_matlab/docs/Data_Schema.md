# ENERGY-025 — MATLAB Data Schema (v1.0 — P17)

| Item | Value |
|---|---|
| Document | `05_matlab/docs/Data_Schema.md` |
| Version | v1.3 (P20, 2026-11-25): §12 run folder as built, anchor.mat, sensitivity outputs, sensitivity_config.json. v1.2 kept as `Data_Schema_v1.2_P19.md`. v1.2 (P19, 2026-11-25): §11 P19 config files, computed `sz`, `ut`, `ec`, `vr`, control logs. v1.1 kept as `Data_Schema_v1.1_P18.md`. v1.1 (P18, 2026-11-23): §4.2 water table on (T, Δp); §2.2 P18 config fields; §10 equipment-interface fixture. v1.0 kept as `Data_Schema_v1.0_P17.md`. |
| Scope | Project marker, config files, bounds file, data files and manifest, results struct, run folder, plot data, log, test summary |
| Units rule | Files may use the engineering units listed in §2.3. **The in-memory engine is SI only**: K, Pa (absolute), kg, m, s, J, W, mol. Gauge pressure is only ever stored in fields with the suffix `_g`. |

---

## 1. Project marker `energy025_project.json`

```json
{
  "project": "ENERGY-025",
  "title": "CSP Thermal Storage — Storage Vessel and Pressure Drop",
  "schema_version": "1.0",
  "model_version": "0.0-P17-stubs",
  "config_paths_file": "config/paths.json",
  "frozen_benchmarks": "../06_tests/Benchmark_Cases",
  "notes": "Root marker for START_HERE. Do not move. Root = folder containing this file."
}
```

### `config/paths.json`: configured search directories

All paths are relative to the root. These are the only places where `io.find_input` searches.

```json
{
  "config":     ["config"],
  "data_src":   ["data/src"],
  "tables":     ["data/tables"],
  "benchmarks": ["../06_tests/Benchmark_Cases"],
  "registers":  ["../01_registers"],
  "fixtures":   ["tests/fixtures"],
  "outputs":    "outputs",
  "logs":       "logs"
}
```

## 2. Case configuration (`config/case_X.json`)

### 2.1 Leaf format

Every physical input is written as a **parameter object**:

```json
"T_hot": {"value": 210.0, "unit": "degC", "source": "DBP-12; Design_Basis_v1", "provenance": "USER"}
```

| Key | Required | Allowed |
|---|---|---|
| `value` | yes | number, numeric array, or string for categorical fields |
| `unit` | yes for numbers | a unit string from §2.3; `"1"` for dimensionless |
| `source` | yes | register IDs (DBP-, A-, SRC-, CALC-) or free text |
| `provenance` | yes | `SOURCED`, `CALCULATED`, `ASSUMED-ILLUSTRATIVE`, `USER` |

- Fields with `ASSUMED-ILLUSTRATIVE` provenance produce one `ENERGY025:input_validation:assumedData` warning each.
- After validation, `cfg.x.y` holds the SI number, and `cfg.prov.x__y` holds the source, provenance and original unit. Dots in the path become `__`.

### 2.2 Top-level structure

| Block | Content (main fields) | Mapped from the frozen `Case_X_inputs.json` |
|---|---|---|
| `meta` | case, title, configuration (`Base`, `Alt-1`, `Alt-2`), frozen_ref, created_by, change_log_id | case, title, configuration, frozen, status |
| `design_basis` | Q_dis, tau_dis, E_use, Q_ch, charge_window, T_min_deliv, T_return_user, dT_approach, p_user, cycles_per_yr, standby_days, availability, life_yr, turndown, max_flow_factor, ambient {min, mean, max, extreme}, wind, T0, P0, schedule {D1, C, H1, D2, H2} | design_basis.* (W, h, MWh, °C, bar(a), K, Pa) |
| `storage` | medium (`water`, `T66+quartzite`, `concrete`), N_vessels, orientation, D, L_or_H, fill_max, fill_min, ullage_frac, T_hot, T_cold, p_gas, p_design_g, T_design, corrosion_allowance, material, bed {eps, d_p, H_bed} (Alt-1), module {n_tubes, pitch, L} (Alt-2) | storage.CALC07, storage.T_hot_C/T_cold_C, storage.cfg_CALC10 |
| `insulation` | material, thickness, k_model, emissivity, bridges_factor | insulation_thickness_m, heat_loss.bridges |
| `heat_loss` | model id, foundation {layer_t, k_layer, k_soil, shape_factor, T_ground}, wind, emissivity | heat_loss.* |
| `lines` | array: tag, circuit, fluid, T_nom, Q_nom, D_i, L, dz, fittings {type: count}, valves, equipment_dp_ref | lines[] |
| `hydraulics` | roughness, friction_model, minor_loss_method, K_tee_branch, K_entrance, K_exit, diffuser_K, HX_dp_normal by config, strainer_dp, eta_pump, eta_motor, eta_vfd, service_factor, head_margin, NPSH3, NPSH_margin, v_suction_max, v_discharge_max | hydraulics.* |
| `hx` | per exchanger: tag, type, arrangement, duty, approach, fouling, tube {D_o, t, L, pitch, passes}, shell {passes} | from CALC-11 inputs (tools/make_configs.py reads calc11 inputs) |
| `properties` | table files and sources: water (`data/tables/water_IAPWS95.csv`), water_sat, n2, t66, quartzite, concrete, insulation_k, air | properties.* (descriptive strings → file references) |
| `cost` | input selector table {id: {low, base, high, unit, source}}, location_factor {towler, calibrated}, active_LF, CEPCI {base, current}, FX, i_rate, n_years | cost.inputs, cost.location_factor_cases |
| `control` | references to Loop_Register, Alarm_Interlock_Register, State_Table, Cause_Effect_Matrix; scan time | — (register files) |
| `sensitivity` | seed, N_lhs, studies to run, constraint set id | Sensitivity_Plan.csv |
| `numerics` | dt_cycle (60 s), max_cycles (60), tol_T_periodic (1e-4 K), tol_M_periodic (1e-7), tol_makeup (1e-6), gas_iter_max (30), tol_gas_p (1e-8), tol_gas_m (1e-9), tol_Tsurf (1e-10 K), ode_reltol (1e-8), tol_U (1e-6), ntu_bracket ([1e-4 60]), tol_colebrook (1e-12) | Software_Architecture §6.1 |
| `outputs` | report units, figures to render, datasheet tags | — |

**Mapping rule.** `tools/make_configs.py` (P18) generates `case_A.json … case_D.json` from the frozen benchmark JSON. Every leaf is mapped from that JSON, so no value is retyped. Unmapped leaves come from the named register and are listed in the generator log. The frozen files are only read, never modified. `base_case.json` is a copy of `case_A.json` and must have the same SHA-256; a smoke test checks this.

### 2.3 Accepted units (by quantity kind)

| Kind | SI | Accepted in files |
|---|---|---|
| temperature | K | K, degC |
| temperature difference | K | K, delta_degC |
| pressure (absolute) | Pa | Pa, kPa, MPa, bar_a |
| pressure (gauge) | Pa (field suffix `_g`) | Pa_g, kPa_g, bar_g |
| pressure difference | Pa | Pa, kPa, bar |
| energy | J | J, kJ, MJ, kWh, MWh |
| power | W | W, kW, MW |
| mass | kg | kg, t |
| mass flow | kg/s | kg/s, kg/h, t/h |
| volume | m3 | m3, L |
| volumetric flow | m3/s | m3/s, m3/h, L/s |
| length | m | m, mm |
| time | s | s, min, h, d, yr (= 365 d) |
| velocity | m/s | m/s |
| density | kg/m3 | kg/m3 |
| specific heat, entropy | J/(kg*K) | J/(kg*K), kJ/(kg*K) |
| specific enthalpy | J/kg | J/kg, kJ/kg |
| viscosity | Pa*s | Pa*s, mPa*s, cP |
| conductivity | W/(m*K) | W/(m*K) |
| heat transfer coefficient | W/(m2*K) | W/(m2*K) |
| currency | INR | INR, INR_Cr (1e7), USD (converted with cfg.cost.FX only in economics) |
| dimensionless | 1 | 1, percent |

- `degC` is converted with an offset. `delta_degC` and `K` differences are converted without an offset.
- A temperature-difference field given in `degC` raises `ENERGY025:units:kindMismatch`. This prevents the classic offset error.

## 3. Bounds file `config/bounds.csv`

Columns: `path, kind, unit_SI, required, min, max, applies_to, source, note`.

Example rows (illustrative of the format; values are set in P18 from the registers):

```
path,kind,unit_SI,required,min,max,applies_to,source,note
storage.T_hot,temperature,K,1,373.15,493.15,Base,EQ-V06 / water table range,base must also satisfy subcooling check
storage.T_hot,temperature,K,1,373.15,618.15,Alt-1,SRC-03 T66 max bulk 345 C,
insulation.thickness,length,m,1,0.05,0.60,all,CALC-08 / S-xx range,
hydraulics.eta_pump,dimensionless,1,1,0.30,0.90,all,A-0xx,
result.sz.lines.v,velocity,m/s,0,0,3.0,all,CON-xx,result rows used by validation_checks
```

- Rows whose path starts with `result.` are plausibility limits that `validation_checks` applies to outputs.
- `required = 1` means that a missing field raises `missingField`.

## 4. Data files

### 4.1 Source data (`data/src/*.csv`), long format, copied unchanged from `02_data/processed/`

The existing header is retained exactly:

```
quantity,value,unit,T_K,P_Pa,source_id,data_type,validity_min,validity_max,note
```

When `io.read_csv_table(path, spec)` reads these files with `spec.format = 'long'`, it checks:
- that the header matches exactly;
- that every `unit` is known;
- that `value` is numeric;
- that `source_id` is non-empty;
- that every file is listed in `data/manifest.csv`.

Some cells hold a range rather than a single temperature (for example `573-673` in the concrete file). These are parsed as strings and allowed only for quantities marked `range_ok` in the manifest.

### 4.2 Generated property tables (`data/tables/*.csv`), wide format

```
# file: water_IAPWS95.csv
# source_id: SRC-01; SRC-05
# generated_by: tools/make_tables.py (CoolProp 8.0.0, backend HEOS, fluid "Water")
# generated_on: 2026-11-2x
# grid: T_K 373.15:0.5:493.15 ; P_Pa 1.0e6:0.25e6:3.0e6
# interpolation: bilinear (T,P); max relative error vs EOS (measured at generation) rho <=…, h <=…, s <=…, cp <=…, mu <=…, k <=…
# validity: compressed liquid only (P > Psat(T) + 0.05 MPa); cells failing are NaN-free by construction (excluded)
T_K,P_Pa,rho,h,s,cp,mu,k
K,Pa,kg/m3,J/kg,J/(kg*K),J/(kg*K),Pa*s,W/(m*K)
373.15,1000000,958.82,…
```

The rules are:
- metadata lines start with `#`;
- row 1 after them is the header, and row 2 is the units row;
- every value is numeric;
- no NaN values are allowed;
- independent variables are strictly monotonic and form a full rectangular grid;
- `source_id` and `generated_by` lines are required.

The grid and the tolerance lines are provisional until `make_tables.py` runs in P18. The measured P17 interpolation errors for this grid type are given in Environment_Check §5.

| Table | Independent vars | Columns | Source |
|---|---|---|---|
| `water_IAPWS95.csv` | T_K, P_Pa | rho, h, s, cp, mu, k | CoolProp 8.0.0 IAPWS-95 (+IAPWS 2008 μ, 2011 k) |
| `water_sat.csv` | T_K | Psat, rho_l, rho_v, h_l, h_v, s_l, s_v | same |
| `n2.csv` | T_K, P_Pa | rho, h, s, cp | CoolProp "Nitrogen" |
| `t66.csv` | T_K | rho, cp, k, mu, pv (+ h, s integrated from cp, reference 298.15 K) | SRC-03 rows; μ below 149 °C from CoolProp INCOMP (as calc10_props) |
| `quartzite.csv` | T_K | cp | SRC-28 correlation nodes |
| `insulation_k.csv` | Tm_K | k | SRC-45 |
| `air.csv` | T_K | rho, cp, mu, k, Pr (1 atm) | SRC-29 |

### 4.3 Manifest `data/manifest.csv`

```
file,format,source_ids,generated_by,sha256,validity_min,validity_max,units_row,range_ok,notes
data/tables/water_IAPWS95.csv,wide,SRC-01;SRC-05,tools/make_tables.py,<hash>,373.15 K,493.15 K,1,0,
data/src/concrete_screening.csv,long,SRC-12;SRC-09,copied from 02_data/processed,<hash>,,,0,1,T_K column holds ranges
```

`input_validation` recomputes each SHA-256. A mismatch gives the `hashMismatch` warning, or an error under `Strict`.

## 5. Results struct (`results`), SI throughout

| Field | Type | Content |
|---|---|---|
| `meta` | struct | runId, case, configuration, status, started/finished (ISO-8601), elapsed_s, platform, version, root, cfg_hash, input_files {path, sha256}, warnings [{id, msg, module}], flags [{id, detail}], assumed [{path, value, unit, source}] |
| `cfg` | struct | validated SI config (+ `cfg.prov`) |
| `props_info` | struct | tables used, ranges, schemes |
| `sz.vessel` | struct | N, D [m], L or H [m], V_each [m³], V_total [m³], V_work [m³], fill_max/min [1], ullage [1], t_shell [m], p_design_g [Pa], T_design [K], m_shell [kg], nozzles [struct array] |
| `sz.inventory` | struct | m_medium [kg], m_N2 [kg], V_gas [m³], dV_exp [m³] |
| `sz.loss` | struct | Q_shell, Q_heads, Q_roof, Q_floor, Q_bridges, Q_total [W]; T_surf [K]; h_conv, h_rad [W/(m²K)]; cooldown {t [s], T [K]} |
| `sz.hx` | struct array | tag, duty [W], U [W/(m²K)], A [m²], eps [1], NTU [1], dp_shell, dp_tube [Pa], n_shells, n_passes |
| `sz.lines` | struct array | tag, mdot [kg/s], Qv [m³/s], v [m/s], Re [1], f [1], dp_major, dp_minor, dp_equip, dp_static, dp_total [Pa], regime flag |
| `sz.pumps` | struct array | tag, Qv [m³/s], H [m], P_hyd, P_shaft, P_el [W], NPSHa [m], NPSH_margin [1], min_flow [m³/s] |
| `sz.aux` | struct | E701 {duty, A}, PK601 {mdot_N2}, PK704 {mdot}, tracing_W, fans_W |
| `eb` | struct | E_nom, E_use, E_ch, E_dis, Q_loss_cycle, W_pump [J]; eta_st, eta_rt, use_ratio [1]; res_abs [J], res_rel [1]; standby_loss_day [J] |
| `cyc` | struct | t [s] (n×1), mode (n×1 cellstr), T_hot, T_cold [K] or T_zt [K] (nz×n), M [kg], p_gas [Pa], mdot_ch, mdot_dis [kg/s], Q_ch, Q_dis, Q_loss [W]; conv {cycles, dT_end, dM_rel} |
| `mb` | struct | streams [struct array: id, desc, mdot, phase, T, p, rho, H, S, Ex], eps_m [%], makeup, vent, drain [kg/cycle] |
| `ex` | struct | Sgen.<source> [J/K per cycle], ExD.<source> [J], ExIn, ExOut [J], eta_ex [1], gs_residual [1], T0 [K], P0 [Pa] |
| `ut` | struct | mode(k) {name, P_el [W], cw [m³/s], n2 [kg/s], makeup [kg/s]}, annual {E_el [J], cw [m³], n2 [kg], makeup [kg]}, co2 [kg/yr], wastes |
| `ec` | struct | basis {...}, capex {C [INR], label, source}, FCI [INR], opex {V, F [INR/yr]}, CRF [1/yr], TAC [INR/yr], deliv [J/yr], LCOH [INR/J] (+ derived INR/kWh in reporting), spec_capex [INR/J] |
| `vr` | struct | checks [struct array], bench [struct array: id, expected, model, err, tol_type, tol, status], summary {n_pass, n_fail, n_notrun} |
| `rep` | struct | files [cellstr], figures [struct array: id, status, plotdata] |

Every numeric field carries its SI unit in its name or in this table. `reporting_plots` writes `results.json` with a parallel `units` map (`{"sz.lines.dp_total": "Pa", …}`) so that downstream readers do not have to infer units.

## 6. Run folder and plot data

```
outputs/20261123_143012_A_3f9c2e1a/
  config_used.json   manifest.json   run.log   results.json
  tables/   stream_table.csv  energy_balance.csv  exergy_by_source.csv  line_dp.csv  pumps.csv
            equipment_list.csv  kpi.csv  benchmark_comparison.csv  capex.csv  opex.csv
  plotdata/ <figId>.csv   (one per planned figure: header row + units row)
  figures/  <figId>.png|svg   (only if Render=true and backend OK)
  datasheets/ TK-101A.md  P-201.md  E-101.md …
```

`manifest.json` holds runId, status, platform, version, input files with hashes, output files, warnings count and the benchmark summary.

## 7. Log format

```
2026-11-23T14:30:12.418 | INFO  | main              | run 20261123_143012_A_3f9c2e1a start; root=/…/05_matlab; Octave 8.4.0
2026-11-23T14:30:12.420 | INFO  | input_validation  | config=config/case_A.json sha256=…; 142 fields; 9 ASSUMED-ILLUSTRATIVE
2026-11-23T14:30:12.421 | WARN  | input_validation  | ENERGY025:input_validation:assumedData hydraulics.eta_pump=0.60 [1] (A-0xx)
2026-11-23T14:30:13.902 | INFO  | +cycle            | periodic converged: cycles=7 dT_end=3.1e-05 K dM_rel=2.0e-09
2026-11-23T14:30:14.010 | ERROR | +hydraulics       | ENERGY025:hydraulics:outOfRange …
```

The numbers above are illustrative of the format only. They are not results.

## 8. Test summary `outputs/test_runs/<stamp>/summary.csv`

```
Test_ID,Category,Status,Message,Elapsed_s,Platform,Version,Refs
RG-A,regression (benchmark),PASS,63/63 within tolerance,4.2,Octave,8.4.0,expected_outputs.csv Case A
GT-01,GUI,NOT RUN,MATLAB only,0,Octave,8.4.0,P§19
```

The rows above illustrate the format only. Status values are PASS, FAIL, NOT RUN, BLOCKED and NOT APPLICABLE.

## 9. Benchmark map `config/benchmark_map.csv` (P18)

Columns: `ID, results_path, unit_SI, unit_expected, conversion, note`.

The map joins frozen `expected_outputs.csv` rows to results fields, for example `A-V01, sz.vessel.V_each, m3, m3, 1,`. Every one of the 222 IDs must map. An unmapped ID is a FAIL of the regression test, not a skip.

## 10. P18 additions (v1.1)

### 10.1 Property grids as generated (tools/make_tables.py, CoolProp 8.0.0)

| File | Grid | Columns | Interpolation |
|---|---|---|---|
| `water_liquid.csv` | T 274.0:0.2:500.0 K × Δp = p − p_sat(T) ∈ {1 kPa, 0.25 … 3.0 MPa} (13) | T_K, dP_Pa, P_Pa, rho, h, s | linear in T and Δp; p_sat(T) = P − Δp |
| `water_sat.csv` | T 373.0:0.05:500.0 K | T_K, Psat, rho_v, h_v, s_v | linear in T |
| `n2.csv` | T 270:1:630 K × 60 log-spaced p, 1 kPa–3 MPa | T_K, P_Pa, rho, h, s | linear in T and ln p; ln ρ |
| `steam_lowp.csv` | T 375:1:630 K × 30 log-spaced p, 500 Pa–101.325 kPa | T_K, P_Pa, h, s | linear in T and ln p |

`tests/fixtures/property_checkpoints.csv` holds 11 points evaluated directly by CoolProp, not from the tables. Unit test UT-PR-01 compares the table interpolation with them (≤ 1e-5 relative for water, ≤ 2e-5 for N₂).

### 10.2 Config fields added in P18

These fields were added to the parameter-object blocks. Each one has a source and, where it is an assumption, provenance ASSUMED-ILLUSTRATIVE:

- `storage`: `rho_steel`, `tk_inventory_fraction`, `T_oil_ref`, `trouton_J_molK`
- `operation`: `reserve_share`, `dp_cv_throttle`, `idle_before_*`, `schedule_*`
- `numerics`: `shift_iter`, `disch_flow_iter`, `init_hot_fraction`, `init_charge_factor`, `T_gas_table_lo/hi`, `dT_gas_table`
- `circuits`: one entry per circuit, each a list of line tags

### 10.3 Equipment-interface struct `sz` (P18 fixture → P19 `equipment_sizing` output)

| Field | Content (SI) |
|---|---|
| `meta` | case, configuration, kind = EQUIPMENT-INTERFACE FIXTURE, produced_by, replaced_by |
| `storage` | Base: V_total, M_water, M_act, V_gross, p_op. Alt-1: parts [{material, mass_kg}], V_shell, V_solid, M_oil, V_gross. Alt-2: parts, V_tk, V_inv, V_reg_oil_cold, M_oil, V_gross |
| `loss` | Ta_K, N, ftb (thermal-bridge factor), t_ins_m, grid_C (uniform °C grid), surfaces [{name, role ∈ split/hot/cold/half, Q_W per surface per vessel}], foundation {role ∈ none/cold/split, Q_W}, pipe_nps, pipe_W_per_m (one row per NPS), source |
| `lines` | [{tag, nps, ID_m, OD_m, L_m, n (parallel lines), T_nom_K}] |
| `hydraulics` | dp_field_a, dp_field_b [Pa] (field-loop Δp = a (ṁ/ṁ_n)² + b), mdot_field_n, pump_dis {tag, dp_n, mdot_n}, pump_ch (Alt-1) {tag, dp_fixed, dp_dyn, mdot_n} |

### 10.4 Benchmark map

`config/benchmark_map.csv` holds 70 P18 rows, joining expected-output IDs E01–E12, R-eps_*, R-E_res_o, K-vE and K-epump to results paths with their conversion factors (Data_Schema §9).

## 11. P19 additions (v1.2)

### 11.1 Config files (generated; parameter objects `{value, unit, source, provenance}`, SI on read by `io.read_model`)

| File | Generator | Content |
|---|---|---|
| `config/equipment_basis.json` | tools/make_p19_config.py | sections vessel_base, vessel_alt1, vessel_alt2, heat_loss, hx, aux, hydraulics (A-045…A-126, DBP-, SRC-IDs) |
| `config/hydraulic_network.json` | tools/make_p19_config.py | tables pipe (NPS, OD, wall), K3 (Darby 3-K), KFIX; network.<Base/Alt_1/Alt_2>: segments {tag, circuit, from_, to, fluid, T_C, L, dz_rule, dz, fittings[{type, n}], candidates, service, share, nps_python} |
| `config/utilities_basis.json` | tools/make_p19_config.py | CALC-13 inputs A-131…A-148; tables maint, n_mod, n_xv, motor_rating_P201 |
| `config/cost_model.json` | tools/make_p19_config.py | inputs (67, low/base/high), crosscheck, correlations (Towler Table 7.2), equipment (34), quantities_static (31), quantities_dynamic (31, with python_reference), constants |
| `config/control_config.json` | tools/make_control_config.py | states, interlocks (C&E + IL-16b derived), action_map, elements (fail position, stroke), alarms (numeric set points transcribed per tag with the register text), plant (proxy parameters, per_config), tests (25 structured CT specs with source_text) |
| `config/result_bounds.csv` | hand-written | plausibility bounds on results (path, unit, min, max, basis) for validation_checks |
| `config/benchmark_map.csv` | tools/make_p19_benchmark_map.py | 70 P18 + 152 P19 rows |

### 11.2 Computed `sz` (replaces the fixture; §10.3 fields unchanged)

Added fields: `basis` (EB, HN, prov), `vessel` (all CALC-07 quantities, thickness note), `thermal` (geometry, selection {t_pp, t_loss, t_econ, t_sel, governing}, study, ambient.{min, mean, max, case_ambient, pp}, cooldown), `net` (segs with selected NPS and sizing velocities, z, flow, dp_hx_n, dp_hx_source), `pumps.{P201, P101}` and `pumps_cold` (dp/H/m/Qv/fric/equip/static/vmax/Re_min/regimes/NPSHa per min/normal/max; H_r, Q_r, P_shaft, motor_min, motor_installed, P_in_normal, NPSH_margin), `charge`, `syscurve`, `hx` (E-201 design and ratings), `aux` (VC, E701, PK601, PK704, tracing, FV401, L_physical, cycle_summary), `datasheets` [{tag, service, type, rows {item, value, unit, basis}, notes, case}], `flags`.

### 11.3 `ut`, `ec`, `vr`

- `ut`: scenario.<charge|hold|discharge|discharge_D1|hold_H1> (P_*_W, N2_kg_h, Q_loss_W), annual (electricity_MWh.*, N2_t, IA_Nm3 …), peak, env (thermal losses, CO2_t, vent), water, consumables, waste.
- `ec`: towler / calibrated {C(1:18), FCI, V(1:9), F(1:6), OPEX, CRF, ACC, TAC, DELIV, LCOH, SPEC_USE, SPEC_NOM, items, out_of_range}, quantities and quantity_source, LF_cal, basis.
- `vr`: checks [{id, group, description, value, limit, status, severity, note}], summary {n_pass, n_fail_error, n_fail_warning, n_not_run, verdict}, benchmarks.

### 11.4 Test outputs (per run folder, copied to `06_tests/logs/<run>_*.csv`)

`regression_p19_<c>.csv`, `fixture_vs_computed_<c>.csv`, `validation_<c>.csv`, `control_results.csv` (Test_ID, Config, Criterion, Expected, Actual, Status), `control_events.csv` (Test_ID, t_s, Type ∈ ALARM/CLEAR/INTERLOCK/STATE/CMD/REFUSED/FAULT, Tag, Text), `chain_<c>.mat` (sz, eb, ut, ec, vr, hx history; Octave -mat7-binary).

## 12. P20 additions (v1.3)

### 12.1 Run folder (as built; supersedes the example in §6)

```
outputs/20261125_050949_A_379e86d7/          <stamp>_<case>_<first 8 hex of sha256(case JSON)>[_n]
  config_used.json   validated cfg (SI) as used
  manifest.json      meta (run_id, case, config_sha256, platform, started/finished, status, stage_s,
                     convergence.cycle[pass, dP_storage, dp_pump_n, cycle_s, converged, n_unconv],
                     convergence.hx_dP_change_Pa, warnings[]), files[], note
  run.log            "yyyy-mm-ddTHH:MM:SS | LEVEL | module | message" (LEVEL padded to 5)
  results.json       case, configuration, kpi{…}, units{…}, status, run_id, validation summary
  anchor.mat         cfg, sz, eb (with periods), mb, ex, ut, ec, vr, meta, cyc_summary (MAT v7; no handles)
  tables/            stream_table, energy_balance, exergy_by_source, line_dp, pumps, equipment_list, kpi,
                     benchmark_comparison, capex, opex (.csv: row 1 header, row 2 units); tables.xlsx (post-process)
  datasheets/        <tag>.md and <tag>.csv (item, value, unit, note)
  plotdata/          fig_cooldown_{min,mean}, fig_syscurve_<pump>[_points], fig_sankey_energy, fig_grassmann_exergy,
                     fig_heatloss_surfaces (.csv: header + SI units row)
  figures/           <figId>.png + render_log.csv (tools/render_plotdata.py; engine render NOT RUN under Octave)
```

### 12.2 `config/sensitivity_config.json` (tools/make_sens_config.py)

`meta` (sources, anchors A/B/D, seed, evaluator note); `studies[]` (id, title, cases, params[{key, unit, values{case: [...]}}], flags {grid2d, grid2d_A, reselect_ins}, metrics, note, plan = the Sensitivity_Plan.csv row); `M1` (N 1000, N_check 500, seed 20261122, inputs[{key, kind cost|tech, lo, hi, dist, source}], outputs, generator); `M2.surfaces[]` (RS-1…RS-3: x/y key+values, outputs, constraints); `OPT` (objective, method, tol, variables per case, robustness); `constraints[]` (CON-01…CON-16 text); `tier2` (points, tol_rel, note). Override keys and units: `sens.evaluate` header; units of metrics/keys: `sens.metric_units`.

### 12.3 Sensitivity plan folder `outputs/<stamp>_sensitivity/`

```
  so_OAT.mat  so_M_1.mat  so_M_2.mat  so_OPT.mat  so_TIER2.mat  so_FINAL.mat   (resumable blocks, MAT v7)
  run_<block>.log            console diary of each block
  sweeps/<study>_<case>_<keys>.csv   one row per evaluated point: point, case, swept keys, status (OK | INFEASIBLE |
                             ERROR:<id>), violated (CON ids joined by +), every metric, m_<CON-id> margins (≥ 0 met)
  sweeps/M-1_{main,check}_<case>_N<N>.csv, RS-<k>_<case>.csv
  tables/  tornado_all, m1_percentiles, m1_prcc, m1_violation_fraction, m1_ranking, m1_convergence,
           rsm_quadratic_fit, opt_summary, opt_active_constraints, opt_robustness_<case>, operating_window,
           tier2_surrogate_check (.csv, header + units row); tables.xlsx
  plotdata/ fig_oat_<study>_<case>_<key>, fig_oat2d_<study>_<case>, fig_tornado_<case>, fig_contour_<RS>_<case>,
           fig_m1_lcoh_<case>, fig_prcc_<case>, fig_opt_history_<case>;  figures/ (PNG, off-engine)
  sensitivity_summary.json
```
Status ERROR:ENERGY025:equipment_sizing:infeasible means no admissible vessel geometry exists for that point; it is treated as infeasible (never dropped).
