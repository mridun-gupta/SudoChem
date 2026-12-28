"""Front matter and Chapters 1–4 of the ENERGY-025 report (P24 Rev B)."""
from rpt_lib import n, eq, fig, table, RUN, SENS, TESTRUN

R = lambda c, i, f=".2f": n(("reg", c, i), f)
K = lambda c, k, f=".2f": n(("kpi", c, k), f)
J = lambda p, jp, f=".2f": n(("json", p, jp), f)
C7 = "03_calcs/CALC-07_results.json"


def front():
    return f"""
---
title: "ENERGY-025 — CSP Thermal Storage: Storage Vessel and Pressure Drop"
subtitle: "Technical report — preliminary academic design, model and verification (P24 Rev B)"
---

**Status.** This is a preliminary academic engineering design exercise. It is **not** a certified plant design, not a code-compliant vessel or piping design and not a certified safety design (SR-6). The model is **verified** against its stated equations; it is **not validated** as a whole against physical data (Chapter 12). Values labelled [ASSUMED-ILLUSTRATIVE] are design-basis choices made for this exercise, not plant or vendor data.

| Item | Value |
|---|---|
| Assignment | ENERGY_025_Assignment_J24IMT624 (sections 1–27) |
| Report revision | P24 Rev B, 2026-11-25. Supersedes the P24 Rev A report, which was written before the engine package was restored and the P23b fixes were applied |
| Results basis | Engine runs `{RUN['A'].split('/')[-1]}` (Base), `{RUN['B'].split('/')[-1]}` (Alt-1), `{RUN['C'].split('/')[-1]}` (Alt-1 cold/boundary case C), `{RUN['D'].split('/')[-1]}` (Alt-2); test run `{TESTRUN.split('/')[-1]}`; sensitivity `{SENS.split('/')[-1]}`; M-1 re-run `20261125_125144_sensitivity` |
| Run environment | GNU Octave 8.4.0 (engine), Python 3.13 with CoolProp 8.0.0 (independent checks, figures). **MATLAB was never run**; the GUI (`uifigure`) has never been rendered |
| Number provenance | Every number in this report is written by the build script from a result file and logged in `07_report/number_ledger.csv`; `07_report/number_crosscheck.log` re-reads each source independently |
| Open gate decisions | OI-87 (IL-07 change), OI-86 (vacuum on cool-down), OI-88 / U-30 (heat-loss multiplier and loss target), usable-fraction modelling. They are reported as **open**; nothing in this report presents them as decided |
"""


def abbreviations():
    rows = [("A§n", "Assignment section n"), ("AACE", "Association for the Advancement of Cost Engineering"), ("BPCS", "Basic process control system"),
            ("C&E", "Cause-and-effect (matrix)"), ("CEPCI", "Chemical Engineering Plant Cost Index"), ("CON-nn", "Model constraint nn (CALC-15)"),
            ("CRF", "Capital recovery factor"), ("CSP", "Concentrated solar power"), ("CT-nn", "Control test case nn"),
            ("DBP-nn", "Design-basis parameter nn"), ("DM", "Demineralised (water)"), ("DR-nn", "Discrepancy register entry"),
            ("EQ-xx", "Equation register entry"), ("ESD", "Emergency shutdown"), ("FCI", "Fixed capital investment"),
            ("HMI", "Human–machine interface"), ("HTF", "Heat-transfer fluid"), ("HTHW", "High-temperature hot water"),
            ("HX, HX-D", "Heat exchanger; discharge heat exchanger (tag E-201)"), ("IAPWS", "International Association for the Properties of Water and Steam"),
            ("IL-nn", "Interlock nn"), ("LCOH", "Levelised cost of heat (here: storage cost adder)"), ("LF", "Location factor"),
            ("LHS", "Latin hypercube sampling"), ("LMTD", "Log-mean temperature difference"), ("NPS", "Nominal pipe size"),
            ("NPSH(a/r)", "Net positive suction head (available/required)"), ("NTU", "Number of transfer units"), ("OAT", "One-at-a-time (sensitivity)"),
            ("OI-nn", "Open issue nn"), ("OPEX", "Operating expenditure"), ("P&ID", "Piping and instrumentation diagram"),
            ("PFD", "Process flow diagram"), ("PLC", "Programmable logic controller"), ("PRCC", "Partial rank correlation coefficient"),
            ("PSA", "Pressure-swing adsorption (N₂ generation)"), ("PSV", "Pressure safety valve"), ("RTM", "Requirements traceability matrix"),
            ("SIF, SIS", "Safety instrumented function / system"), ("SIL", "Safety integrity level (not assigned)"), ("SOC", "State of charge"),
            ("SR-n", "Project standing rule n (project instructions §28)"), ("SRC-nn", "Source register entry"), ("T66", "Therminol 66 heat-transfer oil"),
            ("TES", "Thermal energy storage"), ("U-nn", "Uncertainty register entry"), ("A-nnn", "Assumption register entry"),
            ("VFD", "Variable-frequency drive"), ("V&V", "Verification and validation")]
    return "# Abbreviations\n" + table(["Abbreviation", "Meaning"], rows, "Abbreviations used in this report.", [12, 60])


def nomenclature():
    rows = [
        ("A", "Heat-transfer or surface area", "m²"), ("cₚ", "Specific isobaric heat capacity", "J kg⁻¹ K⁻¹"),
        ("CA", "Corrosion allowance", "m"), ("D", "Inside diameter (vessel, pipe)", "m"), ("E", "Weld joint efficiency (thickness screening)", "–"),
        ("E_nom", "Nominal stored energy between T_cold and T_hot", "J (reported MWh_th)"), ("E_dis", "Energy discharged at the storage boundary per cycle (S-201 − S-202)", "J (MWh_th)"), ("E_del", "Heat delivered to the user per cycle at S-302", "J (MWh_th)"),
        ("E_use", "Usable energy = f_use·E_nom", "J (MWh_th)"), ("E_ch", "Charge heat per cycle (S-101 − S-102)", "J (MWh_th)"),
        ("Ė_D, X_D", "Exergy destruction rate / per cycle", "W / J (kWh)"), ("Ex", "Exergy flow", "W"),
        ("f", "Darcy friction factor", "–"), ("f_use", "Usable fraction of nominal capacity", "–"), ("f_hold", "Fraction of E_nom lost during the design hold", "–"),
        ("F", "LMTD correction factor", "–"), ("g", "Gravitational acceleration, 9.80665", "m s⁻²"), ("h", "Specific enthalpy; film coefficient (context)", "J kg⁻¹; W m⁻² K⁻¹"),
        ("H", "Pump head; vessel height (context)", "m"), ("k", "Thermal conductivity", "W m⁻¹ K⁻¹"), ("K", "Minor-loss coefficient", "–"),
        ("L", "Length", "m"), ("ṁ", "Mass flow rate", "kg s⁻¹"), ("M", "Mass (inventory)", "kg"), ("N", "Number of vessels or shells", "–"),
        ("NTU", "Number of transfer units", "–"), ("p, P", "Pressure", "Pa (also bar(a), bar(g))"), ("P_shaft, P_in", "Pump shaft power; electrical input", "W"),
        ("Q̇", "Heat rate", "W"), ("Q_v", "Volumetric flow rate", "m³ s⁻¹"), ("r", "Flow ratio ṁ/ṁ_normal", "–"), ("R", "Radius", "m"),
        ("Re", "Reynolds number", "–"), ("s", "Specific entropy", "J kg⁻¹ K⁻¹"), ("S", "Allowable stress (screening)", "Pa"),
        ("Ṡ_gen, S_gen", "Entropy generation rate / per cycle", "W K⁻¹ / J K⁻¹"), ("SF", "Motor service (sizing) factor", "–"),
        ("t", "Wall or insulation thickness; time (context)", "m; s"), ("T", "Temperature", "K (also °C)"), ("T₀, P₀", "Dead state, 298.15 K and 101.325 kPa", "K, Pa"),
        ("U", "Overall heat-transfer coefficient", "W m⁻² K⁻¹"), ("v", "Mean velocity", "m s⁻¹"), ("V", "Volume", "m³"),
        ("Ẇ", "Work rate (positive when done by the control volume)", "W"), ("Δp, ΔP", "Pressure difference (line, equipment or pump differential)", "Pa"),
        ("ΔT_lm", "Log-mean temperature difference", "K"), ("ε", "Pipe roughness; HX effectiveness (context)", "m; –"), ("ε_m", "Mass-balance closure residual", "%"),
        ("η_p, η_m", "Pump hydraulic efficiency; motor efficiency", "–"), ("η_dis", "Discharge-path thermal efficiency", "–"),
        ("η_st, η_rt, η_ex", "Storage, round-trip and exergy efficiency (KPI definitions, Chapter 8)", "–"),
        ("μ", "Dynamic viscosity", "Pa s"), ("ρ", "Density", "kg m⁻³"), ("τ", "Duration (discharge, hold)", "s (h)"),
        ("φ, ϕ", "Bed porosity; vessel fill fraction (context)", "–")]
    return "# Nomenclature\n\nSymbols are defined here once and again beside the equations where they are first used. Subscripts: *c* cold, *h* hot, *op* operating, *d* design, *ch* charge, *dis* discharge, *in/out* inlet/outlet.\n" + \
        table(["Symbol", "Meaning", "SI unit"], rows, "Nomenclature.", [14, 50, 18])


def ch1():
    rows = [
        ("Storage concept", "Stratified pressurised-water vessels (C8)", "Single-tank T66 + quartzite thermocline (C5)", "Concrete modules with T66 tube register (C7)"),
        ("Temperature window (°C)", "150 → 210", "160 → 300", "160 → 300"),
        ("Nominal stored energy E_nom (MWh_th)", R("A", "A-E01"), R("B", "B-E01"), R("D", "D-E01")),
        ("Heat delivered per cycle at S-302 (MWh_th)", R("A", "A-E02"), R("B", "B-E02"), R("D", "D-E02")),
        ("Storage volume (m³)", R("A", "A-V-V_gross", ".1f") + " gross, 4 vessels", R("B", "B-V-V_bed", ".1f") + " bed", R("D", "D-V-V_storage", ".1f") + " modules"),
        ("Round-trip efficiency η_rt (–)", R("A", "A-E06", ".4f"), R("B", "B-E06", ".4f"), R("D", "D-E06", ".4f")),
        ("Exergy efficiency η_ex (–)", R("A", "A-E07", ".3f"), R("B", "B-E07", ".3f"), R("D", "D-E07", ".3f")),
        ("Exergy destruction per cycle (kWh)", R("A", "A-E08", ".0f"), R("B", "B-E08", ".0f"), R("D", "D-E08", ".0f")),
        ("Standing heat loss, 27 °C, 5 m/s (kW, model)", R("A", "A-L01", ".2f"), R("B", "B-L01", ".2f"), R("D", "D-L01", ".2f")),
        ("Daily loss (% of E_nom, model)", R("A", "A-L02", ".2f"), R("B", "B-L02", ".2f"), R("D", "D-L02", ".2f")),
        ("P-201 differential, normal flow (kPa)", R("A", "A-H-P201-dp-N", ".1f"), R("B", "B-H-P201-dp-N", ".1f"), R("D", "D-H-P201-dp-N", ".1f")),
        ("P-201 installed motor (kW)", R("A", "A-H-P201-mot", "g"), R("B", "B-H-P201-mot", "g"), R("D", "D-H-P201-mot", "g")),
        ("Annual electricity, all TES loads (MWh_e/yr)", R("A", "A-U01", ".1f"), R("B", "B-U01", ".1f"), R("D", "D-U01", ".1f")),
        ("FCI, LF 1.02 (INR crore)", R("A", "A-C-FCI-T", ".1f"), R("B", "B-C-FCI-T", ".1f"), R("D", "D-C-FCI-T", ".1f")),
        ("LCOH, LF 1.02 / LF 0.30 (INR/kWh_th)", R("A", "A-C-LCOH-T") + " / " + R("A", "A-C-LCOH-L"), R("B", "B-C-LCOH-T") + " / " + R("B", "B-C-LCOH-L"),
         R("D", "D-C-LCOH-T") + " / " + R("D", "D-C-LCOH-L")),
        ("LCOH, M-1 uncertainty P50 [P5–P95] (INR/kWh_th)",
         *[n(("csv", "06_tests/validation/p23b_M1_summary.csv", {"case": c, "KPI": "LCOH_T"}, "P50"), ".2f") + " [" +
           n(("csv", "06_tests/validation/p23b_M1_summary.csv", {"case": c, "KPI": "LCOH_T"}, "P5"), ".2f") + "–" +
           n(("csv", "06_tests/validation/p23b_M1_summary.csv", {"case": c, "KPI": "LCOH_T"}, "P95"), ".2f") + "]" for c in ("A", "B", "D")])]
    t = table(["KPI", "Base (Case A)", "Alt-1 (Case B)", "Alt-2 (Case D)"], rows,
              "Table 1.1 — Headline results for the three configurations on identical boundaries (engine P23b runs; M-1 from 06_tests/validation/p23b_M1_summary.csv).", [30, 22, 22, 22])
    return f"""
# 1 Executive summary and design basis

## 1.1 Purpose and scope

The assignment (A§1–A§3) asks for a modular engineering model of a CSP thermal-storage system with emphasis on the **storage vessel** and the **pressure drop** of its hydraulic circuits, linking capacity, equipment sizing, utilities, cost and automation for a base case and at least two alternatives, and recommending an operating window. The assignment fixes none of the storage medium, heat-transfer fluid, plant scale, site or temperatures. These were therefore set as an illustrative academic design basis (Section 1.4), and every such value carries the label [ASSUMED-ILLUSTRATIVE].

The system boundary runs from the heat-source interface (streams S-101 supply and S-102 return; the CSP field, receiver and its pumps are outside) through the storage, its pumps, piping and the discharge heat exchanger E-201, to the user interface (S-301 return, S-302 product). The product is heat delivered to an industrial user as high-temperature hot water at not less than 180 °C (DBP-10).

## 1.2 Headline results

Table 1.1 compares the three configurations. All three deliver {R("A", "A-E02", ".0f")} MWh_th per daily cycle to the user at S-302 (2 MW_th for 8 h).
{t}
The main conclusions are:

1. **Capacity and vessel.** The Base case needs {R("A", "A-E01")} MWh_th of nominal capacity to deliver {R("A", "A-E02", ".0f")} MWh_th; the difference comes from the assumed usable fraction f_use = 0.90 (A-051), the hold loss and the discharge-path loss. It is stored in {R("A", "A-V-N", "int")} vertical pressure vessels of {R("A", "A-V-D", ".1f")} m diameter and {R("A", "A-V-H", ".2f")} m overall height ({R("A", "A-V-V_gross", ".1f")} m³ gross), holding {R("A", "A-V-M_tot_t", ".1f")} t of water under an N₂ cushion at {R("A", "A-V-p_op_bar", ".2f")} bar(a). The vessels are **pressurised storage**; their screening shell thickness is {R("A", "A-V-t_shell_mm", ".1f")} mm including corrosion allowance (ASME VIII-1 UG-27 *form* only, VERIFY).
2. **Pressure drop.** The Base discharge pump P-201 needs {R("A", "A-H-P201-dp-N", ".1f")} kPa at normal flow, of which E-201 and the strainer (equipment) are {R("A", "A-H-P201-eq", ".1f")} kPa and line friction plus fittings {R("A", "A-H-P201-fric", ".1f")} kPa. The 23 bar(a) vessel pressure is **not** a pump duty: it acts on both suction and discharge of the closed loop (SR-4, Section 6.8). A {R("A", "A-H-P201-mot", "g")} kW motor covers the rated point with margin; NPSH margin is large ({R("A", "A-H-P201-NPSH", ".0f")} m available).
3. **Efficiency.** Round-trip energy efficiency is high in all cases ({R("A", "A-E06", ".3f")}–{R("B", "B-E06", ".3f")}). Exergy efficiency separates the cases: the water store matches the 140 → 180 °C user window better ({R("A", "A-E07", ".3f")}) than the 300 °C oil stores ({R("B", "B-E07", ".3f")} and {R("D", "D-E07", ".3f")}). E-201 heat transfer is the largest source of exergy destruction in every case (Chapter 8).
4. **Cost.** Alt-2 (concrete) has the lowest levelised storage cost in every deterministic scenario and in every one of the 1000 M-1 uncertainty samples. Base and Alt-1 swap places with the location factor. Capital is about 80 % of annualised cost (Chapter 11).
5. **Heat loss is the weakest result.** The surface model is verified, but applied to the only usable published tank (Sandia, SRC-06) it gives only {n(("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.00"}, "ratio_to_measured_20kW"), "pct0")}–{n(("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.50"}, "ratio_to_measured_20kW"), "pct0")} of the measured loss. With the implied correction, the Base daily loss is {n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"= (\d+\.\d+) - \d+\.\d+ %/day"), ".2f")}–{n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"= \d+\.\d+ - (\d+\.\d+) %/day"), ".2f")} %/day against the 2 %/day target (DBP-24). The insulation and loss conclusions are therefore lower bounds (Chapter 12).
6. **New safety finding.** If the N₂ supply is lost and a store cools to 2 °C with its gas space closed, the Base gas space falls to about {n(("re", RUN["A"] + "/manifest.json", r"cool-down to 2\.0 °C gives (\d+\.\d+) bar\(a\)"), ".2f")} bar(a) and the Alt-1 tank to about {n(("re", RUN["B"] + "/manifest.json", r"cool-down to 2\.0 °C gives (\d+\.\d+) bar\(a\)"), ".2f")} bar(a), i.e. vacuum (EQ-V09, OI-86). The P07 hand check, which reported no vacuum, neglected the water-vapour share of the cushion pressure and is superseded.

## 1.3 Decisions still open (gate items)

These items were raised at the P23 verification-and-validation gate and are not decided. The report shows the consequence of each and does not assume an answer.

| ID | Item | Status in this report |
|---|---|---|
| OI-87 | IL-07 low-low flow interlock now trips P-201, signals the user backup and puts the sequence on HOLD; FALL-201 for Base raised to 1.9 kg/s | Implemented in the control configuration and tested (CT-09 PASS); **awaiting approval** |
| OI-86 | Vacuum on cool-down (Base 0.62 bar(a), Alt-1 0.16 bar(a)) | **Open.** Options: reliable N₂ backup, vacuum relief, external-pressure rating |
| OI-88, U-30 | Heat-loss model correction and the 2 %/day target | **Open.** Engine losses reported as computed and treated as lower bounds; U-30 kept at ×1–3 in the register |
| U-27 | Usable fraction f_use is an input (two-zone storage model) | **Open.** A 1-D stratification/thermocline model is listed as future work |

## 1.4 Design basis

The design basis (00_admin/Design_Basis_v1) was fixed in P03 and carried unchanged into the engine configuration files. Its principal values are listed below; all are [ASSUMED-ILLUSTRATIVE] unless stated.

| ID | Parameter | Base | Alt-1 | Alt-2 |
|---|---|---|---|---|
| DBP-01/02 | Application; site | Industrial process heat; Jodhpur, Rajasthan | same | same |
| DBP-03/04/05 | Discharge power; duration; usable energy | 2.0 MW_th; 8 h; 16 MWh_th | same | same |
| DBP-06/08 | Charge window; rated charge power | 7 h; 2.406 MW_th | same | same |
| DBP-10/11/12 | User supply / return; E-201 minimum approach | 180 °C / 140 °C; 10 K | same | same |
| DBP-13/14 | Hot / cold storage temperature | 210 / 150 °C | 300 / 160 °C | 300 / 160 °C |
| DBP-16/17/18 | Schedule; cycles per year; design hold | 06:00–22:00, 300 d/yr; 300; 16 h | same | same |
| DBP-20/22 | Availability; design life | 0.95; 25 yr | same | same |
| DBP-23 | Turndown | 0.30 | 0.30 | 0.30 |
| DBP-24 | Allowable standing loss | ≤ 2 % of E_nom per day | same | same |
| DBP-25/26 | Velocity limits; ΔP budget per circuit | ≤ 2.5 m/s discharge, ≤ 1.0 m/s suction; 3.0 bar | same | same |
| DBP-27/28/29/30 | Ambient min / mean / max; design wind | 2 / 27 / 46 °C; 5 m/s | same | same |
| DBP-31 | Dead state | T₀ = 298.15 K, P₀ = 101.325 kPa | same | same |
| DBP-33/34 | Cost basis; value of charged heat | INR 2026; 0 (storage cost adder only) | same | same |
| DBP-38 | Pressure class | Pressurised (N₂ cushion) | Near-atmospheric (N₂ blanket) | Atmospheric solid store; register at pump pressure |

Table: Table 1.2 — Principal design-basis parameters (00_admin/Design_Basis_v1.csv).

The application (DBP-01), site (DBP-02) and scale (DBP-03) remain [USER-DECISION REQUIRED] items that were not selected at the P02 gate; DB-2 is used provisionally throughout.
"""


def ch2():
    return f"""
# 2 Literature, standards review and data provenance

## 2.1 Storage technology review and selection

Eleven candidate storage concepts were screened in P03 (00_admin/Selection_Rationale.md). Three were removed by kill criteria because they need a heat source or receiver outside the defined interface: two-tank direct solar salt at 550 °C (C1), packed rock bed with air (C10) and receiver-integrated cast iron (C11). The remaining eight were scored on 18 weighted criteria covering the project-instruction list (temperature window, energy density, cₚ, ρ and μ, conductivity, pressure, stability, corrosion, freeze risk, pumping, heat transfer, vessel volume, heat loss, safety, complexity, maturity, data availability and cost).

The result is given in Table 2.1.

| Option | Concept | Weighted score (0–100) | Rank |
|---|---|---|---|
| C8 | Pressurised-water stratified vessels, 150–210 °C (Heineken Seville type, SRC-14/15/16) | {n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, "C8"), ".1f")} | 1 — **Base** |
| C5 | Single-tank thermocline, T66 + quartzite/sand, 160–300 °C (Solar One type, SRC-06) | {n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, "C5"), ".1f")} | 2 — **Alt-1** |
| C7 | Concrete modules with embedded tube register, T66 HTF, 160–300 °C (DLR/EnergyNest type, SRC-09/10) | {n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, "C7"), ".1f")} | 3 — **Alt-2** |
| C3 | Two-tank direct T66, 160–300 °C | {n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, "C3"), ".1f")} | 4 |
| C9 | Latent PCM (nitrate), finned tubes | {n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, "C9"), ".1f")} | 5 |
| C6 | Thermocline, nitrate salt + quartzite | {n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, "C6"), ".1f")} | 6 |
| C4 | Two-tank low-melting nitrate (HITEC) | {n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, "C4"), ".1f")} | 7 |
| C2 | Two-tank indirect solar salt, oil field | {n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, "C2"), ".1f")} | 8 |

Table: Table 2.1 — Technology screening result (01_registers/Technology_Selection_Matrix.csv).

The ranking of the top three was unchanged in all 36 one-at-a-time ±25 % weight perturbations. The scores are judgements on a 1–5 scale and are not measured quantities. Nitrate-salt options lost mainly on freeze risk near the 140 °C user return and on safety (oxidiser). The water store wins on maturity, stability, pumping and data availability but pays for pressure (K06) and vessel volume (K12); these two penalties drive its cost in Chapter 11.

## 2.2 Published systems used as evidence

Table 2.2 lists the real systems whose published data were used, and how.

| System | What was used | Source and access status |
|---|---|---|
| Heineken Seville pressurised-water storage (≈ 800 m³ in several vessels, ≈ 120–210 °C) | Concept, vessel count and capacity density plausibility | SRC-14, SRC-15, SRC-16 (snippets) |
| Solar One thermocline; Sandia 2.3 MWh thermocline test | Usable fraction ≈ 0.69 (A-061), porosity, bed H/D range, tank heat loss used for validation | SRC-06 (opened), SRC-07/08 (snippets) |
| DLR/Züblin concrete storage test module | Module tube density, energy density 25.6 kWh/m³ at 40 K, first-heating issues | SRC-09 (opened) |
| EnergyNest thermal battery | Module concept and maturity | SRC-10 (abstract), SRC-11 (snippets) |

Table: Table 2.2 — Real systems used as evidence.

## 2.3 Standards and regulations to verify

No code or regulation was applied as a compliance basis. Code formula *forms* (for example ASME VIII-1 UG-27 for shell thickness, ASME B31.3 for pipe wall) are used only as screening checks and every such item is marked VERIFY. The regulatory checklist (00_admin/Regulatory_Checklist.md) holds 26 items, all VERIFY; none was confirmed from a full primary legal text. The items that could change the design are listed in Table 2.3.

| ID | Instrument or standard | Why it matters | Status |
|---|---|---|---|
| RC-01 | Boilers Act 2025 (SRC-17) | A gas-cushioned store heated to 210 °C may or may not fall in scope (steam generated for external use is the test) | VERIFY |
| RC-02 | SMPV(U) Rules 2016 (SRC-19) | Vessel with a compressed-gas cushion; exclusions for heated liquid under an inert blanket | VERIFY |
| RC-05 | OSH Code 2020 (in force 21 Nov 2025; SRC-55, SRC-62) | Replaces the Factories Act 1948 for pressure-plant inspection | VERIFY |
| RC-09 | Hazardous and Other Wastes Rules 2016 (SRC-58) | Spent heat-transfer oil is "used oil" (Alt-1/Alt-2) | VERIFY |
| RC-13 | National Building Code Part 4; fire NOC | Alt cases hold oil above its fire point | VERIFY |
| RC-18 | ASME VIII-1 / IS 2825 (SRC-41) | Base vessel design, allowables (ASME II-D not accessed; SRC-43/44 secondary) | VERIFY |
| RC-19 | API 650 Annex M (SRC-20) | Covers only up to 260 °C; Alt-1 tank at 300 °C is outside it (DR-55) | VERIFY — scope gap |
| RC-25 | Relief and depressuring (API 520/521 type) | PSV/vacuum-relief sizing (OI-41, OI-86) | VERIFY — not sized |

Table: Table 2.3 — Regulatory and standards items that could change the design (00_admin/Regulatory_Checklist.md).

## 2.4 Data provenance

Property data were taken from evaluated databases where available and tested against an independent formulation in P23 (Section 12.5). Table 2.4 summarises the sources and their status.

| Data | Source | Range used | Status |
|---|---|---|---|
| Water ρ, h, s, cₚ, μ, k, p_sat | IAPWS-95 via CoolProp (SRC-05), checked against NIST (SRC-01) and IAPWS-IF97 (SRC-02) | 140–225 °C, 15–26 bar(a) | Partial validation: max deviation {n(("expr", "max(abs(a), abs(b), abs(c))", {"a": ("csv", "06_tests/validation/p23_property_tables.csv", {"table": "water_liquid", "T_C": "140.0", "prop": "cp"}, "rel_dev_pct"), "b": ("csv", "06_tests/validation/p23_property_tables.csv", {"table": "water_liquid", "T_C": "140.0", "prop": "h-h(150C)"}, "rel_dev_pct"), "c": ("csv", "06_tests/validation/p23_property_tables.csv", {"table": "water_liquid", "T_C": "140.0", "prop": "rho"}, "rel_dev_pct")}), ".3f")} % at 140 °C (worst point) |
| Therminol 66 ρ, cₚ, k, μ, p_v | Manufacturer bulletin (SRC-03); compared with CoolProp INCOMP::T66 | 27–360 °C | Plausibility only (same underlying data); μ differs by up to 6 % |
| Quartzite and sand | Jacobs and Bruno (SRC-28); Sandia (SRC-06) | 160–300 °C | Secondary; porosity 0.25 assumed (A-035r) |
| Concrete ρ, cₚ, k | SRC-09, SRC-12 | 200–400 °C; extrapolated to 160 °C | cₚ below 200 °C extrapolated (U-10r) |
| Mineral-wool insulation k(T) | Johns Manville MinWool-1200 (SRC-45) | 24–371 °C | Single manufacturer; snippet |
| Air properties | CoolProp (SRC-29) | 2–60 °C, 98.8 kPa | Library |
| Climate | IMD Jodhpur normals and extremes (SRC-25) | — | Opened |
| Cost data | Towler and Sinnott (SRC-64), CEPCI (SRC-24, SRC-65), Indian market listings (SRC-67 to SRC-71), FBIL rate (SRC-22) | 2010 → 2026 | Snippets except SRC-64; see Chapter 11 |

Table: Table 2.4 — Data provenance summary (01_registers/Source_Register.csv, Property_Register.csv).

Values are labelled in the registers as measured, published correlation, calculated, assumed or illustrative. The assumption register holds 192 entries; those cited in this report are listed in Appendix F with their values.
"""


def ch3():
    S = lambda scen, sid, col, f: n(("csv", f"03_calcs/stream_tables/Streams_Base_{scen}.csv", {"Stream ID": sid}, col), f)
    rows = []
    for scen, sids in (("charge", ("S-101", "S-103", "S-104", "S-102")), ("discharge", ("S-201", "S-202", "S-301", "S-302"))):
        for sid in sids:
            rows.append((sid, n(("csv", f"03_calcs/stream_tables/Streams_Base_{scen}.csv", {"Stream ID": sid}, "Description"), "s"),
                         S(scen, sid, "Phase / state", "s"), S(scen, sid, "Mass flow kg/s", ".3f"), S(scen, sid, "T °C", ".2f"),
                         n(("expr", "p/1e5", {"p": ("csv", f"03_calcs/stream_tables/Streams_Base_{scen}.csv", {"Stream ID": sid}, "P Pa(a)")}), ".2f"),
                         S(scen, sid, "ρ kg/m³", ".1f"),
                         n(("expr", "e/1e3", {"e": ("csv", f"03_calcs/stream_tables/Streams_Base_{scen}.csv", {"Stream ID": sid}, "Energy flow W (rel. T0,P0)")}), ".1f"),
                         n(("expr", "s/1e3", {"s": ("csv", f"03_calcs/stream_tables/Streams_Base_{scen}.csv", {"Stream ID": sid}, "Entropy flow W/K (rel. T0,P0)")}), ".3f"),
                         n(("expr", "x/1e3", {"x": ("csv", f"03_calcs/stream_tables/Streams_Base_{scen}.csv", {"Stream ID": sid}, "Exergy flow W")}), ".1f")))
    for sid in ("U-601", "M-704", "W-703"):
        rows.append((sid, n(("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "Description"), "s"),
                     n(("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "Phase / state"), "s"),
                     n(("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "Mass flow kg/s"), ".2e"),
                     n(("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "T °C"), ".1f"),
                     n(("expr", "p/1e5", {"p": ("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "P Pa(a)")}), ".2f"),
                     n(("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "ρ kg/m³"), ".1f"),
                     n(("expr", "e/1e3", {"e": ("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "Energy flow W (rel. T0,P0)")}), ".4f"),
                     n(("expr", "s/1e3", {"s": ("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "Entropy flow W/K (rel. T0,P0)")}), ".5f"),
                     n(("expr", "x/1e3", {"x": ("csv", "03_calcs/stream_tables/Streams_Base_hold.csv", {"Stream ID": sid}, "Exergy flow W")}), ".4f")))
    st = table(["Stream", "Description", "Phase", "ṁ (kg/s)", "T (°C)", "p (bar(a))", "ρ (kg/m³)", "Energy (kW)", "Entropy (kW/K)", "Exergy (kW)"], rows,
               "Table 3.1 — Base-case stream table: charge period (S-1xx), discharge period (S-2xx, S-3xx) and utility/waste streams; energy, entropy and exergy flows relative to T₀, P₀ (03_calcs/stream_tables/Streams_Base_*.csv, CALC-10).",
               [6, 26, 12, 7, 6, 6, 6, 7, 7, 7])
    cyc = []
    for row in ("S-101", "S-102", "S-201", "S-202", "S-301", "S-302", "V-702", "U-601", "M-704", "W-703"):
        cyc.append((row, n(("csv", f"{RUN['A']}/tables/stream_table.csv", {"stream": row}, "mass_per_cycle"), ".4g")))
    cy = table(["Stream", "Mass per daily cycle (kg)"], cyc, "Table 3.2 — Base-case stream masses per daily cycle from the P23b engine run (tables/stream_table.csv).", [10, 20])
    return f"""
# 3 Process description, PFD and stream table

## 3.1 Process description (Base case)

During the solar charge window (08:00–15:00, 7 h), hot pressurised water at 210 °C from the heat source (S-101) enters the top radial diffusers of the four storage vessels TK-101A–D (S-103). The same mass of cold water at about 150 °C leaves the bottom diffusers (S-104) and returns to the heat source (S-102). The vessels are charged directly; there is no charge heat exchanger, and the field-side pump that drives charging is outside the boundary. A stratified hot zone grows downward through the vessels.

During discharge (06:00–08:00 and 16:00–22:00), hot water is drawn from the top of the vessels (S-201) through E-201, where it heats the user's hot-water circuit from 140 °C (S-301) to 180 °C (S-302), and is pumped back by P-201A/B (duty/standby, on the cold leg) into the bottom diffusers (S-202). A minimum-flow recirculation line with FV-401 protects the pump below 30 % flow.

The vessels share a common gas header. The ullage pressure is held at 23.2 bar(a) by a pressure-controlled N₂ cushion: PV-601A admits N₂ from the PSA package PK-601 (U-601) when the gas space must grow, and PV-601B vents through the vent condenser E-701 (V-702) when the hot water expands. Water lost with the vent and with sampling (W-703) is replaced by the make-up package PK-704 (M-704). The 10 K subcooling at 210 °C (T_sat(p_op) = 220 °C) keeps the stored water single-phase.

The alternatives keep the same user interface and E-201 service. Alt-1 stores heat in a single atmospheric thermocline tank TK-201 filled with quartzite and sand, through which T66 flows directly from the heat source; P-101 returns cold oil to the field. Alt-2 passes T66 through steel tube registers cast into four concrete modules TES-301A–D, with an N₂-blanketed expansion tank TK-302.

## 3.2 Operating modes covered

Normal charging, holding and discharging; start-up (first fill and heat-up); shutdown; turndown to 30 % of design flow; simultaneous charge and discharge at part load; and disturbance cases (off-spec charge temperature, loss of power, N₂, instrument air or communications, sensor and actuator failures). The modes are implemented as the state machine of Chapter 9 and tested in CT-01…CT-25 (Section 9.6).

## 3.3 Process flow diagram and P&ID-level sketch

Figure 3.1 shows the Base PFD with the system boundary, stream numbers and major equipment. The Alt-1 and Alt-2 PFDs are in 04_drawings (PFD_Alt1, PFD_Alt2). Figure 3.2 is the P&ID-level sketch of the critical equipment (vessels, P-201, E-201, cushion system) with isolation, control and check valves, vents, drains, relief devices, sample points, bypasses and instrument tags. Tag consistency between drawings, registers and datasheets was checked in P11 (04_drawings/Tag_Consistency_Check.txt).
{fig("figures/PFD_Base_rot.png", "Figure 3.1 — Base-case PFD with the system boundary (04_drawings/PFD_Base.dot; rotated, read with the page turned clockwise).", height="22.5cm")}
{fig("figures/PID_Sketch_Base_rot.png", "Figure 3.2 — P&ID-level sketch of the Base critical equipment (04_drawings/PID_Sketch_Base.dot; rotated, read with the page turned clockwise).", height="22.5cm")}

## 3.4 Stream table

Table 3.1 lists the Base streams at their period-average state (charge for S-1xx; discharge for S-2xx and S-3xx; hold for utilities). Flows are period averages from the CALC-10 cycle simulation; the engine reproduces the per-cycle masses (Table 3.2). The full tables for all three cases and all periods are in 03_calcs/stream_tables.
{st}
The charge-period storage-side flow ({S("charge", "S-101", "Mass flow kg/s", ".3f")} kg/s) is larger than the discharge flow ({S("discharge", "S-201", "Mass flow kg/s", ".3f")} kg/s) because the charge window is shorter than the discharge period. The product stream S-302 carries {n(("expr", "(a-b)/1e3", {"a": ("csv", "03_calcs/stream_tables/Streams_Base_discharge.csv", {"Stream ID": "S-302"}, "Energy flow W (rel. T0,P0)"), "b": ("csv", "03_calcs/stream_tables/Streams_Base_discharge.csv", {"Stream ID": "S-301"}, "Energy flow W (rel. T0,P0)")}), ".1f")} kW more energy than S-301 and {n(("expr", "(a-b)/1e3", {"a": ("csv", "03_calcs/stream_tables/Streams_Base_discharge.csv", {"Stream ID": "S-302"}, "Exergy flow W"), "b": ("csv", "03_calcs/stream_tables/Streams_Base_discharge.csv", {"Stream ID": "S-301"}, "Exergy flow W")}), ".1f")} kW more exergy: about 2 MW of heat at an exergy-to-energy ratio near 0.31, which reflects the moderate user temperature.
{cy}

## 3.5 Process flowchart

Figure 3.3 is the A§19 process flowchart: inputs, state-of-charge calculation, permissives, mode decisions, closure checks, interlocks, exception handling and outputs. In P24 its N₂-loss exception text was corrected to the P23b vacuum finding (EQ-V09, OI-86).
{fig("figures/Process_Flowchart.png", "Figure 3.3 — Process flowchart (A§19; 04_drawings/Process_Flowchart.mmd).", height="21cm")}
"""


def ch4():
    return r"""
# 4 Governing equations, assumptions and numerical method

## 4.1 Conventions

All calculations are in SI units; results are reported in convenient multiples (MWh_th, kPa, bar(a)). Heat Q̇ is positive into a control volume; work Ẇ is positive when done by the control volume (A§8). Entropy generation is Ṡ_gen ≥ 0 with the sign convention of Equation (4.16). The dead state is T₀ = 298.15 K, P₀ = 101.325 kPa (DBP-31); each substance is referred to its own pure state at T₀, P₀. Each equation carries its register ID (01_registers/Equation_Register.csv, 97 rows); Appendix B lists the implementation status of every ID.

## 4.2 Storage capacity

The energy delivered per cycle and the nominal capacity that must be installed are (EQ-S06, CALC-07 CB.1):
""" + eq(r"E_{del} = \dot{Q}_{dis}\,\tau_{dis}, \qquad E_{nom} = \frac{E_{del}}{\eta_{dis}\left(f_{use} - f_{hold}\right)}, \qquad f_{hold} = f_{loss,day}\,\frac{\tau_{hold}}{24\ \mathrm{h}}", "4.1") + r"""
where E_del is the heat delivered to the user per cycle at S-302 (J), Q̇_dis is the rated discharge power (W), τ_dis the discharge duration (s), η_dis the discharge-path thermal efficiency (–, 0.98, A-049), f_use the usable fraction of nominal capacity (–) and f_hold the fraction of E_nom lost during the hold τ_hold. The usable energy is E_use = f_use E_nom.

For sensible storage the nominal energy is the enthalpy difference of the active mass M_act (EQ-S01), with the constant-cₚ approximation (EQ-S02) used only as a check:
""" + eq(r"E_{nom} = M_{act}\int_{T_c}^{T_h} c_p(T)\,\mathrm{d}T = M_{act}\left[h(T_h,p_{op}) - h(T_c,p_{op})\right] \approx M_{act}\,\bar{c}_p\,(T_h - T_c)", "4.2") + r"""
For the composite media of Alt-1 and Alt-2, the volumetric storage density is (EQ-S04):
""" + eq(r"e_v = (1-\phi)\,\rho_s\int_{T_c}^{T_h} c_{p,s}\,\mathrm{d}T + \phi\,\rho_{o}\left[h_o(T_h) - h_o(T_c)\right], \qquad V_{bed} = \frac{E_{nom}}{e_v}", "4.3") + r"""
with φ the bed porosity, ρ_s and c_p,s the solid density and heat capacity and h_o the oil enthalpy.

## 4.3 Vessel volume, pressure and thickness

Liquid volume, thermal expansion and gross volume (EQ-V02, EQ-V04, EQ-V03):
""" + eq(r"V = \frac{M}{\rho(T,p)}, \qquad \Delta V = M\left(\frac{1}{\rho_h} - \frac{1}{\rho_c}\right), \qquad V_{gross} = \frac{V_{liq,max}}{\phi_{max}}", "4.4") + r"""
The operating ullage pressure keeps the hot water subcooled (EQ-V06); the hydrostatic term at the bottom is reported separately from the line pressure drop (EQ-V05):
""" + eq(r"p_{op} = p_{sat}\left(T_h + \Delta T_{sub}\right), \qquad p_{bottom} = p_{d} + \rho_c\,g\,H", "4.5") + r"""
Shell and 2:1 head thickness are screened with the ASME VIII-1 UG-27/UG-32 *forms* (EQ-V10; VERIFY, not a code calculation):
""" + eq(r"t_{shell} = \frac{P\,R}{S\,E - 0.6\,P} + CA, \qquad t_{head} = \frac{P\,D}{2\,S\,E - 0.2\,P} + CA", "4.6") + r"""
The closed cool-down vacuum check (EQ-V09, implemented in P23b) assumes N₂ admission is lost, the gas space keeps its N₂ inventory and the liquid contracts as it cools to T_end:
""" + eq(r"p_{end} = p_{N_2,0}\,\frac{T_{end}}{T_0}\,\frac{V_{g,0}}{V_{g,end}} + p_v(T_{end}), \qquad p_{N_2,0} = p_{op} - p_v(T_h)", "4.7") + r"""
where p_v is the vapour pressure of the stored liquid, V_g the gas volume and T₀ here the initial gas temperature.

## 4.4 Heat loss

Steady loss through each surface is the conduction through the insulation equal to the surface loss by convection and radiation (EQ-L01–L03); the outer surface temperature T_s is found by root finding:
""" + eq(r"\dot{Q} = \frac{T_i - T_s}{R_{ins}} = A_o\left[h_{conv}\,(T_s - T_\infty) + \varepsilon\,\sigma\,(T_s^4 - T_{sur}^4)\right], \qquad R_{ins} = \frac{\ln(r_o/r_i)}{2\pi k L}", "4.8") + r"""
with h_conv from mixed convection, Nu³ = Nu_F³ + Nu_N³ (EQ-L08), Churchill–Chu for natural convection on vertical surfaces (EQ-L04), Churchill–Bernstein for the cylinder in cross-flow (EQ-L05) and flat-plate forms for heads and roofs (EQ-L06/L07); σ is the Stefan–Boltzmann constant and ε the cladding emissivity (0.15, A-043). A thermal-bridge allowance of 15 % (Base) or 10 % (Alt) is added (A-078). The lumped cool-down is C dT/dt = −Q̇(T) (EQ-L11).

## 4.5 Pressure drop

Each line segment combines Darcy–Weisbach friction, 3-K minor losses and elevation (EQ-H01, EQ-H07, EQ-H08):
""" + eq(r"\Delta p_{line} = \left(f\,\frac{L}{D} + \sum K\right)\frac{\rho v^2}{2} + \rho\,g\,\Delta z, \qquad K = \frac{K_1}{Re} + K_i\left(1 + \frac{K_d}{D_{in}^{0.3}}\right)", "4.9") + r"""
with Re = ρvD/μ (EQ-H02). The friction factor is f = 64/Re for Re < 2300, Churchill (all-regime, flagged) for 2300 ≤ Re < 4000 and Colebrook, solved by Newton iteration to |Δx| < 10⁻¹², for Re ≥ 4000 (EQ-H03–H06):
""" + eq(r"\frac{1}{\sqrt{f}} = -2\log_{10}\left(\frac{\varepsilon/D}{3.7} + \frac{2.51}{Re\sqrt{f}}\right)", "4.10") + r"""
Equipment losses scale with the square of flow from their rated values (E-201 from its own rating, Section 7.2; strainer 0.1 bar at normal flow, A-093). The packed bed of Alt-1 uses the Ergun equation (EQ-H11), flagged because the bimodal bed is outside its established range (OI-28). The pump differential is built explicitly from its parts (EQ-H12):
""" + eq(r"\Delta p_{pump} = (p_{end} - p_{start}) + \sum \Delta p_{friction} + \sum \Delta p_{equipment} + \sum \rho\,g\,\Delta z", "4.11") + r"""
In a closed loop through one vessel p_end = p_start, so the vessel pressure does not enter the pump duty (SR-4).

## 4.6 Pump power

Head, shaft power and electrical input follow A§5 (EQ-A5.3, EQ-H13, EQ-H14), with a 10 % head margin at 1.25 × flow (A-090), service factor SF = 1.15 and the next IEC motor rating (A-099):
""" + eq(r"H = \frac{\Delta p_{pump}}{\rho g}, \qquad P_{shaft} = \frac{\rho\,g\,Q_v\,H}{\eta_p}, \qquad P_{in} = \frac{P_{shaft}}{\eta_m\,\eta_{VFD}}, \qquad P_{motor} \ge SF\cdot P_{shaft,rated}", "4.12") + r"""
with η_p = 0.60 and η_m = 0.90 (A-094), η_VFD = 0.95 (A-101). NPSH available is checked against NPSH3 = 3.0 m with the ANSI/HI 9.6.1 margin (ratio ≥ 1.3 and ≥ 1.0 m; SRC-53).

## 4.7 Heat exchanger

E-201 is designed by the ε-NTU method with the LMTD as a check (EQ-X01–X05, EQ-A5.2b):
""" + eq(r"\dot{Q} = U\,A\,F\,\Delta T_{lm}, \qquad \Delta T_{lm} = \frac{\Delta T_1 - \Delta T_2}{\ln\left(\Delta T_1/\Delta T_2\right)}, \qquad \frac{1}{U_o} = \frac{1}{h_o} + R_{f,o} + \frac{d_o \ln(d_o/d_i)}{2k_w} + \frac{d_o}{d_i}R_{f,i} + \frac{d_o}{d_i h_i}", "4.13") + r"""
Tube-side h_i uses Gnielinski with the Petukhov friction factor (EQ-X06); shell-side h_o and ΔP use Kern's method (EQ-X07).

## 4.8 Balances

Mass balance and closure residual (A§5, A§7; EQ-A5.1, EQ-A7.12):
""" + eq(r"\dot{m}_{in} = \dot{m}_{product} + \dot{m}_{recycle} + \dot{m}_{waste} + \frac{\mathrm{d}M}{\mathrm{d}t}, \qquad \varepsilon_m = 100\,\frac{\sum \dot{m}_{in} - \sum \dot{m}_{out} - \mathrm{d}M/\mathrm{d}t}{\max\left(\sum \dot{m}_{in},\ \varepsilon\right)}", "4.14") + r"""
Energy balance (A§8; EQ-A8.15):
""" + eq(r"\sum \dot{H}_{in} + \dot{Q} - \dot{W} = \sum \dot{H}_{out} + \frac{\mathrm{d}E_{cv}}{\mathrm{d}t}", "4.15") + r"""
Entropy generation with heat crossing the boundary at temperature T_k (A§5; EQ-A5.4, EQ-E01):
""" + eq(r"\dot{S}_{gen} = \frac{\mathrm{d}S_{cv}}{\mathrm{d}t} + \sum \dot{S}_{out} - \sum \dot{S}_{in} - \sum_k \frac{\dot{Q}_k}{T_k} \ \ge 0", "4.16") + r"""
Exergy destruction by the Gouy–Stodola theorem and the exergy balance (A§5; EQ-A5.5a/b), with the physical flow exergy (EQ-E03):
""" + eq(r"\dot{E}_D = T_0\,\dot{S}_{gen}, \qquad Ex_{in} + Ex_{fuel} = Ex_{product} + Ex_{waste} + \dot{E}_D, \qquad ex = (h - h_0) - T_0\,(s - s_0)", "4.17") + r"""
The KPIs are defined in 00_admin/KPI_Definitions.md: storage efficiency η_st = E_dis/E_ch at the storage boundary; round-trip efficiency η_rt = E_del/(E_ch + E_aux,th), the heat delivered to the user over the charge heat plus any auxiliary heat (none in these designs); and exergy efficiency η_ex = Ex_use/(Ex_ch + W_el + Ex_aux), where Ex_use is the exergy gain of the user stream (S-301 → S-302) and Ex_ch the exergy given up by the charge stream (S-101 → S-102). KPI_Definitions.md writes E_use for the delivered heat; this report uses E_del, as the engine does since P23b (P22b-12), and keeps E_use = f_use E_nom for usable capacity.

## 4.9 Economics

Purchased equipment is escalated from the correlation basis by the CEPCI ratio, location factor LF and exchange rate (EQ-C01, EQ-C08); capital follows A§16 and OPEX A§17 (EQ-A16.17, EQ-A17.12); the levelised cost uses the capital recovery factor (EQ-C09, EQ-C10):
""" + eq(r"C_{2026} = C_{2010}\,\frac{CEPCI_{2026}}{CEPCI_{2010}}\,LF\,FX, \qquad CAPEX = \sum_i C_{eq,i}\,F_{inst,i} + C_{piping} + C_{I\&C} + C_{civil} + C_{eng} + C_{cont}", "4.18") + eq(r"OPEX = C_{feed} + C_{utilities} + C_{labour} + C_{consumables} + C_{maintenance} + C_{waste} - C_{byproduct}", "4.19") + eq(r"CRF = \frac{i\,(1+i)^n}{(1+i)^n - 1}, \qquad LCOH = \frac{FCI\cdot CRF + OPEX}{E_{del}\,N_{cyc}\,A}", "4.20") + r"""
with i = 10 % real and n = 25 yr (A-017), N_cyc = 300 cycles/yr and availability A = 0.95. C_feed = 0 because charged heat is not valued (DBP-34), so LCOH is the storage cost adder only.

## 4.10 Storage model and principal assumptions

The engine represents each store as **two well-mixed zones** (hot and cold) with temperature-dependent properties (EQ-T00). Base water moves between the zones; in Alt-1 and Alt-2 the composite storage material is converted between zones at the rate fixed by the oil energy flow, with an internal approach δ (3 K Alt-1, 10 K Alt-2; A-108). The registered transient thermocline and multi-node models (EQ-T01–T03) are **not implemented**, so the usable fraction is an **input**:
""" + eq(r"E_{use} = f_{use}\,E_{nom}, \qquad f_{use} = 0.90\ \text{(Base, A-051)},\ 0.69\ \text{(Alt-1, SRC-06)},\ 0.75\ \text{(Alt-2, A-068)}", "4.21") + r"""
This is the largest structural limitation of the capacity results (Chapter 13). The other assumptions with the largest effect on results are the heat-loss multiplier (U-30), the E-201 storage-side ΔP method (±25 %, U-37), the fitting K values (±25–50 %, U-14), pump efficiency (A-094) and the location factor (Chapter 11). Appendix F lists every assumption ID cited in the report.
"""
