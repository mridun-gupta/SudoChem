# CALC-13 independent check — results

Independent of `calc13_engine.py`: literal inputs from HANDOFF_P10/P11 and CALC-07; flash fraction via IAPWS-IF97 (`iapws`).

| Check | Hand | Engine | Deviation | Status |
|---|---|---|---|---|
| Base annual electricity (MWh) | 25.53 | 25.53 | +0.00 % | PASS |
| Base annual thermal loss (MWh) | 172.3 | 172.3 | -0.01 % | PASS |
| Alt-1 annual thermal loss (MWh) | 117.9 | 117.9 | -0.01 % | PASS |
| Base CO2 (t/yr) | 17.23 | 17.23 | +0.00 % | PASS |
| Flash fraction 210 °C → 1 atm (–) | 0.2122 | 0.2121 | -0.03 % | PASS |
| Alt-1 degraded oil (t/yr) | 1.023 | 1.02 | -0.27 % | PASS |
| Base DM water (t/yr) | 77.31 | 77.31 | -0.00 % | PASS |

**7/7 PASS.** Tolerance 1 % (0.5 % for the flash fraction; exact for CO₂).
