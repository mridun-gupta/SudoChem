# CALC-09 Independent check — Base P-201 discharge circuit, normal flow

Differences: water properties from the processed P05 table at 25 bar (vs CoolProp at 23.2 bar); Swamee–Jain explicit friction (vs Colebrook); line data re-read from Line_List.csv; loop static integral written separately.

| Term | Independent (kPa) |
|---|---|
| Line friction | 36.28 |
| Equipment (diffusers, HX-D, strainer) | 60.37 |
| Static loop integral | 3.537 |

| Quantity | Independent | CALC-09 | Δ % | Result (tolerance 3 %) |
|---|---|---|---|---|
| Δp_pump normal (kPa) | 100.18 | 100.05 | +0.13 | PASS |
