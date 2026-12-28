# Datasheet — VLV-Base (Base): Valve schedule (actuated, control, check, manual major)

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)

Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).

| # | Field (assignment §11 ∪ Project §10) | Value |
|---|---|---|
| 1 | Tag / service | XV-101 (S-101 charge inlet isolation, fail-close), XV-102 (3-way divert of off-spec charge to cold header, SC-08), XV-103 (S-102 outlet, fail-close), XV-1A1…XV-1D2 (vessel hot/cold port isolation, actuated), HV-201 (E-201 storage bypass, manual locked-closed), FV-401 (min-flow recirculation), PV-601A (N₂ admit, fail-close), PV-601B (vent, fail-close), NRV-201A/B (pump discharge check), NRV-101 (charge inlet check) |
| 2 | Equipment type | XV: quarter-turn ball or gate with actuator; FV-401: globe control valve, equal %; PV-601A/B: small globe (gas); NRV: swing or dual-plate check |
| 3 | Quantity / sparing | As listed (8 vessel port XVs) |
| 4 | Fluid / phase | Water liquid; PV-601: N₂ / N₂ + steam |
| 5 | Capacity and operating range (turndown) | FV-401: 9.1 m³/h at ΔP 2.12 bar → Kv 6.0, select Kv ≈ 7.5 (+25 %); PV-601A/B: 0–16 kg/h N₂ (vendor sizing) |
| 6 | Flow: normal / min / max | Per line (Line_List.csv) |
| 7 | Temperature: normal / design | 150–210 °C / 230 °C |
| 8 | Pressure: normal / design | 23.2 bar(a) / 27.1 bar(g) loop; pressure class ASME 300 (VERIFY B16.34 P-T rating at 230 °C) |
| 9 | Material of construction | Bodies A216 WCB / A105; trim SS; seats metal (hot water) |
| 10 | Dimensions / volume | XV-101/103 NPS 4; XV-102 NPS 4 3-way; XV-1xx NPS 2; FV-401 NPS 2 (trim per Kv); PV-601A/B DN15 |
| 11 | Thermal duty / heat-transfer area | n/a |
| 12 | Pressure drop / head | Isolation valves in CALC-09 3-K losses (gate K); FV-401 takes pump shut-off head |
| 13 | Power | Actuators: electric or pneumatic (instrument air or N₂ — P12) |
| 14 | Insulation and heat-loss basis | Removable jackets |
| 15 | Corrosion / fouling allowance | Body CA per B16.34 |
| 16 | Connections / nozzles | Flanged |
| 17 | Instrumentation | ZSO/ZSC limit switches on all XV; positioners on FV/PV |
| 18 | Utilities | Actuator air/power |
| 19 | Relief devices / safeguards | Fail positions above (P12 confirms); locked-open on PSV paths |
| 20 | Footprint | In-line |
| 21 | Cleaning / maintenance access | Double isolation on 23 bar hot-water equipment boundaries (P&ID safe-isolation boundaries) |
| 22 | Standard / code to verify | ASME B16.34, IEC 60534 (control valve sizing), B31.3 |
| 23 | Assumptions, uncertainty, margins | Kv by ISO/IEC liquid formula Kv = Q√(SG/ΔP) (incompressible, non-choked — check cavitation at 150 °C with p_v 4.8 bar: P2 ≫ p_v ✓) |
| 24 | Governing equations and calculation references | CALC-11 §6; CALC-09 §6 (authority/VFD) |
| 25 | Normal and upset checks | Throttling not used for flow control (VFD); FV-401 only below 30 % flow; XV-101 closes on LSHH/TSHH (P12) |
