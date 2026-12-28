# P20 — Independent checks of the orchestration and sensitivity layer

Project ENERGY-025 · Phase P20 · 2026-11-25 · engine: GNU Octave 8.4.0 (MATLAB NOT RUN)

Every number below was produced by a logged run. Run folders are under `05_matlab/outputs/`; logs are in `06_tests/logs/`.

## 1. `main` reproduces the P19 engine chain (MA-04, V-20.02)

The four official `main` runs were compared with the P19 chain results (`outputs/test_runs/20261125_035209/chain_<case>.mat`). Both files were read with `scipy.io.loadmat`.

| Case | main run | LCOH Towler [INR/kWh_th] | LCOH LF_cal | FCI [INR] | E_ch [J] | W_el [J] | E-201 ΔP [Pa] | E-201 A [m²] | N₂ [t/yr] | max rel. dev. |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 20261125_050949_A_379e86d7 | 12.20127978 | 4.474685362 | 409 178 919.8 | 5.984776786e10 | 4.3705453e7 | 41 412.52 | 120.911 | 22.501 | 0 |
| B | 20261125_050949_B_ac4a08d5 | 8.006450104 | 5.398415321 | 259 765 418.4 | 5.869799443e10 | 2.10891618e8 | 27 884.40 | 73.744 | 1.287 | 0 |
| C | 20261125_052233_C_19f65f83 | 8.006485274 | 5.398450491 | 259 765 418.4 | 5.880212707e10 | 2.11107118e8 | 27 917.13 | 73.744 | 1.291 | 0 |
| D | 20261125_051307_D_71d347d0 | 4.919766332 | 2.185386407 | 162 571 001.5 | 5.880118676e10 | 3.0970322e7 | 25 736.91 | 120.911 | 0.0589 | 0 |

`main` is bit-identical to the P19 chain. All four runs report validation verdict PASS: A 60/60, B 64/64, C 64/64, D 56/56 checks. The E-201 fixed point changes by 0.0 Pa between passes in Case A. The run status is COMPLETE_WITH_WARNINGS because `property_models` always raises the concrete-cp extrapolation flag (U-10r). This is logged, not hidden.

The P15 preliminary KPIs (`03_calcs/CALC-15_prelim.json`) give the same anchor LCOH:

| Case | P15 | P20 |
|---|---|---|
| Base | 12.2013 | 12.2013 |
| Alt-1 | 8.0064 | 8.0065 |
| Alt-2 | 4.9198 | 4.9198 |

## 2. Surrogate evaluator: anchor identity and hand checks (TS-EV-01/02, V-20.03)

At the anchor, with no override, `sens.evaluate` returns the anchor's LCOH (Towler and LF_cal), electricity, heat loss and P-201 Δp to a relative error of 1e-12 (TS-EV-01). The FINAL plan files also show the same base LCOH for every 1-D sweep that contains the anchor value.

The hand checks below use plain arithmetic on the sweep CSV values (`<plan>/sweeps/S-08_*`, `S-09_*`, `S-12_*`):

| Check | Expected (hand) | Engine (A / B / D) |
|---|---|---|
| S-08: P_el(η = 0.45) / P_el(η = 0.60) = 0.60/0.45 | 1.333333 | 1.3333333336 / 1.3333333335 / 1.3333333337 |
| S-09: ΔLCOH for ELEC 5.20 → 7.80 = E_el,yr × 2.60 / DELIV | A 0.0145571146; B 0.0190957313; D 0.0101723885 | 0.0145571100 / 0.0190957310 / 0.0101723890 |
| S-12: LCOH(AVAIL 0.85) / LCOH(0.95) = 0.95/0.85, with TAC unchanged | 1.1176470588 | 1.1176470588 / 1.1176470589 / 1.1176470588 (TAC ratio 1.0) |
| S-14: FCI(LF 0.5) / FCI(LF 1.0) | < 0.5 is impossible: the storage media (C13) and part of the OSBL/commissioning terms are not scaled by LF | 0.547 / 0.761 / 0.597. Alt-1 is highest because the T66 inventory, bought at the Indian price, is a large share of its cost. |

## 3. Random-number generator and LHS (TS-RNG-01, TS-LHS-01, TS-M1-01, V-20.05)

- **Park–Miller generator (`sens.pm_rand`, multiplier 48271, modulus 2³¹ − 1).** From seed 1 the first draw is 48271/M and the second is 182605794/M. The 10 000th value is 399268537, which is the published minimal-standard check value (the C++ `minstd_rand` requirement).
- **LHS stratification.** Each column of `sens.lhs(50, 4, 20261122)` has exactly one point per stratum. The same seed reproduces the design, and a different seed changes it.
- **M-1 repeatability.** M-1 at N = 40 was run twice with the fixed seed and gave identical LCOH samples and PRCC matrices.

## 4. M-1 sample-size check (V-20.06)

The PRCC of LCOH at N = 1000 (seed 20261122) was compared with an independent design at N = 500 (seed 20261123). The table is from `tables/m1_convergence.csv` and an Octave read of `so_M_1.mat`.

| Case | max abs. ΔPRCC (all inputs) | max abs. ΔPRCC (abs. PRCC ≥ 0.5) | Worst input | Top-5 ranking N 1000 vs N 500 | Plan criterion 0.02 |
|---|---|---|---|---|---|
| Base | 0.087 | 0.087 | AVAIL −0.571 / −0.483 | identical: LF, OS, DISC, MAINT, DE | **FAIL** |
| Alt-1 | 0.132 | 0.132 | AVAIL −0.575 / −0.443 | identical: LF, OS, T66L, DISC, MAINT | **FAIL** |
| Alt-2 | 0.098 | 0.095 | mu_scale +0.039 / −0.059 | identical: LF, OS, DISC, MAINT, DE | **FAIL** |

The sampling standard error of a PRCC of about 0.55 is roughly (1 − ρ²)/√N, which is 0.03 at N = 500. The difference of two independent estimates therefore has an SE near 0.04, and the maximum over 20 inputs reaches 0.09–0.13.

The 0.02 criterion in the plan would need N of order 10⁴. The ranking of the dominant drivers, the P50 values (within 0.07 INR/kWh_th) and the case ranking are stable. The PRCC magnitudes are uncertain at about ±0.1. This is recorded as a FAIL against the plan criterion (OI-81), not re-labelled.

## 5. Tier-2: surrogate versus full-chain rerun (V-20.04)

The full chain was rerun with `sens.full_chain`, which applies the overrides through `sens.apply_overrides`, exactly as the surrogate does: two cycle passes, E-201 redesign, auxiliaries, utilities and economics.

- **Source.** `outputs/20261125_054758_sensitivity/tables/tier2_surrogate_check.csv`.
- **Tolerances.** LCOH 2 %, FCI 1 %, Q_loss 1 %, P_el 5 %, η_rt 1 %.

| Point | LCOH sur / full (rel) | FCI rel | Q_loss rel | P_el rel | η_rt rel | Status |
|---|---|---|---|---|---|---|
| A t_ins 0.20 m | 12.1786 / 12.1847 (−0.05 %) | −0.04 % | 0 | +1.47 % | +0.04 % | PASS |
| A t_ins 0.45 m | 12.2239 / 12.2233 (+0.01 %) | 0 | 0 | +0.17 % | −0.02 % | PASS |
| A T_hot 200 °C | 13.5767 / 13.9514 (**−2.69 %**) | **−2.67 %** | 0 | **+10.8 %** | −0.15 % | **FAIL** |
| A η_pump 0.45 | 12.2314 / 12.2022 (+0.24 %) | +0.23 % | 0 | 0.00 % | 0 | PASS |
| B t_ins 0.20 m | 7.9904 / 7.9925 (−0.03 %) | −0.02 % | 0 | +0.01 % | 0.00 % | PASS |
| D T_hot 290 °C | 5.0705 / 5.0451 (+0.50 %) | +0.51 % | 0 | −2.68 % | +0.10 % | PASS |

**Result: 5 of 6 points within tolerance.**

- **Failing point (A, T_hot 200 °C).** The surrogate keeps the E-201 geometry: area is scaled by duty/LMTD and the storage-side ΔP is held constant. The full chain redesigns E-201 for the new inlet temperature. That redesign adds about 1.25 crore INR of exchanger cost and lowers its ΔP, so pump power is 11 % lower. Away from the design window, the surrogate therefore under-states the Base LCOH by about 3 %. The direction of the S-02 conclusions does not change: the full chain gives an even higher LCOH at 200 °C than at the 210 °C anchor (DR-103).
- **η_pump point.** The +0.24 % comes from the full chain keeping the static P-201 motor and pump cost quantities (DR-95). The surrogate re-selects the motor (4 → 5.5 kW) and costs it.
- **Points not checkable.** Discharge power and duration points cannot be checked by the full chain. The cycle keeps the 8 h schedule and the design charge rate and leaves the water table (DR-99, OI-77).

## 6. Test runs

| Run | Set | Result | Note |
|---|---|---|---|
| 20261125_054845 | run_tests('all'), 144 tests | 136 PASS, 8 FAIL | All P17–P19 tests PASS except CT-09 (known control finding, OI-72). The 7 P20 failures were caused by MA-05 running before the anchor tests: restoring the path reloads property_models and breaks subfunction handles held by the cached run (DR-104). |
| 20261125_070338 / 070540 | TS-EV-01 alone; MA-05 alone | diagnostic | TS-EV-01 tolerance revised. LCOH 1e-9 because E_ch is re-summed from its terms. P-201 Δp 1e-6 because the network is re-solved with the final E-201 ΔP, a 2.3e-7 relative difference. |
| 20261125_071555 | run_tests('P20'), 47 tests | **47 PASS** | MA-05 moved last; layout L-01…L-06 for all 13 modules included. |

The full suite was not re-run after the reorder (about 1 h). Its P17–P19 part is unaffected by the change.
