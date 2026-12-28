# HANDOFF P06 — Equations, Variable Dictionary, Model Formulation

**Date:** 2026-11-21 | **Status:** COMPLETE (draft) — ⛔ **GATE: please confirm the equation set and correlation choices before P07 calculations.**

## 1. Deliverables
| File | Content |
|---|---|
| `01_registers/Equation_Register.csv` / `.md` | 80 equations: 13 assignment equations verbatim plus storage, inventory/tank pressure, hydraulics, heat loss, HX, thermocline/stratification, entropy, exergy, economics. Each has assumptions, source, validity, module and dimensional result |
| `01_registers/Variable_Dictionary.csv` | 77 symbols (A§22 columns plus MATLAB name and module; A§22.1–22.8 mapped) |
| `03_calcs/Dimensional_Checks.md` | pint-executed checks: 80/80 equations plus 11 transcendental-argument checks PASS. The first run had 1 FAIL from a mis-declared LHS in the check script (EQ-C04); it was corrected and recorded |
| `03_calcs/Model_Formulation.md` | L1 steady sizing vs L2 daily-cycle simulation; states per case; integrator, tolerances and events; 8 coupled loops with residuals, tolerances, iteration limits and diagnostics; closure checks; validity vs operating window |
| `04_drawings/Solver_Flowchart.mmd` / `.svg` | A§19 solver/calculation flowchart |
| `00_admin/P06_acceptance_check.txt` | Acceptance log (all PASS) |

**Sign convention:** Q̇ > 0 into the CV; Ẇ > 0 done BY the CV; Ṡ_gen, Ė_D ≥ 0; T₀ = 298.15 K, P₀ = 101.325 kPa.

## 2. Points to note
- **Ergun (EQ-H11)** and **Wakao–Kaguei (EQ-T02)** are not shown to be valid for a bimodal rock+sand bed at φ 0.22–0.25. Both are flagged in outputs and given ±50 % bands (OI-28).
- **Shell thickness (EQ-V10, UG-27 form)** is used in VERIFY status only and is **parametric in allowable stress** until OI-21 is closed.
- **Constant-cₚ forms (EQ-A5.2a, EQ-S02, EQ-E07)** are retained verbatim but are not the default. Over the windows, cₚ rises by +6 % (water), +25 % (T66) and +8 % (quartzite), so the ∫cₚdT and EOS forms are used. EQ-S03 gives the error bound.
- **Cold-start T66 lines** may be laminar or transitional. The regime is selected automatically and the transitional range is flagged.
- Textbook and standard references (SRC-32…42) are registered as **NOT OPENED**. Their bibliographic details are to be verified by P24.

## 3. ⛔ Gate decisions (defaults apply if no answer)
| # | Decision | Default |
|---|---|---|
| G6-1 | Friction factor | Colebrook reference, Haaland check, Churchill transitional only |
| G6-2 | Minor losses | 3-K (Darby), 2-K check |
| G6-3 | External convection | Churchill–Chu, Churchill–Bernstein, flat-plate, Nu³ combination |
| G6-4 | Thermocline | Schumann two-phase with validity flags |
| G6-5 | Entropy/exergy | Transient forms with accumulation (closes OI-07) |
| G6-6 | εₘ floor | 1e-6 kg/s plus cycle-integrated εₘ (closes OI-08) |
| G6-7 | CAPEX/OPEX | Verbatim plus extended EQ-C05/C06 (closes OI-09) |
| G6-8 | Algorithm order | Project §17 order traced to A§6 (closes OI-06) |
| P05 carry-over | DR-55 / OI-26: tank route at 300 °C | Option (b), ASME VIII-1 low-pressure screening |

## 4. P07 needs
The gate decisions above; Design_Basis_v1; the processed data; and OI-21 (allowables). Without allowables, thickness is reported parametrically.
