# HANDOFF P08 — Heat Loss, Insulation, Cool-down

**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P08_acceptance_check.txt` — all PASS.
**Basis:** P07 decisions were not returned, so the defaults were applied (N₂ cushion B; project-specific basis for 300 °C tanks).

## 1. Results for P10, P13, P14, P15
| Item | Base (4 × TK-101) | Alt-1 (TK-201) | Alt-2 (TES-301 block) |
|---|---|---|---|
| Insulation (walls/roof) | **325 mm** mineral wool + Al cladding | **375 mm** | **400 mm** |
| Governing criterion | personnel protection (≤60 °C at 49 °C, calm) and 2 %/day | economic (illustrative costs) | economic (illustrative costs) |
| Steady loss min / mean / max ambient (kW) | 16.2 / 14.9 / 13.8 | 12.0 / 11.5 / 11.1 | 10.6 / 10.1 / 9.8 |
| Daily loss at mean (% E_nom) | 1.94 | 1.15 | 1.10 |
| Same with loss multiplier ×2 / ×3 (U-30) | 3.88 / 5.82 | 2.29 / 3.44 | 2.20 / 3.30 |
| 16 h hold, loss at min ambient (% E_nom) | 1.40 | 0.80 | 0.76 |
| ΔT after 72 h outage at 2 °C (lumped) | 3.2 K | 4.2 K | 4.5 K |
| Foundation | elevated on skirts | soil interface 119 °C > 90 °C → **foundation cooling** | 129 °C → **foundation cooling** |
| Piping loss at mean (120 m, NPS 4, 75 mm) | 5.7 kW | 8.6 kW | 8.6 kW |
| Heat tracing | dead legs only | 0.61 kW to hold oil ≥20 °C at 2 °C ambient; idle line reaches 11 °C after ≈68 h → tracing or drain-back needed only for long winter outages | same |
| Surface-iteration residual | ≤1e-11 | ≤2e-12 | ≤5e-12 |

## 2. Key findings
1. **The base needs the most insulation.** Four small vessels give the highest surface-to-volume ratio, so 325 mm is needed to stay at 2 %/day. Fewer, larger vessels or more insulation are P15 trade-offs (R-12 updated).
2. **Plausibility:** for Sandia's 2.3 MWh tank, the idealised wall/roof model gives 5.2 kW against 12 kW predicted and 20 kW measured by the authors (26–43 %). **Treat the computed losses as lower bounds.** At a ×2 multiplier, the base exceeds the 2 %/day target. → U-30 (×1–3) for P15; OI-33 to find a second dataset.
3. **Storage freeze risk is nil.** Water stores never reach 0 °C (record minimum 1.8 °C). Oil stores take more than 3 years to reach 11 °C. **The lines control freeze and pumpability.**
4. **The Alt-1/Alt-2 flat hot floors need foundation cooling or more foundation insulation** (OI-32, R-19). The base vessels on skirts avoid this.
5. The CALC-07 hold-loss assumption (2 %/day → 1.33 %/16 h) is replaced by computed values: 1.29 % (base), 0.76 % (Alt-1), 0.73 % (Alt-2) per 16 h at mean ambient. The base E_nom changes little. Alt-1/Alt-2 E_nom would fall by about 1 % (to update in P15/P16).

## 3. Not done in P08
- The stratified L2 simulation for f_use (OI-31) is moved to P15/P18. P08's cool-down is lumped.
- The economic thickness uses illustrative costs (A-080/A-081) and is to be replaced in P14/P15.

## 4. Decisions carried forward
- OI-29: base pressurisation (default B, N₂).
- OI-26/DR-58: tank basis for 300 °C oil (default: project-specific).
- New: OI-32, the foundation cooling concept for Alt-1/Alt-2 (P11).
