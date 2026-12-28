# CALC-08 — Vessel and Piping Heat Loss, Insulation, Cool-down

**Status:** DRAFT (P08), 2026-11-21. Computed with `03_calcs/calc08_engine.py` (Python 3.13, CoolProp 8.0.0, SciPy 1.18). The independent check is `independent_checks/CALC08_independent.py`.
**Gate note:** The P07 decisions (OI-29, OI-26) were not returned with this prompt. Defaults apply: N₂ pressure-control cushion (B) for the base; a project-specific basis for the 300 °C tanks.

## 1 Thermal model and boundary conditions

| Item | Basis |
|---|---|
| Paths | Base: cylindrical shell, top and bottom 2:1 heads (vessel elevated on a skirt, so the bottom head is exposed to air). Alt-1: shell, roof and flat floor on the foundation. Alt-2: 4 modules treated as one insulated block 12.0 × 4.8 × 4.8 m (2 × 2 stack): long sides, ends, top, and floor on the foundation |
| Internal temperature | Design (conservative) case: the whole store at T_hot (base 210 °C; Alt 300 °C) for walls and roof. Floor (Alt-1/2) at the cycle mean (T_hot + T_cold)/2, because the bottom is the cold end of the store |
| Layers | Steel wall (k ≈ 45 W/m·K) and the internal film are negligible (§1.1). Mineral wool, k(T_mean) from the JM MinWool-1200 ASTM C335 data (SRC-45): 0.032 at 24 °C to 0.094 W/m·K at 371 °C, interpolated at the layer mean temperature. Aluminium cladding ε = 0.15 (A-043) |
| Heads/roof | Conduction as a plane layer over the head area (2:1 head ≈ 1.084·D²) or roof area; convection as a horizontal plate with L = A/P (natural) or L = D (wind). Screening simplification |
| Ambient | min 2 / mean 27 / max 46 °C (DBP-27…29; IMD record min 1.8 °C, SRC-25); extreme max 49 °C for surface checks (A-046). Air properties at film temperature and site pressure 98.8 kPa (CoolProp, SRC-29) |
| Wind | 5 m/s design (DBP-30, unverified, U-26). Mixed convection Nu³ = Nu_F³ + Nu_N³ (EQ-L08). Calm (0 m/s) used for personnel-protection checks |
| Radiation | Grey surface to surroundings at T_amb (vertical surfaces); upward surfaces see a sky at T_amb − 20 K (A-079, assumed) |
| Correlations | Vertical: Churchill–Chu (EQ-L04), cylinder in crossflow: Churchill–Bernstein (EQ-L05), roof forced: flat plate (EQ-L06), roof natural hot-up: 0.54/0.15 forms (EQ-L07), hot surface facing down: Nu = 0.52 Ra^0.2 (Incropera, SRC-32, not opened, flagged), horizontal pipe natural: Churchill–Chu horizontal form |
| Foundation (Alt-1/2) | 0.5 m insulating foundation layer, k = 0.15 W/m·K (A-075, assumed), on soil k = 1.0 W/m·K (A-076, assumed). Soil resistance from the disk-on-semi-infinite-medium shape factor S = 2D (EQ-L09; equivalent diameter for Alt-2). Deep soil at the 27 °C annual mean |
| Thermal bridges | Allowance on body loss: base 15 % (4 small vessels each with a skirt, 11 nozzles and a manway); Alt-1 10 %; Alt-2 10 % (A-078, assumed). Not computed nozzle by nozzle |
| Surface iteration | Brent's method on T_s with residual r = |Q̇_cond − Q̇_surf|/Q̇_cond, tolerance x_tol 1e-10 K (EQ-L03) |

### 1.1 Internal film and steel wall — negligible

Base shell with 200 mm insulation: R_ins = 4.3196e-02 K/W. With a deliberately low internal film coefficient h_i = 50 W/m²·K (free convection of water inside a large vessel is generally higher; A-074), R_film = 1/(h_i·A_i) = 2.079e-04 K/W = **0.48 %** of R_ins. Steel wall R = ln(D_o/D_i)/(2πkL) = 8.553e-06 K/W = 0.020 %. Both are omitted; the error is about 0.5 % and conservative, so loss is slightly overstated. The oil and filler cases have higher insulation resistance relative to these terms, so the conclusion holds.

## 2 Insulation thickness study and selection

Selection rule (per case, same thickness on all walls and roof): t_sel = max(t_PP, t_loss, t_econ), rounded up to a 25 mm step.
- **t_PP:** outer surface ≤ 60 °C at the 49 °C extreme ambient, calm. ASTM C1055 basis: about 60 °C for a 5 s industrial contact (SRC-47).
- **t_loss:** daily loss ≤ 2 % of E_nom at mean ambient (DBP-24).
- **t_econ:** minimum of [insulation annualised cost + value of lost heat]. Screening inputs: c_ins = ₹25,000/m³ installed incl. cladding (A-081), c_heat = ₹4.0/kWh_th displaced heat (A-080), 7 200 h/yr hot (A-083), CRF(10 %, 25 yr) = 0.1102. **These cost inputs are illustrative; P14/P15 replace them.**

| Case | t_PP (mm) | t_loss (mm) | t_econ (mm, illustrative costs) | **Selected (mm)** | Governing |
|---|---|---|---|---|---|
| Base | 325 | 325 | 275 | **325** | personnel protection, 2 %/day loss |
| Alt-1 | 300 | 200 | 375 | **375** | economic |
| Alt-2 | 300 | 200 | 400 | **400** | economic |

Figure: `03_calcs/figures/P08_loss_vs_thickness.png` (loss, surface temperature and daily loss against thickness).

## 3 Steady heat loss at the selected thickness (all three ambients, 5 m/s)

### Base — 325 mm mineral wool, T_i = 210 °C, 4 unit(s)

| Ambient | Surface | T_s (°C) | h_c (W/m²K) | h_rad | k_ins | Ra | Re | Correlation range | Q̇ (kW) | Residual |
|---|---|---|---|---|---|---|---|---|---|---|
| min 2 °C | shell | 4.21 | 10.38 | 0.72 | 0.0423 | 3.99e+11 | 1.41e+06 | Churchill–Chu, all Ra; Churchill–Bernstein Re·Pr>0.2 | 2.89 | 1.8e-14 |
| min 2 °C | top head | 3.11 | 12.01 | 0.64 | 0.0422 | 8.00e+07 | 1.18e+06 | hot-up plate 1e4–1e11; flat plate | 0.31 | 1.5e-13 |
| min 2 °C | bottom head | 4.11 | 11.97 | 0.72 | 0.0423 | 1.51e+08 | 1.18e+06 | hot-down plate 1e4–1e9; flat plate | 0.31 | 0.0e+00 |
| min | **per unit: body 3.51 + bridges 0.53 = 4.04 kW; total 16.15 kW** | | | | | | | | | |
| mean 27 °C | shell | 29.11 | 9.76 | 0.93 | 0.0443 | 2.55e+11 | 1.21e+06 | Churchill–Chu, all Ra; Churchill–Bernstein Re·Pr>0.2 | 2.66 | 4.2e-14 |
| mean 27 °C | top head | 27.70 | 10.67 | 0.84 | 0.0442 | 3.38e+07 | 1.01e+06 | hot-up plate 1e4–1e11; flat plate | 0.29 | 1.5e-14 |
| mean 27 °C | bottom head | 29.13 | 10.63 | 0.93 | 0.0443 | 1.02e+08 | 1.01e+06 | hot-down plate 1e4–1e9; flat plate | 0.29 | 9.9e-12 |
| mean | **per unit: body 3.23 + bridges 0.48 = 3.72 kW; total 14.87 kW** | | | | | | | | | |
| max 46 °C | shell | 47.99 | 9.35 | 1.12 | 0.0458 | 1.82e+11 | 1.08e+06 | Churchill–Chu, all Ra; Churchill–Bernstein Re·Pr>0.2 | 2.46 | 2.8e-14 |
| max 46 °C | top head | 46.26 | 9.74 | 1.01 | 0.0456 | 9.65e+06 | 9.08e+05 | hot-up plate 1e4–1e11; flat plate | 0.27 | 8.5e-16 |
| max 46 °C | bottom head | 48.11 | 9.70 | 1.12 | 0.0458 | 7.60e+07 | 9.03e+05 | hot-down plate 1e4–1e9; flat plate | 0.27 | 1.8e-12 |
| max | **per unit: body 3.00 + bridges 0.45 = 3.44 kW; total 13.78 kW** | | | | | | | | | |

### Alt-1 — 375 mm mineral wool, T_i = 300 °C, 1 unit(s)

| Ambient | Surface | T_s (°C) | h_c (W/m²K) | h_rad | k_ins | Ra | Re | Correlation range | Q̇ (kW) | Residual |
|---|---|---|---|---|---|---|---|---|---|---|
| min 2 °C | shell | 5.59 | 9.60 | 0.72 | 0.0496 | 3.55e+11 | 2.77e+06 | Churchill–Chu, all Ra; Churchill–Bernstein Re·Pr>0.2 | 8.27 | 1.9e-12 |
| min 2 °C | roof | 3.98 | 12.59 | 0.64 | 0.0495 | 1.38e+09 | 2.51e+06 | hot-up plate 1e4–1e11; flat plate | 1.50 | 3.0e-16 |
| min | **per unit: body 9.77 + bridges 0.98; foundation 1.28 kW (soil interface 118.7 °C) = 12.03 kW; total 12.03 kW** | | | | | | | | | |
| mean 27 °C | shell | 30.56 | 8.97 | 0.94 | 0.0517 | 2.36e+11 | 2.37e+06 | Churchill–Chu, all Ra; Churchill–Bernstein Re·Pr>0.2 | 7.88 | 1.1e-12 |
| mean 27 °C | roof | 28.65 | 11.61 | 0.84 | 0.0515 | 7.69e+08 | 2.15e+06 | hot-up plate 1e4–1e11; flat plate | 1.43 | 1.4e-15 |
| mean | **per unit: body 9.31 + bridges 0.93; foundation 1.28 kW (soil interface 118.7 °C) = 11.53 kW; total 11.53 kW** | | | | | | | | | |
| max 46 °C | shell | 49.49 | 8.57 | 1.12 | 0.0532 | 1.75e+11 | 2.13e+06 | Churchill–Chu, all Ra; Churchill–Bernstein Re·Pr>0.2 | 7.55 | 3.0e-13 |
| max 46 °C | roof | 47.30 | 10.94 | 1.01 | 0.0530 | 4.58e+08 | 1.93e+06 | hot-up plate 1e4–1e11; flat plate | 1.38 | 2.3e-15 |
| max | **per unit: body 8.92 + bridges 0.89; foundation 1.28 kW (soil interface 118.7 °C) = 11.10 kW; total 11.10 kW** | | | | | | | | | |

### Alt-2 — 400 mm mineral wool, T_i = 300 °C, 1 unit(s)

| Ambient | Surface | T_s (°C) | h_c (W/m²K) | h_rad | k_ins | Ra | Re | Correlation range | Q̇ (kW) | Residual |
|---|---|---|---|---|---|---|---|---|---|---|
| min 2 °C | long sides (2) | 4.84 | 12.14 | 0.72 | 0.0496 | 4.06e+10 | 4.30e+06 | Churchill–Chu, all Ra; flat plate | 4.21 | 1.3e-14 |
| min 2 °C | ends (2) | 4.76 | 12.51 | 0.72 | 0.0496 | 3.95e+10 | 1.72e+06 | Churchill–Chu, all Ra; flat plate | 1.69 | 4.5e-12 |
| min 2 °C | top | 3.86 | 12.17 | 0.64 | 0.0495 | 1.22e+09 | 4.31e+06 | hot-up plate 1e4–1e11; flat plate | 2.11 | 2.2e-16 |
| min | **per unit: body 8.01 + bridges 0.80; foundation 1.75 kW (soil interface 128.9 °C) = 10.56 kW; total 10.56 kW** | | | | | | | | | |
| mean 27 °C | long sides (2) | 29.84 | 11.33 | 0.93 | 0.0516 | 2.72e+10 | 3.68e+06 | Churchill–Chu, all Ra; flat plate | 4.02 | 6.1e-15 |
| mean 27 °C | ends (2) | 29.83 | 11.38 | 0.93 | 0.0516 | 2.71e+10 | 1.47e+06 | Churchill–Chu, all Ra; flat plate | 1.61 | 7.9e-13 |
| mean 27 °C | top | 28.49 | 11.35 | 0.84 | 0.0515 | 6.56e+08 | 3.70e+06 | hot-up plate 1e4–1e11; flat plate | 2.01 | 1.2e-15 |
| mean | **per unit: body 7.63 + bridges 0.76; foundation 1.75 kW (soil interface 128.9 °C) = 10.14 kW; total 10.14 kW** | | | | | | | | | |
| max 46 °C | long sides (2) | 48.81 | 10.77 | 1.12 | 0.0532 | 2.03e+10 | 3.30e+06 | Churchill–Chu, all Ra; flat plate | 3.85 | 5.2e-14 |
| max 46 °C | ends (2) | 48.85 | 10.60 | 1.12 | 0.0532 | 2.06e+10 | 1.32e+06 | Churchill–Chu, all Ra; flat plate | 1.54 | 8.8e-14 |
| max 46 °C | top | 47.12 | 10.79 | 1.01 | 0.0530 | 3.74e+08 | 3.32e+06 | hot-up plate 1e4–1e11; flat plate | 1.93 | 8.2e-16 |
| max | **per unit: body 7.31 + bridges 0.73; foundation 1.75 kW (soil interface 128.9 °C) = 9.79 kW; total 9.79 kW** | | | | | | | | | |

### 3.1 Summary

| Case | Thickness | Q̇ total min / mean / max ambient (kW) | Daily loss at mean (% E_nom) | Max surface T at design ambients (°C) | Max iteration residual |
|---|---|---|---|---|---|
| Base | 325 mm | 16.2 / 14.9 / 13.8 | 1.94 % (min amb 2.11 %) | 48.1 | 9.9e-12 |
| Alt-1 | 375 mm | 12.0 / 11.5 / 11.1 | 1.15 % (min amb 1.20 %) | 49.5 | 1.9e-12 |
| Alt-2 | 400 mm | 10.6 / 10.1 / 9.8 | 1.10 % (min amb 1.14 %) | 48.8 | 4.5e-12 |

**Alt-1 foundation:** soil interface ≈ 118.7 °C under the cycle-mean floor temperature. Criterion: ≤ 90 °C to avoid soil drying and concrete degradation (A-077, assumed). → **foundation cooling (air ducts) or a thicker foundation insulation layer required**.
**Alt-2 foundation:** soil interface ≈ 128.9 °C under the cycle-mean floor temperature. Criterion: ≤ 90 °C to avoid soil drying and concrete degradation (A-077, assumed). → **foundation cooling (air ducts) or a thicker foundation insulation layer required**.

## 4 Cool-down (EQ-L11) — lumped store temperature

Model: C·dT/dt = −Q̇_unit(T, T_amb), with Q̇ re-evaluated at each T (k_ins and h depend on T). Integrated with `solve_ivp` (LSODA, rtol 1e-8). C per unit: water/oil/solids + steel (cₚ values from PR registers; steel 500 J/kg·K, A-070).
**Limitation:** this is a lumped mean temperature. In a stratified or thermocline store the hot zone loses heat mainly through its own share of the wall, so the time for the *outlet* temperature to cross a threshold is longer than shown. The results are conservative indicators. Stratification degradation by conduction inside the store is in P15/L2.

### Base (C = 322.1 MJ/K per unit, start 210 °C)

| Ambient | ΔT after 16 h hold (K) | Energy lost in 16 h (% E_nom) | ΔT after 72 h outage (K) | Time to thresholds |
|---|---|---|---|---|
| min 2 °C | 0.72 | 1.40 | 3.21 | 190 °C: 19.8 d; 150 °C: 69.3 d; 100 °C: 161.6 d; 0 °C (freezing): never (≤ ambient) |
| mean 27 °C | 0.66 | 1.29 | 2.96 | 190 °C: 21.6 d; 150 °C: 77.5 d; 100 °C: 189.5 d; 0 °C (freezing): never (≤ ambient) |
| max 46 °C | 0.61 | 1.19 | 2.74 | 190 °C: 23.5 d; 150 °C: 85.8 d; 100 °C: 222.2 d; 0 °C (freezing): never (≤ ambient) |

### Alt-1 (C = 739.2 MJ/K per unit, start 300 °C)

| Ambient | ΔT after 16 h hold (K) | Energy lost in 16 h (% E_nom) | ΔT after 72 h outage (K) | Time to thresholds |
|---|---|---|---|---|
| min 2 °C | 0.94 | 0.80 | 4.20 | 190 °C: 103.5 d; 160 °C: 146.9 d; 60 °C: 432.9 d; 11 °C: > 3 yr |
| mean 27 °C | 0.90 | 0.76 | 4.03 | 190 °C: 109.8 d; 160 °C: 157.5 d; 60 °C: 521.5 d; 11 °C (T66 pumpability (A-048)): never (≤ ambient) |
| max 46 °C | 0.86 | 0.74 | 3.88 | 190 °C: 115.9 d; 160 °C: 167.8 d; 60 °C: 651.1 d; 11 °C (T66 pumpability (A-048)): never (≤ ambient) |

### Alt-2 (C = 607.0 MJ/K per unit, start 300 °C)

| Ambient | ΔT after 16 h hold (K) | Energy lost in 16 h (% E_nom) | ΔT after 72 h outage (K) | Time to thresholds |
|---|---|---|---|---|
| min 2 °C | 1.00 | 0.76 | 4.50 | 190 °C: 94.5 d; 160 °C: 134.0 d; 60 °C: 394.2 d; 11 °C: > 3 yr |
| mean 27 °C | 0.96 | 0.73 | 4.33 | 190 °C: 99.7 d; 160 °C: 142.6 d; 60 °C: 465.6 d; 11 °C (T66 pumpability (oil in tubes)): never (≤ ambient) |
| max 46 °C | 0.93 | 0.71 | 4.19 | 190 °C: 104.6 d; 160 °C: 150.9 d; 60 °C: 562.3 d; 11 °C (T66 pumpability (oil in tubes)): never (≤ ambient) |

Figure: `03_calcs/figures/P08_cooldown.png` (60-day lumped cool-down at min and mean ambient).

**Freeze/solidification margin.** No case contains a freezing medium in the storage. Base water freezes at 0 °C, and the minimum design and recorded ambients are 2.0 and 1.8 °C, so the stores never reach 0 °C (they approach ambient only asymptotically). Oil stores fall to the 11 °C pumpability limit only when ambient is below 11 °C, and the lumped times above show this takes more than 3 years. **Lines are the controlling item (§5).**

## 5 Piping heat loss and heat tracing

Basis: NPS 4 (OD 114.3 mm, VERIFY P09), 75 mm mineral wool, aluminium cladding, horizontal, 5 m/s wind. Line length 60 m hot + 60 m cold per case (A-082, placeholder until the P09 line list).

| Case | Line T (°C) | q' at min / mean / max ambient (W/m) | Total line loss at mean (kW) | Surface T (°C, mean) |
|---|---|---|---|---|
| Base | 210/150 | hot: 64.9 / 59.7 / 55.2; cold (mean): 35.8 | 5.73 | 30.6 |
| Alt-1 | 300/160 | hot: 108.9 / 103.7 / 99.3; cold (mean): 39.4 | 8.59 | 33.3 |
| Alt-2 | 300/160 | hot: 108.9 / 103.7 / 99.3; cold (mean): 39.4 | 8.59 | 33.3 |

**Oil lines (Alt-1/Alt-2) — tracing.** Maintain ≥ 20 °C (11 °C pumpability + 9 K margin, A-084) at 2 °C ambient and 5 m/s. Tracing duty = q'(20 °C) × 1.2 safety factor (A-084) = **5.1 W/m → 0.61 kW for 120 m** (feeds P13). An idle oil-filled line at 2 °C ambient cools from 160 °C to 11 °C in ≈ **67.7 h** (lumped oil + steel; wall 6 mm assumed). Normal daily idle periods (≤16 h) therefore do not approach the pumpability limit. **Tracing (or drain-back) is needed only for outages longer than about 68 h when ambient is below 11 °C (Jan mean min 9.6 °C, SRC-25), and for restart after a long outage.** Start-up viscosity is a separate issue for P09: below about 60 °C, T66 viscosity rises steeply (P05 figure), so pump and line sizing at cold restart must be checked.
**Recommendation:** drain-back of the oil loop to the store during long outages, with self-regulating tracing on drain-incapable sections (pump casings, valve bodies, instrument legs).

**Base water lines:** 0 °C freezing against the 1.8 °C recorded minimum. Insulated water lines cannot freeze from air temperature alone. Uninsulated small-bore instrument and drain legs exposed to a clear night sky could locally fall below air temperature (sky radiation), so low-wattage freeze-protection tracing is recommended on dead legs only (A-085). No continuous tracing is needed on main lines.

## 6 Plausibility comparison with published data (not validation)

**Sandia 2.3 MWh thermocline (SRC-06).** Tank 3.0 m dia × 6.1 m (dimensions as read in P05, VERIFY), 23 cm fibreglass sides, 20 cm calcium silicate top, salt ≈290–390 °C. The authors report ≈20 kW measured against 12 kW predicted over 41 h. This model, using mineral-wool k as a proxy for both insulations, 340 °C, 20 °C ambient, 2 m/s wind, **walls and roof only**, gives **5.2 kW**. That is 43 % of the authors' prediction and 26 % of the measurement.
**Interpretation.** (i) Part of the gap is the floor/foundation path, which is excluded here. The authors' prediction basis was not accessed, so its share is unknown. (ii) Fibreglass and calcium silicate k differ from the mineral-wool proxy. (iii) The authors' own prediction was 40 % below their measurement, and they note large measurement uncertainty. **Conclusion:** in this single comparison, the idealised wall/roof model gives 26–43 % of the reported values. The 10–15 % thermal-bridge allowance is therefore probably optimistic. The computed losses are treated as **lower-bound estimates**, and P15 applies a loss multiplier band of ×1–3 (U-30). The selected thicknesses keep daily loss ≤ 2 % only at a multiplier of 1; at ×2–3, the base case would exceed DBP-24 (see §7). This is not validation (P23).

**Allowable-loss check:** daily losses at mean ambient are within the DBP-24 target of 2 %/day by construction of t_sel. Heineken and Prieto tank heat-loss figures were not accessed (SP-08 NOT ACCESSED), so there is no further comparison.

## 7 Results for P10, P13, P14, P15

| Item | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Insulation (walls/roof) | 325 mm mineral wool + Al cladding | 375 mm mineral wool + Al cladding | 400 mm mineral wool + Al cladding |
| Steady loss, storage, min/mean/max ambient (kW) | 16.2 / 14.9 / 13.8 | 12.0 / 11.5 / 11.1 | 10.6 / 10.1 / 9.8 |
| Daily loss at mean (% E_nom) | 1.94 | 1.15 | 1.10 |
| Daily loss at mean with loss multiplier ×2 / ×3 (U-30) | 3.88 / 5.82 | 2.29 / 3.44 | 2.20 / 3.30 |
| 16 h hold, energy lost at min ambient (% E_nom) | 1.40 | 0.80 | 0.76 |
| Piping loss at mean (kW, 120 m) | 5.73 | 8.59 | 8.59 |
| Heat tracing (kW) | dead legs only (small) | 0.61 (120 m oil lines) | 0.61 |
| Replaces CALC-07 f_hold (2 %/day assumed) by | 1.29 % per 16 h | 0.76 % | 0.73 % |

## 8 Independent check (P08 instruction 8)

Method differences: air properties from the processed P05 table (not CoolProp at runtime); fixed-point iteration with 0.5 under-relaxation (not Brent); insulation k by k-integral over the layer (ASTM C680-style) instead of k at the mean temperature.

| Surface | Q̇ (W) | T_s (°C) | iterations |
|---|---|---|---|
| shell | 2684.0 | 29.127 | 32 |
| top | 290.8 | 27.721 | 32 |
| bottom | 289.1 | 29.150 | 32 |

| Quantity | Independent | CALC-08 | Δ % | Result (tolerance 3 %) |
|---|---|---|---|---|
| Q̇ per vessel incl. 15 % bridges (W) | 3753.5 | 3718.1 | +0.95 | PASS |

The 3 % tolerance allows for the k-integral vs mean-temperature k (k is convex in T, so the k-integral gives a slightly higher effective k) and for table vs EOS air properties.

**Limitation:** the check was written by the same author and shares the same correlations, so it verifies the numerics, property route and k-averaging, not the choice of correlations. The plausibility comparison (§6) is the only external test.
