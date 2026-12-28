# CALC-07 Independent check — results

Executed with Python 3.13 + CoolProp 8.0.0. Script: `CALC07_independent.py`.

| Quantity | Independent | CALC-07 | Δ % | Tolerance result |
|---|---|---|---|---|
| Base E_nom (MWh) | 18.41 | 18.41 | +0.000 | PASS |
| Base Δh water (J/kg) — Simpson ∫cp vs h-difference | 2.645e+05 | 2.645e+05 | +0.000 | PASS |
| Base M_act (t) | 250.7 | 250.7 | -0.000 | PASS |
| Base V_gross (m³) | 342.1 | 342.1 | -0.000 | PASS |
| Base expansion ΔV (m³) | 23.22 | 23.22 | -0.000 | PASS |
| Base L_shell by bisection (m) | 9.568 | 9.568 | -0.000 | PASS |
| Base shell t (mm) in US units | 37.48 | 37.45 | +0.074 | PASS |
| Alt-1 e_v (kWh/m³) via ∫cp of oil (cp column) | 90.23 | 90.31 | -0.087 | PASS |
| Alt-1 E_nom (MWh) | 24.13 | 24.13 | +0.000 | PASS |
| Alt-1 V_bed incl. 5 % (m³) | 280.8 | 280.5 | +0.087 | PASS |
| Alt-2 concrete-only e_v (kWh/m³) vs module e_v | 91.81 | 92.09 | -0.299 | PASS |
| Alt-2 e_v vs DLR measured 25.6 kWh/m³ × 140/40 | 89.6 | 92.09 | -2.699 | PASS |
