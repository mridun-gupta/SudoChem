# HANDOFF P10 — Stream Tables and Cycle Balances

**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P10_acceptance_check.txt` — 4/4 criteria PASS.
**Basis:** P09 decisions were not returned, so the defaults were applied. Same boundary, product (2 MW_th, HTHW 140 → 180 °C, 8 h/day) and schedule for all three cases. All A-103…A-114 values are [ASSUMED-ILLUSTRATIVE].

## 1. Results (per daily cycle, mean ambient 27 °C)

| KPI | Base (pressurised water) | Alt-1 (T66 thermocline) | Alt-2 (concrete + T66) |
|---|---|---|---|
| Charge energy E_ch (MWh) | 16.62 | 16.30 | 16.33 |
| Delivered E_use (MWh) | 16.00 | 16.00 | 16.00 |
| η_st = E_dis/E_ch | 0.964 | 0.983 | 0.982 |
| η_rt = E_use/E_ch | 0.962 | 0.981 | 0.980 |
| Vessel / piping loss (kWh) | 275 / 179 | 189 / 141 | 171 / 149 |
| Pump electricity (kWh) | 13.3 | 61.3 | 11.3 |
| N₂ / vapour vented (kg) | 72.8 / 216.7 | 3.9 / 12.6 | 0.2 / 0.0 |
| Make-up medium (kg) | 226.7 | 16.0 | 0.2 |
| Exergy in, net charge (kWh) | 5,668 | 6,668 | 6,825 |
| Product exergy (kWh) | 4,978 | 4,978 | 4,978 |
| Exergy destruction total (kWh) | 678 | 1,747 | 1,856 |
| of which HX-D (kWh) | 475 | 1,465 | 1,326 |
| **η_ex (KPI)** | **87.6 %** | **74.0 %** | **72.8 %** |

Closures: |εₘ| ≤ 2×10⁻⁴ %; energy residual ≤ 1.5×10⁻⁸ of E_ch; Ṡ_gen ≥ 0 for every source and period; constructive vs balance S_gen ≤ 0.43 % per period. These are verification results, not validation (no plant data).

## 2. Key findings

1. **HX-D is the dominant exergy destruction in all cases** (70 % base, 84 % Alt-1, 71 % Alt-2). The cause is a temperature-window mismatch with the 140 → 180 °C product. The alternatives' 300 °C storage temperature is destroyed in HX-D, so they need 17–20 % more charge exergy for the same product. **η_ex: base 87.6 % vs 74.0 % / 72.8 %.** This strengthens the base selection for this application. It would reverse only for a user needing ≥ 250 °C (DR-30).
2. **The base N₂ cushion is ≈82 mol % steam (DR-61).** Pressure-controlled venting loses ≈217 kg steam + 73 kg N₂ per cycle: ≈166 kWh/cycle (≈1 % of throughput) and ≈68 t/yr of treated make-up. CALC-07's 372 kg N₂/cycle estimate is superseded. **Recommended:** a vent condenser cooled by the cold leg (M4: recovers ≈200 kg steam and ≈118 kWh per cycle). A cold-side cushion vessel (M3) cuts steam venting 79 % but raises N₂ use 3.7×. **OI-29 needs your decision.**
3. **Piping losses ≈ vessel losses** (base 179 vs 275 kWh/cycle). 59–63 % of the piping loss is idle-line cool-down. CALC-08's 120 m steady-flow estimate is superseded for P13 (DR-62; OI-39).
4. **Alt-1 ideal thermocline is thermodynamically infeasible at zero approach** (DR-64): the cₚ(T) shapes of T66 and quartzite differ, which gives a −1.7 K internal pinch. δ = 3 K is adopted, and Alt-1 delivers ≈296 °C. A parametric stratification term adds ≈166 kWh/cycle Ex_D for Alt-1 (≈20 kWh base). A 1-D model is needed (OI-36).
5. **Alt-1 vents ≈12.6 kg T66 vapour per cycle** (≈3.8 t/yr; flammable). CALC-07's formula double-counted the mole fraction (DR-63). A vent condenser is mandatory (OI-38, R-22).
6. **Measures quantified:** M1 insulation +100/+50 mm: −22 to −32 kWh Ex_D and −57 to −103 kWh charge per cycle. M2 VFD vs throttling: the VFD avoids +3 to +4 kWh Ex_D and +4.6 to +5.6 kWh electricity per cycle (confirms P09). M3/M4 as above. M5 temperature-window matching: base 190 °C halves HX-D destruction but needs +51 % inventory; this trade-off goes to P15.

## 3. Handoff data

| For | Quantity | Base | Alt-1 | Alt-2 |
|---|---|---|---|---|
| P11/P13 | Pump electricity kWh/day (cold day) | 13.3 (13.3) | 61.3 (61.4) | 11.3 (11.3) |
| P13 | Vessel loss kWh/day (cold day) | 275 (307) | 189 (206) | 171 (187) |
| P13 | Piping loss kWh/day (cold day) | 179 (201) | 141 (154) | 149 (162) |
| P13 | N₂ kg/day | 72.81 | 3.87 | 0.18 |
| P13/P14 | Make-up medium kg/day | 226.71 | 15.99 | 0.20 |
| P11 | Charge flow kg/s (period average) | 8.864 | 7.474 | 7.074 |
| P11 | Vent gas kg/day (N₂ + vapour) | 289.5 | 16.5 | 0.2 |

Stream tables: `03_calcs/stream_tables/` (9 scenario tables + 3 daily totals). Register: `01_registers/Stream_Register.csv` (3 cases × 19 streams).

## 4. Decisions requested (defaults apply if no answer)

| # | Decision | Default |
|---|---|---|
| D-10.1 | OI-29 base pressurisation: B + vent condenser (M4) / B + cold-side cushion vessel (M3) / D steam pad | **B + M4** |
| D-10.2 | Accept δ = 3 K (Alt-1) and the parametric EQ-E05 add-on until the 1-D model (OI-36) | Accept |
| D-10.3 | ε_floor = 1 kg/period for εₘ (A-114; closes OI-08 provisionally) | Accept |
| D-10.4 | Carry M5 (lower base T_hot, e.g. 190–200 °C) into P15 as an optimisation variable | Yes |

## 5. Files

`03_calcs/CALC-10_Balances.md`; `calc10_props.py`, `calc10_engine.py`, `calc10_run.py`, `calc10_report.py`, `calc10_md.py`, `p10_handoff.py`; `CALC-10_results.json` (+ `_full`, `_screening`); `stream_tables/*.csv`; `figures/P10_cycle_states.png`, `P10_grassmann.png`, `P10_exergy_ranking.png`, `P10_measures.png`; `independent_checks/CALC10_independent.py` + results; registers listed in Change_Log (pre-P10 copies kept). Run: `python3 calc10_run.py && python3 calc10_report.py && python3 calc10_md.py` (≈2 min).
