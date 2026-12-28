# ENERGY-025 — Validation Report (P23 Rev B; supersedes Validation_Plan.md v0.1 and Rev A)

| Item | Value |
|---|---|
| Date | 2026-11-25 |
| Scope | **Validation** asks whether the model represents the real system. It is separate from **verification** (P22b), which asks whether the code solves the stated equations. |
| Overall classification | **NOT VALIDATED as a whole.** The water property layer is partially validated. Capacity density passes plausibility checks. **Heat loss is not validated: the engine underpredicts the only usable published tank by a factor of 2.4–3.5.** Pump ΔP, E-201, the stratification/thermocline behaviour, cost and control have no validation data. |
| What changed from Rev A | Rev A used an independent Python model because the engine was absent. Rev B runs the **engine's own** property tables and heat-loss functions, and re-runs the engine M-1 multivariable study on post-fix anchors. |
| Runtime | GNU Octave 8.4.0 (engine); Python 3.13.18 with CoolProp 8.0.0 (comparisons). MATLAB NOT RUN. |

## 1 Validation levels

| Level | Meaning |
|---|---|
| Partial validation | Compared with an independent reference dataset or formulation over the operating range, with a quantified metric |
| Plausibility check | Same order of magnitude as published data at different conditions, or a comparison with a non-independent source |
| Not validated | No suitable data, or the data contradict the model |
| Not applicable | The quantity is not modelled |

## 2 Summary

| Quantity | Reference data | Conditions | Metric | Result | Level |
|---|---|---|---|---|---|
| Water ρ, h, cₚ (engine table `water_liquid.csv`, interpolated as in `property_models`) | IAPWS-IF97, an independently fitted industrial formulation anchored to measurements | 140–215 °C, 23.2 bar(a) | max \|rel. dev.\| | ρ 0.0012 %, Δh 0.078 %, cₚ 0.081 % | **Partial validation** |
| Water p_sat (engine table `water_sat.csv`) | IAPWS-IF97 | 100–225 °C | max \|rel. dev.\| | 0.018 % | **Partial validation** |
| T66 ρ, cₚ, k, μ (engine table SRC-03) | CoolProp INCOMP::T66, a fit of the same manufacturer data | 27–360 °C | max \|rel. dev.\| | ρ 0.23 %, cₚ 0.39 %, k 0.20 %, **μ 6.0 %** | **Plausibility only** (not independent) |
| Stored-energy density, Base | Heineken Seville pressurised water, 84.5 kWh/m³ (wider ΔT) | Model ΔT 60 K | magnitude | 67.4 kWh/m³ | Plausibility (carried from CALC-07; not re-run) |
| Energy density, Alt-2 | DLR concrete module, 25.6 kWh/m³ at ΔT 40 K (SRC-09), scaled to 140 K | — | rel. dev. | +2.8 % | Plausibility (linear scaling assumed; carried) |
| **Tank heat loss** | **Sandia 2.3 MWh thermocline tank (SRC-06):** about 20 kW measured over 41 h; 12 kW predicted by the authors | 340 °C, 20 °C ambient, 2 m/s; D 3.0 × H 6.1 m (VERIFY) | engine/measured | **0.28–0.41** (5.66–8.17 kW, floor proxy, insulation k ×1–1.5) | **Not validated. The model underpredicts.** |
| Tank heat-loss flux | Prieto et al. 2016 (Solar Energy, doi 10.1016/j.solener.2016.06.030): 61 W/m² bottom, 73 W/m² cover, 80 W/m² walls | Salt temperature and insulation **not accessed** | — | No comparison possible | Not run (dataset identified) |
| Pump/loop ΔP | No published loop or plant data for this layout | — | — | Colebrook, Haaland and Churchill agree within 1.4 % (CALC-09) | **Not validated** (plausibility only) |
| E-201 ΔP and U | No vendor rating | — | — | Independent re-rating from geometry agrees within 0.11 % (P22b; verification, not validation) | Not validated |
| Thermocline / stratification profile | Solar One (Pacheco 2002), Heineken | — | — | Not simulated: the engine is a two-zone model (EQ-T00) with f_use as an input | **Not applicable** |
| Usable fraction f_use, Base 0.90 | Heineken one-point implication ≈ 0.83 | — | — | Assumed value exceeds the single data point | Not validated (assumption U-27) |
| Cost (FCI, LCOH) | One bottom-up Indian vessel calibration (CALC-14 §5) | — | LF 1.02 vs 0.30 | Factor of 3.4 on the dominant item | Not validated (AACE Class 4) |
| Control logic | No plant, FAT or HIL data | — | — | Logic verified only (25/25 CT on a proxy plant) | Not validated |

## 3 Discussion

### 3.1 Properties

**Water.** The tables the engine actually reads, including its own bilinear interpolation, agree with IAPWS-IF97 to within 0.081 % on every quantity used by the storage, hydraulics and exergy calculations (`validation/p23_property_tables.csv`). That is well inside the 0.2 % benchmark tolerance. This is the only part of the model anchored to measurement-based references over its whole operating range.

**T66.** The only comparison available is CoolProp's INCOMP::T66 fit, which was built from the same manufacturer data. The 6.0 % viscosity spread is therefore a measure of fitting differences, not of physical accuracy (U-21).

### 3.2 Heat loss — the main validation gap

**Method.** The engine functions `thermal.surface`, `thermal.h_conv` and `thermal.foundation` were applied to the Sandia tank as described in CALC-08 §6:
- shell: 0.23 m of insulation;
- roof: 0.20 m;
- salt: 340 °C; ambient: 20 °C; wind: 2 m/s.

The engine holds no fibreglass or calcium-silicate k(T), so mineral-wool k(T) (SRC-45) was used, scaled by 1.0, 1.25 and 1.5. The floor uses the project foundation basis as a proxy (`validation/p23_sandia_engine.m`).

**Results.**

| k multiplier | Walls + roof (kW) | With floor proxy (kW) | Fraction of 20 kW measured | Fraction of 12 kW predicted |
|---|---|---|---|---|
| 1.00 | 5.16 | 5.66 | 0.28 | 0.47 |
| 1.25 | 6.42 | 6.92 | 0.35 | 0.58 |
| 1.50 | 7.67 | 8.17 | 0.41 | 0.68 |

**Agreement with Rev A.** The engine's walls-and-roof value (5.16 kW) reproduces the CALC-08 estimate (5.2 kW). The engine and the hand calculation are consistent with each other; both disagree with the data.

**Interpretation.**
- Even with generous insulation-k and floor allowances, the model gives 28–41 % of the measured loss. The implied model-to-reality factor is about **2.4–3.5**, or about 2.1–3.1 if the project's 15 % thermal-bridge allowance is added.
- The register's loss multiplier U-30 (×1–3) **is not supported at its low end** by the only usable data point.
- **Caveats.** This is one tank, of a different size, insulation and era. Its dimensions were read in P05 and are marked VERIFY.
- **Decision (OI-88 / gate).** Treat the engine loss as a lower bound and use a multiplier band of about 2–3.5 for design. Alternatively, obtain measured data for a comparable insulated pressure vessel.

### 3.3 Hydraulics

The pump-circuit model is standard and verified: the independent recomputation agrees within 0.05 % for A and 0.007 % for B. There are still no published loop data for this layout, and the dominant terms have no data behind them:
- E-201, 45 % of the Base Δp;
- the strainer, 11 %.

Published K values scatter by ±25–50 % (U-14). The status remains **not validated**.

### 3.4 Thermocline and stratification

The registered thermocline and multi-node models (EQ-T01–T03) are not implemented. The engine uses two well-mixed zones (EQ-T00, P22b-02).

No temperature-profile validation is possible. The f_use values are inputs taken from the very sources that would be used to validate them, so such a comparison would be circular.

## 4 Uncertainty propagation into headline KPIs

### 4.1 Engine multivariable study M-1 (re-executed in P23b)

**Run.** LHS, N = 1000 per case plus an N = 500 check, seed 20261122, Park–Miller generator.
- Anchors: the post-fix runs `outputs/20261125_122622_A_*`, `_122808_B_*`, `_124447_D_*`.
- Output folder: `05_matlab/outputs/20261125_125144_sensitivity/`.
- Run time: 1205 s.
- Summary files: `validation/p23b_M1_summary.csv` and `p23b_M1_prcc_top.csv`.

| KPI (P5 / P50 / P95) | Base (A) | Alt-1 (B) | Alt-2 (D) |
|---|---|---|---|
| LCOH (INR/kWh_th) | 5.32 / 9.41 / 14.50 | 5.55 / 7.72 / 10.37 | 2.53 / 4.06 / 5.93 |
| Standing loss (kW) | 13.4 / 15.7 / 18.2 | 10.6 / 12.1 / 13.5 | 9.4 / 10.6 / 11.8 |
| P-201 Δp, discharge (kPa) | 84.2 / 107.0 / 129.9 | 66.7 / 88.9 / 111.5 | 85.0 / 107.2 / 129.8 |
| Exergy efficiency (–) | 0.872 / 0.875 / 0.878 | 0.737 / 0.739 / 0.741 | 0.726 / 0.728 / 0.729 |
| Fraction of samples meeting every constraint | 0.167 | 0.152 | 0.400 |

**Results.**
- **Reproducibility.** The LCOH percentiles are identical to the P20 run, so the P23b fixes did not change the economics chain.
- **Ranking.** Alt-2 has the lowest LCOH in 100 % of samples. Base is cheaper than Alt-1 in 18.6 % of samples.
- **Drivers by PRCC:**
  - LCOH: location factor (0.99), offsites, discount rate, maintenance, D&E;
  - standing loss: insulation k (+0.99), ambient (−0.97), wind;
  - pump Δp: E-201 ΔP (+1.00), fitting K (+0.98); for Alt-1/2 also oil cₚ and μ scaling.
- **PRCC precision.** The PRCC criterion is still not met (OI-81), but the ranking is stable.
- **Δp median above the deterministic value.** The P-201 Δp median (107 kPa) is higher than the deterministic value (91.5 kPa) because the sampled E-201 ΔP range is skewed upwards (U-37).
- **Constraint feasibility.** The low fraction of samples meeting every constraint (0.15–0.40) has three causes (`20261125_054758_sensitivity/tables/m1_violation_fraction.csv`; P23b reproduces the same p_feasible):
  - CON-15c (E-201 storage-side ΔP ≤ 0.5 bar) fails in 60 % of samples in every case, because the sampled E-201 ΔP range (U-37) extends above the allowance;
  - Base: CON-09 (surface temperature) 39 % and CON-10 (2 %/day loss) 56 % (OI-82);
  - Alt-1: CON-08 (cold-restart NPSH margin) 85 % (OI-83).

  *Corrected in P24: Rev B first attributed this mainly to CON-09/10.*

### 4.2 Technical KPIs of Case A with a real-world heat-loss multiplier

Source: the independent P23 propagation (`independent/p23_uq_summary.csv`, re-executed in P26b) and the P23b variant (`validation/p23b_loss_multiplier_variant.log`).

| Loss multiplier | Daily loss P5 / P50 / P95 (% E_nom) | P(> 2 %/day) |
|---|---|---|
| None (model only) | 1.72 / 2.09 / 2.51 | 0.64 |
| U-30 ×1–3 (register) | 2.24 / 4.13 / 6.47 | 0.98 |
| Sandia-implied ×2.1–3.5 (P23b) | 4.19 / 5.76 / 7.83 | **1.00** |

The deterministic engine value is 1.94 %/day; scaled by ×2.1–3.5 it becomes **4.1–6.8 %/day**.

**Consequence.** On the available evidence, the Base design with 0.325 m of insulation will not meet the 2 %/day target (DBP-24). Either:
- much thicker insulation is needed, and its effect must then be measured; or
- the target must be revised.

This is a **gate decision**.

## 5 What would raise the validation level

1. **Heat loss.** A commissioning cool-down test of TK-101 with TT-101 profile thermocouples, or published measured losses for a comparable insulated pressure vessel. Obtain the full Prieto 2016 paper for its operating conditions.
2. **Stratification and thermocline.** Implement a 1-D multi-node model (EQ-T03) and the Schumann model (EQ-T01). Compare with published stratified-tank and Solar One profiles.
3. **Hydraulics.** Vendor ratings for E-201 and the strainer, and a pump curve with efficiency at duty.
4. **T66 properties.** An independent measured dataset, or aged-oil data.
5. **Cost.** Budgetary quotations for TK-101 and E-201 (OI-54).
6. **Control.** FAT or hardware-in-the-loop testing of the PLC logic, including the revised IL-07.
