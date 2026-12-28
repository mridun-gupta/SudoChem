"""Writes 00_admin/HANDOFF_P10.md and P10_acceptance_check.txt from CALC-10 results."""
import json
B = "/home/claude/ENERGY025"; R = f"{B}/03_calcs"
J = json.load(open(f"{R}/CALC-10_results.json"))["results"]; K = 3.6e6
S = {c: J[f"{c}|design"] for c in ["Base", "Alt-1", "Alt-2"]}; C = {c: J[f"{c}|cold_day"] for c in S}
f = lambda x, n=1: f"{x:,.{n}f}"
L = ["# HANDOFF P10 — Stream Tables and Cycle Balances\n",
     "**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P10_acceptance_check.txt` — 4/4 criteria PASS.",
     "**Basis:** P09 decisions were not returned, so the defaults were applied. Same boundary, product (2 MW_th, HTHW 140 → 180 °C, 8 h/day) and schedule for all three cases. All A-103…A-114 values are [ASSUMED-ILLUSTRATIVE].\n",
     "## 1. Results (per daily cycle, mean ambient 27 °C)\n",
     "| KPI | Base (pressurised water) | Alt-1 (T66 thermocline) | Alt-2 (concrete + T66) |\n|---|---|---|---|"]
rows = [("Charge energy E_ch (MWh)", lambda s: f(s['E_ch'] / 3.6e9, 2)), ("Delivered E_use (MWh)", lambda s: f(s['E_use'] / 3.6e9, 2)),
        ("η_st = E_dis/E_ch", lambda s: f(s['eta_st'], 3)), ("η_rt = E_use/E_ch", lambda s: f(s['eta_rt'], 3)),
        ("Vessel / piping loss (kWh)", lambda s: f"{f(s['Q_tank'] / K, 0)} / {f(s['Q_line'] / K, 0)}"),
        ("Pump electricity (kWh)", lambda s: f(s['W_el'] / K, 1)), ("N₂ / vapour vented (kg)", lambda s: f"{f(s['m_U601'], 1)} / {f(s['m_V702v'], 1)}"),
        ("Make-up medium (kg)", lambda s: f(s['m_M704'], 1)), ("Exergy in, net charge (kWh)", lambda s: f(s['X_ch'] / K, 0)),
        ("Product exergy (kWh)", lambda s: f(s['X_use'] / K, 0)), ("Exergy destruction total (kWh)", lambda s: f(s['XD_total'] / K, 0)),
        ("of which HX-D (kWh)", lambda s: f(s['XD']['hxd'] / K, 0)), ("**η_ex (KPI)**", lambda s: f"**{f(100 * s['eta_ex_KPI'], 1)} %**")]
for l, fn in rows: L.append(f"| {l} | " + " | ".join(fn(S[c]) for c in S) + " |")
L += ["\nClosures: |εₘ| ≤ 2×10⁻⁴ %; energy residual ≤ 1.5×10⁻⁸ of E_ch; Ṡ_gen ≥ 0 for every source and period; constructive vs balance S_gen ≤ 0.43 % per period. These are verification results, not validation (no plant data).\n",
      "## 2. Key findings\n",
      "1. **HX-D is the dominant exergy destruction in all cases** (70 % base, 84 % Alt-1, 71 % Alt-2). The cause is a temperature-window mismatch with the 140 → 180 °C product. The alternatives' 300 °C storage temperature is destroyed in HX-D, so they need 17–20 % more charge exergy for the same product. **η_ex: base 87.6 % vs 74.0 % / 72.8 %.** This strengthens the base selection for this application. It would reverse only for a user needing ≥ 250 °C (DR-30).",
      "2. **The base N₂ cushion is ≈82 mol % steam (DR-61).** Pressure-controlled venting loses ≈217 kg steam + 73 kg N₂ per cycle: ≈166 kWh/cycle (≈1 % of throughput) and ≈68 t/yr of treated make-up. CALC-07's 372 kg N₂/cycle estimate is superseded. **Recommended:** a vent condenser cooled by the cold leg (M4: recovers ≈200 kg steam and ≈118 kWh per cycle). A cold-side cushion vessel (M3) cuts steam venting 79 % but raises N₂ use 3.7×. **OI-29 needs your decision.**",
      "3. **Piping losses ≈ vessel losses** (base 179 vs 275 kWh/cycle). 59–63 % of the piping loss is idle-line cool-down. CALC-08's 120 m steady-flow estimate is superseded for P13 (DR-62; OI-39).",
      "4. **Alt-1 ideal thermocline is thermodynamically infeasible at zero approach** (DR-64): the cₚ(T) shapes of T66 and quartzite differ, which gives a −1.7 K internal pinch. δ = 3 K is adopted, and Alt-1 delivers ≈296 °C. A parametric stratification term adds ≈166 kWh/cycle Ex_D for Alt-1 (≈20 kWh base). A 1-D model is needed (OI-36).",
      "5. **Alt-1 vents ≈12.6 kg T66 vapour per cycle** (≈3.8 t/yr; flammable). CALC-07's formula double-counted the mole fraction (DR-63). A vent condenser is mandatory (OI-38, R-22).",
      "6. **Measures quantified:** M1 insulation +100/+50 mm: −22 to −32 kWh Ex_D and −57 to −103 kWh charge per cycle. M2 VFD vs throttling: the VFD avoids +3 to +4 kWh Ex_D and +4.6 to +5.6 kWh electricity per cycle (confirms P09). M3/M4 as above. M5 temperature-window matching: base 190 °C halves HX-D destruction but needs +51 % inventory; this trade-off goes to P15.\n",
      "## 3. Handoff data\n",
      "| For | Quantity | Base | Alt-1 | Alt-2 |\n|---|---|---|---|---|"]
for lbl, q, fn in [("P11/P13", "Pump electricity kWh/day (cold day)", lambda c: f"{f(S[c]['W_el'] / K, 1)} ({f(C[c]['W_el'] / K, 1)})"),
                   ("P13", "Vessel loss kWh/day (cold day)", lambda c: f"{f(S[c]['Q_tank'] / K, 0)} ({f(C[c]['Q_tank'] / K, 0)})"),
                   ("P13", "Piping loss kWh/day (cold day)", lambda c: f"{f(S[c]['Q_line'] / K, 0)} ({f(C[c]['Q_line'] / K, 0)})"),
                   ("P13", "N₂ kg/day", lambda c: f(S[c]['m_U601'], 2)), ("P13/P14", "Make-up medium kg/day", lambda c: f(S[c]['m_M704'], 2)),
                   ("P11", "Charge flow kg/s (period average)", lambda c: f(S[c]['mch'], 3)),
                   ("P11", "Vent gas kg/day (N₂ + vapour)", lambda c: f(S[c]['m_U601'] + S[c]['m_V702v'], 1))]:
    L.append(f"| {lbl} | {q} | " + " | ".join(fn(c) for c in S) + " |")
L += ["\nStream tables: `03_calcs/stream_tables/` (9 scenario tables + 3 daily totals). Register: `01_registers/Stream_Register.csv` (3 cases × 19 streams).\n",
      "## 4. Decisions requested (defaults apply if no answer)\n",
      "| # | Decision | Default |\n|---|---|---|",
      "| D-10.1 | OI-29 base pressurisation: B + vent condenser (M4) / B + cold-side cushion vessel (M3) / D steam pad | **B + M4** |",
      "| D-10.2 | Accept δ = 3 K (Alt-1) and the parametric EQ-E05 add-on until the 1-D model (OI-36) | Accept |",
      "| D-10.3 | ε_floor = 1 kg/period for εₘ (A-114; closes OI-08 provisionally) | Accept |",
      "| D-10.4 | Carry M5 (lower base T_hot, e.g. 190–200 °C) into P15 as an optimisation variable | Yes |\n",
      "## 5. Files\n",
      "`03_calcs/CALC-10_Balances.md`; `calc10_props.py`, `calc10_engine.py`, `calc10_run.py`, `calc10_report.py`, `calc10_md.py`, `p10_handoff.py`; `CALC-10_results.json` (+ `_full`, `_screening`); "
      "`stream_tables/*.csv`; `figures/P10_cycle_states.png`, `P10_grassmann.png`, `P10_exergy_ranking.png`, `P10_measures.png`; `independent_checks/CALC10_independent.py` + results; "
      "registers listed in Change_Log (pre-P10 copies kept). Run: `python3 calc10_run.py && python3 calc10_report.py && python3 calc10_md.py` (≈2 min)."]
open(f"{B}/00_admin/HANDOFF_P10.md", "w").write("\n".join(L) + "\n")
A = ["PASS closure residuals reported for every balance: mass (per tank, component, overall; 5 periods + cycle × 3 cases), energy (tank + overall), entropy (balance vs constructive), exergy (balance vs Gouy–Stodola) — CALC-10 §5–§8",
     "PASS Ṡ_gen ≥ 0 for every source, period and case (min source term 0 for inactive sources) — CALC-10 §7",
     "PASS exergy destruction ranked (7 sources × 3 cases + EQ-E05 add-on) — CALC-10 §8.1, figures/P10_exergy_ranking.png, P10_grassmann.png",
     "PASS ≥ 2 improvement measures quantified: M1, M2, M3 re-simulated; M4, M5 screening — CALC-10 §9, figures/P10_measures.png",
     "NOTE independent check 9/11 PASS; 2 first-pass hand estimates FAIL (hand method incomplete), revised method PASS; recorded in Change_Log",
     "NOTE validation against measured data NOT RUN (none available)",
     "NOTE RTM rows owned by P10 updated: 43"]
open(f"{B}/00_admin/P10_acceptance_check.txt", "w").write("\n".join(A) + "\n")
print("ok")
