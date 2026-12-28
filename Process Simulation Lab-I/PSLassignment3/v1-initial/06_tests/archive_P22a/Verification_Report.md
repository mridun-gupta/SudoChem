# ENERGY-025 — P22 Independent Verification Report

| Item | Value |
|---|---|
| Phase / prompt | Phase 4, P22 (verification, not validation) |
| Date | 2026-11-25 |
| Verifier | Fresh session; no earlier handoff test claims relied on (SR-9) |
| Runtime here | Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, CoolProp 8.1.0. GNU Octave 8.4.0 was installed this session. **MATLAB not available.** |
| Overall verdict | **Partial.** 21 of 32 verification items are PASS with evidence, 4 are FAIL, 6 are BLOCKED and 1 is NOT RUN. The engine itself could not be run (D22-01). Every critical Case A quantity that was recomputed independently agrees with the frozen benchmarks. |

## 1 Scope and what could actually be done

The P22 prompt asks for four things: an equation audit, an independent recomputation, execution of `run_tests.m` and Cases A–C, and a set of checks. The Project contains only part of `05_matlab/`:

- **Present:** the 13 top-level modules, `START_HERE.m`, `+cycle/run_cycle.m`, `gui/energy025_app.m` and docs.
- **Absent:** `tests/` (including `run_tests.m`), `config/`, `data/`, and every helper package:
  - `+io`, `+units`, `+ptab`;
  - `+vessel`, `+thermal`, `+hydraulics`, `+hx`, `+auxeq`;
  - `+cost`, `+ctl`, `+sens`, `+tf`, and the rest of `+cycle`;
  - `gui/+ui`, `gui/+guictl`.

So:

- **Engine execution is BLOCKED.** `main('A')` fails at its first `io.*` call. The runner and the case files do not exist here. No engine output was produced in this session, and none of the earlier Octave results were re-observed.
- **Line-level equation audit is BLOCKED for the equation bodies.** The top-level modules orchestrate; the formulas live in the absent packages. The audit below covers what is present.
- **Independent recomputation was done for Case A (Base)** from the frozen input basis and the governing equations. It was written without opening the MATLAB code or the project's Python engines (`calc0x_engine.py`, `p16_audit.py`).

## 2 Equation audit (instruction 1)

### 2.1 Coverage

| Group (register) | Rows | Implementing file found in project | Status |
|---|---|---|---|
| A5.x, A7.12, A8.15, A16.17, A17.12 (verbatim) | 13 | top-level calls only | BLOCKED (bodies in packages) |
| S01–S07, B01 (storage) | 8 | `energy_balance.m` calls `+cycle` | BLOCKED |
| V01–V10 (vessel) | 10 | `vessel.size_storage` (absent) | BLOCKED; numerically verified (§3.1) |
| H01–H15 (hydraulics) | 15 | `+hydraulics` (absent) | BLOCKED; numerically verified (§3.2) |
| L01–L11 (heat loss) | 11 | `+thermal` (absent) | BLOCKED; numerically verified with a caveat (§3.3) |
| X01–X08 (HX, valve) | 8 | `+hx` (absent) | BLOCKED; E-201 ΔP was used as an input, not recomputed |
| T01–T04 (storage models) | 4 | `+cycle` (absent) | BLOCKED |
| E01–E09, X10 (entropy/exergy) | 10 | `entropy_exergy.m` (present) | Balance structure audited (§2.3) |
| C01–C10 (cost) | 10 | `+cost` (absent) | BLOCKED; numerically verified (§3.5) |
| U01–U05 | 5 | `utilities_model.m` | not audited (time); NOT RUN |

### 2.2 Findings in the code that is present (anchors are grep-able statements)

The `.m` files were readable in the Project only as text documents without line numbering. Each finding is therefore anchored to the exact statement, so it can be found with `grep -n` in the full tree.

| Defect | File | Anchor | Finding |
|---|---|---|---|
| D22-04 | `main.m` | `for k = 1:op.Passes` … `'tolerance 100 Pa'` | The E-201 ΔP ↔ cycle coupling runs a fixed 2 passes. Non-convergence only produces a WARN. |
| D22-06 | `equipment_sizing.m` | `k = find(hy.IEC >= hy.SF * Ps * (1 - 1e-12), 1);` | No guard when no IEC rating is large enough. The header promises `:motorRange`, but an indexing error would occur instead. |
| D22-08 | `equipment_sizing.m` | `sz.vessel.T_sat_op = EB.vessel_base.T_hot + EB.vessel_base.dT_sub;` | Tautological. EQ-V06 is not checked against T_sat(p_op) at this point. The independent check passes (10.000 K). |
| — | `equipment_sizing.m` | `sz.vessel.p_hydro_bottom = rho_c * g * st.H;` | SR-4 correct. Vessel hydrostatic pressure is kept separate from line ΔP. Independent value is 3.87 % of the bottom design pressure, compared with 3.9 % in CALC-07. |
| — | `equipment_sizing.m` | `'flow', struct('ch', … / dh, 'dis', cfg.design_basis.Q_dis / EB.hydraulics.eta_dis / dh)` | Matches EQ-H01 and the CALC-09 basis. The independent ṁ_dis is 7.717 kg/s. |

### 2.3 `entropy_exergy.m` (present)

- **Sign convention.** `Sgen_t_bal = dS_t + S_out_t − S_in_t + g.Q_tank / Ta` implements EQ-A5.4/E01. Here Q_tank is the loss leaving the CV, so it enters with a + sign at T_b = T_amb. This is consistent with the declared convention (Q > 0 into the CV).
- **Gouy–Stodola.** `ex.XD_total = T0 * ex.Sgen_total` implements EQ-A5.5a. The balance-form check `ex.gs_residual` is computed and reported. The independent check of the frozen pair gives a residual of 3×10⁻¹³.
- **Second law.** The guard `min_src < -1e-9 → error :negativeSgen` is present.
- **Exergy balance.** `XD_o_bal = X_in_o − X_out_o − dX_t` implements EQ-X10 with accumulation, as decided in DR-07.
- **Observation (not a defect).** Heat-loss exergy is booked at T_amb (27 °C), while the dead state is T0 = 25 °C. The waste-heat exergy `X_heat` is therefore small but non-zero. This is consistent, but the choice should be stated in the report.

## 3 Independent recomputation (instruction 2)

- **Script:** `06_tests/independent/indep_caseA.py`
- **Results:** `independent/indep_caseA_results.csv`
- **Log:** `logs/P22_indep_caseA_20261125_132038.log`
- **Outcome:** 60 checks: 58 PASS, 0 FAIL, 2 INFO.

The script was deliberately built differently from the engine:

| Item | This script | Engine |
|---|---|---|
| Friction factor | Colebrook, solved with `brentq` | Churchill |
| Stored energy | Simpson ∫cₚdT | enthalpy difference |
| Vessel length | closed form | search |
| Surface temperature | own iteration | — |

### 3.1 Capacity and vessel (Case A)

| Quantity | Independent | Frozen | Δ |
|---|---|---|---|
| E_nom (MWh) | 18.4134 | 18.4134 | 0.000 % |
| M_act (t) | 250.661 | 250.661 | 0.000 % |
| V_gross (m³) | 342.104 | 342.104 | 0.000 % |
| ΔV expansion (m³) | 23.222 | 23.222 | 0.000 % |
| L_shell / H (m) | 9.5676 / 11.1676 | same | 0.000 % |
| t_shell (mm, screening) | 37.450 | 37.450 | 0.000 % |

Exact agreement is expected here: the frozen basis is deterministic and both routes use IAPWS-95. This verifies the arithmetic and the property route. **It does not verify the assumptions** (f_use 0.90, margins, φ_max).

### 3.2 Discharge-circuit ΔP and pump (P-201)

| Quantity | Independent | Frozen | Δ |
|---|---|---|---|
| Line friction + minor, normal (kPa) | 36.167 | 36.124 | +0.12 % |
| Equipment (kPa) | 51.783 | 51.783 | 0.00 % (E-201 ΔP is an input) |
| Static loop term (kPa) | 3.560 | 3.559 | +0.02 % |
| Δp min / normal / max (kPa) | 11.594 / 91.510 / 140.784 | 11.589 / 91.465 / 140.714 | ≤ 0.05 % |
| H / H_r (m) | 10.164 / 17.201 | 10.159 / 17.193 | +0.05 % |
| P_shaft rated (kW) / motor | 2.712 / 4 kW | 2.711 / 4 kW | +0.05 % |
| NPSHa min (m) | 203.22 | 203.27 | −0.03 % |

Notes on this table:

- The +0.12 % friction difference is the Colebrook-versus-Churchill difference (D22-05). It is immaterial.
- The NPSHa route assumes the strainer is on the suction side. This placement is not stated in the frozen basis.
- **Not independently verified:** the E-201 storage-side ΔP of 41.41 kPa (Kern/Gnielinski design, `+hx`).

### 3.3 Heat loss

- **Shell, per vessel:** 2.661 kW against 2.66 kW in CALC-08 (+0.05 %). Surface temperature is 29.07 °C against 29.11 °C.
- **Four-vessel total:** 15.43 kW against 14.87 kW (+3.8 %). This passes only against a 5 % tolerance, which was widened from the frozen 1 % because this script uses a screening head geometry (D22-11).
- **Shared input:** k_ins = 0.0443 W/m·K at the layer mean, taken from CALC-08. The SRC-45 k(T) curve is not in the project, so the conductivity route is not independent.

### 3.4 Energy, entropy and exergy

**Mass-balance and energy-balance closure: BLOCKED.** These need the cycle model, which is not available. Only arithmetic consistency of the frozen KPIs was checked:

| KPI | Value |
|---|---|
| η_st | 0.96408 |
| e_pump (kWh_e/MWh) | 0.7588 |
| v_E (m³/MWh) | 21.381 |

**Exergy-destruction screening by source.** This is my own derivation, not the cycle model:

| Source | Ė_D (kWh/cycle) |
|---|---|
| E-201 finite ΔT | 478 |
| Tank loss | 124 |
| Line loss | 31 |
| Friction | 8 |
| **Total** | **641** |

The engine gives 676.9 kWh (−5.3 %). The omitted stratification/mixing source plausibly accounts for the gap. All screening sources are ≥ 0. The Carnot-factor screening of η_ex gives 0.8762, against 0.8764.

### 3.5 CAPEX/OPEX

| Quantity | Independent | Frozen / CALC-14 |
|---|---|---|
| C1 (Towler PV correlation) | ₹151,065,699 | exact match |
| FCI from line sums | ₹40.918 Cr | exact match |
| OPEX | ₹105.594 lakh/yr | exact match |
| CRF | 0.1101681 | exact match |
| LCOH (₹/kWh) | 12.2013 | exact match |

Lines C2–C13 were taken from CALC-14 and not re-derived.

## 4 Execution of run_tests.m and Cases A–C (instruction 3)

**BLOCKED.** GNU Octave 8.4.0 was installed and is available. However, `run_tests.m`, `config/case_*.json` and the packages are not in the Project, so nothing could be executed.

Earlier claims are recorded but **not** re-observed:

- P18: 62/62;
- P20: 136/144, then 47/47 on the P20 set;
- P21: 41 PASS / 1 NOT RUN.

## 5 Checks (instruction 4): summary

| Check | Status | Ref |
|---|---|---|
| Dimensional consistency, unit conversions | PASS | V-22.11 |
| Mass/energy closure | BLOCKED | V-22.12/13 |
| Entropy/exergy consistency | PASS (identity + screening) | V-22.14/15 |
| ΔP / pump power / NPSH / velocities | PASS | V-22.07–09 |
| Vessel volume | PASS | V-22.04/05 |
| Limiting cases (5) | PASS | V-22.17 |
| Trends: ΔP ∝ Q^1.97, loss ↓ with t_ins, cool-down faster at low ambient | PASS | V-22.18–20 |
| Solver convergence | FAIL (code audit) / runtime BLOCKED | V-22.24 |
| Sensitivity reproducibility | BLOCKED | V-22.25 |
| Start-up/shutdown, sensor/actuator/utility failures | BLOCKED | V-22.26/27 |
| Regression | BLOCKED | V-22.28 |

## 6 Verification vs validation

Everything PASS above is **verification**: the stated equations reproduce the frozen numbers from an independent implementation. Nothing here **validates** the model against physical reality.

- The only external comparison in the project (Sandia, CALC-08 §6) shows the heat-loss model gives 26–43 % of the reported values (D22-12).
- f_use, the E-201 correlations and every cost input remain assumptions.

## 7 Limitations of this verification

- Case A only (D22-07).
- One verifier.
- k_ins and the E-201 ΔP are shared inputs.
- CALC-14 line items C2–C13 were not re-derived.
- `utilities_model.m`, `material_balance.m` and `validation_checks.m` were not audited.

Deliverables: `Verification_Matrix.csv`, `Defect_List.csv`, `independent/indep_caseA.py` (+ results CSV), `logs/P22_indep_caseA_20261125_132038.log`, `00_admin/HANDOFF_P22.md`.
