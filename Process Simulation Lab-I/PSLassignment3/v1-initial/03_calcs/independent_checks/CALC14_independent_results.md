# CALC-14 checks

## A. Workbook (LibreOffice recalculation) vs Python model, base scenario

| Sheet | Line | Case | Workbook | Model | Rel. diff | Status |
|---|---|---|---|---|---|---|
| CAPEX | C1 | Base | 151,065,699.0433 | 151,065,699.0433 | 1.8e-15 | PASS |
| CAPEX | C1 | Alt-1 | 19,615,023.3664 | 19,615,023.3664 | 2.5e-15 | PASS |
| CAPEX | C1 | Alt-2 | 28,822,169.1157 | 28,822,169.1157 | 1.6e-15 | PASS |
| CAPEX | C13 | Base | 58,758.1639 | 58,758.1639 | 1.2e-16 | PASS |
| CAPEX | C13 | Alt-1 | 87,320,032.5410 | 87,320,032.5410 | 0.0e+00 | PASS |
| CAPEX | C13 | Alt-2 | 7,802,898.2240 | 7,802,898.2240 | 6.0e-16 | PASS |
| CAPEX | FCI | Base | 409,178,948.0080 | 409,178,948.0080 | 4.4e-16 | PASS |
| CAPEX | FCI | Alt-1 | 259,765,425.0477 | 259,765,425.0477 | 1.5e-15 | PASS |
| CAPEX | FCI | Alt-2 | 162,571,016.5121 | 162,571,016.5121 | 2.7e-15 | PASS |
| OPEX | OPEX | Base | 10,559,384.1883 | 10,559,384.1883 | 2.6e-15 | PASS |
| OPEX | OPEX | Alt-1 | 7,891,554.6118 | 7,891,554.6118 | 1.2e-16 | PASS |
| OPEX | OPEX | Alt-2 | 4,523,999.6857 | 4,523,999.6857 | 6.2e-16 | PASS |
| Metrics | CRF | Base | 0.1102 | 0.1102 | 1.8e-15 | PASS |
| Metrics | CRF | Alt-1 | 0.1102 | 0.1102 | 1.8e-15 | PASS |
| Metrics | CRF | Alt-2 | 0.1102 | 0.1102 | 1.8e-15 | PASS |
| Metrics | LCOH | Base | 12.2013 | 12.2013 | 1.0e-15 | PASS |
| Metrics | LCOH | Alt-1 | 8.0064 | 8.0064 | 1.1e-15 | PASS |
| Metrics | LCOH | Alt-2 | 4.9198 | 4.9198 | 1.8e-16 | PASS |

144/144 line values agree (tolerance 1e-9 relative).

## B. Hand recomputation from literals

| Item | Hand | Workbook/model | Rel. diff | Status |
|---|---|---|---|---|
| TK-101A–D purchased (INR) | 151,065,213.8055 | 151,065,699.0433 | 3.21e-06 | PASS |
| Base E-201 purchased (INR) | 14,314,337.3119 | 14,314,337.3119 | 1.95e-15 | PASS |
| Alt-1 T66 inventory (INR) + filler | 87,320,078 | 87,320,033 | 5.22e-07 | PASS |
| CRF (10 %, 25 yr) | 0.1102 | 0.1102 | 0.00e+00 | PASS |
| Base LCOH from FCI, OPEX (INR/kWh) | 12.2013 | 12.2013 | 1.91e-14 | PASS |

**Overall: PASS**
