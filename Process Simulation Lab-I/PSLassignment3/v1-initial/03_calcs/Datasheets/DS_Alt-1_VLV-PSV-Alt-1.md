# Datasheet — VLV/PSV-Alt-1 (Alt-1): Valve and relief schedule (oil system)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | XV-101/XV-103 (charge isolation), XV-102 (off-spec divert), XV-201 (discharge isolation), FV-401 (min-flow), PCV-601 (blanket), PVRV-201/302, PSV-301 (user side), PSV-201 (oil side thermal relief of blocked-in HX/register), NRV-201A/B, NRV-101A/B |
| 2 | Equipment type | As base; fire-safe valves for oil service (API 607 type, VERIFY) |
| 3 | Quantity / sparing | As listed |
| 4 | Fluid / phase | T66; N₂ |
| 5 | Capacity and operating range (turndown) | FV-401: 7.4 m³/h at 1.75 bar → Kv 5.4, select ≈ 6.7 |
| 6 | Flow: normal / min / max | Per Line_List |
| 7 | Temperature: normal / design | 150–300 °C / 330 °C |
| 8 | Pressure: normal / design | ≤ 10 bar(g); ASME class 150/300 (VERIFY P-T at 330 °C) |
| 9 | Material of construction | WCB/A105, SS trim, graphite packing |
| 10 | Dimensions / volume | Line size; FV-401 NPS 2 |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | In CALC-09 |
| 13 | Power | Actuators |
| 14 | Insulation and heat-loss basis | Removable jackets |
| 15 | Corrosion / fouling allowance | B16.34 |
| 16 | Connections / nozzles | Flanged (minimise flanges in oil service — leak/fire) |
| 17 | Instrumentation | Limit switches, positioners |
| 18 | Utilities | Actuator air/power |
| 19 | Relief devices / safeguards | PSV/PVRV sizing NOT RUN — P14 |
| 20 | Footprint | In-line |
| 21 | Cleaning / maintenance access | Drain to TK-703 |
| 22 | Standard / code to verify | B16.34, IEC 60534, API 607, API 2000 (venting) — VERIFY |
| 23 | Assumptions, uncertainty, margins | Kv liquid formula; viscosity correction negligible at 160 °C (μ ≈ 1.3 mPa·s) |
| 24 | Governing equations and calculation references | CALC-11 §6 |
| 25 | Normal and upset checks | Fire case relief and oil-spill bunding: P14 |
