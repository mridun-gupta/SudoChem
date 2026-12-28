# ENERGY-025 — Verification & Validation Plan v0.1 (P04)

## Definitions (P§21)

| Term | Meaning |
|---|---|
| **Verification** | The implementation solves the stated equations correctly |
| **Validation** | The model adequately represents the real physical system |

Neither is claimed from a MATLAB run or solver convergence alone. Status uses PASS / FAIL / BLOCKED / NOT RUN / NOT APPLICABLE, and every PASS needs an evidence path.

## Benchmark cases (frozen in P16)

| Case | Definition | Purpose |
|---|---|---|
| A | Base C8 at design (2 MW_th, 8 h, 210/150 °C, mean ambient) | Reference regression |
| B | Alt-1 C5 at design (300/160 °C) | Technology cross-check; Ergun ΔP path |
| C | Alt-2 C7 at design | Solid-media path |
| D | Boundary: base at 30 % turndown, 2 °C ambient, 72 h extended hold | Limits: min flow, NPSH, cool-down |

## Verification tests (planned → Verification_Matrix.csv)

| Group | Checks |
|---|---|
| Dimensional / units | Every equation (P06); unit-conversion round trips |
| Conservation | Mass closure εₘ (verbatim + absolute residual, DR-10); energy closure; S_gen ≥ 0; Gouy–Stodola consistency |
| Limiting cases | ṁ → 0 ⇒ friction ΔP → 0; insulation thickness → ∞ ⇒ Q̇_loss → 0; T_hot → T_cold ⇒ E_nom → 0; ε_bed → 1 ⇒ Ergun → empty-tube flow |
| Expected trends | Turbulent ΔP ∝ ~v^1.75–2; loss ↓ with insulation; cool-down faster at low ambient; pump power ∝ Q_v·H |
| Independent re-derivation | Fresh session (P22): standalone Python recalculation of stored energy, inventory, vessel volume, heat loss, discharge-circuit ΔP, pump power, S_gen/Ex_D, CAPEX |
| Control logic | Fault injection: utility loss, sensor frozen/drift/out-of-range, valve stuck, pump trip, comms loss, off-spec T_S302, high/low level, loss of subcooling (base) |
| Solver | Convergence and residual logging for every iterative solve (DR-33) |
| Regression | Cases A–D within frozen tolerances after every change |

## Validation sources (to be verified in P05)

| Quantity | Source | Status |
|---|---|---|
| Stratified pressurised-water usable capacity | Heineken Seville: 68 MWh in ~800 m³ at 120–210 °C / 25 bar (P03 check implies ≈0.83 usable) [SP-16] | Plausibility only (one data point) |
| Oil–rock thermocline behaviour | Solar One thermal-storage reports (OSTI 5873493; Pacheco 2002) [SP-18] | To open in P05 |
| Tank heat-loss magnitude | Prieto et al. 2024 (~1 K/day, large salt tanks) [SP-08]; Lleida pilot wall/bottom flux | Order-of-magnitude |
| Concrete storage performance | DLR/Züblin test module; EnergyNest Masdar verification [SP-20, SP-25] | To open in P05 |
| Property data | IAPWS (water); Eastman TF8695 (T66); rock/concrete literature | P05 |

The validation level will be reported honestly in P23: plausibility check, partial validation, or not validated.
