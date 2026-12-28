# CALC-15 — Scenario comparison, sensitivity plan, optimisation formulation (ENERGY-025)

| Item | Value |
|---|---|
| Prompt | P15 |
| Version | v1.0 (draft) |
| Date | 2026-11-22 |
| Status | Plan complete; **preliminary** OAT/LHS runs from the Python check tools. All numbers in §5 are labelled **PRELIMINARY** — the final sensitivity and optimisation results come from MATLAB `sensitivity_optimisation.m` in P20. |
| Inputs | CALC-07 … CALC-14 result files, `KPI_Definitions.md`, `Uncertainty.csv`, `calc14_model.py`, `HANDOFF_P14.md` |
| Scripts | `03_calcs/calc15_prelim.py` (runs) → `CALC-15_prelim.json`, `figures/P15_*.png`; `03_calcs/calc15_md.py` (this document) |
| Decisions carried in | D-13.1…D-13.4 and D-14.1…D-14.4 were not answered; defaults applied (both location factors carried, C_feed = 0, taxes excluded, OS = 0.1) |

## 1. Objective and design basis

Compare the base case and two alternatives on one KPI set with identical boundaries. Specify the sensitivity studies (≥ 6 parameters, one-at-a-time plus at least one multivariable method). Formulate the constrained optimisation. Propose an operating window with the binding constraint for each limit.

Common basis for all three cases (unchanged from P02/P03): 2 MW_th × 8 h = 16 MWh_th usable per day delivered to the user HTHW loop at ≥ 180 °C (15 bar(a), return 140 °C); site Jodhpur; 300 cycles/yr; availability 0.95; dead state 298.15 K / 101.325 kPa. Boundary: charge interface S-101 to discharge interface S-302, plus the storage utilities (N₂, make-up, tracing, foundation cooling, controls). The heat source and the user loop are outside the boundary.

## 2. KPI comparison (identical boundary and assumptions)

All values are read from the CALC-07…CALC-14 result files by `calc15_prelim.py`; none are retyped. Cost lines use the Towler location factor 1.02 (column "LF 1.02") and the Indian-market-calibrated factor 0.299 (column "LF_cal"), as decided in D-14.1.

| KPI | Unit | Base (TK-101A–D) | Alt-1 (TK-201) | Alt-2 (TES-301A–D) |
|---|---|---|---|---|
| Storage concept |  | Pressurised water, 23.2 bar(a) N₂ cushion | T66 + quartzite/sand thermocline, atmospheric | Concrete modules + T66 tube registers |
| Temperature window |  | 150 → 210 °C | 160 → 300 °C | 160 → 300 °C |
| Design pressure / temperature |  | 25 bar(g) / 230 °C | +7.5/−0.5 kPa(g) / 330 °C | +7.5/−0.5 kPa(g) / 330 °C (tank); 10 bar(g) registers |
| Nominal stored energy E_nom | MWh_th | 18.41 | 24.13 | 22.16 |
| Usable energy E_use | MWh_th | 16.00 | 16.00 | 16.00 |
| Utilisation f_use = E_use/E_nom | – | 0.869 | 0.663 | 0.722 |
| Charge energy E_ch (design cycle) | MWh_th | 16.62 | 16.31 | 16.33 |
| Storage efficiency η_st | – | 0.964 | 0.983 | 0.982 |
| Round-trip efficiency η_rt | – | 0.962 | 0.981 | 0.980 |
| Exergy efficiency η_ex | – | 0.876 | 0.740 | 0.728 |
| Exergy destruction per cycle Ex_D | kWh | 677 | 1,745 | 1,854 |
| Standing heat loss (27 °C ambient) | kW | 14.87 | 11.53 | 10.14 |
| Loss fraction f_loss | % E_nom/day | 1.94 | 1.15 | 1.10 |
| Annual thermal loss | MWh_th/yr | 172.3 | 117.9 | 113.3 |
| Max surface temperature at 46 °C ambient | °C | 48.1 | 49.5 | 48.8 |
| Soil interface temperature (no cooling) | °C | n/a (vessels on saddles/skirts) | 118.7 | 128.9 |
| Discharge-circuit ΔP (normal, incl. static; CALC-11 HX-D ΔP) | kPa | 91.5 | 60.9 | 77.1 |
| Of which friction + equipment | kPa | 87.9 | 57.0 | 75.6 |
| Pump electrical input, normal (all TES pumps) | kW | 1.42 | 7.63 | 0.98 |
| Pumping energy per cycle | kWh_e | 12.1 | 58.6 | 8.6 |
| Specific pumping energy e_pump | kWh_e/MWh_th | 0.76 | 3.66 | 0.54 |
| Minimum NPSH margin (NPSHa − NPSHr) | m | 199.3 | 7.3 | 11.0 |
| Gross storage volume V_gross | m³ | 342 | 353 | 255 |
| Volume per usable MWh v_E | m³/MWh | 21.4 | 22.1 | 16.0 |
| Plot area (storage block) | m² | 147 | 121 | 78 |
| Electricity (all TES loads) | MWh_e/yr | 25.5 | 33.5 | 17.8 |
| N₂ consumption | t/yr | 22.50 | 1.29 | 0.06 |
| DM water | t/yr | 77.3 | 0.0 | 0.0 |
| Grid CO₂ (0.675 t/MWh) | t/yr | 17.2 | 22.6 | 12.0 |
| FCI, LF 1.02 | ₹ Cr | 40.92 | 25.98 | 16.26 |
| FCI, LF_cal 0.299 | ₹ Cr | 14.66 | 17.11 | 6.96 |
| Specific CAPEX (LF 1.02) | ₹/kWh_th usable | 25,574 | 16,235 | 10,161 |
| OPEX (LF 1.02) | ₹ lakh/yr | 105.6 | 78.9 | 45.2 |
| LCOH (storage adder), LF 1.02 | ₹/kWh_th | 12.20 | 8.01 | 4.92 |
| LCOH, LF_cal 0.299 | ₹/kWh_th | 4.47 | 5.40 | 2.19 |
| Availability (target) | – | 0.95 | 0.95 | 0.95 |

Sources: CALC-07 (E_nom, V), CALC-08 (losses, surfaces, soil), CALC-09/CALC-11 (ΔP with the computed HX-D ΔP, pumps, NPSH), CALC-10 (rerun in P16, INC-01) (E_ch, η, Ex_D, W_el), CALC-13 (utilities, CO₂), CALC-14 (cost). Plot area is the storage block footprint with 1.5 m access (A-057; Alt-1 11 × 11 m ring footprint; Alt-2 13 × 6 m module block) and is [ASSUMED-ILLUSTRATIVE].

### 2.1 Trade-offs

1. **Energy and efficiency.** All three deliver the same 16 MWh_th at ≥ 180 °C. The base has the lowest energy efficiency (η_rt 0.962) because its four steel vessels lose 1.94 %/day, but the **highest exergy efficiency** (η_ex 0.876 vs 0.740/0.728). The Alt cases store heat at 300 °C and deliver it at 180 °C: the 120 K degradation through HX-D destroys 1,745–1,854 kWh of exergy per cycle, 2.6–2.7 × the base. If the heat source can supply 210 °C, the base window is the thermodynamically better match to a 180 °C user; this is the main technical argument for the base.
2. **Utilisation.** f_use is 0.87 for the base but 0.66 (Alt-1) and 0.72 (Alt-2): the thermocline degradation band and the concrete-module discharge cut-off at the 180 °C delivered limit leave a third of the nominal energy unused. E_nom/E_use is therefore 1.51 (Alt-1) and 1.39 (Alt-2) against 1.15 for the base: the Alt cases install 20–31 % more nominal capacity than the base for the same duty.
3. **Hydraulics.** Discharge ΔP is similar (61–91 kPa) because every circuit was sized to the same velocity limits. Alt-1 adds the charge-return pump P-101 lifting oil through the packed bed and back to the source (455 kPa normal), so its pumping energy per cycle is 4.8–6.8 × the others (58.6 vs 12.1/8.6 kWh_e). Pumping is still < 0.4 % of delivered heat in all cases. Alt-1 also has the thinnest NPSH margin (7.3 m above the required 4.0 m on P-201, with NPSH3 assumed at 3 m, A-097), which becomes a hard constraint in turndown and cold restart.
4. **Pressure classification.** The base is a set of pressure vessels (25 bar(g)/230 °C): heavy shells (37.5 mm), N₂ cushion, PSVs, inspection under the Indian pressure-vessel regime (VERIFY, RC list). The Alt cases are atmospheric tanks with a +7.5/−0.5 kPa(g) blanket; their pressure duty sits in the Alt-2 tube registers (10 bar(g)). This is why the base costs most and needs the most N₂ (22.5 t/yr).
5. **Cost.** At LF 1.02 the ranking is Alt-2 < Alt-1 < Base (LCOH 4.92/8.01/12.20 ₹/kWh_th). At the market-calibrated LF 0.299 Base and Alt-1 swap places (4.47 vs 5.40) because the base cost is dominated by fabricated pressure vessels (the item the calibration corrects) while Alt-1 is dominated by T66 oil, which is priced from Indian listings already. Alt-2 is cheapest under both factors. The preliminary LHS (§5.4) confirms Alt-2 ranks first in 100 % of 500 samples; Base beats Alt-1 in 19 %.
6. **Materials and safety.** Alt-1/Alt-2 carry ≈ 99 t / 6.3 m³ of combustible T66 above its flash point (HZ-11, fire), need oil tracing above 20 °C and active foundation cooling (soil interface 119/129 °C without cooling vs the 90 °C criterion, A-077). The base has stored-energy and flashing hazards (HZ-01/HZ-03) but uses a non-flammable medium. Alt-2 is the least mature at this scale in India (thermal-concrete TES has pilot-scale references only; SRC list in CALC-07) — a technology-maturity risk that the cost KPI does not capture (R-07 concrete degradation; new R-32 maturity).
7. **Footprint.** Alt-2 has the smallest gross volume and plot area; the base needs about 1.9 × the plot of Alt-2 because four 3.2 m vessels need individual access.

**Reading of the comparison.** No case dominates. Alt-2 is cheapest and most compact but least mature and exergetically weakest. The base is the best thermodynamic match to a 180 °C user and uses the safest medium, but is the most expensive under the Towler factor. Alt-1 is the intermediate case with the largest pumping and fire-safety burden. The base remains the reference design for the MATLAB model (P03 selection). The cost ranking is decided by the location factor, which no further desk work can settle (OI-54: Indian fabricator budget prices).

## 3. Sensitivity plan

The full 10-item record (Project Instructions §16) for every study is in `03_calcs/Sensitivity_Plan.csv`. The table below is the summary. Studies S-04, S-05 and S-07 were run in preliminary form (§5). The remaining studies are specified for `sensitivity_optimisation.m` (P20).

Assignment §18 candidate parameters are covered as follows: throughput → S-01; feed composition → S-06 (medium property/degradation, adapted TI-03); temperature → S-02, S-07; pressure → S-15 (base cushion set point); residence time → S-03 (storage duration/holding time); recovery/yield → S-16 (η_rt via return temperature and cut-off); utility prices → S-09; downtime → S-12; efficiency → S-08; control set points → S-15, S-16.

| ID | Parameter | Cases | Base value | Range | Step / sampling | Status |
|---|---|---|---|---|---|---|
| S-01 | Rated thermal power (throughput) | All | 2.0 MW_th | 1.0–4.0 MW_th | 0.25 MW step (13 points); storage duration fixed 8 h | PLAN (P20) |
| S-02 | Storage temperature window ΔT = T_hot − T_cold | All | Base 150→210 °C; Alt 160→300 °C | Base T_hot 190–215 °C, T_cold 145–160 °C; Alt T_hot 260–320 °C, T_cold 150–180 °C | 5 K grid (2-D) | PLAN (P20) |
| S-03 | Storage duration (residence time) | All | 8 h | 4–12 h | 1 h step (9 points) | PLAN (P20) |
| S-04 | Insulation thickness | All | Base 0.325 m; Alt-1 0.375 m; Alt-2 0.400 m | 0.10–0.60 m | 0.025 m step (21 points) | PRELIMINARY RUN (Python); final P20 |
| S-05 | Pipe diameter (discharge circuit) | Base, Alt-2 (Alt-1 in P20) | Suction NPS 5 (L-202), discharge NPS 3 (L-201/L-203) | NPS 2–6 | Discrete: 2, 2.5, 3, 4, 5, 6 | PRELIMINARY RUN (Python); final P20 |
| S-06 | Medium property uncertainty (feed composition / degradation) | All | Correlations SRC-03 (T66), IAPWS (water), concrete/quartzite SRC list | T66 μ × 0.8–1.5 (degradation raises viscosity); cp ± 3 %; ρ ± 2 %; filler porosity 0.20–0.30; concrete k 1.0–1.6 W/m·K | OAT at the range ends + LHS (§4) | PLAN (P20) |
| S-07 | Ambient temperature and wind | All | 27 °C, 5 m/s | Ambient 2–46 °C (site record DBP-27…29); wind 0–10 m/s | 4 K × 6 wind values (OAT); 2-D surface in P20 | PRELIMINARY RUN (Python); final P20 |
| S-08 | Pump efficiency | All | η_pump 0.60 (A-094) | 0.45–0.75 | 0.05 step (7 points) | PLAN (P20) |
| S-09 | Electricity tariff (utility price) | All | ₹6.50/kWh (SRC-23) | ₹5.20–7.80/kWh (±20 %, U-17) and a stress case ₹10/kWh | ₹0.65 step | PLAN (P20) |
| S-10 | Storage-medium price | Alt-1, Alt-2 (T66); Base (DM water); Alt-2 (concrete premium) | T66 ₹850/L; concrete premium × 1.5 | T66 ₹650–1,050/L (SRC-67); premium 1.2–2.0 | Range ends + 5 interior points | PLAN (P20); in preliminary LHS |
| S-11 | Vessel aspect ratio H/D (and vessel count) | Base (H/D, N); Alt-1 (H/D) | Base D 3.2 m, H/D 3.49, N = 4; Alt-1 H/D 1.04 | Base H/D 2.5–4.5 (A-057), N 2–6; Alt-1 H/D 0.8–1.6 | Base: D in 0.1 m steps, N integer; Alt-1: 0.1 steps | PLAN (P20) |
| S-12 | Downtime / availability | All | 0.95 (A-015) | 0.85–0.98 | 0.01 step | PLAN (P20); in preliminary LHS |
| S-13 | Storage-side flow / turndown | All | r = 1.0 (base 7.72 kg/s discharge) | r = 0.30–1.25 | 0.05 step | PLAN (P20) |
| S-14 | Location factor (cost basis) | All | 1.02 and 0.299 (D-14.1) | 0.30–1.02 | 0.05 step | PLAN (P20); in preliminary LHS |
| S-15 | Base N₂ cushion pressure set point (pressure / control set point) | Base | 23.2 bar(a) | 21.5–24.0 bar(a) | 0.25 bar step | PLAN (P20) |
| S-16 | Return temperature and discharge cut-off set point (recovery/yield) | All | Return 140 °C; TAL-302 180 °C; T_cold 150/160 °C | User return 130–150 °C; cut-off 175–185 °C | 5 K step | PLAN (P20) |

## 4. Multivariable methods (specification for `sensitivity_optimisation.m`)

**M-1 Latin-hypercube Monte Carlo with partial rank correlation (PRCC).**
- Sample size N = 1 000 (P20). The preliminary run here used N = 500 on the cost model only. Random seed **20261122** (MATLAB `rng(20261122, "twister")`; Python `numpy.random.default_rng(20261122)` — the two generators give different streams, so P20 compares distributions and PRCC values, not individual samples).
- Sampling: one sample per equal-probability stratum for each input, random pairing (no correlation control). Uniform distributions on the ranges in `Uncertainty.csv` unless stated (technical inputs: U-21, U-23, U-25, U-26, U-32, U-33, U-47…U-50); triangular where the register gives a most-likely value.
- Inputs (P20): cost drivers LF, T66L, CEPCI26, OS, DE, X, MAINT, DISC, AVAIL, ELEC, PK601, CONCHT, INSMAT, PIPEM; technical inputs μ_T66 scale (0.8–1.5), cp scale (0.97–1.03), k_ins scale (0.9–1.2), K-factor scale (0.75–1.5, U-14), ambient (2–46 °C), wind (0–10 m/s), η_pump (0.45–0.75), HX-D ΔP (0.3–0.8 bar), filler porosity (0.20–0.30).
- Outputs: LCOH, FCI, OPEX, η_rt, η_ex, Q_loss, ΔP per circuit, P_el, NPSH margin, constraint flags.
- Statistics: P5/P50/P95 per output; PRCC with rank-transformed inputs; probability of each case ranking first; fraction of samples violating each constraint. Convergence check: PRCC change < 0.02 between N = 500 and N = 1 000.
- Limitation: PRCC measures monotonic association after removing the other inputs. With a nearly deterministic model it returns values close to ±1 for any input with a monotonic effect. It ranks drivers; it is not a variance share. If a variance decomposition is required, a Sobol analysis is the follow-up (N ≈ 10 000; not planned).

**M-2 Two-dimensional response surfaces (full-factorial grids).**
- RS-1 insulation thickness (0.10–0.60 m, 0.025 m) × ambient (2–46 °C, 4 K): outputs Q_loss and Ts_max, with CON-09/CON-10 contours.
- RS-2 pipe size (NPS 2–6) × flow ratio (0.30–1.25, 0.05): outputs ΔP, v, NPSHa, P_el, with CON-06…CON-08 contours.
- RS-3 T_hot × T_cold (S-02 grid): outputs LCOH, V_gross, η_ex, with CON-04/05/11/12 shading.

## 5. PRELIMINARY one-at-a-time results (Python check tools)

> **PRELIMINARY.** These runs reuse the CALC-08 and CALC-09 engine functions and the CALC-14 cost model unchanged (`calc15_prelim.py` loads their function definitions). They confirm trends and constraint behaviour only. Final results come from MATLAB in P20 and must reproduce these to the tolerances frozen in P16.

### 5.1 S-04 insulation thickness

Cost basis: CALC-14 bottom-up rates (mineral wool ₹7,500/m³ + Al cladding ₹1,100/m²), multiplied by the CALC-14 indirect chain FCI/ISBL = 1.57 (offsites, D&E, contingency, commissioning), annualised with CRF 0.1102. Lost heat valued at ₹0 (CALC-14 base, C_feed = 0) and ₹4/kWh_th (A-080, high case). Volume uses the same outer-area × thickness approximation as CALC-08.

| Case | t_PP (surface ≤ 60 °C) | t_loss (≤ 2 %/day) | Minimum feasible | Optimum, lost heat ₹0 | Optimum, lost heat ₹4 | Selected in CALC-08 | TAC at selected vs optimum (₹4) | TAC at selected vs optimum (₹0) |
|---|---|---|---|---|---|---|---|---|
| Base | 325 mm | 325 mm | 325 mm | 325 mm (binding: loss ≤ 2 %/day and surface ≤ 60 °C) | 375 mm | 325 mm | +1.0 % | +0.0 % |
| Alt-1 | 300 mm | 200 mm | 300 mm | 300 mm (binding: surface ≤ 60 °C) | 525 mm | 375 mm | +4.5 % | +18.8 % |
| Alt-2 | 300 mm | 200 mm | 300 mm | 300 mm (binding: surface ≤ 60 °C) | 575 mm | 400 mm | +5.6 % | +22.4 % |

![Insulation OAT](figures/P15_OAT_insulation.png)

**Interpretation.**
- The reproduced t_PP and t_loss equal the CALC-08 values exactly (V-15.02), so the engine reuse is faithful.
- **Base:** both constraints bind at 325 mm. The economic optimum at ₹4/kWh_th is 375 mm, but the TAC curve is flat: 325 mm costs only 1.0 % more. The CALC-08 selection stands.
- **Alt-1/Alt-2:** with no value on lost heat (the CALC-14 storage-adder basis) the optimum is the surface-temperature limit, 300 mm. With ₹4/kWh_th it moves to 525/575 mm. The CALC-08 selections (375/400 mm) were made with the older ₹25,000/m³ rate (DR-70) and sit between the two. They cost +18.8/+22.4 % in TAC at ₹0 and +4.5/+5.6 % at ₹4 relative to the respective optima.
- **Engineering implication.** The economic thickness for the Alt cases depends on what the heat is worth, which is a user decision (U-20/OI-11). In absolute terms the difference is small: thinning Alt-1/Alt-2 to 300 mm saves ₹0.28/0.28 lakh/yr of annualised insulation cost (< 0.5 % of OPEX) and adds 17.5/20.0 MWh_th/yr of loss. Default **D-15.1:** keep the CALC-08 thicknesses (375/400 mm) in the frozen benchmark. They are feasible, give more margin on the surface-temperature limit, and sit within 4.5–5.6 % of the optimum TAC at ₹4/kWh_th. Revisit if C_feed is fixed.
- **Limitation.** Insulation cost is linear in volume; real installations step in 25/50 mm layers and the cladding cost has a fixed part. The ₹4/kWh_th upper value is an assumption (A-080).

### 5.2 S-05 pipe diameter (P-201 discharge circuit)

Two sweeps: (a) every P-201 line at the same NPS, to show which segment sets the size; (b) suction L-202 fixed at its selected NPS 5 and only the discharge lines L-201/L-203 varied. Pump energy: 8 h/day × 300 d at normal flow; ₹6.50/kWh; pipe material Sch 40 ₹110/kg × installed multiplier 2.5 × indirect chain 1.57; CRF 0.1102.

| NPS (discharge lines) | Base ΔP (kPa) | Base P_el (kW) | Base v_max at 1.25 × (m/s) | Base TAC (₹/yr) | Alt-2 ΔP (kPa) | Alt-2 v_max (m/s) | Alt-2 TAC (₹/yr) | Feasible |
|---|---|---|---|---|---|---|---|---|
| 2 | 302.1 | 4.95 | 5.23 | 92,741 | 212.9 | 4.50 | 57,574 | no (v > 2.5 m/s) |
| 2.5 | 165.2 | 2.71 | 3.66 | 66,853 | 137.2 | 3.16 | 49,293 | no (v > 2.5 m/s) |
| 3 | 100.1 | 1.64 | 2.37 | 57,796 | 101.3 | 2.04 | 48,096 | yes |
| 4 | 74.3 | 1.22 | 1.38 | 64,846 | 87.2 | 1.19 | 56,499 | yes |
| 5 | 67.8 | 1.11 | 0.88 | 79,453 | 83.7 | 0.75 | 69,314 | yes |
| 6 | 65.8 | 1.08 | 0.61 | 97,460 | 82.6 | 0.52 | 84,521 | yes |

![Pipe OAT](figures/P15_OAT_pipe.png)

**Basis note (P16).** The sweep uses the CALC-09 engine, which carries the A-088 HX-D allowance of 0.5 bar. CALC-11 computed 41.4 kPa (base) and 25.7 kPa (Alt-2), so every point in the table is 8.6 kPa (base) and 24.3 kPa (Alt-2) lower on the consistent basis frozen in P16 (INC-01). The offset is independent of pipe size, so the optimum and the velocity constraints are unchanged.

**Interpretation.** In sweep (b) the unconstrained and the constrained optimum coincide at NPS 3 for both cases, which is the CALC-09 selection. At NPS 3 the script reproduces the CALC-09 normal ΔP exactly (100.053 kPa base, 101.347 kPa Alt-2; V-15.01). NPS 2.5 is cheaper to buy but fails the 2.5 m/s velocity limit at 1.25 × flow. Sweep (a) shows the suction line is the governing segment: at a uniform size the 1.0 m/s suction limit forces NPS 5 everywhere, which costs 1.46 × the mixed selection. **Binding constraints:** suction velocity (L-202 NPS 5) and discharge velocity at 1.25 × flow (L-201/L-203 NPS 3). Because pumping is cheap at this scale, the cost minimum is driven by pipe capital; a higher tariff or longer runs would shift it towards NPS 4. Limitation: line lengths are the Line_List values, which differ from the CALC-10/13 totals (DR-71, reconciled in P16).

### 5.3 S-07 ambient temperature and wind

| Case | Q_loss at 2 °C (kW) | at 46 °C (kW) | Change 2→46 °C | Q_loss at 1 m/s | at 10 m/s | Change | Ts_max at 46 °C (wind 5 m/s, DBP-30) |
|---|---|---|---|---|---|---|---|
| Base | 16.15 | 13.78 | -14.7 % | 14.69 | 14.92 | +1.6 % | 48.1 °C |
| Alt-1 | 12.03 | 11.10 | -7.8 % | 11.42 | 11.56 | +1.2 % | 49.5 °C |
| Alt-2 | 10.56 | 9.79 | -7.2 % | 10.05 | 10.16 | +1.1 % | 48.8 °C |

![Ambient OAT](figures/P15_OAT_ambient.png)

**Interpretation.** Heat loss changes by 7–15 % over the full ambient range and by < 2 % with wind, because the insulation resistance dominates the outside film. Ambient matters through the surface temperature, which rises almost one-for-one with ambient; calm conditions are the governing case for personnel protection (S-04). The loss constraint is defined at mean ambient (DBP-24). At the design-minimum ambient (2 °C) the loss rises by 4 % (Alt cases) to 9 % (base): the Alt cases stay below 2 %/day (≈ 1.2 %/day), but **the base reaches ≈ 2.1 %/day** on the coldest days. This is acceptable under the DBP-24 definition but is recorded as OI-58 (decide whether the 2 %/day target applies at mean or minimum ambient; meeting it at 2 °C would need ≈ 350 mm on the base). Limitation: no solar gain on the cladding (would raise surface temperature in summer afternoons); no rain/wet-insulation case (R-list).

### 5.4 Multivariable M-1 on the cost model (preliminary, N = 500)

Seed 20261122; 14 cost drivers sampled uniformly between their CALC-14 low and high values (LF between the calibrated 0.299 and 1.02).

| Case | LCOH P5 | P50 | P95 (₹/kWh_th) | Probability of lowest LCOH |
|---|---|---|---|---|
| Base | 5.41 | 9.65 | 14.54 | 0 % |
| Alt-1 | 5.62 | 7.69 | 10.33 | 0 % |
| Alt-2 | 2.55 | 4.10 | 5.98 | 100 % |

Base beats Alt-1 in 18.8 % of samples.

![PRCC](figures/P15_LHS_PRCC.png)

**Interpretation.** Location factor, offsites, discount rate, maintenance fraction, D&E and contingency drive LCOH for every case; availability acts in the opposite direction. The T66 price is a top driver only for Alt-1 (99 t of oil). Electricity, pipe and insulation rates have almost no leverage. The ranking result (Alt-2 first in every sample) holds because Alt-2 is cheaper on every major line and the common factors move all cases together; it does not include technical risk or maturity (R-07, R-32). As noted in §4, the PRCC magnitudes overstate certainty for a near-deterministic model; read them as an ordering.

## 6. Optimisation formulation

**Problem.** For each case k ∈ {Base, Alt-1, Alt-2}, minimise the levelised cost of delivered heat subject to delivering the duty and all technical constraints:

minimise LCOH_k(x) = [FCI_k(x)·CRF + OPEX_k(x)] / [E_use·N_cyc·A·1 000]   (EQ-C10)

subject to E_use(x) ≥ 16.0 MWh_th per cycle at T_S302 ≥ 180 °C, and CON-01…CON-16 below. A secondary objective (reported, not optimised) is exergy destruction Ex_D; the Pareto front LCOH vs Ex_D is plotted for the base and Alt-1.

**Decision variables.**

| Variable | Symbol | Type | Bounds | Cases |
|---|---|---|---|---|
| Pipe size per circuit/segment | NPS_j | discrete | NPS 2, 2.5, 3, 4, 5, 6, 8 | All |
| Insulation thickness | t_ins | continuous (rounded to 25 mm) | 0.10–0.60 m | All |
| Vessel diameter / count | D, N | continuous / integer | D 2.5–4.0 m; N 2–6 | Base |
| Bed aspect ratio | H/D | continuous | 0.8–1.6 | Alt-1 |
| Module count / tube pitch | N_mod, s | integer / continuous | 3–6; 60–100 mm | Alt-2 |
| Hot temperature | T_hot | continuous | Base 190–215 °C; Alt 260–320 °C | All |
| Cold temperature | T_cold | continuous | Base 145–160 °C; Alt 150–180 °C | All |
| Cushion pressure | p_N2 | continuous | 21.5–24.0 bar(a) | Base |
| Design storage-side flow | ṁ | continuous | 0.8–1.25 × minimum duty flow | All |

**Constraints** (all hard; a candidate violating any is rejected, never reported as an optimum).

| ID | Constraint | Expression | Basis | Evaluated in |
|---|---|---|---|---|
| CON-01 | Usable energy | E_use ≥ 16.0 MWh_th | DBP-03/04 | CALC-07/10 |
| CON-02 | Fill fraction (base) | 0.05 ullage at all-hot: φ_max ≤ 0.95; φ_min ≥ 0.85 + 3 % margin to LAL | A-053; alarm register | CALC-07 |
| CON-03 | Fill / oil level (Alt) | Alt-1 ullage ≥ 0.5 m; Alt-2 TK-302 swing within 10–90 % | A-053 | CALC-07 |
| CON-04 | Subcooling (base) | T_sat(p_N2) − T_hot ≥ 10 K at normal pressure; ≥ 0 K at PALL 21.0 bar(a) | A-053 | CALC-07/10 |
| CON-05 | Medium upper temperature (Alt) | T_hot ≤ 330 °C design; bulk ≤ 345 °C and film ≤ 375 °C limits of T66 with margin | SRC-03 | CALC-07 |
| CON-06 | Suction velocity | v ≤ 1.0 m/s at 1.25 × flow | VLIM, A-087 | CALC-09 |
| CON-07 | Discharge velocity | v ≤ 2.5 m/s at 1.25 × flow (≥ 0.3 m/s at minimum flow for oil, to limit fouling — advisory) | VLIM | CALC-09 |
| CON-08 | NPSH | NPSHa − NPSHr ≥ 1.0 m in all cases incl. cold restart (60 °C oil); submergence above vortex limit | A-097 | CALC-09 |
| CON-09 | Personnel protection | Outer surface ≤ 60 °C at 49 °C calm | SRC-47 | CALC-08 |
| CON-10 | Standing loss | ≤ 2 % of E_nom per day at mean ambient (checked also at 2 °C) | DBP-24 | CALC-08 |
| CON-11 | Delivered temperature (quality) | T_S302 ≥ 180 °C over the whole discharge at r = 0.30…1.25 | DBP-12; TAL-302 | CALC-11 |
| CON-12 | Cold-end approach | T_cold ≥ T_return + 10 K | DBP-12 | CALC-11 |
| CON-13 | Freeze / pumpability | Oil ≥ 20 °C everywhere (pumpability 11 °C + 9 K); water dead legs ≥ 5 °C | A-084, A-085 | CALC-08 |
| CON-14 | Foundation | Soil/foundation interface ≤ 75 °C with cooling (D-13.3); never > 90 °C | A-077 | CALC-08/13 |
| CON-15 | Equipment limits | D ≤ 4.0 m, H ≤ 18 m (base); bearing ≤ allowable (Alt-1); motor ≤ installed rating; HX-D ΔP ≤ 0.5 bar storage side | A-057, A-070, A-088 | CALC-07/09/11 |
| CON-16 | Pressure limits | Base PAHH 24.5 bar(a) ≤ PSV set − 1.5 bar; Alt blanket within +7.5/−0.5 kPa(g) | Alarm register | CALC-07/12 |

**Method.**
1. Enumerate the discrete variables (NPS per segment, N, N_mod) — the space is small (< 10⁴ combinations per case).
2. For each discrete combination, solve the continuous sub-problem with `fmincon` (SQP, constraint tolerance 1e-6, optimality tolerance 1e-6, multiple starts from the grid) if the Optimization Toolbox is available; otherwise a bounded grid search at the S-02/S-04 step sizes followed by `fminsearch` on a penalty-free feasible subset (OI-17).
3. Report the optimum only if every constraint is satisfied, with the active (binding) constraints and their Lagrange multipliers or finite-difference shadow prices.
4. Check robustness: re-evaluate the optimum over the M-1 samples and report the probability of constraint violation.

**Preliminary evidence on the optimum.** S-04 and S-05 show that the current selections are at or near the constrained optimum and that the active constraints are the velocity limits, the surface-temperature limit and (base) the 2 %/day loss limit. No reported optimum violates a constraint.

## 7. Recommended operating window

See `00_admin/Operating_Window_Draft.md` for the full table with the binding constraint for each limit.

## 8. Limitations

- All runs in §5 are PRELIMINARY (Python check tools); MATLAB results (P20) are the deliverable.
- The cost model is a Class 4 screening estimate; the location factor dominates the ranking (DR-69).
- Heat-loss and hydraulic engines are the P08/P09 versions; Line_List lengths vs CALC-10/13 totals are not yet reconciled (DR-71, P16).
- No validation against plant data; trends only.
