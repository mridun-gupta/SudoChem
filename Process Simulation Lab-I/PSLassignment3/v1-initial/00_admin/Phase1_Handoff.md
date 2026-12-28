# ENERGY-025 — Phase 1 Handoff (consolidated, P04)

**Project:** CSP Thermal Storage — Storage Vessel and Pressure Drop | **Date:** 2026-11-21 | **Status:** ⛔ **Phase 1 review gate.** Phase 2 does not start until you approve.

**Decision status.** No gate decision has been recorded since P01: the "User decisions" placeholders were left empty in P02, P03 and P04. At the P03 question you instructed that every such condition rest on industry-level real-world case studies (DR-50). Everything below that depends on a choice is therefore **PROVISIONAL**. The open decisions are collected in section 11 and in `01_registers/Open_Issues.csv`.

---

## 1. Assignment understanding and technical objective

The assignment is a **generic sector template** applied to "CSP thermal storage — storage vessel and pressure drop" in an Indian manufacturing/process-industry context. It is a preliminary academic exercise, not a certified design.

**Objective.** Build a modular, reproducible engineering model that turns a defined design basis into:
- delivered-heat and waste flows;
- operating conditions;
- equipment dimensions and duties (centred on the **storage vessel** and **hydraulic pressure drop**);
- utilities, CAPEX/OPEX screening and a PLC/DCS-compatible control philosophy.

It must also:
- compare a base case with at least two alternatives and recommend an operating window;
- implement 13 named MATLAB modules plus a GUI and a Python migration note;
- be verified and validated against independent evidence.

**Key interpretations made in Phase 1:**

| Interpretation | Reference |
|---|---|
| "Product" = heat delivered at ≥ T_min at the user interface | TI-02 |
| "Yield" = storage / round-trip efficiency | TI-04 |
| "Residence time" = discharge/hold duration | TI-18 |
| "Lot identity" = cycle ID | TI-31 |
| 18 template terms proposed NOT APPLICABLE (kinetics, sterility, separation …), kept in the RTM pending approval | TI table |
| Application: industrial process heat rather than power-block storage, because it fits the brief's industrial context | DR-30 |

## 2. Requirements breakdown — all 27 sections retained

The master is `01_registers/RTM.csv` (v0.4): **686 rows** (451 assignment + 235 Project-only). Each row carries all 10 required fields plus Origin, Cross-ref and **Owning prompt**. It is too large to write to the Project from the session, so please upload or attach it.

| § | Section | Rows | IN PROGRESS | Proposed NOT APPLICABLE | Owning prompt(s) |
|---|---|---|---|---|---|
| 0 | Title block | 4 | 2 | 0 | P05 (sources) / P26 (audit) |
| 1 | Assignment Purpose | 9 | 0 | 0 | P20 |
| 2 | Core Problem Statement | 10 | 2 | 0 | P02, P03/P15, P10, P11, P12, P13, P14, P15 |
| 3 | Project-Specific Technical Scope | 10 | 8 | 0 | P02, P13, P15 |
| 4 | Engineering Inputs and Data | 42 | 22 | 4 | P02/P03, P05 |
| 5 | Governing Equations and Model Formulation | 27 | 1 | 5 | P06 |
| 6 | Numerical Algorithm | 7 | 0 | 0 | P20 |
| 7 | Material Balances | 12 | 0 | 0 | P10 |
| 8 | Energy Balance and Thermal Design | 15 | 0 | 5 | P08, P10 |
| 9 | Entropy Balance | 7 | 0 | 2 | P10 |
| 10 | Exergy Balance | 6 | 1 | 0 | P10 |
| 11 | Detailed Equipment Selection and Design Calculations | 48 | 0 | 0 | P07, P09, P11, P12 |
| 12 | PFD and P&ID-Level Definition | 17 | 0 | 1 | P11 |
| 13 | Industrial Process Automation and Control | 17 | 0 | 5 | P12 |
| 14 | PLC/DCS, HMI, Sequencing and Alarm Requirements | 30 | 0 | 0 | P12 |
| 15 | Utilities, Environment and Waste | 16 | 0 | 2 | P13 |
| 16 | CAPEX Screening | 17 | 0 | 0 | P14 |
| 17 | OPEX Screening | 12 | 0 | 1 | P14 |
| 18 | Sensitivity Analysis | 16 | 0 | 0 | P15 (plan) / P20 (run) |
| 19 | Flowchart Requirements | 10 | 0 | 0 | P06, P11, P12 |
| 20 | MATLAB Modular Architecture | 17 | 0 | 0 | P17, P18, P19, P20 |
| 21 | GUI Requirements | 16 | 0 | 0 | P21 |
| 22 | Variable Dictionary and Units | 8 | 0 | 0 | P06 |
| 23 | Verification and Validation | 19 | 0 | 0 | P22 |
| 24 | Python/Open-Source Migration Requirements | 14 | 0 | 0 | P25 |
| 25 | Technical Report Structure | 10 | 0 | 0 | P24 |
| 26 | Final Submission Package | 26 | 0 | 0 | P25, P26 |
| 27 | Acceptance Checklist | 9 | 1 | 0 | P26 (gate evidence per phase) |
| P§ | Project-Instructions-only requirements | 235 | 39 | – | P02–P26 (see CSV) |
| **Total** | | **686** | **76** | | |

Equations are recorded verbatim (A§5.1–5.6, A§7.12, A§8.15, A§16.17, A§17.12). Notation and typographical issues are logged in DR-07/08/10/12/13/14/15, not corrected silently.

## 3. Project boundary and configuration options

**Boundary** (`04_drawings/Boundary_Diagram.mmd/.svg`): from the heat-source interface **S-101/S-102** to the user-side product **S-301/S-302**.
- Inside: storage vessel(s), pumps, piping, HX-D (and HX-C if indirect), recirculation R-401, auxiliaries, I&C.
- Outside, entering as boundary conditions: the solar field (S-101 profile), the user process (demand, T_min, T_ret), the grid, ambient.

**Configurations evaluated (P03):** 11 (C1–C11).
- **Killed:** C1 direct salt field; C10 air rock bed; C11 receiver-integrated iron storage.
- **Retained only with an intermediate loop:** the salt options C2, C4, C6.

**Provisional selection** (same boundary and KPIs for all three):

| | **BASE — C8** | **ALT-1 — C5** | **ALT-2 — C7** |
|---|---|---|---|
| Concept | Pressurised-water stratified tanks, direct charging | Single-tank Therminol 66 + quartzite/sand thermocline | Concrete modules with embedded tube HX, T66 HTF |
| T_hot / T_cold | 210 / 150 °C | 300 / 160 °C | 300 / 160 °C |
| Vessel pressure class | **Pressurised**: p_sat(210 °C) = 19.1 bar(a); design ≈25 bar(g) placeholder | Near-atmospheric, N₂ blanket | Atmospheric solid store |
| Real-world analogue | Heineken Seville (2023): 68 MWh, 8 tanks / 800 m³, 120–210 °C, 25 bar | Solar One (182 MWh oil–rock thermocline) | EnergyNest (Masdar 1 MWh; Yara 4–5 MWh; 30 MWh project) |
| Matrix score | 78.0 (rank 1) | 74.8 (rank 2) | 70.4 (rank 3) |

## 4. Missing technical data and unresolved ambiguities

**Missing data** (`00_admin/Missing_Data_List.md`, 50 items):
- 27 now have proposed or placeholder values (DBP-xx); 23 are open, each with an owning phase.
- Critical open items:
  - verified properties for rock, porosity and concrete, and PCM latent heat (P05);
  - site DNI and design climate from an authoritative database (P05);
  - piping layout (P09);
  - pump/motor efficiencies and NPSHr basis (P05/P09);
  - cost data, tariffs and CEPCI (P05/P14);
  - set points (P12);
  - numerical tolerances (P06).

**Unresolved ambiguities** (`01_registers/Discrepancy_Register.md`, DR-01…DR-51). Items needing your decision:

| DR | Issue |
|---|---|
| DR-01 | GUI tab union |
| DR-06 | Algorithm order |
| DR-07 / DR-22 | Accumulation terms in exergy/entropy |
| DR-10 | εₘ conditioning |
| DR-12 / DR-13 | Extended CAPEX/OPEX equations |
| DR-18 / DR-46 | Boundary placement |
| DR-30 | Application |
| DR-47 | T_ret |
| DR-48 | Base vs Alt-1 |
| DR-02 / DR-40 | At P17 |

## 5. Storage technology and HTF selection — strategy and outcome

**Strategy** (P§5, no assumption before comparison):
1. Case-study evidence (11 industrial or demonstration plants).
2. Screening properties from traceable correlations (CoolProp IAPWS-95 and T66; Zavoico Solar Salt; HITEC table), with unsourced items flagged.
3. Kill criteria K1–K5.
4. 18-criterion weighted matrix (weights sum to 100; safety and maturity 9 each).
5. Robustness tests.

All of this is reproducible with `03_calcs/independent_checks/P03_screening.py`.

**Outcome:**
- Base C8 > Alt-1 C5 > Alt-2 C7.
- **Weight-robust:** OAT ±25 % gives 36/36 unchanged; Monte Carlo (N = 10,000) gives C8 first 99.9 % and the top-3 set 100 %.
- **Judgement-sensitive** for the base: removing the Heineken maturity credit, or scoring C8 pessimistically on safety/cost, makes C5 first by 0.4–6 points (DR-48).
- C3 (two-tank oil) ties C7 under equal weights.
- The salt exclusion hinges on T_ret = 140 °C (DR-47).

Full detail: `00_admin/Selection_Rationale.md`.

## 6. Preliminary design-basis framework

`00_admin/Design_Basis_v1.md/.csv` (44 parameters DBP-01…44; every value carries a provenance label).

| Common basis (provisional) | Value |
|---|---|
| Application | Industrial process heat |
| Site | Jodhpur |
| Rating | Q̇_dis 2 MW_th, τ_dis 8 h, E_use 16 MWh_th; Q̇_ch 2.41 MW_th over a 7 h window |
| User side | T_min 180 °C; T_ret 140 °C; ΔT_app 10 K |
| Operation | 300 cycles/yr; 06:00–22:00; τ_hold 16 h (72 h extended) |
| Life and performance | 25 yr; A 0.95; turndown 0.30; loss ≤ 2 %/day |
| Hydraulics | v_max 2.5 m/s (suction 1.0); ΔP_allow 3 bar/circuit excluding static head |
| Ambient | 2 / 27 / 46 °C; wind 5 m/s |
| Dead state | T₀ 298.15 K, P₀ 101.325 kPa |
| Cost basis | INR 2026; charged-heat value 0 (option a, pending) |

Case-specific values (medium, configuration, temperatures, pressure class, vessel, pump, HX-D, freeze, ullage) are in DBP-35…44. Scenarios SC-01…SC-13 are in `Operating_Scenarios.md`; KPIs in `KPI_Definitions.md`.

## 7. Research and standards plan (executed in P05)

All items below are **to verify**. No compliance is claimed (SR-6).

| # | Data needed | Target source type | What it supplies | Feeds |
|---|---|---|---|---|
| R1 | Water/steam properties at 0.1–30 bar, 20–250 °C | IAPWS-95 / IAPWS-IF97 releases (via CoolProp, cited to IAPWS) | ρ, c_p, μ, k, h, s, p_sat | Base, all calcs |
| R2 | Therminol 66 properties and limits | Manufacturer data sheet (Eastman TF8695); compare with CoolProp INCOMP::T66 | ρ(T), c_p(T), μ(T), k(T), vapour pressure, max bulk/film T, flash/fire/autoignition | Alt-1, Alt-2 |
| R3 | Quartzite/silica sand filler: ρ, c_p(T), k, porosity, particle size, thermal-cycling compatibility with oil | Peer-reviewed thermocline studies; Sandia reports (SAND2004-3207; Solar One TSS reports) | Bed energy density, Ergun ΔP inputs, ratcheting data | Alt-1 |
| R4 | High-temperature concrete: ρ, c_p(T), k(T), max T, cycling behaviour | DLR/Züblin publications; peer-reviewed concrete-TES studies; EnergyNest technical papers | Solid-media capacity and conduction model | Alt-2 |
| R5 | Insulation materials (mineral wool, calcium silicate, foam glass): k(T), max T; cladding emissivity | Manufacturer data sheets; insulation standards (e.g., ASTM C680 method; relevant IS codes — identify in P05) | Heat-loss calc, surface-temperature limit | P08 |
| R6 | Pipe dimensions and roughness; fittings K-values | ASME B36.10/B36.19 (dimensions); Crane TP-410 / 2-K or 3-K methods (Hooper, Darby); handbooks | ΔP inputs | P09 |
| R7 | Pump guidance: efficiency ranges, NPSH margins, hot-water service | Pump handbooks (e.g., Karassik); Hydraulic Institute guidance; manufacturer typical curves (no vendor selection) | η_p, NPSH margin rules | P09 |
| R8 | **Pressure-vessel design basis** (base case) | ASME BPVC Sec. VIII Div. 1; IS 2825 (unfired pressure vessels) — scope check | Design P/T margins, preliminary thickness method | P07 |
| R9 | **Atmospheric/low-pressure tank basis** (Alt-1) | API 650 incl. its high-temperature annex (scope to verify against 300 °C); API 620; IS 803 | Applicability; shell method | P07 |
| R10 | Process piping | ASME B31.3 (scope/allowable stress); B31.1 if the user interface is a boiler-external pipe | Design pressure, allowable stress | P07/P09 |
| R11 | **Indian regulations** | Factories Act 1948 and state factory rules (pressure plant); Indian Boiler Regulations (scope: steam vs pressurised hot water); Petroleum Act/Rules or PESO (if thermal oil classification applies); CEA electrical-safety regulations; CPCB/SPCB consent; Hazardous & Other Wastes Rules; MNRE CST guidelines | Regulatory checklist (VERIFY status only) | P05, P13 |
| R12 | Site climate and DNI (Jodhpur) | IMD normals; NASA POWER; NREL NSRDB (India); NIWE SRRA | Design ambient, wind, DNI, hourly profiles | P05, P08, P15 |
| R13 | Cost references | Turton/Seider/Peters–Timmerhaus correlations; CEPCI; NREL SAM/ATB TES costs; IRENA; Indian vendor-independent price indices; RBI INR/USD | CAPEX/OPEX inputs | P14 |
| R14 | Tariffs and emission factor | Rajasthan ERC tariff order (industrial HT); CEA CO₂ baseline database | OPEX, emissions | P13/P14 |
| R15 | **Validation data** | Heineken/Azteq performance (REX 2025); Solar One TSS reports (OSTI 5873493); Prieto 2024 heat loss; EnergyNest/Masdar verification; DLR concrete tests | Validation comparisons (P23) | P23 |
| R16 | Verify preliminary sources SP-01…SP-29 | Open the primary documents | Upgrade or replace each source | P05 |

## 8. Governing-equation and calculation plan

The equation register (`01_registers/Equation_Register.csv`, structured) is filled in P06. It covers all verbatim assignment equations plus the extended forms (DR-07/12/13/22). Planned calculations (`01_registers/Calc_Register.csv`):

| Calc ID | Calculation | RTM IDs | MATLAB module | Prompt |
|---|---|---|---|---|
| CALC-06 | Equation register, dimensional checks, model formulation, solver flowchart | A§5, A§22, P§7, P§17 | all | P06 |
| CALC-07.1 | Usable vs nominal stored energy (∫c_p dT) | P§6.2, A§8.1 | energy_balance.m | P07 |
| CALC-07.2 | Inventory, working/gross volume, fill levels, expansion | P§6.3, A§5.6b, A§11.7–11.9 | equipment_sizing.m | P07 |
| CALC-07.3 | Vessel count and geometry | P§6.3.11–12, A§11.11 | equipment_sizing.m | P07 |
| CALC-07.4 | Pressure classification; design P/T; preliminary thickness | P§6.4, A§4.18–4.20 | equipment_sizing.m | P07 |
| CALC-07.5 | Thermocline bed definition (Alt-1) | P§6.3.19 | equipment_sizing.m | P07 |
| CALC-08.1–3 | Heat loss; cool-down; insulation study | P§6.7, A§8.5 | equipment_sizing.m / energy_balance.m | P08 |
| CALC-09.1–4 | Line list; segment ΔP (Darcy–Weisbach, minor, equipment, Ergun); system curve, pump head/power/motor/SF; **NPSH/subcooling** | P§6.5–6.6, A§5.3, A§5.22 | equipment_sizing.m | P09 |
| CALC-10.1–4 | Mass (εₘ), energy, entropy, exergy balances; ≥2 improvement measures | A§7–A§10 | material_balance.m, energy_balance.m, entropy_exergy.m | P10 |
| CALC-11.1–2 | HX-D/HX-C sizing; datasheets | A§5.2b, A§5.6a, A§11 | equipment_sizing.m, reporting_plots.m | P11 |
| CALC-12.1 | Loops, alarm limits, state-machine timing | A§13–14 | control_logic.m | P12 |
| CALC-13.1 | Utilities, emissions, wastes | A§15 | utilities_model.m | P13 |
| CALC-14.1–2 | CAPEX, OPEX, LCOH | A§16–17 | economics.m | P14 |
| CALC-15.1 | KPI comparison; ≥6-parameter OAT + multivariable; operating window | A§18, A§2.9–2.10 | sensitivity_optimisation.m | P15 |
| CALC-16.1 | Benchmark cases A–D frozen | A§23 | validation_checks.m | P16 |

Every calculation follows the 15-step documentation standard (P§23) and gets an independent check.

## 9. MATLAB architecture and GUI plan

See `05_matlab/docs/Software_Architecture.md` (structure only).

- **Modules.** The 13 required modules, named exactly as in A§20, in `src/`, with helper packages.
- **Layers.** Nine layers (P§18), traced to the five in A§20.
- **Launch.** `START_HERE.m` resolves the root via `mfilename('fullpath')` and a marker file. It discovers inputs only from configured directories, writes timestamped output folders and runs everything through `run_tests.m`.
- **Engine independence.** The calculation engine is independent of the GUI and callable from tests.
- **GUI.** The 13-tab union (DR-01).
- **Execution environment (check in P17).** MATLAB/Octave availability in the AI workspace is unknown. If unavailable, runtime tests are NOT RUN there and you run them locally (SR-1).
- **GUI approach** `[USER DECISION at P17]`: App Designer `.mlapp` files are binary. A programmatic `uifigure` app in `.m` files is proposed as the "equivalent" (DR-02).

## 10. Verification and validation strategy

See `01_registers/Validation_Plan.md` and `Verification_Matrix.csv` (structured).

| Element | Plan |
|---|---|
| Benchmarks | **Cases A–D**: base, Alt-1 and Alt-2 at design, plus a boundary case (turndown, 2 °C ambient, 72 h hold) |
| Closure tests | εₘ and absolute residual; energy closure; S_gen ≥ 0; Gouy–Stodola |
| Limiting cases | Zero flow; infinite insulation; ΔT → 0; porosity → 1 |
| Trend tests | ΔP vs v; loss vs insulation; cool-down vs ambient |
| Control failure tests | Fault injection, including loss of subcooling for the base |
| Independence | Re-derivation in a **fresh session** (P22) |
| Validation sources | Heineken capacity, Solar One thermocline, published heat-loss rates, concrete test data — honestly classified |

## 11. Risk register and critical technical issues

`01_registers/Risk.csv` (R-01…R-14), plus two Phase-1 additions:
- **R-15**: atmospheric-tank standard scope at the 300 °C Alt-1 design temperature (verify the API 650 high-temperature annex limit; otherwise API 620 or another basis).
- **R-16**: MATLAB not available in the workspace.

**Critical issues:**
1. **Base vessel is a pressure vessel** (19.1 bar(a) saturation at 210 °C). Cost and Indian statutory applicability are uncertain (R-01, DR-49).
2. **Flash and cavitation risk** when pumping near-saturated water; NPSH/subcooling governs the hydraulics (R-02).
3. **Base vs Alt-1 depends on judgement** (R-09, DR-48).
4. **Salt exclusion depends on T_ret** (R-10, DR-47).
5. **Unsourced property data** for rock, concrete and PCM (R-08).
6. **Thermocline ratcheting and oil fire** for Alt-1 (R-04, R-05).
7. **Decision backlog**: gates keep being passed without decisions (R-14); 20 open issues (OI-01…OI-20).

## 12. Phase 1 deliverables and acceptance criteria

| Deliverable | Path | Acceptance criterion | Status (SR-9) |
|---|---|---|---|
| RTM (686 rows, owners) | `01_registers/RTM.csv` v0.4 | Every A§1–§27 section covered; every row has an owning prompt | PASS (`check_P04` output, HANDOFF_P04) — awaiting approval |
| Discrepancy register | `01_registers/Discrepancy_Register.md` | Conflicts and ambiguities recorded with options | PASS — decisions pending |
| Template interpretation | `00_admin/Template_Interpretation.md` | All template terms classified | PASS — approval pending |
| Missing-data list + disposition | `00_admin/Missing_Data_List.md` | Every item valued or owned | PASS |
| Design basis | `Design_Basis_Draft.*` (P02), `Design_Basis_v1.*` (P03) | Provenance labels on all values | PASS — provisional |
| Boundary diagram | `04_drawings/Boundary_Diagram.*` | Interface streams labelled | PASS |
| Operating scenarios; KPIs | `Operating_Scenarios.md`; `KPI_Definitions.md` | Required scenarios; dimensionally consistent KPIs | PASS |
| Technology selection | `Selection_Rationale.md`; `Technology_Selection_Matrix.csv`; `P03_*` | ≥5 configurations; weights; robustness | PASS — selection pending approval |
| Registers (21 per P§26) | `01_registers/`, `00_admin/`, `05_matlab/docs/` | Exist and structured | PASS (see HANDOFF_P04 §2) |
| Project charter; deliverables checklist; open issues; uncertainty | `00_admin/`, `01_registers/` | Checklist rows have path + producing prompt; issues have owners | PASS |
| Phase 1 handoff (13 items) | this file | All 13 items present | PASS |
| **Phase 1 approval** | — | User approval at this gate | **NOT STARTED (awaiting you)** |

## 13. Prioritised execution plan (P05–P26)

| # | Prompt | Depends on | Gate | Priority notes |
|---|---|---|---|---|
| 1 | **P05** Literature, standards and property data | Phase 1 approval | — | Highest: unsourced properties, regulatory scope (R-01, R-08, R-15) |
| 2 | **P06** Equations, variable dictionary, model formulation, solver flowchart | P05 | ⛔ | Resolves DR-06/07/10/22 implementation |
| 3 | **P07** Capacity, vessel sizing, pressure classification | P06 | — | Central topic; base = pressure vessel |
| 4 | **P08** Heat loss, insulation, cool-down | P07 | — | |
| 5 | **P09** Hydraulics, ΔP, pumping, NPSH | P07 (P08 for temperatures) | — | Central topic; Ergun for Alt-1 |
| 6 | **P10** M/E/S/Ex balances | P07–P09 | — | |
| 7 | **P11** Equipment, datasheets, PFD, P&ID, process flowchart | P07–P10 | — | |
| 8 | **P12** Automation, loops, alarms, state machine, HMI | P11 | — | |
| 9 | **P13** Utilities, environment, safety screening | P10–P12 | — | |
| 10 | **P14** CAPEX/OPEX | P11, P13 | — | Needs DR-12/13, TI-28 |
| 11 | **P15** Scenarios, sensitivity design, operating window | P07–P14 | — | |
| 12 | **P16** Phase-2 freeze and benchmarks | P05–P15 | ⛔ | |
| 13 | **P17** Software architecture, environment check | P16 | ⛔ | DR-02, DR-40 |
| 14 | **P18–P20** Core engine A, B; sensitivity/reporting/main/START_HERE | P17 → P18 → P19 → P20 | — | |
| 15 | **P21** GUI | P20 | — | |
| 16 | **P22** Independent verification (fresh session) | P21 | — | |
| 17 | **P23** Validation, defects, limitations | P22 | ⛔ | |
| 18 | **P24–P26** Report; presentation/README/migration; final audit and ZIP | P23 → P24 → P25 → P26 | ⛔ final | |

```mermaid
flowchart LR
  G1{{Phase 1 gate}} --> P05 --> P06{{P06 gate}} --> P07
  P07 --> P08 --> P09
  P07 --> P09
  P07 & P08 & P09 --> P10 --> P11 --> P12 --> P13 --> P14
  P10 & P11 & P12 & P13 & P14 --> P15 --> P16{{P16 gate}}
  P16 --> P17{{P17 gate}} --> P18 --> P19 --> P20 --> P21 --> P22 --> P23{{P23 gate}}
  P23 --> P24 --> P25 --> P26{{Final gate}}
```
