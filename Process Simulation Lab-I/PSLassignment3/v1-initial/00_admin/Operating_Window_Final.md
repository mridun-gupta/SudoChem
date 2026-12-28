# Operating Window — FINAL (ENERGY-025, P20)

**Status: FINAL for the preliminary academic design.** This document supersedes `Operating_Window_Draft.md`, which is kept for the record. It is not a certified operating envelope (SR-6).

- **Model.** Every edge below comes from the MATLAB/Octave engine. Points were evaluated with the steady surrogate around the full-chain anchors (A-183). Constraints CON-01…CON-16 were checked at every point.
- **Evidence.** `05_matlab/outputs/20261125_054758_sensitivity/tables/operating_window.csv`, `opt_summary.csv`, `opt_active_constraints.csv`, `opt_robustness_<case>.csv`, `m1_violation_fraction.csv`, and the sweep CSVs in `sweeps/`.
- **Anchors.** The main runs are `20261125_050949_A_379e86d7` (Base), `20261125_050949_B_ac4a08d5` (Alt-1) and `20261125_051307_D_71d347d0` (Alt-2).
- **Run environment.** GNU Octave 8.4.0. MATLAB NOT RUN.

## Method

1. **Lower and upper limits.** Each limit is the edge of the contiguous feasible interval that contains the anchor value. Every other input stays at the anchor. The "set by" column gives the constraint violated at the next swept value; "end of swept range" means the plan range was feasible to its end.
2. **2-D studies** are sliced at the anchor value of the other variable:
   - S-02: T_hot at the anchor T_cold, and T_cold at the anchor T_hot.
   - S-07: ambient at the design wind.
   - S-11: diameter at the anchor vessel count.
3. **Design versus operating flow.** The design checks are CON-06/07, velocity at 1.25 × flow, and CON-15c, E-201 ΔP ≤ 0.5 bar at design flow. For operation at a flow ratio r on the as-built lines, the velocity and NPSH checks use the actual flow (DR-97, DR-98, A-186).
4. **"Optimiser"** is the constrained LCOH minimum. The method is a block-coordinate grid search followed by a compass search, with infeasible points rejected (DR-96). Insulation thickness stays on a 25 mm grid (A-185).
5. **"Recommended"** adds engineering judgement where the optimum sits on an uncertain constraint. Each such case is stated.

## 1. Base case (pressurised water, TK-101)

| Variable | Anchor | Lower (set by) | Upper (set by) | Optimiser | Recommended | Comment |
|---|---|---|---|---|---|---|
| T_hot | 210 °C | 200 °C (CON-06: at 195 °C the larger flow exceeds 1.0 m/s in the suction line) | 210 °C (CON-04 subcooling, CON-16 PAHH/PSV, CON-16b design pressure, CON-02b fill) | 210 °C | **210 °C** | LCOH falls with T_hot (larger ΔT, less water). The pressure rating caps it at 210 °C. At 215 °C, LCOH would be −0.53 INR/kWh_th, but this needs a higher design pressure (OI-76). |
| T_cold | 150 °C | 150 °C (CON-12: user return 140 °C + 10 K; CON-02b) | 160 °C (end of plan range) | 150 °C | **150 °C** | Each +5 K costs ≈ +0.6 INR/kWh_th (S-02). |
| N₂ cushion | 23.196 bar(a) | 23.196 bar(a) (CON-04: T_sat − T_hot ≥ 10 K) | 23.20 bar(a) (CON-16: PAHH = p + 1.3 ≤ 26.0 − 1.5) | 23.196 | **23.2 bar(a) set point; zero design freedom** | The draft band of 22.4–24.0 bar(a) is the alarm band (PAL/PAH) around the set point, not a design window. The set point itself has a 0.004 bar window. To create margin: raise the design pressure, accept < 10 K subcooling, or lower T_hot (OI-76). |
| Storage-side flow r | 1.0 | 0.30 (end of range; FV-401 minimum flow below) | 1.25 (end of range) | — | **0.30–1.25** | Delivered T at r with both flows scaled stays at the user set point (S-13). |
| Discharge-line NPS (L-201/203) | 3 | 3 (CON-07 at NPS 2.5) | 6 | 5 | **4 or 5** | NPS 5 is 0.034 INR/kWh_th cheaper than NPS 3: the smaller Δp drops the P-201 motor from 4 kW to 2.2 kW. P15 found NPS 3 because its TAC omitted pump and motor capital. The difference is within the cost-model uncertainty. |
| Insulation t | 0.325 m | 0.325 m (CON-09 + CON-10 at 0.30) | 0.60 m | 0.325 m | **0.35 m** | At 0.325 m, CON-09/10 are violated in 40 %/46 % of the uncertainty samples (k_ins ×0.9–1.2, ambient, wind). One 25 mm step more costs about +0.005 INR/kWh_th (OI-82). |
| Vessels N × D | 4 × 3.2 m | D 3.0–3.6 m at N = 4 (CON-15a H/D, H) | | 3 × 3.225 m | **3 × 3.2–3.3 m** | −0.58 INR/kWh_th versus 4 × 3.2. H/D is at its 4.5 limit (CON-15a active). N = 2 is cheaper still but outside the CALC-07 search set (OI-79). |
| Ambient / wind | 27 °C, 5 m/s | 2 °C / 0 m/s | 46 °C / 10 m/s | — | **2–46 °C, 0–10 m/s** | No constraint is violated anywhere on the 72-point grid. Loss is 16.1 kW at 2 °C and 13.8 kW at 46 °C (S-07). |
| Discharge power / duration | 2.0 MW_th, 8 h | 1.25 MW_th, 5 h (no admissible N × D) | 2.0 MW_th, 8 h (CON-02 fill at 2.25 MW / 9 h) | — | Design point | The Base vessel family has no margin for more duty. Higher power also violates CON-06 (suction NPS 5 limit at ≥ 2.5 MW). |
| Pump efficiency | 0.60 | 0.45 | 0.75 | — | — | No constraint is active. LCOH spread is 0.05 INR/kWh_th. |

## 2. Alt-1 (T66 + quartzite thermocline, TK-201)

| Variable | Anchor | Lower (set by) | Upper (set by) | Optimiser | Recommended | Comment |
|---|---|---|---|---|---|---|
| T_hot | 300 °C | 260 °C (end) | 320 °C (end; CON-05 limit 330 °C) | 307.5 °C | **300 °C** | The optimum needs a charge supply above the design 300 °C. No source constraint exists yet (OI-80), so the design-basis value is kept. |
| T_cold | 160 °C | 150 °C (end) | 180 °C (end) | 150 °C | **150–160 °C** | 150 °C is cheaper but leaves only the 10 K CON-12 margin to the user return. |
| Discharge cut-off | 180 °C | 180 °C (CON-11 at 175 °C) | 185 °C | — | **≥ 180 °C** | Deliverable temperature. |
| Storage-side flow r | 1.0 | 0.30 | 1.25 | — | **0.30–1.25** | Cold-restart NPSH margin falls from 14.4 m at r = 0.3 to 4.8 m at r = 1.25 (S-13). |
| Discharge-line NPS | 3 | 3 (CON-07 at 2.5) | 6 | 3 | **3** | |
| Insulation t | 0.375 m | 0.30 m (CON-09 at 0.275) | 0.60 m | 0.30 m | **0.325 m** | At 0.30 m, CON-09 is violated in 66 % of the uncertainty samples (OI-82). |
| Bed H/D | 1.04 | 0.8 (end) | 1.4 (CON-15a at 1.5) | 1.5 (at the limit) | **1.2–1.4** | −0.04 INR/kWh_th at the limit. Bearing and aspect limit A-064/CALC-07 apply. |
| Ambient / wind | | 2 °C / 0 | 46 °C / 10 | — | **2–46 °C** | All feasible. |
| P-201 cold restart | NPSH margin ≥ 1 m | — | — | — | **Restart only on warm suction** | In M-1, 85 % of samples violate CON-08 at the 60 °C cold restart (viscosity, K uncertainty). Warm the suction line with tracing first (OI-83). |

## 3. Alt-2 (concrete modules with T66 registers, TES-301A–D)

| Variable | Anchor | Lower (set by) | Upper (set by) | Optimiser | Recommended | Comment |
|---|---|---|---|---|---|---|
| T_hot | 300 °C | 260 °C (end) | 320 °C (end) | 302.5 °C | **300 °C** | As Alt-1 (OI-80). |
| T_cold | 160 °C | 155 °C (CON-11: E-201 temperature cross at 150 °C) | 180 °C (end) | 158.75 °C | **160 °C** | Before DR-102 was fixed, the optimiser moved T_cold to 175 °C because a 5-module point was costed as 4 registers. After the fix, the LCOH surface is flat (±0.02) between 155 and 165 °C. |
| User return T_ret | 140 °C | 130 °C (end) | 145 °C (CON-11 at 150 °C) | — | **≤ 145 °C** | |
| Discharge cut-off | 180 °C | 180 °C (CON-11) | 185 °C | — | **≥ 180 °C** | |
| Storage-side flow r | 1.0 | 0.30 | 1.25 | — | **0.30–1.25** | |
| Discharge-line NPS | 3 | 3 (CON-07) | 6 | 3 | **3** | |
| Insulation t | 0.40 m | 0.30 m (CON-09) | 0.60 m | 0.30 m | **0.325 m** | 67 % of samples violate CON-09 at 0.30 m (OI-82). |
| Ambient / wind | | 2 °C / 0 | 46 °C / 10 | — | **2–46 °C** | All feasible. The foundation interface without cooling exceeds 90 °C, so FC-301 must run whenever the store is hot (CON-14, report only). |

## 4. Turndown (all cases)

Continuous operation stays between **30 % and 125 % of design storage-side flow**, which is 0.6–2.5 MW_th. This confirms the draft.

- No velocity, NPSH (normal operation) or E-201 design constraint binds inside this band once the design checks are applied at the actual flow.
- **Below 30 %**, the pump runs on FV-401 minimum-flow recirculation. CT-09 showed that at 20 % with FV-401 stuck closed nothing trips (OI-72).
- **Alt-1 cold restart** is the exception, as noted in §2.

## 5. Differences from the draft and why

1. **N₂ cushion (Base).** The draft listed 22.4–24.0 bar(a) as the window. The final window is only the set point, because CON-04 and CON-16 meet at 23.2 bar(a) (S-15: every swept value from 21.5 to 24.0 bar(a) violates one of them).
2. **Base T_hot lower edge.** The draft gave 205 °C on stratification quality. The model gives 200 °C (CON-06). Stratification quality is not modelled, so the draft value stays as an operating limit (TAL-101).
3. **Base vessel arrangement.** The optimiser prefers 3 vessels of ≈ 3.2 m over the anchor 4 × 3.2 m, a 4.8 % LCOH reduction. Whether N ≥ 3 must hold, and whether any N may be chosen, is a user decision (OI-79).
4. **Insulation.** The minimum feasible thickness matches P15 (Base 325 mm, Alt 300 mm). The final recommendation is one step thicker for robustness (OI-82).
5. **Discharge NPS.** P15 gave NPS 3 (TAC of pipe and pumping only). The final result is NPS 4–5 for Base, because pump and motor capital follow the motor size steps. For Alt-1 and Alt-2 it is NPS 3 or 4 (cost differences < 0.01 INR/kWh_th).
