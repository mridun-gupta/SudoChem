# CALC-10 independent check — results

Script: `independent_checks/CALC10_independent.py` (does not import the engine). Tolerances are screening-level and stated per item.

| # | Item | Hand / independent | Engine | Δ % | Tolerance % | Status | Method |
|---|---|---|---|---|---|---|---|
| 1 | Product exergy X_use (kWh/cycle) | 4,978.243 | 4,978.242 | -0.00 | ±0.5 | PASS | hand: ṁ_u[(Δh) − T₀Δs]·8 h − user-side flow work |
| 2 | HX-D exergy destruction (kWh/cycle) | 471.873 | 474.503 | +0.56 | ±2.0 | PASS | hand: steady HX at mean inlet T, 8 h |
| 3 | Discharge storage flow (kg/s, normal) | 7.780 | 7.713 | -0.86 | ±1.0 | PASS | engine D2 average 7.7129 kg/s (Stream_Register) |
| 4 | Steam vented per cycle (kg) — first-pass (volume swing only) | 170.930 | 216.719 | +26.79 | ±3.0 | FAIL | ΔV = swing 223.3 t × (1/ρ_h − 1/ρ_c) = 18.23 m³ × ρ_g,sat |
| 5 | N₂ vented per cycle (kg) — first-pass (volume swing only) | 57.931 | 72.818 | +25.70 | ±3.0 | FAIL | ΔV × ρ_N₂(T_h, p − p_sat) |
| 6 | N₂ vented per cycle (kg) — revised (volume + T_h effect) | 72.671 | 72.818 | +0.20 | ±5.0 | PASS | N₂ in gas space at start minus end of charge (pressure-controlled) |
| 7 | Steam vented per cycle (kg) — revised | 208.717 | 216.719 | +3.83 | ±5.0 | PASS | vented N₂ × mean vapour/N₂ mass ratio of the gas space |
| 8 | Storage heat loss (kWh/cycle) | 294.359 | 275.085 | -6.55 | ±10.0 | PASS | linear-in-ΔT scaling of CALC-08 all-hot loss; crude hot share |
| 9 | Charge energy E_ch (kWh/cycle) | 16,624.429 | 16,624.381 | -0.00 | ±0.2 | PASS | hand first-law sum: E_use − W_user + losses + vent (209 °C) + drain − W_el |
| 10 | Stratification add-on Ex_D (kWh/cycle) | 19.877 | 19.668 | -1.05 | ±3.0 | PASS | constant cₚ = 4.45 kJ/kg·K vs IAPWS in engine |

**Item 11 — Alt-1 δ = 0 feasibility (independent of the pinch routine):** entropic mean temperature of oil T̄_o = 502.50 K, of the bed composite T̄_m = 501.35 K over 160–300 °C. Discharge with zero approach at both ends gives S_gen per J = 1/T̄_o − 1/T̄_m = -4.576e-06 J/K per J → NEGATIVE: infeasible, confirms the engine pinch result.

