# Benchmark cases — ENERGY-025 (frozen P16, 2026-11-22)

These files are the reference that `validation_checks.m` and the MATLAB test suite must reproduce (P19–P22). They were produced by `03_calcs/p16_audit.py` from the Phase 2 calculation set after the P16 consistency audit.

| File | Content |
|---|---|
| `Case_A_inputs.json` | Base case at design conditions |
| `Case_B_inputs.json` | Alt-1 (T66 thermocline) at design conditions — alternative technology |
| `Case_C_inputs.json` | Boundary case: Alt-1, design-minimum ambient 2 °C, turndown 0.30, maximum viscosity (60 °C cold restart), personnel check 49 °C calm |
| `Case_D_inputs.json` | Alt-2 (concrete modules) at design conditions |
| `expected_outputs.csv` | 222 frozen outputs: Case, ID, Quantity, Symbol, Expected, Unit, Tol_type (rel/abs/exact), Tolerance, Calc_ref, Source, Notes |
| `Limiting_Cases.csv` | 18 limiting-case unit tests (inputs, expected, tolerance, MATLAB module, Python result) |

**Comparison rule:**
- **rel:** |MATLAB − Expected| ≤ Tolerance × |Expected|.
- **abs:** |MATLAB − Expected| ≤ Tolerance.
- **exact:** equal.

Any FAIL is reported as FAIL. Do not change tolerances to obtain a PASS; a change needs a Change_Log entry.

**What these cases verify.** They check that the MATLAB code solves the same equations as the Phase 2 calculations, which is verification. They do not show that the model represents a real plant, which would be validation; see Validation_Plan.md.

