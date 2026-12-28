# ENERGY-025 — Model Formulation (P06, v0.1 — DRAFT, awaiting P06 gate)

Equation IDs refer to `01_registers/Equation_Register.csv`. The sign convention is declared once in `Equation_Register.md` and applies to every module. This document defines **how** the equations are solved. It contains no design numbers.

## 1. Two model levels

| Level | Purpose | Form | Used for |
|---|---|---|---|
| **L1 — steady-state sizing** | Size inventory, vessels, lines, pumps and HX at rated and limiting conditions | Algebraic equations plus small scalar iterations | CALC-07…11, P07–P11 manual calculations, `equipment_sizing.m` |
| **L2 — daily-cycle simulation** | Charge, hold and discharge over 24 h (and the 72 h outage case), usable fraction, heat loss, T at S-302, cycle balances | ODE/PDE in time, method of lines | CALC-08.2, CALC-10.x, KPIs, `energy_balance.m` |

L1 results are inputs to L2. L2 then **checks** them: the delivered temperature must be ≥ T_min for τ_dis, the levels must stay within limits, and the loss must be ≤ f_loss.

## 2. Calculation order (Project §17 / A§6)

1. **Input validation** (`input_validation.m`): units, bounds, and the case-applicability matrix. The phase check EQ-V06 runs before any water property call.
2. **Properties** (`property_models.m`): table and EOS calls with validity guards. Out of range raises an error unless an assumption ID authorises it (A-041).
3. **Stream conditions:** T and p at each stream ID from the design basis.
4. **Mass and energy flows:** ṁ_dis = Q̇_dis / ∫cₚdT (EQ-A5.2a with the ∫ form), and ṁ_ch similarly.
5. **Hydraulics** (EQ-H01…H15): this step is coupled with step 7 through viscosity (§4.1).
6. **Capacity and vessels** (EQ-S01…S07, EQ-V01…V10).
7. **Heat loss and thermal performance** (EQ-L01…L11; L2 simulation).
8. **Entropy and exergy** (EQ-E01…E09, EQ-A5.4/5.5, EQ-X10).
9. **Auxiliary equipment** (HX EQ-X01…X04; pumps EQ-H14/H15).
10. **Utilities and economics** (EQ-C01…C06, EQ-A16.17/17.12).
11. **Scenarios and sensitivity.**
12. **Validation checks** (closures, limiting cases).
13. **Outputs.**

## 3. L2 state variables and equations per case

| Case | States | Equations | Discretisation |
|---|---|---|---|
| Base (C8) stratified water tanks | T_n (n = 1…N_z per tank group, N_z = 50 default), M_k, p_g | EQ-T03, EQ-V01, EQ-V07/V08, EQ-L11 per node | Method of lines; first-order upwind advection plus central diffusion; buoyancy inversion removed by mixing adjacent nodes after each step |
| Alt-1 (C5) thermocline | T_f,n, T_s,n (n = 1…N_z, default 100), M_oil, p_g | EQ-T01/T02, EQ-V08 (with p_v), EQ-L11 | Method of lines; upwind for T_f; source term h_v(T_s − T_f) |
| Alt-2 (C7) concrete | T_HTF,j, T_c,j per axial segment j (default 40) per module | EQ-T04, EQ-L11 | Two-node lumped per segment |

**Grid-convergence requirement (P18/P22):** KPIs (usable energy, outlet T at τ_dis) change by < 0.5 % when N_z is doubled.

### 3.1 Integrator, tolerances and events

| Item | Choice |
|---|---|
| MATLAB | `ode15s`, since upwind plus large h_v makes the system stiff. RelTol 1e-6, AbsTol 1e-6·(reference scale per state: 1 K for T, 1 kg for M, 10 Pa for p) |
| Python mirror | `scipy.integrate.solve_ivp(method="BDF")` with the same tolerances |
| Max step | 60 s during charge/discharge transitions; otherwise free |
| Events (terminal unless noted) | (E1) level ≤ ϕ_min or ≥ ϕ_max; (E2) outlet T at S-201 < T_min + ΔT_app, i.e. end of useful discharge; (E3) base: T_node > T_sat(p_g) − ΔT_sub (flash margin lost, ALARM, non-terminal record); (E4) Alt: any T_oil < 11 °C pumpability (A-048, non-terminal); (E5) T_oil,film > 375 °C or bulk > 345 °C (terminal error); (E6) p_g < vacuum limit (EQ-V09) |
| Mode switching | Piecewise integration between scheduled mode changes (charge 7 h / hold / discharge 8 h per Operating_Scenarios); boundary conditions change at each segment start |

## 4. Coupled and iterative parts

| # | Coupling | Method | Residual | Tolerance | Max iter | Failure diagnostics |
|---|---|---|---|---|---|---|
| 4.1 | μ(T) ↔ ΔP ↔ ṁ (and T along the line from heat loss) | Fixed-point iteration: segment mean T → properties → ΔP; the line ΔT from heat loss updates T | max relative change of ΔP_total | 1e-6 | 50 | Report the last two iterates; if ΔP oscillates, apply under-relaxation 0.5; if still not converged, return status `HYD_NOT_CONVERGED` and block downstream sizing |
| 4.2 | Colebrook implicit f | Newton on x = 1/√f; start from Haaland | Δx | 1e-10 | 20 | Fall back to bisection on [0.005, 0.2]; log the case |
| 4.3 | Pipe diameter selection | Discrete loop over ASME B36.10 nominal sizes (OI-25 table): choose the smallest D with v ≤ v_max (DBP-25) **and** ΔP_seg ≤ allocated budget **and** NPSH_a ≥ NPSH_r + margin (suction) | constraint set | exact | number of sizes | If no size satisfies all constraints, return `NO_FEASIBLE_DN` with the binding constraint |
| 4.4 | Surface temperature in heat loss (h_c, h_rad depend on T_s) | Secant on T_s; energy residual Q̇_cond − Q̇_surf | |r|/Q̇ | 1e-6 | 50 | Bracket [T_amb, T_i]; bisection fallback |
| 4.5 | Pump operating point (H_pump(Q) = H_sys(Q)) | Brent root on Q, with the pump curve represented parametrically (no vendor curve; quadratic H = H₀ − aQ², labelled ILLUSTRATIVE) | H difference | 1e-6 m | 100 | No intersection → `PUMP_SYSTEM_MISMATCH` |
| 4.6 | Simultaneous charge and discharge (DBP-32) and recirculation R-401 | Tank node equations with combined net flow per node; R-401 split fraction is a control MV (P12), not an algebraic recycle loop | εₘ (EQ-A7.12) per step | |εₘ| ≤ 1e-6 % | — | Mass residual logged per step |
| 4.7 | Vessel count and size | Enumerate N_vessels in 1…N_max under limits on D (transport/fabrication, P07 assumption) and H/D, then pick the minimum gross volume or cost | constraints | exact | N_max | Infeasible → report the binding limit |
| 4.8 | Cycle periodicity (L2) | Repeat daily cycles from a charged initial state until the end-of-cycle state repeats | max|T_n(day k) − T_n(day k−1)| | 0.01 K | 10 days | Report non-periodic drift |

**Statement (Project §17):** convergence of 4.1–4.8 shows only that the equations were solved. It does not validate the model physically. Validation is in P23.

## 5. Closure and consistency checks computed every run

| Check | Definition | Pass criterion (proposed; OI-08) |
|---|---|---|
| Mass closure | EQ-A7.12 per tank and per plant, per step and cycle-integrated | |εₘ| ≤ 0.01 % |
| Energy closure | EQ-A8.15 cycle-integrated: residual / Q_ch | ≤ 0.1 % |
| Entropy | Ṡ_gen ≥ 0 for every component and step | no negative values beyond −1e-9 W/K numerical noise |
| Exergy | Gouy–Stodola: Ė_D − T₀Ṡ_gen = 0 | ≤ 1e-6 relative |
| Phase | EQ-V06 at every water node | no violation in design runs |

## 6. Validity of correlations vs the operating window

| Eq | Validity | Expected range in this design | Status |
|---|---|---|---|
| EQ-H03/H04/H05 | laminar < 2300; turbulent ≥ 4000 | Water lines: turbulent. T66 hot lines: turbulent. **T66 cold start (μ ≈ 70 mPa·s at 27 °C): laminar or transitional possible** | Regime selected automatically; transitional flagged |
| EQ-H06 Churchill | all Re | — | Used only to bridge 2300–4000, flagged |
| EQ-H11 Ergun | not established for a bimodal bed at φ 0.22–0.25 | Alt-1 bed | **FLAGGED** (OI-28); ±50 % band |
| EQ-T02 Wakao–Kaguei | to verify (OI-28) | Low Re_p in the bed (slow interstitial flow) | Check in P07; constant-h_v sensitivity as fallback |
| EQ-L04 Churchill–Chu | all Ra_L | tank walls Ra_L ~1e11–1e12 (H 5–10 m, ΔT ≈20 K; order of magnitude, confirm P08) | Inside |
| EQ-L05 Churchill–Bernstein | Re_D Pr > 0.2 | Re_D ~3e5–6e6 (D 5–10 m, 1–10 m/s; order of magnitude) | Inside |
| EQ-L06/L07 | stated Re/Ra ranges | Roofs: Re_L up to ~5e6 | Inside; mixed form used |
| EQ-X03 ε-NTU | constant properties | T66 cₚ varies 25 % across HX-D → segment the HX into 10 zones | Segmented |
| EQ-E07 constant-cₚ exergy | cₚ variation < 2 % | Water: use the EOS (EQ-E06); T66: ∫ form | Simplified form not used except as a check |
| EQ-S02 constant cₚ | EQ-S03 bound ≤ 0.5 % | Quartzite cₚ +8 % over the window; T66 +25 %; water +6 % | ∫ form is the default; S02 is reported only as a comparison |
| EQ-V07 ideal gas | low p, high T | Base N₂ cushion at ~20–26 bar | Compressibility check (Z from CoolProp N₂) in P07 |
| EQ-V10 UG-27 | thin wall; allowables needed | Base vessels | Parametric in S_a (OI-21) |

## 7. Error handling (shared by all modules)

- Every function returns `[result, status]`. Status codes are `OK`, `WARN_*` (flagged, continue) and `ERR_*` (block downstream).
- Out-of-range property calls give `ERR_PROPERTY_RANGE`, unless the assumption ID is in the case's allowed list (it then gives `WARN_EXTRAPOLATION` with the ID).
- Any flagged correlation (Ergun, transitional f) is reported with a `WARN_CORRELATION_VALIDITY` tag in the results table and the GUI.

## 8. Decisions needed at the P06 gate

| # | Decision | Recommendation |
|---|---|---|
| G6-1 | Reference friction correlation | Colebrook (EQ-H04), with Haaland as the explicit check and Churchill only for the transitional range |
| G6-2 | Minor losses | 3-K method (Darby), with 2-K as a check (sources still to open: OI-25) |
| G6-3 | External convection | Churchill–Chu (walls, natural), Churchill–Bernstein (walls, wind), flat-plate forms (roof), combined Nu³ rule |
| G6-4 | Thermocline model | Schumann two-phase (EQ-T01/T02), accepting the Ergun/Wakao validity flags |
| G6-5 | Entropy/exergy | Transient forms with accumulation (EQ-E01, EQ-X10; resolves OI-07 / DR-07/22) |
| G6-6 | εₘ floor | ε_floor = 1e-6 kg/s, plus a cycle-integrated εₘ during hold (OI-08) |
| G6-7 | Extended CAPEX/OPEX lines | Adopt EQ-C05/C06 alongside the verbatim forms (OI-09) |
| G6-8 | Algorithm order | Use the §2 order (Project §17), with a traceability note to A§6 (OI-06) |
