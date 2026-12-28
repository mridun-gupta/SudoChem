# CALC-14 — Screening CAPEX and OPEX Model (assignment §16–§17)

**Project:** ENERGY-025 · **Phase:** P14 · **Status:** DRAFT for review · **Workbook:** `03_calcs/CALC-14_CAPEX_OPEX.xlsx` (559 live formulas, recalculated with 0 errors) · **Reference implementation:** `calc14_model.py` (same equations, used for the tornado and as the template for MATLAB `economics.m`) · **Builder:** `calc14_build.py` · **Checks:** `independent_checks/CALC14_workbook_vs_model.py` → `CALC14_independent_results.md` (all workbook lines agree with the model; 5/5 hand checks PASS).

> **This is a preliminary academic screening estimate. It is not a vendor quotation and not an investment-grade estimate (SR-1, SR-2).** Every cost line carries a source ID or an [ASSUMED-ILLUSTRATIVE] label in the workbook (Inputs column I, CAPEX/OPEX column F).

## 1 Basis of estimate

| Item | Basis |
|---|---|
| Currency | INR. USD shown at ₹94.1997/USD (FBIL reference rate, 13 Nov 2026, SRC-22) |
| Estimate year | 2026. Correlations are on a January 2010 US Gulf Coast basis (CEPCI 532.9, SRC-64). They are escalated by the CEPCI ratio to 812.8, which is the 2025 annual average: 2024 ≈ 800 (monthly values hovered around 800, SRC-65) × 1.016 (SRC-24). This is the latest annual value published; 2026 is not yet available. Low/high cases use 800 and 830 |
| Location | Jodhpur, Rajasthan. Location factor (LF) base **1.02** (Towler Table 7.7, India, 2003 data, SRC-64). Low case **0.30**, a market-calibrated factor from the Crosscheck sheet (§5) |
| Escalation method | C₂₀₂₆ = C₂₀₁₀ × CEPCI₂₀₂₆ / CEPCI₂₀₁₀ × LF × FX (EQ-C01, EQ-C08). Indian market prices are used as 2026 values without escalation |
| Estimate class and accuracy | AACE 18R-97 **Class 4** methodology: equipment-factored, study/feasibility level. Expected accuracy **−30 % / +50 %**, the wide end of the Class 4 range (L −15 % to −30 %, H +20 % to +50 %, SRC-66). Project definition is at the low end of Class 4, so the Class 5 range (−20 % to −50 % / +30 % to +100 %) cannot be ruled out |
| Method | Hybrid factored estimate. (i) Purchased equipment by Towler correlations Cₑ = a + b·Sⁿ (Table 7.2). (ii) Installation factors from Towler Table 7.5 (fluids): erection f_er on all equipment; electrical, civil and structures on process equipment only. (iii) Bottom-up costing for piping, valves, I&C, insulation, storage foundations and storage media. Why: applying f_p = 0.8 and f_i = 0.3 to storage-vessel cost would put ≈₹12 Cr of piping on 225 m of NPS 2–5 line, which is not credible for a storage-dominated system |
| Exclusions | Land; solar field, receiver and heat-source plant; user process and backup boiler; **GST, customs duties and other taxes (decision: excluded, D-14.3)**; owner's costs; interest during construction; working capital; escalation beyond 2026; decommissioning |
| Charged heat | Value of charged heat C_feed = 0 in the base case, so the result is the **storage cost adder** only (OI-11). Sensitivity uses ₹4/kWh_th (A-080) |
| Delivered heat | 16.0 MWh_th/cycle × 300 cycles × availability 0.95 = **4,560 MWh_th/yr** (CALC-10, A-012, A-015) |

## 2 CAPEX by assignment §16 line (INR, base scenario)

| ID | Line | Base | Alt-1 | Alt-2 | Basis |
|---|---|---|---|---|---|
| C1 | Storage vessels / modules, purchased | 151,065,699 | 19,615,023 | 28,822,169 | Equipment sheet, class Storage (SRC-64 correlations × CEPCI × LF × FX) |
| C2 | Process equipment (pumps, motors, HX, small vessels, packages), purchased | 24,946,392 | 28,894,414 | 24,644,851 | Equipment sheet, class Process |
| C3 | Installation — equipment erection | 52,803,627 | 14,552,831 | 16,040,106 | f_er × all equipment (SRC-64 Table 7.5) |
| C4 | Electrical systems (incl. MCC, VFD, cabling) | 4,989,278 | 5,778,883 | 4,928,970 | f_el × process equipment (SRC-64) |
| C5 | Civil — process-equipment foundations | 7,483,918 | 8,668,324 | 7,393,455 | f_c × process equipment (SRC-64) |
| C6 | Structures and buildings | 4,989,278 | 5,778,883 | 4,928,970 | f_s × process equipment (SRC-64) |
| C7 | Storage foundations (RCC + insulating layer + cooling ducts) | 1,271,700 | 2,380,756 | 1,944,600 | Bottom-up (replaces f_c on storage items): concrete SRC-69, rebar SRC-68, formwork/insulating layer [ASSUMED] |
| C8 | Piping (pipe, fittings, supports, fabrication, erection) | 711,879 | 460,864 | 455,991 | Bottom-up: Line_List lengths × Sch 40 mass × ₹/kg × installed multiplier (replaces f_p, which on storage vessels would be unrealistic) |
| C9 | Valves (actuated, control, relief, check) | 3,300,000 | 2,210,000 | 2,054,000 | Counts from VLV/PSV datasheets × unit costs [ASSUMED]; fire-safe premium for oil |
| C10 | Instrumentation and control (field + PLC/HMI) | 6,760,000 | 5,020,000 | 4,600,000 | Instrument_Index tag count × ₹/tag + PLC lump [ASSUMED] (replaces f_i) |
| C11 | Insulation (mineral wool + Al cladding, vessels and lines) | 2,194,232 | 1,242,030 | 1,198,407 | CALC-13 volumes × SRC-70 rates (replaces f_l and A-081) |
| C12 | Heat tracing | 60,000 | 219,000 | 225,000 | Traced length × ₹/m [ASSUMED] |
| C13 | Storage medium and filler inventory (first fill) | 58,758 | 87,320,033 | 7,802,898 | Water (DM), T66 SRC-67, quartzite/sand SRC-68, concrete SRC-69 × HT premium + placing |
| C14 | **DIRECT COST (sum C1…C13)** | **260,634,761** | **182,141,041** | **105,039,418** | Sum |
| C15 | Offsites (tie-ins, utilities connections, roads) | 26,063,476 | 18,214,104 | 10,503,942 | OS × direct (SRC-64 0.3 greenfield; base 0.1 brownfield) |
| C16 | Design and engineering | 85,991,844 | 33,910,534 | 32,322,138 | D&E × (direct excl. media + offsites) (SRC-64) |
| C17 | Contingency | 28,669,824 | 20,035,515 | 11,554,336 | X × (direct + offsites) (SRC-64) |
| C18 | Commissioning and start-up (incl. first fill / first heat-up) | 7,819,043 | 5,464,231 | 3,151,183 | COMM × direct + first heat-up MWh × value of heat (0 in base); no melting step in any case |
| FCI | **FIXED CAPITAL INVESTMENT (C14…C18)** | **409,178,948** | **259,765,425** | **162,571,017** | Excludes land, solar field, heat-source plant, user plant, taxes/duties, owner costs, working capital, IDC |
| | **FCI (₹ crore)** | **40.92** | **25.98** | **16.26** | |
| | Accuracy range (₹ crore) | 28.6 – 61.4 | 18.2 – 39.0 | 11.4 – 24.4 | −30 % / +50 % |
| | FCI (USD million) | 4.34 | 2.76 | 1.73 | |
| | Specific CAPEX, usable (₹/kWh_th) | 25,574 | 16,235 | 10,161 | ÷ 16.0 MWh_th |
| | Specific CAPEX, nominal (₹/kWh_th) | 22,222 | 10,766 | 7,335 | ÷ E_nom 18.4 / 24.1 / 22.2 MWh_th |
| | Specific CAPEX, usable (USD/kWh_th) | 271 | 172 | 108 | |
| | Storage-medium share of FCI | 0.0 % | 33.6 % | 4.8 % | |

**Equipment correlations used** (Correlations and Equipment sheets; SRC-64 Table 7.2, Cₑ in USD Jan 2010):

| Correlation | a | b | n | S | Validity range | Items |
|---|---|---|---|---|---|---|
| PV vertical CS | 11,600 | 34 | 0.85 | kg shell | 160–250,000 | TK-101A–D storage vessels (Base) |
| PV horizontal CS | 10,200 | 31 | 0.85 | kg shell | 160–50,000 | V-701 knock-out pot (Alt-1); TK-302 expansion tank (Alt-2) |
| Tank cone roof | 5,800 | 1,600 | 0.7 | m3 | 10–4,000 | TK-201 thermocline tank (Alt-1); TK-703 drain/first-fill tank (Alt-1); TK-703 drain/first-fill tank (Alt-2) |
| Pump centrifugal 1-stage | 8,000 | 240 | 0.9 | L/s | 0.2–126 | P-201A/B pumps (Base); P-101A/B pumps (Alt-1); P-201A/B pumps (Alt-1); P-703 transfer pump (Alt-1); P-201A/B pumps (Alt-2); P-703 transfer pump (Alt-2) |
| Motor explosion-proof | -1,100 | 2,100 | 0.6 | kW | 1.0–2,500 | P-201A/B motors (Base); P-101A/B motors (Alt-1); P-201A/B motors (Alt-1); P-703 motor (Alt-1); P-201A/B motors (Alt-2); P-703 motor (Alt-2) |
| HX U-tube S&T | 28,000 | 54 | 1.2 | m2 | 10–1,000 | E-201 shells (Base); E-201 shells (Alt-1); TES-301A–D tube registers (Alt-2); E-201 shells (Alt-2) |
| HX double pipe | 1,900 | 2,500 | 1.0 | m2 | 1.0–80 | E-701 vent condenser (Base); SC-701 sample cooler (Base); E-701 vent condenser (Alt-1) |
| Blower | 4,450 | 57 | 0.8 | m3/h | 200–5,000 | FC-201 foundation fans (Alt-1); FC-301 foundation fans (Alt-2) |

All sizes are inside the validity ranges. TK-703 (10 m³) sits on the lower bound; the in-range flag is in Equipment column K. The vessel correlation excludes heads, ports and internals (Towler note 4). The mass used here includes the heads, so it slightly overstates the correlation input (DR-72). Packages without a correlation in range (PK-601, PK-704, flame arrester, instrument-air and N₂ packages) are **lump sums labelled [ASSUMED-ILLUSTRATIVE]**; no vendor data were used (SR-2).

## 3 OPEX by assignment §17 line (INR/yr, base scenario)

| ID | Line | Base | Alt-1 | Alt-2 | Basis |
|---|---|---|---|---|---|
| V1 | Electricity — energy (pumps, N₂, IA, controls, fans, make-up) | 165,562 | 216,640 | 114,887 | CALC-13 MWh × tariff (SRC-23) |
| V2 | Electricity — heat tracing | 390 | 1,047 | 1,076 | CALC-13 MWh × tariff |
| V3 | Electricity — demand charge on added load | 39,326 | 51,761 | 19,347 | Coincident peak kW / PF × ₹/kVA/month × 12 (SRC-23) |
| V4 | Demineralised water | 16,236 | 0 | 0 | CALC-13 × DM price |
| V5 | Cooling water | 375 | 0 | 0 | CALC-13 |
| V6 | Consumables — water-conditioning chemicals | 3,000 | 0 | 0 | CALC-13 A-141 |
| V7 | Storage medium make-up / degradation replacement | 0 | 939,214 | 50,293 | CALC-13 oil make-up × T66 price |
| V8 | Waste treatment (hazardous, non-hazardous, wastewater) | 3,201 | 13,522 | 1,693 | CALC-13 Table 5.3 × rates |
| V9 | Charged heat (C_feed) | 0 | 0 | 0 | E_ch × cycles × value of heat (0 in base, OI-11) |
| VAR | **TOTAL VARIABLE** | **228,089** | **1,222,184** | **187,295** | None |
| F1 | Operating labour | 150,000 | 150,000 | 150,000 | FTE × loaded cost [ASSUMED] |
| F2 | Supervision and overhead | 75,000 | 75,000 | 75,000 | [ASSUMED] |
| F3 | Maintenance | 8,183,579 | 5,195,309 | 3,251,420 | % of FCI (SRC-72) |
| F4 | Insurance | 1,636,716 | 1,039,062 | 650,284 | % of FCI (SRC-72) |
| F5 | Inspection (statutory/periodic) incl. re-heat of inspection refill | 250,000 | 150,000 | 150,000 | [ASSUMED] |
| F6 | Quality testing (water chemistry / oil analysis) | 36,000 | 60,000 | 60,000 | Samples/yr × ₹/sample [ASSUMED]; oil programme per HZ-08 |
| FIX | **TOTAL FIXED** | **10,331,295** | **6,669,370** | **4,336,704** | None |
| PACK | Packaging | 0 | 0 | 0 | NOT APPLICABLE (TI-55): no product is packaged; heat is delivered by pipe |
| BYP | By-product credit | 0 | 0 | 0 | Zero: no saleable product; recovered vent heat (E-701) is already in the energy balance; used T66 sold to recyclers taken at zero (conservative) |
| OPEX | **TOTAL OPEX (VAR + FIX − BYP)** | **10,559,384** | **7,891,555** | **4,524,000** | None |
| MEMO | Memo (excluded from OPEX): downtime cost = backup heat for unavailable storage | 960,000 | 960,000 | 960,000 | Borne by user plant; excluded to avoid double counting because LCOH uses available delivered heat |

**By-product credit is zero.** The system sells nothing. Heat recovered by the vent condenser is already inside the energy balance, and used T66 sent to authorised recyclers is credited at zero, which is conservative. **Downtime cost** is shown as a memo line and kept out of OPEX: unavailability is already reflected in the delivered-heat denominator (×0.95), and the backup heat is a cost borne by the user plant.

**Mapping to the verbatim assignment equations.**

- **A§16.17** CAPEX = Σ C_equipment,i·F_install,i + C_piping + C_I&C + C_civil + C_engineering + C_contingency maps to the workbook lines as follows:
  - Σ C_eq·F_install = C1 + C2 + C3 + C4 + C6;
  - C_piping = C8 + C9;
  - C_I&C = C10;
  - C_civil = C5 + C7;
  - C_engineering = C16;
  - C_contingency = C17.
- **Extended terms (EQ-C05, OI-09):** C11 insulation, C12 tracing, C13 medium, C15 offsites, C18 commissioning.
- **A§17.12** OPEX = C_feed + C_utilities + C_labour + C_consumables + C_maintenance + C_waste − C_byproduct maps as follows:
  - C_feed = V9;
  - C_utilities = V1–V5;
  - C_labour = F1 + F2;
  - C_consumables = V6 + V7;
  - C_maintenance = F3;
  - C_waste = V8;
  - C_byproduct = BYP = 0.
- **Extended OPEX terms (EQ-C06):** F4 insurance, F5 inspection, F6 quality testing (A§17.7). Packaging (A§17.8) is not applicable. Downtime cost (A§17.9) is the memo line.

## 4 Metrics

| Metric | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Capital recovery factor | 0.1102 | 0.1102 | 0.1102 |
| Annual capital charge (INR/yr) | 45,078,456 | 28,617,856 | 17,910,135 |
| OPEX (INR/yr) | 10,559,384 | 7,891,555 | 4,524,000 |
| Total annualised cost (INR/yr) | 55,637,840 | 36,509,411 | 22,434,135 |
| Heat delivered by storage (MWh_th/yr) | 4,560 | 4,560 | 4,560 |
| LCOH (INR/kWh_th) | **12.20** | **8.01** | **4.92** |
| LCOH (USD/MWh_th) | 129.5 | 85.0 | 52.2 |
| Capital share of LCOH | 81 % | 78 % | 80 % |
| Rank by LCOH (1 = lowest) | 3 | 2 | 1 |

CRF uses a 10 % real discount rate and a 25-year life (A-017). The rate is an illustrative choice: CERC discounts generic RE tariffs at the post-tax WACC with a normative 14 % RoE (SRC-75), but no TES-specific value exists. The LCOH is the **storage-only cost adder** per kWh_th delivered by storage.

## 5 Location-factor cross-check — the decisive uncertainty

The base-case cost is dominated by the four TK-101 pressure vessels: ₹15.1 Cr purchased, before erection and engineering. Towler's India factor (1.02) dates from 2003 and is applied here at the 2026 exchange rate. To test it, one TK-101 vessel (34.7 t) was costed bottom-up from 2026 Indian market rates:

- SA-516 Gr 70 plate ₹67/kg;
- dished ends ₹120/kg;
- heavy MS fabrication ₹78/kg (SRC-71);
- assumed multipliers for pressure-vessel welding/NDT/PWHT (×1.5) and for nozzles/skirt/test/inspection/design/overhead/profit (×1.6).

| Item | Value |
|---|---|
| Indian bottom-up vessel cost | ₹110.8 lakh (₹319/kg) |
| Towler correlation, same vessel, LF = 1 | ₹370.3 lakh |
| **Market-calibrated LF** | **0.30** |

| Result | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| FCI, LF 1.02 (₹ crore) | 40.9 | 26.0 | 16.3 |
| FCI, LF 0.30 (₹ crore) | 14.7 | 17.1 | 7.0 |
| LCOH, LF 1.02 (₹/kWh_th) | 12.20 | 8.01 | 4.92 |
| LCOH, LF 0.30 (₹/kWh_th) | 4.47 | 5.40 | 2.19 |
| Rank, LF 1.02 | 3 | 2 | 1 |
| Rank, market-calibrated LF | 2 | 3 | 1 |

**What this means:**

- **The base and Alt-1 swap places depending on LF.**
  - The base case is steel-intensive, so its cost scales with LF.
  - Alt-1 is dominated by its 102 t T66 inventory, priced at Indian market rates (medium + filler ₹8.76 Cr, 34 % of FCI), so it does not scale with LF.
- **Alt-2 (concrete) has the lowest cost in every scenario tested.** Its technical risks are separate and still stand:
  - first-heating moisture damage;
  - f_use is an assumption;
  - only pilot-scale evidence (SRC-09/10).
- **Calibration limits:** the calibration rests on one item and assumed multipliers (DR-69). A current India location factor or budgetary quotes for TK-101 and E-201 are needed (OI-54). Until then, **both columns should be carried into P15**.

## 6 Uncertainty — low/base/high and tornado inputs for P15

Full scenarios (all drivers together; `calc14_model.compute`, identical to the workbook global selector, verified):

| Scenario | Base LCOH | Alt-1 LCOH | Alt-2 LCOH | Base FCI (Cr) | Alt-1 FCI (Cr) | Alt-2 FCI (Cr) |
|---|---|---|---|---|---|---|
| All low-cost | 2.55 | 2.80 | 1.10 | 11.3 | 11.7 | 4.7 |
| Base | 12.20 | 8.01 | 4.92 | 40.9 | 26.0 | 16.3 |
| All high-cost | 30.93 | 23.73 | 16.51 | 60.9 | 43.7 | 27.4 |

One-at-a-time swings (top drivers, ranked by the largest LCOH swing in any case; full list in the Tornado sheet):

| Rank | Driver | Low-cost → high-cost value | Base LCOH | Alt-1 LCOH | Alt-2 LCOH | Max ΔLCOH (₹/kWh_th) |
|---|---|---|---|---|---|---|
| 1 | LF — Location factor, India vs USGC | 0.299 → 1.02 | 4.47–12.20 | 5.40–8.01 | 2.19–4.92 | 7.73 |
| 2 | CHEAT — Value of charged heat (C_feed) | 0 → 4 | 12.20–16.59 | 8.01–12.30 | 4.92–9.22 | 4.39 |
| 3 | OS — Offsites fraction of direct cost | 0 → 0.3 | 11.13–14.35 | 7.26–9.51 | 4.49–5.79 | 3.22 |
| 4 | DISC — Discount rate (real) | 0.08 → 0.12 | 10.72–13.76 | 7.07–8.99 | 4.33–5.54 | 3.03 |
| 5 | MAINT — Maintenance and repairs | 0.01 → 0.04 | 11.30–14.00 | 7.44–9.15 | 4.56–5.63 | 2.69 |
| 6 | DE — Design & engineering fraction | 0.2 → 0.4 | 11.36–13.04 | 7.67–8.34 | 4.60–5.24 | 1.69 |
| 7 | T66L — Therminol 66 price | 650 → 1,050 | 12.20–12.20 | 7.20–8.81 | 4.87–4.97 | 1.61 |
| 8 | X — Contingency fraction | 0.1 → 0.25 | 12.20–13.47 | 8.01–8.89 | 4.92–5.43 | 1.27 |
| 9 | AVAIL — Storage availability | 0.98 → 0.9 | 11.83–12.88 | 7.76–8.45 | 4.77–5.19 | 1.05 |
| 10 | LIFE — Economic life | 30 → 20 | 11.83–12.86 | 7.77–8.42 | 4.77–5.18 | 1.02 |
| 11 | REGCF — Concrete-module tube register factor on U-tube S&T correlation (no shell) | 0.6 → 1 | 12.20–12.20 | 8.01–8.01 | 4.49–5.35 | 0.87 |
| 12 | INSUR — Insurance | 0.004 → 0.01 | 12.20–12.74 | 8.01–8.35 | 4.92–5.13 | 0.54 |

**Tornado input list for P15** (ID, low-cost/base/high-cost in the Inputs sheet):

- Capital drivers: LF, CEPCI26, OS, DE, X, COMM, TK201CF, REGCF, PK601, INST, PLC, XV, PIPE, PIPEM, CONC, CONCHT, INSMAT, INSCLAD.
- Market price: T66L.
- Operating drivers: MAINT, INSUR, ELEC, FTE, WAGE.
- Financial and performance drivers: DISC, LIFE, AVAIL, CHEAT.

P15 should also vary the technical quantities that drive cost:

- vessel mass (design pressure);
- usable fraction f_use;
- insulation thickness. The P08 economic thickness used ₹25,000/m³ installed, whereas this bottom-up gives ≈₹12,100/m³, so thinner insulation may be economic (DR-70).

## 7 Findings

1. **Capital dominates.** Capital is 78–81 % of the annualised cost in all three cases (base scenario). Electricity and utilities are 2.1–3.4 % of OPEX. Maintenance at 2 % of FCI is the largest OPEX line.
2. **Alt-1 is an oil-inventory problem.** T66 alone costs ₹8.65 Cr for 102 t. A cheaper thermic fluid would cut this by up to about 5×: listings show ₹125–225/L (SRC-67 page and related listings). But it needs a lower maximum temperature and fresh property data, so it is a P15 option and not a substitution made here.
3. **Base is a pressure-vessel problem.** The four 25 bar(g) vessels carry, through erection, offsites, engineering, contingency and commissioning, about 75 % of the base FCI. Fewer, larger vessels or a lower design pressure (OI-29, M3) are the levers.
4. **Alt-2 is cheapest on cost alone.** Its technical maturity and performance assumptions carry more risk than the base case. That trade-off is for P15.
5. **Ranking robustness:** Alt-2 ranks first in all four scenarios tested. The base/Alt-1 order depends on the location factor (§5).

## 8 Calculation documentation (Project §23)

| Field | Content |
|---|---|
| Equations | EQ-C01 (CEPCI escalation), EQ-C03 (CRF), EQ-C04 (LCOH), EQ-C07 (Cₑ = a + b·Sⁿ), EQ-C08 (INR conversion with LF and FX), EQ-C09 (hybrid installed cost), EQ-C10 (LCOH with availability) |
| Worked example (TK-101, base) | Cₑ = 11,600 + 34 × 34,733^0.85 = $257,589 per vessel (2010). × 812.8/532.9 × 1.02 × 94.1997 = ₹3.777 Cr per vessel; × 4 = ₹15.11 Cr (C1). Hand check 3 × 10⁻⁶ relative |
| Dimensional check | USD × (–) × (–) × INR/USD = INR ✓; INR/(MWh × 1000 kWh/MWh) = INR/kWh ✓ |
| Independent check | All workbook lines equal the Python model; 5/5 hand recomputations PASS; the global low/high selector reproduces the model scenarios exactly |
| Limitations | Lump-sum packages and unit costs are assumptions; LF basis is uncertain (§5); taxes excluded; the correlation basis is US Gulf Coast 2010; Indian prices are retail listings, not quotations; relief-valve sizing NOT RUN (OI-41), so PSV costs are allowances |

## 9 Hand-off to P19 (`economics.m`)

Reproduce the structure Inputs (low/base/high + selector) → Quantities (per case) → Equipment (correlation table + lump sums) → CAPEX lines C1–C18 → OPEX lines V1–V9, F1–F5 → Metrics (CRF, TAC, LCOH, specific CAPEX, rank). `calc14_model.compute(sel)` is the executable specification. Test vectors are the base, all-low, all-high and LF-calibrated results above.
