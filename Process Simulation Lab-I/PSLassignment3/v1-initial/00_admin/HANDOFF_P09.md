# HANDOFF P09 — Hydraulics, Pressure Drop, Pumping

**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P09_acceptance_check.txt` — 6/6 PASS.
**Basis:** P08 decisions were not returned, so the defaults were applied. Layout, lengths, elevations and fittings are **[ASSUMED-ILLUSTRATIVE]** (A-086; isometric `figures/P09_isometric.png`).

## 1. Pump data for P10–P15
| Pump (2 × 100 %, VFD) | Q rated (m³/h) | TDH rated (m) | P_shaft (kW) | Motor (kW) | Input at normal flow (kW) | NPSHa min / required (m) |
|---|---|---|---|---|---|---|
| Base P-201 (cold leg, 150 °C water) | 37.8 | 18.8 | 2.97 | 4.0 | 1.56 | 202 / 4.0 |
| Alt-1 P-101 (tank bottom → S-102) | 36.6 | 58.0 | 8.79 | 11 | 6.85 | 17.8 / 4.0 |
| Alt-1 P-201 (cold leg, 160 °C oil) | 31.0 | 15.6 | 2.01 | 3.0 | 1.06 | 7.5 / 4.0 |
| Alt-2 P-201 (cold leg, 160 °C oil) | 31.0 | 19.3 | 2.48 | 3.0 | 1.29 | 15.0 / 4.0 |

NPSH criterion: ANSI/HI 9.6.1-2017, margin ratio ≥ 1.3 and ≥ 1.0 m, with NPSH3 = 3.0 m assumed (no vendor curve). Pump curves in the plots are illustrative quadratics, not vendor data.

## 2. Lines (Sch 40, selected by velocity limits, SRC-50/51)
| | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Charge in / out | NPS 4 / NPS 4 (branches NPS 2) | NPS 3 / P-101 suction NPS 5, discharge NPS 3 | NPS 3 / NPS 3 |
| Discharge loop | NPS 3, suction NPS 5 | NPS 3, suction NPS 5 | NPS 3, suction NPS 5 |
| Min-flow recirc. R-401 | NPS 2 | NPS 2 | NPS 2 |

Interface requirements at S-101 for the field pump outside the boundary, at normal flow: base 21.6 kPa; Alt-1 107 kPa above the blanket (8.3 m lift to the top distributor); Alt-2 55 kPa.

## 3. Key findings
1. **Placing the discharge pumps on the cold leg is decisive for the base case.** NPSHa is about 200 m at 150 °C, compared with about 56 m on the hot leg, and the cold-leg pump keeps its margin even if the N₂ cushion fails.
2. **The 23 bar vessel pressure is not a pump duty** (SR-4). The base pump head is 11 m at normal flow: friction 36 kPa + HX/strainer/diffusers 60 kPa + thermosiphon 3.6 kPa.
3. **The assumed HX-D ΔP (0.5 bar) is about 50 % of each discharge head.** P11 must replace it (OI-34).
4. **The thermocline bed ΔP is < 1 kPa** (Ergun Re_p ≈ 1, laminar). It is negligible for pumping, but it provides almost no flow-equalising resistance, so the distributor design must prevent channelling (OI-35, R-20).
5. **Alt-1 P-101 head is dominated by the assumed 5 bar(g) return pressure at S-102** (A-086). Its 11 kW motor is the largest pump load of all cases.
6. **Worst-case temperature** is the oil cold restart at 60 °C, with Δp +57 % (Alt-1 P-201) and +53 % (Alt-2 P-201). Motors still cover it.
7. **VFD is preferred.** Authority with throttling is only 0.33–0.39. The percentage savings at turndown are overstated (part-load drive losses not modelled), but the absolute loads are ≤ 7 kW.

## 4. For P13 (utilities/OPEX)
Normal electrical input per case: base 1.56 kW; Alt-1 1.06 kW discharge + 6.85 kW charge; Alt-2 1.29 kW. Use these with operating hours (charge 7 h, discharge 8 h per cycle; 300 cycles/yr).

## 5. Decisions still open (defaults applied)
OI-29 (base N₂ cushion); OI-26/DR-58 (300 °C tank basis); OI-32 (foundation cooling). New: OI-34 (HX-D ΔP), OI-35 (thermocline distributor).
