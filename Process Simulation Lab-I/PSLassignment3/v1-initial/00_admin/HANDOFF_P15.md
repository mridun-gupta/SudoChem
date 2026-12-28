# HANDOFF P15 — Scenarios, sensitivity plan, optimisation formulation, operating window

| Item | Value |
|---|---|
| Prompt | P15 |
| Date | 2026-11-22 |
| Status | Complete (draft). Acceptance check 7/7 PASS (`00_admin/P15_acceptance_check.txt`). Preliminary runs are Python check tools only — **PRELIMINARY**; final results from MATLAB P20. |
| Decisions carried in | P14 decisions D-14.1…D-14.4 not answered → defaults applied (both location factors carried; C_feed = 0; taxes excluded; OS = 0.1). P13 defaults D-13.1…D-13.4 also still apply. |
| Next prompt | P16 — Phase 2 consistency audit and benchmark freeze (⛔ gate after P16) |

## 1. Deliverables

| File | Content |
|---|---|
| `03_calcs/CALC-15_Scenarios_Sensitivity_Plan.md` | KPI comparison (35 KPIs, identical boundary), trade-offs, sensitivity plan summary, multivariable methods M-1/M-2, preliminary OAT and LHS results, optimisation formulation (variables, LCOH objective, CON-01…CON-16, method) |
| `03_calcs/Sensitivity_Plan.csv` | 16 OAT studies (S-01…S-16) + M-1 + M-2, each with the 10 §16 items, run status and register references |
| `03_calcs/calc15_prelim.py` → `CALC-15_prelim.json` | Preliminary runs (reuses CALC-08/09 engine functions and `calc14_model.py` unchanged) |
| `03_calcs/figures/P15_OAT_insulation.png`, `P15_OAT_pipe.png`, `P15_OAT_ambient.png`, `P15_LHS_PRCC.png` | Preliminary plots, titled PRELIMINARY |
| `03_calcs/calc15_md.py` | Generates the md, CSV and operating window from the JSON (no retyped numbers) |
| `00_admin/Operating_Window_Draft.md` | Base and Alt windows: min/normal/max with binding constraint per edge; turndown band; 5 notes |
| `05_matlab/p15_registers.py` | Register updates, verification checks V-15.01…06, acceptance check |

## 2. Key results

**KPI comparison (LF 1.02 / LF_cal 0.299):**

| KPI | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| η_rt / η_ex | 0.962 / 0.876 | 0.981 / 0.740 | 0.980 / 0.728 |
| Ex_D per cycle (kWh) | 678 | 1 747 | 1 856 |
| f_use | 0.87 | 0.66 | 0.72 |
| Loss (%/day) | 1.94 | 1.15 | 1.10 |
| Pumping energy (kWh_e/cycle) | 13.3 | 61.3 | 11.3 |
| V_gross (m³) / plot (m²) | 342 / 147 | 353 / 121 | 255 / 78 |
| FCI (₹ Cr) | 40.9 / 14.7 | 26.0 / 17.1 | 16.3 / 7.0 |
| LCOH (₹/kWh_th) | 12.20 / 4.48 | 8.01 / 5.40 | 4.93 / 2.20 |

No case dominates. Alt-2 is cheapest and most compact but least mature and exergetically weakest. The base is the best thermodynamic match to a 180 °C user and uses the safest medium. The cost ranking between Base and Alt-1 depends on the location factor.

**PRELIMINARY OAT:**
- **Insulation (S-04).** The sweep reproduces the CALC-08 t_PP/t_loss exactly. The base optimum is constraint-bound at 325 mm. For the Alt cases the optimum is 300 mm (surface limit) at ₹0/kWh_th lost-heat value and 525/575 mm at ₹4. The selected 375/400 mm are kept (D-15.1); the TAC difference is < ₹0.3 lakh/yr. DR-70 closed.
- **Pipe size (S-05).** With the suction line fixed at NPS 5, NPS 3 is the constrained and unconstrained optimum for the discharge lines and reproduces the CALC-09 ΔP exactly (100.053 / 101.347 kPa). Binding constraints: suction velocity 1.0 m/s and discharge velocity 2.5 m/s at 1.25 × flow.
- **Ambient/wind (S-07).** Loss varies 7–15 % over 2–46 °C and < 2 % with wind. The base reaches ≈ 2.1 %/day at 2 °C (OI-58).

**PRELIMINARY LHS (N = 500, seed 20261122, cost model).** Median LCOH 9.65 / 7.70 / 4.12 ₹/kWh_th. Alt-2 is cheapest in 100 % of samples; Base beats Alt-1 in 18.8 %. Top PRCC drivers: LF, OS, DISC, MAINT (all cases); T66 price (Alt-1).

**Operating window (draft).**
- Base: T_hot 205–210 °C (subcooling-bound, T_sat 220.0 °C at 23.2 bar(a)), T_cold 150–160 °C, N₂ 22.4–24.0 bar(a), level 88.2–95 %.
- Alt cases: T_hot ≤ 300 °C continuous (T66 margin), oil ≥ 20 °C, blanket +1.0…+6.5 kPa(g), foundation ≤ 75 °C with cooling.
- All cases: storage-side flow 0.30–1.25 × design. The minimum is set by pump stable flow; the maximum by discharge velocity.

## 3. Issues found and logged
- **DR-73 / OI-59.** LAH-101 = 95 % equals the normal all-hot level. Propose 95.5 % (fix in P16).
- **DR-75 / OI-61.** FAL-201 = 2.3 kg/s is base-specific; the Alt 30 % flow is 1.89 kg/s (fix in P16).
- **DR-74.** DR-70 follow-up closed.
- **OI-58.** Is the 2 %/day loss target at mean or minimum ambient?
- **OI-57.** D-15.1, insulation thickness for the Alt cases.
- **R-32.** Alt-2 maturity risk.
- **R-33.** Constraint-edge optima.
- **R-34.** PRCC interpretation.
- **OI-60.** Thermal-concrete reference data.
- **DR-71** (Line_List vs CALC-10/13 pipe lengths) is still open and goes to the P16 audit.

## 4. Self-review corrections (logged in Change_Log)
1. The W·h → MWh conversion was wrong in the first insulation sweep; fixed.
2. The surface check first used 5 m/s wind instead of calm; fixed.
3. Added a discharge-only pipe sweep.
4. Text corrections on the ambient effect and the base loss at 2 °C; register cross-references corrected.

## 5. Register updates

| Register | Entries |
|---|---|
| Assumptions | A-162…A-167 |
| Uncertainty | U-47…U-50 |
| Risk | R-32…R-34 |
| Open_Issues | OI-57…OI-61 |
| Verification | V-15.01…V-15.06 PASS; V-15.07 NOT RUN (MATLAB) |
| Calc_Register | CALC-15.1…15.5 |
| Discrepancy | DR-73…DR-75 |
| RTM | P15-owned rows → IN PROGRESS with evidence |
| Change_Log, Phase_Handoff_Index | Updated |

Pre-P15 register copies are kept as `*_pre_P15.*`.

## 6. Handoff to `sensitivity_optimisation.m` (P20)

**Implement:**
- S-01…S-16 per `Sensitivity_Plan.csv`.
- M-1 LHS: N = 1 000, `rng(20261122,'twister')`, inputs as CALC-15 §4. Report P5/P50/P95, PRCC, ranking probability and constraint-violation fraction; convergence |ΔPRCC| < 0.02 between N = 500 and 1 000.
- M-2 response surfaces RS-1…RS-3.
- The optimisation of CALC-15 §6: enumerate the discrete variables, then fmincon (or grid + fminsearch if the toolbox is unavailable, OI-17). Reject infeasible points and report the active constraints.

**Reproduce:** the PRELIMINARY OAT results in `CALC-15_prelim.json` to the tolerances frozen in P16.

## 7. Decisions requested (defaults applied if unanswered)

| ID | Question | Default |
|---|---|---|
| D-15.1 | Alt insulation thickness | Keep 375/400 mm |
| D-15.2 | 2 %/day loss target basis (OI-58) | Mean ambient, per DBP-24; base stays at 325 mm |
| D-15.3 | Fix LAH-101 → 95.5 % and FAL-201 → case-specific in P16 | Yes |
