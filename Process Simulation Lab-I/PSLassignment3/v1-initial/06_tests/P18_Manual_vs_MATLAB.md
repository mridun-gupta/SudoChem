# P18 — Manual / Phase 2 reference vs MATLAB (GNU Octave 8.4.0) comparison

Run: `05_matlab/outputs/test_runs/20261123_104751/` (copied to `06_tests/logs/20261123_104751_*.csv`). Platform: GNU Octave 8.4.0. **MATLAB: NOT RUN** (not available; user to repeat, Environment_Check §4).

Reference values are the frozen P16 benchmark (`06_tests/Benchmark_Cases/expected_outputs.csv`): CALC-07 hand calculation (E01) and the CALC-10 Python cycle model (all other rows). The equipment quantities (vessel geometry, heat-loss tables, line list, pump Δp) enter through the equipment-interface fixture `tests/fixtures/sz_case_*.json`, exported from the same Python chain; they are verified separately when `equipment_sizing.m` exists (P19). This table therefore verifies the five P18 modules **given identical equipment inputs**; it is not a validation against plant data.

Test summary of this run: **62 tests — 62 PASS, 0 FAIL, 0 NOT RUN**.

## 1. Benchmark rows (70 = 18 + 18 + 16 + 18)

| ID | Quantity | Reference | MATLAB (Octave) | Unit | Tolerance | |error| (rel.) | Status |
|---|---|---|---|---|---|---|---|
| A-E01 | Nominal stored energy | 18.41338039 | 18.41338039 | MWh_th | rel 0.002 | 3e-10 (1.63e-11) | PASS |
| A-E02 | Usable energy per cycle | 16 | 16 | MWh_th | rel 0.001 | 0 (0.00e+00) | PASS |
| A-E03 | Charge energy per cycle | 16.62438123 | 16.62437989 | MWh_th | rel 0.005 | 1.34e-06 (8.09e-08) | PASS |
| A-E04 | Discharged energy at storage boundary | 16.027271 | 16.02727096 | MWh_th | rel 0.005 | 4.43e-08 (2.76e-09) | PASS |
| A-E05 | Storage efficiency | 0.9640822586 | 0.9640823337 | – | abs 0.002 | 7.51e-08 (7.79e-08) | PASS |
| A-E06 | Round-trip efficiency | 0.9624418367 | 0.9624419142 | – | abs 0.002 | 7.75e-08 (8.06e-08) | PASS |
| A-E07 | Exergy efficiency (KPI) | 0.8764255985 | 0.8764256653 | – | abs 0.005 | 6.68e-08 (7.62e-08) | PASS |
| A-E08 | Exergy destruction per cycle | 676.8944011 | 676.8952286 | kWh | rel 0.01 | 0.000828 (1.22e-06) | PASS |
| A-E09 | Entropy generation per cycle | 8173.133805 | 8173.143797 | kJ/K | rel 0.01 | 0.00999 (1.22e-06) | PASS |
| A-E10 | Gouy–Stodola residual |Ex_D(balance) − T₀S_gen| / Ex_D | 2.827600406e-05 | 2.659718342e-05 | – | abs 0.001 | 1.68e-06 (5.94e-02) | PASS |
| A-R-eps_t | Mass closure residual eps_t | -1.564361561e-09 | -1.568267561e-09 | % (A§7.12) | abs 0.01 | 3.91e-12 (2.50e-03) | PASS |
| A-R-eps_o | Mass closure residual eps_o | -1.25758176e-09 | -1.260711103e-09 | % (A§7.12) | abs 0.01 | 3.13e-12 (2.49e-03) | PASS |
| A-R-eps_N2 | Mass closure residual eps_N2 | -2.625053357e-06 | -2.630801333e-06 | % (A§7.12) | abs 0.01 | 5.75e-09 (2.19e-03) | PASS |
| A-R-E_res_o | Energy residual E_res_o | -0.000255887875 | -0.0002564528402 | kWh per cycle | abs 16.6244 | 5.65e-07 (2.21e-03) | PASS |
| A-E11 | Pumping electricity per cycle | 12.14041077 | 12.14040579 | kWh_e | rel 0.02 | 4.98e-06 (4.10e-07) | PASS |
| A-E12 | Utilisation | 0.8689333333 | 0.8689333333 | – | abs 0.003 | 3.3e-11 (3.80e-11) | PASS |
| A-K-vE | Gross volume per usable MWh | 21.38146914 | 21.38146914 | m³/MWh | rel 0.003 | 2.7e-09 (1.26e-10) | PASS |
| A-K-epump | Specific pumping energy | 0.7587756729 | 0.758775362 | kWh_e/MWh_th | rel 0.02 | 3.11e-07 (4.10e-07) | PASS |
| B-E01 | Nominal stored energy | 24.12787775 | 24.12787775 | MWh_th | rel 0.002 | 2.1e-09 (8.70e-11) | PASS |
| B-E02 | Usable energy per cycle | 16 | 16 | MWh_th | rel 0.001 | 0 (0.00e+00) | PASS |
| B-E03 | Charge energy per cycle | 16.30500962 | 16.30500982 | MWh_th | rel 0.005 | 1.96e-07 (1.20e-08) | PASS |
| B-E04 | Discharged energy at storage boundary | 16.03330903 | 16.03330902 | MWh_th | rel 0.005 | 5.6e-09 (3.49e-10) | PASS |
| B-E05 | Storage efficiency | 0.9833363732 | 0.9833363613 | – | abs 0.002 | 1.19e-08 (1.21e-08) | PASS |
| B-E06 | Round-trip efficiency | 0.9812935024 | 0.9812934908 | – | abs 0.002 | 1.16e-08 (1.18e-08) | PASS |
| B-E07 | Exergy efficiency (KPI) | 0.7400335733 | 0.740033577 | – | abs 0.005 | 3.74e-09 (5.06e-09) | PASS |
| B-E08 | Exergy destruction per cycle | 1745.109747 | 1745.109718 | kWh | rel 0.01 | 2.89e-05 (1.65e-08) | PASS |
| B-E09 | Entropy generation per cycle | 21071.25638 | 21071.25603 | kJ/K | rel 0.01 | 0.00035 (1.66e-08) | PASS |
| B-E10 | Gouy–Stodola residual |Ex_D(balance) − T₀S_gen| / Ex_D | 0.0001232666529 | 0.000123267281 | – | abs 0.001 | 6.28e-10 (5.10e-06) | PASS |
| B-R-eps_t | Mass closure residual eps_t | 1.369478831e-14 | 1.235081412e-14 | % (A§7.12) | abs 0.01 | 1.34e-15 (9.81e-02) | PASS |
| B-R-eps_o | Mass closure residual eps_o | 2.114177761e-14 | -2.200636858e-15 | % (A§7.12) | abs 0.01 | 2.33e-14 (1.10e+00) | PASS |
| B-R-eps_N2 | Mass closure residual eps_N2 | 0 | 0 | % (A§7.12) | abs 0.01 | 0 (—) | PASS |
| B-R-E_res_o | Energy residual E_res_o | -1.098231845e-05 | -1.09830051e-05 | kWh per cycle | abs 16.305 | 6.87e-10 (6.25e-05) | PASS |
| B-E11 | Pumping electricity per cycle | 58.57867989 | 58.57868211 | kWh_e | rel 0.02 | 2.22e-06 (3.79e-08) | PASS |
| B-E12 | Utilisation | 0.6631333333 | 0.6631333333 | – | abs 0.003 | 3.3e-11 (4.98e-11) | PASS |
| B-K-vE | Gross volume per usable MWh | 22.05413273 | 22.05413273 | m³/MWh | rel 0.003 | 3.1e-09 (1.41e-10) | PASS |
| B-K-epump | Specific pumping energy | 3.661167493 | 3.661167632 | kWh_e/MWh_th | rel 0.02 | 1.39e-07 (3.79e-08) | PASS |
| C-E01 | Nominal stored energy | 24.12787775 | 24.12787775 | MWh_th | rel 0.002 | 2.1e-09 (8.70e-11) | PASS |
| C-E02 | Usable energy per cycle | 16 | 16 | MWh_th | rel 0.001 | 0 (0.00e+00) | PASS |
| C-E03 | Charge energy per cycle | 16.33393937 | 16.33393956 | MWh_th | rel 0.005 | 1.95e-07 (1.19e-08) | PASS |
| C-E04 | Discharged energy at storage boundary | 16.03605366 | 16.03605366 | MWh_th | rel 0.005 | 4.1e-09 (2.56e-10) | PASS |
| C-E05 | Storage efficiency | 0.9817627759 | 0.9817627641 | – | abs 0.002 | 1.18e-08 (1.20e-08) | PASS |
| C-E06 | Round-trip efficiency | 0.9795554908 | 0.9795554794 | – | abs 0.002 | 1.14e-08 (1.17e-08) | PASS |
| C-E07 | Exergy efficiency (KPI) | 0.7388910936 | 0.7388910986 | – | abs 0.005 | 4.97e-09 (6.73e-09) | PASS |
| C-E08 | Exergy destruction per cycle | 1790.728762 | 1790.728738 | kWh | rel 0.01 | 2.36e-05 (1.32e-08) | PASS |
| C-E09 | Entropy generation per cycle | 21622.08131 | 21622.08103 | kJ/K | rel 0.01 | 0.000283 (1.31e-08) | PASS |
| C-E10 | Gouy–Stodola residual |Ex_D(balance) − T₀S_gen| / Ex_D | 0.0001202587209 | 0.0001202592975 | – | abs 0.001 | 5.77e-10 (4.80e-06) | PASS |
| C-R-eps_t | Mass closure residual eps_t | 7.477097199e-15 | 6.083948363e-15 | % (A§7.12) | abs 0.01 | 1.39e-15 (1.86e-01) | PASS |
| C-R-eps_o | Mass closure residual eps_o | 5.440136622e-15 | 4.426518673e-15 | % (A§7.12) | abs 0.01 | 1.01e-15 (1.86e-01) | PASS |
| C-R-eps_N2 | Mass closure residual eps_N2 | 0 | 0 | % (A§7.12) | abs 0.01 | 0 (—) | PASS |
| C-R-E_res_o | Energy residual E_res_o | -1.080000559e-05 | -1.080071343e-05 | kWh per cycle | abs 16.3339 | 7.08e-10 (6.55e-05) | PASS |
| C-E11 | Pumping electricity per cycle | 58.63447587 | 58.63447771 | kWh_e | rel 0.02 | 1.84e-06 (3.13e-08) | PASS |
| C-E12 | Utilisation | 0.6631333333 | 0.6631333333 | – | abs 0.003 | 3.3e-11 (4.98e-11) | PASS |
| D-E01 | Nominal stored energy | 22.16271124 | 22.16271124 | MWh_th | rel 0.002 | 1.7e-09 (7.67e-11) | PASS |
| D-E02 | Usable energy per cycle | 16 | 16 | MWh_th | rel 0.001 | 0 (0.00e+00) | PASS |
| D-E03 | Charge energy per cycle | 16.33367431 | 16.33367431 | MWh_th | rel 0.005 | 3.3e-09 (2.02e-10) | PASS |
| D-E04 | Discharged energy at storage boundary | 16.03384793 | 16.03384793 | MWh_th | rel 0.005 | 2.7e-09 (1.68e-10) | PASS |
| D-E05 | Storage efficiency | 0.981643666 | 0.981643666 | – | abs 0.002 | 3.1e-11 (3.16e-11) | PASS |
| D-E06 | Round-trip efficiency | 0.9795713869 | 0.9795713869 | – | abs 0.002 | 1.5e-11 (1.53e-11) | PASS |
| D-E07 | Exergy efficiency (KPI) | 0.728406861 | 0.7284068663 | – | abs 0.005 | 5.29e-09 (7.27e-09) | PASS |
| D-E08 | Exergy destruction per cycle | 1853.87897 | 1853.878934 | kWh | rel 0.01 | 3.56e-05 (1.92e-08) | PASS |
| D-E09 | Entropy generation per cycle | 22384.58592 | 22384.58549 | kJ/K | rel 0.01 | 0.00043 (1.92e-08) | PASS |
| D-E10 | Gouy–Stodola residual |Ex_D(balance) − T₀S_gen| / Ex_D | 5.973343303e-08 | 5.973361195e-08 | – | abs 0.001 | 1.79e-13 (3.00e-06) | PASS |
| D-R-eps_t | Mass closure residual eps_t | -3.32480092e-15 | 1.273682843e-14 | % (A§7.12) | abs 0.01 | 1.61e-14 (4.83e+00) | PASS |
| D-R-eps_o | Mass closure residual eps_o | -2.360663765e-15 | -2.360168937e-15 | % (A§7.12) | abs 0.01 | 4.95e-19 (2.10e-04) | PASS |
| D-R-eps_N2 | Mass closure residual eps_N2 | 0 | 0 | % (A§7.12) | abs 0.01 | 0 (—) | PASS |
| D-R-E_res_o | Energy residual E_res_o | -2.771100786e-05 | -2.771165212e-05 | kWh per cycle | abs 16.3337 | 6.44e-10 (2.32e-05) | PASS |
| D-E11 | Pumping electricity per cycle | 8.601429224 | 8.601429385 | kWh_e | rel 0.02 | 1.61e-07 (1.87e-08) | PASS |
| D-E12 | Utilisation | 0.7219333333 | 0.7219333333 | – | abs 0.003 | 3.3e-11 (4.57e-11) | PASS |
| D-K-vE | Gross volume per usable MWh | 15.95747694 | 15.95747694 | m³/MWh | rel 0.003 | 3e-10 (1.88e-11) | PASS |
| D-K-epump | Specific pumping energy | 0.5375893265 | 0.5375893366 | kWh_e/MWh_th | rel 0.02 | 1.01e-08 (1.87e-08) | PASS |

**70/70 rows PASS.** Largest relative deviation among `rel` rows: 1.22e-06 (A-E09); the tolerances are 0.1–2 %. Residual-type rows (ε_m, energy residual, Gouy–Stodola residual) are compared on the absolute limit, as frozen.

**Why the agreement is not exact.** The Python reference interpolates water properties on 0.02 K fixed-pressure tables generated at run time; the MATLAB code interpolates the stored IAPWS-95 grid (0.2 K × Δp levels, `data/tables/water_liquid.csv`). The differences (≤ 1e-6 relative in the cycle totals) are of that size. The oil/composite tables use the same 0.02 K trapezoid integration as Python.

## 2. Independent hand checks (recomputed in this script, not by the MATLAB code)

| Check | Hand calculation | Hand value | MATLAB | Difference | Result |
|---|---|---|---|---|---|
| HC-1A E_nom | 2 MW × 8 h / [0.98 (0.9 − 0.02·16/24)] | 18.41338 | 18.41338 | 2.7e-12 | PASS (≤ 1e-09) |
| HC-1B E_nom | 2 MW × 8 h / [0.98 (0.69 − 0.02·16/24)] | 24.127878 | 24.127878 | 5.8e-13 | PASS (≤ 1e-09) |
| HC-1D E_nom | 2 MW × 8 h / [0.98 (0.75 − 0.02·16/24)] | 22.162711 | 22.162711 | 1.9e-12 | PASS (≤ 1e-09) |
| HC-2A E_use | Q_user × τ_dis = 2 MW × 8 h (user duty at S-302) | 16 | 16 | 0.0e+00 | PASS (≤ 1e-09) |
| HC-2B E_use | Q_user × τ_dis = 2 MW × 8 h (user duty at S-302) | 16 | 16 | 0.0e+00 | PASS (≤ 1e-09) |
| HC-2C E_use | Q_user × τ_dis = 2 MW × 8 h (user duty at S-302) | 16 | 16 | 0.0e+00 | PASS (≤ 1e-09) |
| HC-2D E_use | Q_user × τ_dis = 2 MW × 8 h (user duty at S-302) | 16 | 16 | 0.0e+00 | PASS (≤ 1e-09) |
| HC-3A η_st | E_dis / E_ch (from MATLAB E04, E03) | 0.96408233 | 0.96408233 | 2.9e-12 | PASS (≤ 1e-09) |
| HC-4A η_rt | E_use / E_ch (from MATLAB E02, E03) | 0.96244191 | 0.96244191 | 2.3e-12 | PASS (≤ 1e-09) |
| HC-5A S_gen | Ex_D / T₀ = E08 × 3600 / 298.15 | 8173.1438 | 8173.1438 | 9.8e-13 | PASS (≤ 1e-09) |
| HC-6A utilisation | E_use / E_nom (CALC-07) | 0.86893333 | 0.86893333 | 3.8e-13 | PASS (≤ 1e-09) |
| HC-3B η_st | E_dis / E_ch (from MATLAB E04, E03) | 0.98333636 | 0.98333636 | 1.7e-12 | PASS (≤ 1e-09) |
| HC-4B η_rt | E_use / E_ch (from MATLAB E02, E03) | 0.98129349 | 0.98129349 | 1.2e-12 | PASS (≤ 1e-09) |
| HC-5B S_gen | Ex_D / T₀ = E08 × 3600 / 298.15 | 21071.256 | 21071.256 | 3.7e-12 | PASS (≤ 1e-09) |
| HC-6B utilisation | E_use / E_nom (CALC-07) | 0.66313333 | 0.66313333 | 5.0e-13 | PASS (≤ 1e-09) |
| HC-3C η_st | E_dis / E_ch (from MATLAB E04, E03) | 0.98176276 | 0.98176276 | 2.7e-12 | PASS (≤ 1e-09) |
| HC-4C η_rt | E_use / E_ch (from MATLAB E02, E03) | 0.97955548 | 0.97955548 | 1.4e-12 | PASS (≤ 1e-09) |
| HC-5C S_gen | Ex_D / T₀ = E08 × 3600 / 298.15 | 21622.081 | 21622.081 | 2.3e-12 | PASS (≤ 1e-09) |
| HC-6C utilisation | E_use / E_nom (CALC-07) | 0.66313333 | 0.66313333 | 5.0e-13 | PASS (≤ 1e-09) |
| HC-3D η_st | E_dis / E_ch (from MATLAB E04, E03) | 0.98164367 | 0.98164367 | 2.2e-12 | PASS (≤ 1e-09) |
| HC-4D η_rt | E_use / E_ch (from MATLAB E02, E03) | 0.97957139 | 0.97957139 | 4.5e-13 | PASS (≤ 1e-09) |
| HC-5D S_gen | Ex_D / T₀ = E08 × 3600 / 298.15 | 22384.585 | 22384.585 | 1.3e-12 | PASS (≤ 1e-09) |
| HC-6D utilisation | E_use / E_nom (CALC-07) | 0.72193333 | 0.72193333 | 4.6e-13 | PASS (≤ 1e-09) |
| HC-7 Base E_nom = M_act Δh | M_act 250.661 t × Δh(150→210 °C, 23.196 bar) (CoolProp) / 3.6e9 | 18.41338 | 18.41338 | 2.7e-12 | PASS (≤ 1e-06) |
| HC-8 Base v_E | V_gross / 16 MWh (CALC-07) | 21.381469 | 21.381469 | 6.5e-13 | PASS (≤ 1e-09) |
| HC-9 Base e_pump | W_el / 16 MWh | 0.75877536 | 0.75877536 | 2.0e-12 | PASS (≤ 1e-09) |

HC-3…HC-6 and HC-9 check the internal arithmetic of the outputs; HC-1, HC-2, HC-7 and HC-8 are independent recomputations from the design basis and CALC-07.

## 3. What this does not show

- MATLAB execution: **NOT RUN**. All results above are from GNU Octave 8.4.0.
- Equipment quantities are taken from the Python CALC-07/08/09/11 chain (fixture). `equipment_sizing.m` (P19) must reproduce them; the regression is then rerun with MATLAB-computed equipment.
- Agreement with the Python model is verification (same equations solved), not validation (A§21; Validation_Plan.md). The two-zone idealisation and assumed f_use remain open (OI-31, OI-36).
