# HANDOFF — P22: Independent verification

| Item | Value |
|---|---|
| Phase / prompt | Phase 4, P22 |
| Date | 2026-11-25 |
| Runtime | Python 3.13.18 + CoolProp 8.1.0. GNU Octave 8.4.0 installed but unusable (engine files absent). MATLAB NOT RUN. |
| Acceptance criteria | (1) Every verification item has a status and evidence: **met** (32 items). (2) ≥ 3 cases executed, or NOT RUN with a reason: **BLOCKED.** Engine cases could not be executed (D22-01). Case A was recomputed independently. B, C and D are NOT RUN (D22-07). (3) Defect list complete for what could be inspected: **met** (12 entries). |
| Phase 4 status | **Not complete.** Do not mark A§21 PASS. |

## Results

- **Independent Case A recomputation:** 58/58 compared quantities PASS. This covers capacity, inventory, vessel, ΔP, pump, NPSH, heat loss (shell 0.05 %; total +3.8 % at a widened tolerance), exergy screening, CAPEX/OPEX/LCOH, limiting cases and trends.
- **Verification matrix (V-22.01…32):**

| Status | Count |
|---|---|
| PASS | 21 |
| FAIL | 4 (D22-02/03/04/05) |
| BLOCKED | 6 |
| NOT RUN | 1 |

## Defects for P23 (by priority)

1. **D22-01 (CRITICAL).** Upload the full `05_matlab/` tree: `tests/`, `config/`, `data/` and every `+package`, plus the GUI subpackages. Without it, `run_tests`, Cases A–D, the closures, the control tests and the line-level equation audit stay BLOCKED.
2. **D22-04.** Enforce E-201 ΔP fixed-point convergence in `main.m`.
3. **D22-03.** Resolve the double meaning of E_use (16.57 vs 16.00 MWh).
4. **D22-02.** Bring `Equation_Register.csv` statuses and evidence up to date.
5. **D22-09 / D22-10 (carried).** CT-09 (OI-72) and PRCC convergence (OI-81).
6. **D22-05, D22-06, D22-08, D22-11.** Low severity.
7. **D22-07.** Extend the independent script to Cases B, C and D once the T66 and quartzite tables are available.

## What to do after D22-01 is fixed

```
octave --no-gui --eval "cd 05_matlab; ctx = START_HERE('Tests',true); run_tests('all')"
python3 -I 06_tests/independent/indep_caseA.py
```

Then re-run P22 steps 1, 3 and 4 and update the BLOCKED rows.

## Registers

`01_registers/Verification_Matrix.csv` (the register) was not overwritten. The P22 matrix is a separate file: `06_tests/Verification_Matrix.csv`. Merge in P23.
