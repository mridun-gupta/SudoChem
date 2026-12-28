# CALC-08 Independent check — Base vessel TK-101A, mean ambient 27 °C, 5 m/s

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
