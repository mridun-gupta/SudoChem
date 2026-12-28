# ENERGY-025 — Dimensional Checks (P06)

**Method.** Each variable is assigned a pint quantity of magnitude 1 in its declared SI unit (`Variable_Dictionary.csv`). The LHS and RHS expressions of every equation are evaluated, and their dimensionalities are compared. A sum of terms with different dimensions raises an error and counts as FAIL. Pure numbers and dimensionless groups are treated as dimensionless. This tests **dimensional consistency only**; it does not test coefficients or correctness.

Script: `03_calcs/independent_checks/P06_equation_register.py`. Executed 2026-11-21 with Python 3.13 and pint 0.26.2.

| Eq ID | LHS units (SI base) | RHS units (SI base) | Result |
|---|---|---|---|
| EQ-A5.1 | kilogram / second | kilogram / second | PASS |
| EQ-A5.2a | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-A5.2b | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-A5.3 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-A5.4 | kilogram * meter ** 2 / kelvin / second ** 3 | kilogram * meter ** 2 / kelvin / second ** 3 | PASS |
| EQ-A5.5a | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-A5.5b | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-A5.6a | meter ** 2 | meter ** 2 | PASS |
| EQ-A5.6b | meter ** 3 | meter ** 3 | PASS |
| EQ-A7.12 | dimensionless | dimensionless | PASS |
| EQ-A8.15 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-A16.17 | dimensionless | dimensionless | PASS |
| EQ-A17.12 | 1 / second | 1 / second | PASS |
| EQ-S01 | kilogram * meter ** 2 / second ** 2 | kilogram * meter ** 2 / second ** 2 | PASS |
| EQ-S02 | kilogram * meter ** 2 / second ** 2 | kilogram * meter ** 2 / second ** 2 | PASS |
| EQ-S03 | kilogram * meter ** 2 / second ** 2 | kilogram * meter ** 2 / second ** 2 | PASS |
| EQ-S04 | kilogram * meter ** 2 / second ** 2 | kilogram * meter ** 2 / second ** 2 | PASS |
| EQ-S05 | kilogram * meter ** 2 / second ** 2 | kilogram * meter ** 2 / second ** 2 | PASS |
| EQ-S06 | kilogram * meter ** 2 / second ** 2 | kilogram * meter ** 2 / second ** 2 | PASS |
| EQ-S07 | dimensionless | dimensionless | PASS |
| EQ-V01 | kilogram / second | kilogram / second | PASS |
| EQ-V02 | meter ** 3 | meter ** 3 | PASS |
| EQ-V03 | meter ** 3 | meter ** 3 | PASS |
| EQ-V04 | meter ** 3 | meter ** 3 | PASS |
| EQ-V05 | kilogram / meter / second ** 2 | kilogram / meter / second ** 2 | PASS |
| EQ-V06 | kilogram / meter / second ** 2 | kilogram / meter / second ** 2 | PASS |
| EQ-V07 | kilogram * meter ** 2 / second ** 2 | kilogram * meter ** 2 / second ** 2 | PASS |
| EQ-V08 | meter ** 3 / second | meter ** 3 / second | PASS |
| EQ-V09 | kilogram / meter / second ** 2 | kilogram / meter / second ** 2 | PASS |
| EQ-V10 | meter | meter | PASS |
| EQ-H01 | meter / second | meter / second | PASS |
| EQ-H02 | dimensionless | dimensionless | PASS |
| EQ-H03 | dimensionless | dimensionless | PASS |
| EQ-H04 | dimensionless | dimensionless | PASS |
| EQ-H05 | dimensionless | dimensionless | PASS |
| EQ-H06 | dimensionless | dimensionless | PASS |
| EQ-H07 | kilogram / meter / second ** 2 | kilogram / meter / second ** 2 | PASS |
| EQ-H08 | kilogram / meter / second ** 2 | kilogram / meter / second ** 2 | PASS |
| EQ-H09 | kilogram / meter / second ** 2 | kilogram / meter / second ** 2 | PASS |
| EQ-H10 | kilogram / meter / second ** 2 | kilogram / meter / second ** 2 | PASS |
| EQ-H11 | kilogram / meter ** 2 / second ** 2 | kilogram / meter ** 2 / second ** 2 | PASS |
| EQ-H12 | meter | meter | PASS |
| EQ-H13 | meter | meter | PASS |
| EQ-H14 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-H15 | meter | meter | PASS |
| EQ-L01 | kelvin * second ** 3 / kilogram / meter ** 2 | kelvin * second ** 3 / kilogram / meter ** 2 | PASS |
| EQ-L02 | kilogram / kelvin / second ** 3 | kilogram / kelvin / second ** 3 | PASS |
| EQ-L03 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-L04 | dimensionless | dimensionless | PASS |
| EQ-L05 | dimensionless | dimensionless | PASS |
| EQ-L06 | dimensionless | dimensionless | PASS |
| EQ-L07 | dimensionless | dimensionless | PASS |
| EQ-L08 | dimensionless | dimensionless | PASS |
| EQ-L09 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-L10 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-L11 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-X01 | kelvin | kelvin | PASS |
| EQ-X02 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-X03 | dimensionless | dimensionless | PASS |
| EQ-X04 | kelvin * second ** 3 / kilogram | kelvin * second ** 3 / kilogram | PASS |
| EQ-T01 | kilogram / meter / second ** 3 | kilogram / meter / second ** 3 | PASS |
| EQ-T02 | kilogram / kelvin / meter / second ** 3 | kilogram / kelvin / meter / second ** 3 | PASS |
| EQ-T03 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-T04 | kelvin * second ** 3 / kilogram / meter ** 2 | kelvin * second ** 3 / kilogram / meter ** 2 | PASS |
| EQ-E01 | kilogram * meter ** 2 / kelvin / second ** 3 | kilogram * meter ** 2 / kelvin / second ** 3 | PASS |
| EQ-E02 | meter ** 2 / kelvin / second ** 2 | meter ** 2 / kelvin / second ** 2 | PASS |
| EQ-E03 | kilogram * meter ** 2 / kelvin / second ** 3 | kilogram * meter ** 2 / kelvin / second ** 3 | PASS |
| EQ-E04 | kilogram * meter ** 2 / kelvin / second ** 3 | kilogram * meter ** 2 / kelvin / second ** 3 | PASS |
| EQ-E05 | kilogram * meter ** 2 / kelvin / second ** 2 | kilogram * meter ** 2 / kelvin / second ** 2 | PASS |
| EQ-E06 | meter ** 2 / second ** 2 | meter ** 2 / second ** 2 | PASS |
| EQ-E07 | meter ** 2 / second ** 2 | meter ** 2 / second ** 2 | PASS |
| EQ-E08 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-E09 | dimensionless | dimensionless | PASS |
| EQ-X10 | kilogram * meter ** 2 / second ** 3 | kilogram * meter ** 2 / second ** 3 | PASS |
| EQ-C01 | dimensionless | dimensionless | PASS |
| EQ-C02 | dimensionless | dimensionless | PASS |
| EQ-C03 | 1 / second | 1 / second | PASS |
| EQ-C04 | second ** 2 / kilogram / meter ** 2 | second ** 2 / kilogram / meter ** 2 | PASS |
| EQ-C05 | dimensionless | dimensionless | PASS |
| EQ-C06 | 1 / second | 1 / second | PASS |

## Transcendental-function arguments (must be dimensionless)

| Eq ID | Argument | Result |
|---|---|---|
| EQ-H04 | Colebrook log argument ε_r/(3.7D) | PASS |
| EQ-H04 | Colebrook log argument 2.51/(Re√f) | PASS |
| EQ-H05 | Haaland log argument | PASS |
| EQ-H06 | Churchill 7/Re, ε_r/D | PASS |
| EQ-H08 | 3-K D_n in inches — dimensional empirical: D_n must be passed as number in inches | PASS |
| EQ-H11 | Ergun (1−φ), φ³ | PASS |
| EQ-L01 | ln(r₂/r₁) | PASS |
| EQ-L04 | Ra_L | PASS |
| EQ-X03 | exp(−NTU) | PASS |
| EQ-E07 | ln(T/T₀) | PASS |
| EQ-C03 | (1+i)^n | PASS |

**Summary:** 80 equations and 11 argument checks; FAIL count = 0.

**Note on dimensional-empirical forms.** EQ-H08 (3-K method, D_n in inches) and the numeric constants in EQ-H05/H06/L04–L07 are empirical. Their units are enforced in code: inputs are converted before the call and unit tests are written in P18. The constant term '871' in EQ-L06 is dimensionless (Nu).

**Run history:** first run: 1 FAIL (EQ-C04). The check script had declared the LHS as INR/(J/yr) instead of INR/J; the equation itself was unchanged. Corrected and re-run: 0 FAIL.
