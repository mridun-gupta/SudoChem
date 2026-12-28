# HANDOFF P14 — Screening CAPEX and OPEX Model

**Date:** 2026-11-21 | **Status:** COMPLETE (draft). Acceptance: `00_admin/P14_acceptance_check.txt`, 4/4 PASS.

**Checks:**
- All 144 line values in the workbook match the Python model.
- 5/5 hand recomputations PASS.
- The low/high scenario switch reproduces the model exactly.
- The workbook has 0 formula errors in 559 formulas.

**Basis:** The P13 decisions (D-13.1…D-13.4) were not returned, so their defaults stand.

> **This is a screening estimate (AACE 18R-97 Class 4 method, −30 %/+50 %). It is not a vendor quotation and not an investment-grade estimate.**

## 1. Deliverables
| Item | File |
|---|---|
| Cost model with live formulas. Sheets: Basis, Inputs (low/base/high + selectors), Quantities, Correlations, Crosscheck, Equipment, CAPEX, OPEX, Metrics, Tornado, Sources | `03_calcs/CALC-14_CAPEX_OPEX.xlsx` |
| Markdown summary | `03_calcs/CALC-14_CAPEX_OPEX.md` |
| Reference implementation (single source of inputs; tornado; template for `economics.m`) | `03_calcs/calc14_model.py` |
| Workbook builder and summary writer | `03_calcs/calc14_build.py`, `03_calcs/calc14_md.py` |
| Checks | `03_calcs/independent_checks/CALC14_workbook_vs_model.py` → `CALC14_independent_results.md` |
| Register updates and acceptance check | `05_matlab/p14_registers.py`; `00_admin/P14_acceptance_check.txt` |

## 2. Basis (stated in the workbook Basis sheet and in md §1)

**Currency, rate and year**
- Currency is INR. USD is converted at ₹94.1997/USD (FBIL, 13 Nov 2026).
- The estimate year is 2026, escalated by the CEPCI ratio 812.8/532.9 (Jan 2010 → 2025 annual, the latest published).

**Location factor (LF)**
- Base: 1.02 (Towler, India, 2003 data).
- Low case: 0.30, calibrated against Indian market prices (DR-69).

**Method**
- Towler correlations and installation factors on equipment.
- Bottom-up costing for piping, valves, I&C, insulation, foundations and storage media.

**Exclusions**
- Land; solar field and heat-source plant; user plant; GST and duties; owner's costs; interest during construction; working capital.

**Financial basis**
- Value of charged heat = 0, so the result is the storage cost adder only.
- CRF at 10 % real over 25 yr.
- Delivered heat 4,560 MWh_th/yr (16 MWh_th × 300 cycles × 0.95 availability).

## 3. Results (base scenario)
| | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| FCI (₹ crore), LF 1.02 | **40.9** (28.6–61.4) | **26.0** (18.2–39.0) | **16.3** (11.4–24.5) |
| Specific CAPEX (₹/kWh_th usable) | 25,578 | 16,245 | 10,191 |
| OPEX (₹ lakh/yr) | 105.6 | 79.0 | 45.4 |
| LCOH (₹/kWh_th, storage adder) | **12.20** | **8.01** | **4.93** |
| FCI / LCOH at market-calibrated LF 0.30 | 14.7 Cr / 4.48 | 17.1 Cr / 5.40 | 7.0 Cr / 2.20 |

**Findings**
1. **Alt-2 (concrete) is cheapest in every scenario tested.** Its technical-maturity risks remain open for P15.
2. **Base vs Alt-1 depends on the location factor.**
   - The base cost is about 75 % pressure vessels and the costs that scale with them. It falls almost 3× at the market-calibrated LF.
   - Alt-1 is dominated by its T66 inventory: ₹8.65 Cr for 102 t at Indian market prices.
   - Resolving the location factor (OI-54) is the most valuable next data item.
3. **Capital is 78–81 % of the annualised cost.** Maintenance (2 % of FCI) is the largest OPEX line. Electricity and utilities are only 2–4 % of OPEX.

## 4. Inputs for P15 (tornado, ranked by largest LCOH swing)
1. LF
2. CHEAT
3. OS
4. DISC
5. MAINT
6. DE
7. T66L
8. X
9. AVAIL
10. LIFE
11. REGCF
12. INSUR
13. TK201CF
14. CEPCI26
15. PK601
16. COMM
17. INST
18. PLC
19. XV
20. FTE
21. CONCHT
22. WAGE
23. CONC
24. PIPEM
25. ELEC
26. INSCLAD
27. INSMAT
28. PIPE

Low/base/high values are in the Inputs sheet. Recorded swings are in the Tornado sheet.

P15 should add these technical levers:
- vessel design pressure and count;
- f_use;
- insulation thickness, re-optimised with CALC-14 insulation costs (DR-70);
- a cheaper thermic fluid at lower T_hot for Alt-1.

## 5. Hand-off to P19 (`economics.m`)
- **Model structure to reproduce:** Inputs → Quantities → Equipment → CAPEX C1–C18 → OPEX V1–V9 and F1–F6 → Metrics.
- **Executable specification:** `calc14_model.compute(sel)`.
- **Regression vectors:** base, all-low, all-high and LF-calibrated results (md §5–6).
- V-14.05 (MATLAB reproduction) is NOT RUN.

## 6. Register changes
- **New:**
  - Assumptions A-149…A-161
  - Sources SRC-64…SRC-75
  - Uncertainty U-43…U-46
  - Risks R-30, R-31
  - Open issues OI-54…OI-56
  - Equations EQ-C07…C10
  - Verification V-14.01…V-14.06
  - CALC-14.3
  - Discrepancies DR-69…DR-72
- **Updated:**
  - OI-27: partly closed
  - OI-09: provisionally closed
  - OI-24 and OI-11: notes added
  - CALC-14.1 and CALC-14.2: DONE (draft)
- **RTM → v1.3:** 34 P14 rows set to IN PROGRESS.

## 7. Decisions for review (defaults apply if not answered)
| ID | Decision | Default |
|---|---|---|
| D-14.1 | Location factor for the P15 base case | Carry both: 1.02 (sourced, conservative) and 0.30 (market-calibrated); report the ranking under each |
| D-14.2 | Value of charged heat (OI-11) | 0 (storage adder); ₹4/kWh_th as a sensitivity |
| D-14.3 | Taxes and duties | Excluded |
| D-14.4 | Offsites fraction | 0.1 (brownfield) |

## 8. Limitations
- Indian prices are retail listings (snippet level), not quotations.
- Package costs and many unit costs are assumptions.
- The CEPCI 2024/2025 annual values are derived, not read: the CEPCI database is paywalled.
- The relief-valve sizing in OI-41 was not run, so PSV costs are allowances only.
- There is no validation against built Indian TES costs (V-14.06 NOT RUN).
