# ENERGY-025 — Requirements Traceability Matrix v0.2 (after P02)

Readable rendering of `01_registers/RTM.csv`. v0.1 (P01) is preserved as `RTM_v0.1_P01.csv`; changes are in `00_admin/Change_Log.md`.

**Status summary:** IN PROGRESS 43, NOT STARTED 643 (total 686).

| Group | Rows | IN PROGRESS |
|---|---|---|
| A§0 | 4 | 2 |
| A§1 | 9 | 0 |
| A§2 | 10 | 2 |
| A§3 | 10 | 8 |
| A§4 | 42 | 15 |
| A§5 | 27 | 0 |
| A§6 | 7 | 0 |
| A§7 | 12 | 0 |
| A§8 | 15 | 0 |
| A§9 | 7 | 0 |
| A§10 | 6 | 1 |
| A§11 | 48 | 0 |
| A§12 | 17 | 0 |
| A§13 | 17 | 0 |
| A§14 | 30 | 0 |
| A§15 | 16 | 0 |
| A§16 | 17 | 0 |
| A§17 | 12 | 0 |
| A§18 | 16 | 0 |
| A§19 | 10 | 0 |
| A§20 | 17 | 0 |
| A§21 | 16 | 0 |
| A§22 | 8 | 0 |
| A§23 | 19 | 0 |
| A§24 | 14 | 0 |
| A§25 | 10 | 0 |
| A§26 | 26 | 0 |
| A§27 | 9 | 1 |
| P§2 | 1 | 0 |
| P§3 | 4 | 0 |
| P§4 | 8 | 1 |
| P§5 | 5 | 1 |
| P§6 | 77 | 2 |
| P§7 | 7 | 0 |
| P§8 | 8 | 7 |
| P§9 | 3 | 0 |
| P§10 | 2 | 0 |
| P§11 | 2 | 0 |
| P§12 | 3 | 0 |
| P§13 | 3 | 0 |
| P§14 | 4 | 0 |
| P§15 | 4 | 0 |
| P§16 | 3 | 0 |
| P§17 | 3 | 0 |
| P§18 | 3 | 0 |
| P§19 | 10 | 0 |
| P§20 | 3 | 0 |
| P§21 | 4 | 0 |
| P§22 | 5 | 0 |
| P§23 | 2 | 0 |
| P§24 | 7 | 0 |
| P§25 | 23 | 0 |
| P§26 | 22 | 3 |
| P§27 | 3 | 0 |
| P§28 | 15 | 0 |
| P§29 | 1 | 0 |

### A§0 (4)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§0.1 | Student brief for an Indian manufacturing/process-industry context. | All data, tariffs, standards and costs use an Indian context (site, INR, Indian regulations). \| P02: site Jodhpur, Rajasthan proposed (DBP-02); INR 2026 basis (DBP-33). | Site/state (MD-02) | Context statement in design basis | all modules (provenance flags) | Report front matter; 01_registers/Assumptions.csv | P26 audit of labels and claims | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§0.2 | Use traceable data. | Every input carries a source ID or assumption ID. | All inputs | Source register (P05) | all modules (provenance flags) | 01_registers/Source_Register.csv | P26 audit of labels and claims | NOT STARTED |  | P§22.2 |
| A§0.3 | Clearly label assumptions. | Every assumed value labelled [ASSUMED-ILLUSTRATIVE] and listed. \| P02: provenance labels applied to all design-basis values; Assumptions.csv A-001..A-032. | All inputs | Provenance labelling (SR-2); assumptions register | all modules (provenance flags) | Report front matter; 01_registers/Assumptions.csv | P26 audit of labels and claims | IN PROGRESS | 00_admin/Design_Basis_Draft.md; 01_registers/Assumptions.csv | P§28.2 |
| A§0.4 | This is a preliminary academic design exercise, not a certified plant design. | Statement in report and limitations; no certification claims. | — | Limitations statement | all modules (provenance flags) | 00_admin/Limitations.md; Report | P26 audit of labels and claims | NOT STARTED |  | P§28.11; A§27.9 |

### A§1 (9)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§1.1 | Develop a modular engineering model for CSP thermal storage — storage vessel and pressure drop. | Modular MATLAB model centred on storage-vessel sizing and hydraulic pressure drop. | Design basis (P02/P03) | Integrated modular model | main.m | 05_matlab/; Report Ch.1 | P22 end-to-end run; P26 RTM audit | NOT STARTED |  | P§4.1–4.6; A§20 |
| A§1.2 | Model links product quality. | ADAPTED (TI-03): delivered temperature/power/duration and medium quality as outputs/constraints. | Design basis (P02/P03) | Integrated modular model | main.m | 05_matlab/; Report Ch.1 | P22 end-to-end run; P26 RTM audit | NOT STARTED |  | TI-03 |
| A§1.3 | Model links throughput. | ADAPTED (TI-41): rated thermal power and medium mass flow drive all sizing. | Design basis (P02/P03) | Integrated modular model | main.m | 05_matlab/; Report Ch.1 | P22 end-to-end run; P26 RTM audit | NOT STARTED |  | TI-41 |
| A§1.4 | Model links equipment sizing. | Tanks, pumps, piping, HX, insulation sized from design basis. | Design basis (P02/P03) | Integrated modular model | main.m | 05_matlab/; Report Ch.1 | P22 end-to-end run; P26 RTM audit | NOT STARTED |  | A§11 |
| A§1.5 | Model links utilities. | Electricity (pumps, tracing), inert gas, etc. computed from model. | Design basis (P02/P03) | Integrated modular model | main.m | 05_matlab/; Report Ch.1 | P22 end-to-end run; P26 RTM audit | NOT STARTED |  | A§15 |
| A§1.6 | Model links economics. | CAPEX/OPEX computed from sized equipment and utilities. | Design basis (P02/P03) | Integrated modular model | main.m | 05_matlab/; Report Ch.1 | P22 end-to-end run; P26 RTM audit | NOT STARTED |  | A§16, A§17 |
| A§1.7 | Model links industrial automation. | Control logic module tied to same tags/states. | Design basis (P02/P03) | Integrated modular model | main.m | 05_matlab/; Report Ch.1 | P22 end-to-end run; P26 RTM audit | NOT STARTED |  | A§13, A§14 |
| A§1.8 | Demonstrate reproducible calculations. | Fixed inputs/configs, seeds, logged runs; hand calcs reproduced by MATLAB. | Design basis (P02/P03) | Benchmark cases + regression tests | main.m | 05_matlab/; Report Ch.1 | P22 rerun gives identical outputs | NOT STARTED |  | P§23.2 |
| A§1.9 | Evaluate feasible operating conditions. | Feasible operating window w.r.t. thermal, hydraulic, equipment, safety constraints. | Design basis (P02/P03) | Constraint evaluation over scenarios/sensitivity | sensitivity_optimisation.m | 05_matlab/; Report Ch.1 | P22 end-to-end run; P26 RTM audit | NOT STARTED |  | A§2.10; P§8.8 |

### A§2 (10)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§2.1 | Define the feed/design basis. | ADAPTED (TI-01): design basis = application, rated power, duration, temperatures, medium, site. \| P02: three candidate illustrative bases DB-1/DB-2/DB-3; DB-2 (2 MW_th × 8 h = 16 MWh_th) recommended; application (a) process heat recommended. | MD-01..MD-12 | Candidate design-basis table + user selection at P02 gate | main.m | 00_admin/Design_Basis_v1.* | P22 benchmark cases A–C | IN PROGRESS | 00_admin/Design_Basis_Draft.md; 00_admin/Design_Basis_Draft.csv | TI-01 |
| A§2.2 | Convert design basis into product flow rates. | ADAPTED (TI-02): delivered thermal power and medium discharge mass flow. | Design basis (P02/P03) | ṁ = Q̇/∫cp dT | material_balance.m; energy_balance.m | Report Ch.1; results tables | P22 benchmark cases A–C | NOT STARTED |  | TI-02 |
| A§2.3 | Convert design basis into waste flow rates. | ADAPTED: heat-loss rate, vent gas, degraded medium, maintenance waste (TI-22..25). | Design basis (P02/P03) | Design-basis conversion via model chain | utilities_model.m | Report Ch.1; results tables | P22 benchmark cases A–C | NOT STARTED |  | TI-22..25 |
| A§2.4 | Convert design basis into operating conditions. | Temperatures, pressures, flows, levels per scenario. | Design basis (P02/P03) | Design-basis conversion via model chain | main.m | Report Ch.1; results tables | P22 benchmark cases A–C | NOT STARTED |  |  |
| A§2.5 | Convert design basis into equipment dimensions/duties. | Tank D/H/volumes, pump head/power, pipe sizes, HX duty/area. | Design basis (P02/P03) | Design-basis conversion via model chain | equipment_sizing.m | Report Ch.1; results tables | P22 benchmark cases A–C | NOT STARTED |  | A§11 |
| A§2.6 | Convert design basis into utility requirements. | Electricity, inert gas, air, water as applicable. | Design basis (P02/P03) | Design-basis conversion via model chain | utilities_model.m | Report Ch.1; results tables | P22 benchmark cases A–C | NOT STARTED |  | A§15 |
| A§2.7 | Convert design basis into preliminary cost estimates. | Screening CAPEX/OPEX. | Design basis (P02/P03) | Design-basis conversion via model chain | economics.m | Report Ch.1; results tables | P22 benchmark cases A–C | NOT STARTED |  | A§16, A§17 |
| A§2.8 | Convert design basis into a control philosophy. | Control philosophy for charge/hold/discharge. | Design basis (P02/P03) | Design-basis conversion via model chain | control_logic.m | Report Ch.1; results tables | P22 benchmark cases A–C | NOT STARTED |  | A§13 |
| A§2.9 | Compare a base case with at least two alternatives. | Base + ≥2 alternatives, identical boundary/KPIs (technology chosen in P03). \| P02: KPI set defined identically for base and alternatives. | Technology screening (P03) | Common KPI formulas (KPI_Definitions.md) | main.m (case configs) | CALC-15; Report scenario chapter | ≥3 cases reported | IN PROGRESS | 00_admin/KPI_Definitions.md | P§8.6; P§5.5 |
| A§2.10 | Recommend an operating window. | Recommended T, flow, level, turndown limits with binding constraint for each. | Sensitivity + constraints | Constrained optimisation | sensitivity_optimisation.m | Operating_Window.md; Report recommendations | Each limit linked to binding constraint | NOT STARTED |  | P§8.8 |

### A§3 (10)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§3.1 | Define process boundaries from feed receipt/conditioning to product, recycle, waste and utilities. | ADAPTED (TI-01/02/20/53): boundary from heat-source charge interface to discharge interface incl. recirculation, losses, utilities. \| P02: boundary drawn — charge interface (S-101/S-102) to user-side product S-302; HX-D inside boundary (DR-18 proposal). | Application and boundary decision (P02) | Block boundary diagram with interface streams | main.m (scenario config) | 04_drawings/Boundary_Diagram; PFD | P26 checklist A§27.1 | IN PROGRESS | 04_drawings/Boundary_Diagram.mmd/.svg | P§6.1.2; DR-18 |
| A§3.2 | Include steady state. | Steady charge and steady discharge design points. \| P02: steady charge/discharge defined (SC-01, SC-03). | Application and boundary decision (P02) | Boundary definition and scenario set | main.m (scenario config) | 00_admin/Operating_Scenarios.md; PFD; Report process description | P26 checklist A§27.1 | IN PROGRESS | 00_admin/Operating_Scenarios.md | P§8.1 |
| A§3.3 | Include start-up. | First fill/melting/preheat and daily start-up. \| P02: SC-06 first fill/start-up; SC-07 daily start-up. | Application and boundary decision (P02) | Boundary definition and scenario set | main.m (scenario config) | 00_admin/Operating_Scenarios.md; PFD; Report process description | P26 checklist A§27.1 | IN PROGRESS | 00_admin/Operating_Scenarios.md |  |
| A§3.4 | Include shutdown. | Normal shutdown incl. drain-back/heat-tracing. \| P02: SC-07 normal shutdown; SC-12 ESD. | Application and boundary decision (P02) | Boundary definition and scenario set | main.m (scenario config) | 00_admin/Operating_Scenarios.md; PFD; Report process description | P26 checklist A§27.1 | IN PROGRESS | 00_admin/Operating_Scenarios.md |  |
| A§3.5 | Include turndown. | Minimum flow/power case (value MD-20). \| P02: SC-11 turndown, r_TD = 0.30. | Application and boundary decision (P02) | Boundary definition and scenario set | main.m (scenario config) | 00_admin/Operating_Scenarios.md; PFD; Report process description | P26 checklist A§27.1 | IN PROGRESS | 00_admin/Operating_Scenarios.md |  |
| A§3.6 | Include at least one disturbance case. | e.g., loss of charge flow, cloud transient, demand step (chosen P02). \| P02: disturbances SC-08 (loss of charge/cloud) and SC-09 (demand step/off-spec). | Application and boundary decision (P02) | Boundary definition and scenario set | main.m (scenario config) | 00_admin/Operating_Scenarios.md; PFD; Report process description | P26 checklist A§27.1 | IN PROGRESS | 00_admin/Operating_Scenarios.md |  |
| A§3.7 | Address quality relevant to CSP thermal storage. | ADAPTED (TI-03): delivered-temperature and medium-quality constraints. \| P02: quality = T_S302 ≥ T_min (180 °C placeholder). | Application and boundary decision (P02) | Boundary definition and scenario set | main.m (scenario config) | 00_admin/Operating_Scenarios.md; PFD; Report process description | P26 checklist A§27.1 | IN PROGRESS | 00_admin/Design_Basis_Draft.md | TI-03 |
| A§3.8 | Address yield relevant to CSP thermal storage. | ADAPTED (TI-04): storage/round-trip efficiency. \| P02: yield KPIs η_st, η_rt, f_use defined. | Application and boundary decision (P02) | Boundary definition and scenario set | main.m (scenario config) | 00_admin/Operating_Scenarios.md; PFD; Report process description | P26 checklist A§27.1 | IN PROGRESS | 00_admin/KPI_Definitions.md | TI-04 |
| A§3.9 | Address environmental impacts. | Thermal losses, emissions from grid electricity, vents, wastes. | Application and boundary decision (P02) | Boundary definition and scenario set | utilities_model.m | 00_admin/Operating_Scenarios.md; PFD; Report process description | P26 checklist A§27.1 | NOT STARTED |  | A§15 |
| A§3.10 | Address process hazards. | Preliminary hazard screening (not HAZOP). | Application and boundary decision (P02) | Boundary definition and scenario set | main.m (scenario config) | 00_admin/Hazard_Screening.md | P26 checklist A§27.1 | NOT STARTED |  | P§14.2 |

### A§4 (42)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§4.1 | Input: design throughput. | ADAPTED (TI-41): rated charge/discharge thermal power. \| P02: Q̇_dis 0.5/2/10 MW_th (DBP-03); Q̇_ch derived (DBP-08). | MD-03, MD-04 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§4.2 | Input: operating hours. | Annual operating hours / daily cycle hours. \| P02: 16 h/d × 300 d = 4800 h/yr (DBP-16). | MD-15 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§4.3 | Input: feed composition. | ADAPTED (TI-42): storage-medium composition. | MD-09 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-42 |
| A§4.4 | Input: density. | ρ(T) of medium/HTF over window. | MD-10 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.5 | Input: viscosity. | μ(T) of medium/HTF. | MD-10 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.6 | Input: heat capacity. | cp(T) of medium/HTF. | MD-10 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.7 | Input: moisture/solids. | ADAPTED (TI-06/07): as-received medium moisture; insoluble solids/filler fraction. | MD-11 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-06, TI-07 |
| A§4.8 | Input: relevant phase/property data. | ADAPTED (TI-13): freezing/liquidus, upper stability, vapour pressure, k(T). | MD-10, MD-11 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-13 |
| A§4.9 | Input: target product specification (as applicable). | ADAPTED (TI-03): T_min delivered, rated power, duration. \| P02: T_min = 180 °C, T_ret = 140 °C placeholders (DBP-10/11). | MD-08 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md | TI-03 |
| A§4.10 | Input: yield/recovery target (as applicable). | ADAPTED (TI-04): target storage efficiency. \| P02: design η_st = 0.95 for charge sizing (DBP-07); targets set after P08/P15. | MD-23 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md | TI-04 |
| A§4.11 | Input: purity (as applicable). | ADAPTED (TI-05): medium impurity/degradation limits. | MD-11 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-05 |
| A§4.12 | Input: moisture (product spec, as applicable). | Proposed NOT APPLICABLE for product (TI-06) — pending user approval. | — | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-06 |
| A§4.13 | Input: particle size (as applicable). | ADAPTED conditional (TI-08): filler size for packed-bed/thermocline alternative only. | MD-13 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-08 |
| A§4.14 | Input: conversion (as applicable). | Proposed NOT APPLICABLE (TI-09) — pending user approval. | — | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-09 |
| A§4.15 | Input: sterility (as applicable). | Proposed NOT APPLICABLE (TI-10) — pending user approval. | — | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-10 |
| A§4.16 | Input: energy performance (as applicable). | APPLICABLE (TI-11): capacity, efficiency, loss targets. \| P02: KPIs and loss target (DBP-24) defined; numeric efficiency targets remain open. | MD-23, MD-24 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md; 00_admin/KPI_Definitions.md | TI-11; DR-27 |
| A§4.17 | Input: operating temperature. | T_hot, T_cold per tank and lines. \| P02: T_hot 300 °C / T_cold 200 °C PLACEHOLDERS (DBP-13/14), finalised P03. | MD-06, MD-07 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§4.18 | Input: operating pressure. | Ullage/blanket pressure; line pressures (SR-4 separation). | MD-26 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.19 | Input: design temperature. | Design T with margin above T_hot. | MD-27 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.20 | Input: design pressure. | Design P incl. hydrostatic and vacuum case. | MD-27 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.21 | Input: residence time. | ADAPTED (TI-18): discharge duration / hold time. \| P02: τ_dis 6/8/10 h; τ_hold 16 h (DBP-04/18). | MD-05 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md | TI-18 |
| A§4.22 | Input: allowable pressure drop. | Allowable ΔP per circuit / velocity limits. \| P02: ΔP_allow 3 bar/circuit excl. static; v_max limits (DBP-25/26) — verify P05. | MD-28 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§4.23 | Input: cycle time. | Charge/hold/discharge cycle period (TI-19). \| P02: daily cycle, 24 h (DBP-19). | MD-14 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md | TI-19 |
| A§4.24 | Input: turndown. | Minimum flow/power ratio. \| P02: r_TD = 0.30 (DBP-23). | MD-20 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§4.25 | Input: downtime. | Planned/unplanned downtime. \| P02: 14 d/yr planned downtime (DBP-21). | MD-18 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§4.26 | Tariff: steam (as relevant). | ADAPTED conditional (TI-54); likely zero. | MD-40 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-54 |
| A§4.27 | Tariff: cooling (as relevant). | ADAPTED conditional (TI-54): foundation/equipment cooling. | MD-40 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-54 |
| A§4.28 | Tariff: electricity (as relevant). | Indian state industrial tariff (pumps, tracing). | MD-39 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.29 | Tariff: fuel (as relevant). | ADAPTED conditional (TI-54): only if fuel-fired start-up heater. | MD-40 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-54 |
| A§4.30 | Tariff: water (as relevant). | Water make-up if any. | MD-40 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.31 | Tariff: compressed air (as relevant). | Instrument air. | MD-40 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.32 | Tariff: solvent/catalyst (as relevant). | Proposed NOT APPLICABLE (TI-26) — pending user approval. | — | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | TI-26 |
| A§4.33 | Tariff: waste treatment (as relevant). | Disposal cost of degraded medium/insulation. | MD-40 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.34 | Input: materials compatibility. | Medium–MOC compatibility at temperature. | MD-31 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.35 | Input: corrosion/fouling assumptions. | Corrosion allowance, fouling factors. | MD-32 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.36 | Input: utility limits. | Available electrical supply, inert gas, air. | MD-41 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  |  |
| A§4.37 | Input: equipment availability. | Plant/equipment availability, sparing. \| P02: availability target 0.95 (DBP-20). | MD-17 | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§4.38 | Input: uncertainty ranges. | Ranges for every key input. \| P02: sensitivity ranges given for each design-basis parameter (partial; completed P05/P15). | MD-50 | Design-basis table with provenance labels | input_validation.m; property_models.m | 01_registers/Uncertainty.csv | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| A§4.39 | For missing site/vendor data, create an illustrative design basis. | Illustrative basis proposed in P02, approved by user. \| P02: illustrative basis created (DB-1..3), awaiting user gate. | See Missing_Data_List.md | Design-basis options + user gate | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 00_admin/Design_Basis_Draft.md | P§5 |
| A§4.40 | Mark assumptions. | Provenance labels and Assumptions.csv. \| P02: all assumptions labelled and registered. | See Missing_Data_List.md | Design-basis table with provenance labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | IN PROGRESS | 01_registers/Assumptions.csv | A§0.3 |
| A§4.41 | Test the impact of assumptions. | Assumed inputs included in sensitivity. | See Missing_Data_List.md | Design-basis table with provenance labels | sensitivity_optimisation.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | A§18 |
| A§4.42 | Do not present assumed values as industrial facts. | Report/GUI warnings for assumed data. | See Missing_Data_List.md | Audit of labels | input_validation.m; property_models.m | 00_admin/Design_Basis_v1.*; 02_data/processed/ | P05 source register; P18 validation tests | NOT STARTED |  | P§28.2; A§21.16 |

### A§5 (27)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§5.1 | Equation (verbatim): ṁ_in = ṁ_product + ṁ_recycle + ṁ_waste + dM/dt — Overall mass balance. | Applied per tank and overall; ṁ_product = discharge medium flow (TI-02); ṁ_recycle at boundary normally 0 (TI-20). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | material_balance.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | DR-09; TI-02; TI-20 |
| A§5.2a | Equation (verbatim): Q̇ = ṁ Cₚ (T_out - T_in) — Sensible heat duty. | Constant-cp approximation; primary calc uses ∫cp(T)dT; difference reported. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | energy_balance.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | DR-21; P§6.2.2 |
| A§5.2b | Equation (verbatim): Q̇ = U A ΔT_lm — preliminary exchanger. | Discharge (and charge, if in boundary) HX duty–area relation. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | equipment_sizing.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  |  |
| A§5.3 | Equation (verbatim): P_shaft = ρ g Qᵥ H / ηₚ — Pump power estimate. | H = total dynamic head of pump (symbol clash DR-14). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | equipment_sizing.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | DR-14; P§6.5 |
| A§5.4 | Equation (verbatim): Ṡ_gen = ΣṠ_out - ΣṠ_in - Σ(Q̇ₖ/Tₖ) ≥ 0 — Entropy balance with declared sign convention. | Steady-flow form; storage transients need accumulation term (DR-22). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | entropy_exergy.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | DR-22 |
| A§5.5a | Equation (verbatim): Ė_D = T₀ Ṡ_gen — exergy destruction. | Gouy–Stodola; T₀ from declared dead state. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | entropy_exergy.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  |  |
| A§5.5b | Equation (verbatim): Ex_in + Ex_fuel = Ex_product + Ex_waste + Ė_D — exergy balance relative to a defined environment. | ADAPTED terms (TI-46); no accumulation term (DR-07); notation Ex vs Ė (DR-08). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | entropy_exergy.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | DR-07; DR-08; TI-46 |
| A§5.6a | Equation (verbatim): A = Q̇/(U ΔT_lm) — preliminary heat-transfer area. | HX area sizing. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | equipment_sizing.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  |  |
| A§5.6b | Equation (verbatim): V_working = Qᵥ τ — vessel volume. | τ = discharge duration (TI-18); add heel, expansion, ullage, ρ(T) (DR-19). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | equipment_sizing.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | DR-19; TI-18; P§6.3 |
| A§5.7 | Implement project-specific equations for reaction kinetics. | Proposed ADAPTED-limited (TI-12): upper stability T constraint, no kinetic model. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-12 |
| A§5.8 | Implement project-specific equations for phase equilibrium. | ADAPTED (TI-13): freezing/liquidus margin; oil vapour pressure. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | property_models.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-13 |
| A§5.9 | Implement project-specific equations for separation. | Proposed NOT APPLICABLE (TI-14). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-14 |
| A§5.10 | Implement project-specific equations for filtration. | ADAPTED (TI-15): strainer ΔP. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | equipment_sizing.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-15 |
| A§5.11 | Implement project-specific equations for drying. | Proposed NOT APPLICABLE (TI-16a). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-16a |
| A§5.12 | Implement project-specific equations for membrane flux. | Proposed NOT APPLICABLE (TI-16b). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-16b |
| A§5.13 | Implement project-specific equations for crystallisation. | Proposed NOT APPLICABLE as unit op (TI-16c); solidification under TI-13. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-16c |
| A§5.14 | Implement project-specific equations for electrochemical conversion. | Proposed NOT APPLICABLE (TI-16d). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-16d |
| A§5.15 | Implement project-specific equations for hydraulics. | APPLICABLE (TI-17): Re, Darcy–Weisbach, minor losses, Ergun if applicable, system curve. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | equipment_sizing.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | P§6.5 |
| A§5.16 | Implement project-specific equations for other relevant phenomena. | Heat loss/insulation, cool-down ODE, tank hydrostatics, thermal expansion, stratification. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | P§6.7; P§6.3 |
| A§5.17 | State assumptions for equations. | Assumptions column of equation register. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  |  |
| A§5.18 | State units for equations. | Units column; SI internally. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  |  |
| A§5.19 | State validity limits for equations. | Validity-range column compared with operating window (SR-5). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  |  |
| A§5.20 | Write component balances for key species. | ADAPTED: medium components (if mixture) and blanket gas; degradation products where data allow. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | material_balance.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-42 |
| A§5.21 | Include latent/reaction heat when applicable. | Latent heat for PCM alternative/first-fill melting; reaction heat = 0 justified (TI-12). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | energy_balance.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | TI-12 |
| A§5.22 | Include motor efficiency and service factor in pump power. | P_motor_in = P_shaft/η_motor; rating ≥ SF·P_shaft (definitions to confirm). | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | equipment_sizing.m | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | DR-20 |
| A§5.23 | Use a declared sign convention (entropy balance). | Sign convention declared once for Q, W, S, Ex. | Properties ρ(T), cp(T), μ(T); flows; U; T0 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | DR-11 |
| A§5.24 | Exergy relative to a defined environment. | Dead state T₀, P₀ declared. | MD-35 | Equation register entry, dimensional check, validity range | per equation (see row) | 01_registers/Equation_Register.csv; Report equations chapter (OMML) | P06 dimensional check; P22 code-vs-register audit | NOT STARTED |  | A§10.1 |

### A§6 (7)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§6.1 | Step 1: Validate inputs, units, bounds and composition totals. | Composition totals = medium mass fractions (TI-42). | Validated inputs | Calculation sequence in main.m | input_validation.m | 04_drawings/Solver_Flowchart; 05_matlab/src/main.m | P22 trace of call order and logs | NOT STARTED |  |  |
| A§6.2 | Step 2: Calculate feed/component flows and solve material balances in process-flow order. | Charge/discharge medium flows from duties. | Validated inputs | Calculation sequence in main.m | material_balance.m | 04_drawings/Solver_Flowchart; 05_matlab/src/main.m | P22 trace of call order and logs | NOT STARTED |  |  |
| A§6.3 | Step 3: Iterate recycle loops to a stated residual tolerance; log convergence. | ADAPTED (TI-20): applies to any iterative coupling (T–μ–ΔP, surface temperature); report if no recycle loop. | Tolerance (MD-49) | Calculation sequence in main.m | main.m | 04_drawings/Solver_Flowchart; 05_matlab/src/main.m | P22 trace of call order and logs | NOT STARTED |  | DR-33 |
| A§6.4 | Step 4: Calculate energy, entropy and exergy balances and balance closure. | As stated. | Validated inputs | Calculation sequence in main.m | energy_balance.m; entropy_exergy.m | 04_drawings/Solver_Flowchart; 05_matlab/src/main.m | P22 trace of call order and logs | NOT STARTED |  |  |
| A§6.5 | Step 5: Size main and auxiliary equipment for normal, turndown and upset cases. | Three sizing cases minimum. | Validated inputs | Calculation sequence in main.m | equipment_sizing.m | 04_drawings/Solver_Flowchart; 05_matlab/src/main.m | P22 trace of call order and logs | NOT STARTED |  | DR-06 |
| A§6.6 | Step 6: Estimate utilities, economics and KPIs; run sensitivity and optimisation. | As stated. | Validated inputs | Calculation sequence in main.m | utilities_model.m; economics.m; sensitivity_optimisation.m | 04_drawings/Solver_Flowchart; 05_matlab/src/main.m | P22 trace of call order and logs | NOT STARTED |  |  |
| A§6.7 | Step 7: Export stream tables, equipment datasheets, plots, control logic and test results. | As stated. | Validated inputs | Calculation sequence in main.m | reporting_plots.m | 04_drawings/Solver_Flowchart; 05_matlab/src/main.m | P22 trace of call order and logs | NOT STARTED |  |  |

### A§7 (12)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§7.1 | Tabulate every major feed stream. | ADAPTED (TI-01): charge-side medium inflow. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | TI-01 |
| A§7.2 | Tabulate every major product stream. | ADAPTED (TI-02): discharge-side medium outflow / delivered heat. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | TI-02 |
| A§7.3 | Tabulate every major recycle stream. | ADAPTED (TI-20): recirculation/min-flow/bypass. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | TI-20 |
| A§7.4 | Tabulate every major purge stream. | ADAPTED (TI-21): vent/blanket purge, drain-down. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | TI-21 |
| A§7.5 | Tabulate every major wastewater stream. | ADAPTED conditional (TI-23): likely zero, justified. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | TI-23 |
| A§7.6 | Tabulate every major off-gas stream. | ADAPTED (TI-22): tank vent/breathing. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | TI-22 |
| A§7.7 | Tabulate every major solid-waste stream. | ADAPTED (TI-24): degraded/solidified medium, residues. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | TI-24 |
| A§7.8 | Stream attributes: flow, composition, phase, temperature, pressure and quality attributes. | Quality attribute = delivered T / medium quality (TI-03). | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | P§9.1 |
| A§7.9 | Report overall closure. | Per tank, per scenario, per cycle. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  |  |
| A§7.10 | Report component closure. | For medium components/blanket gas (A§5.20). | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  |  |
| A§7.11 | Explain discrepancies. | Residual explanation; no rounding concealment. | Stream table, inventories | Mass balance per tank, per scenario, per cycle | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | P§28.7 |
| A§7.12 | Equation (verbatim): εₘ = 100(Σṁ_in - Σṁ_out - dM/dt)/max(Σṁ_in, ε). | Ill-conditioned when Σṁ_in=0 (holding); ε undefined (DR-10). | ε value (MD-49) | Closure metric | material_balance.m | Stream_Register.csv; CALC-10; Report material balance | εm closure test; P22 | NOT STARTED |  | DR-10; DR-15 |

### A§8 (15)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§8.1 | Calculate sensible heat. | Stored/delivered sensible energy via ∫cp dT. | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | P§6.2.1 |
| A§8.2 | Calculate latent heat. | PCM alternative / first-fill melting. | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  |  |
| A§8.3 | Calculate reaction work/heat. | Proposed NOT APPLICABLE (TI-12): zero, justified. | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | TI-12 |
| A§8.4 | Calculate electrical work. | Pump and heat-tracing/heater electrical input. | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  |  |
| A§8.5 | Calculate losses. | Tank and piping heat losses (P§6.7). | Duties, losses, work, utilities | Energy balance per scenario/cycle | equipment_sizing.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | P§6.7 |
| A§8.6 | Calculate heat recovery. | Any recovery (e.g., pump heat to fluid); state if none. | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  |  |
| A§8.7 | Calculate utility consumption. | As stated. | Duties, losses, work, utilities | Energy balance per scenario/cycle | utilities_model.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  |  |
| A§8.8 | Duty table: heaters. | ADAPTED (TI-47a): start-up/immersion heaters, heat tracing. | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | TI-47a |
| A§8.9 | Duty table: coolers. | ADAPTED conditional (TI-47b): foundation/equipment cooling. | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | TI-47b |
| A§8.10 | Duty table: condensers. | Proposed NOT APPLICABLE (TI-47c). | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | TI-47c |
| A§8.11 | Duty table: reboilers. | Proposed NOT APPLICABLE (TI-47d). | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | TI-47d |
| A§8.12 | Duty table: dryers. | Proposed NOT APPLICABLE (TI-47e). | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | TI-47e |
| A§8.13 | Duty table: reactors/stacks. | Proposed NOT APPLICABLE (TI-47f). | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | TI-47f |
| A§8.14 | Duty table: other selected equipment. | Charge/discharge HX(s), tanks (loss duty), pumps (dissipation). | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  |  |
| A§8.15 | Equation (verbatim): ΣĤ_in + Q̇ - Ẇ = ΣĤ_out + dE_cv/dt. | Ẇ positive when done by CV (pump work negative) — declare (DR-11). | Duties, losses, work, utilities | Energy balance per scenario/cycle | energy_balance.m | CALC-10; duty table; Report energy balance | Energy closure test; P22 | NOT STARTED |  | DR-11 |

### A§9 (7)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§9.1 | Estimate entropy flow changes for major streams when properties are available. | s(T) from ∫cp/T dT for liquids. | s(T,P) of streams; heat-transfer temperatures | Entropy balance with declared sign convention | entropy_exergy.m | CALC-10; Report entropy chapter | Ṡgen ≥ 0 test; P22 | NOT STARTED |  |  |
| A§9.2 | Identify irreversibility from finite-temperature heat transfer. | HX ΔT, heat loss to ambient. | s(T,P) of streams; heat-transfer temperatures | Entropy balance with declared sign convention | entropy_exergy.m | CALC-10; Report entropy chapter | Ṡgen ≥ 0 test; P22 | NOT STARTED |  |  |
| A§9.3 | Identify irreversibility from pressure drop. | ≈ṁΔP/(ρT) for incompressible flow (assumption stated). | s(T,P) of streams; heat-transfer temperatures | Entropy balance with declared sign convention | entropy_exergy.m | CALC-10; Report entropy chapter | Ṡgen ≥ 0 test; P22 | NOT STARTED |  |  |
| A§9.4 | Identify irreversibility from mixing. | ADAPTED (TI-44): thermal mixing/stratification. | s(T,P) of streams; heat-transfer temperatures | Entropy balance with declared sign convention | entropy_exergy.m | CALC-10; Report entropy chapter | Ṡgen ≥ 0 test; P22 | NOT STARTED |  | TI-44 |
| A§9.5 | Identify irreversibility from reaction. | Proposed NOT APPLICABLE (TI-12). | s(T,P) of streams; heat-transfer temperatures | Entropy balance with declared sign convention | entropy_exergy.m | CALC-10; Report entropy chapter | Ṡgen ≥ 0 test; P22 | NOT STARTED |  | TI-12 |
| A§9.6 | Identify irreversibility from separation. | Proposed NOT APPLICABLE (TI-14). | s(T,P) of streams; heat-transfer temperatures | Entropy balance with declared sign convention | entropy_exergy.m | CALC-10; Report entropy chapter | Ṡgen ≥ 0 test; P22 | NOT STARTED |  | TI-14 |
| A§9.7 | State approximations where property data are unavailable. | Listed in Assumptions/Uncertainty registers. | s(T,P) of streams; heat-transfer temperatures | Entropy balance with declared sign convention | entropy_exergy.m | CALC-10; Report entropy chapter | Ṡgen ≥ 0 test; P22 | NOT STARTED |  |  |

### A§10 (6)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§10.1 | Define dead-state T₀ and reference environment. | T₀, P₀ (P§7.5) from site design ambient. \| P02: dead state T₀ = 298.15 K, P₀ = 101.325 kPa proposed (DBP-31); site values as sensitivity. | MD-35 | Exergy balance, destruction ranking | entropy_exergy.m | CALC-10; Grassmann diagram; Report exergy chapter | Gouy–Stodola consistency check; P22 | IN PROGRESS | 00_admin/Design_Basis_Draft.md | P§7.5 |
| A§10.2 | Estimate physical exergy. | Thermomechanical flow exergy of medium. | T0, P0, stream states, electrical work | Exergy balance, destruction ranking | entropy_exergy.m | CALC-10; Grassmann diagram; Report exergy chapter | Gouy–Stodola consistency check; P22 | NOT STARTED |  |  |
| A§10.3 | Estimate chemical exergy where justified. | ADAPTED (TI-45): ≈0 change, justified. | T0, P0, stream states, electrical work | Exergy balance, destruction ranking | entropy_exergy.m | CALC-10; Grassmann diagram; Report exergy chapter | Gouy–Stodola consistency check; P22 | NOT STARTED |  | TI-45 |
| A§10.4 | Estimate electrical exergy where justified. | Electrical input = pure exergy. | T0, P0, stream states, electrical work | Exergy balance, destruction ranking | entropy_exergy.m | CALC-10; Grassmann diagram; Report exergy chapter | Gouy–Stodola consistency check; P22 | NOT STARTED |  |  |
| A§10.5 | Rank major exergy destruction sources. | Ranking table + Grassmann diagram. | T0, P0, stream states, electrical work | Exergy balance, destruction ranking | entropy_exergy.m | CALC-10; Grassmann diagram; Report exergy chapter | Gouy–Stodola consistency check; P22 | NOT STARTED |  |  |
| A§10.6 | Propose two improvement measures. | ≥2 measures, quantified effect. | T0, P0, stream states, electrical work | Exergy balance, destruction ranking | entropy_exergy.m | CALC-10; Grassmann diagram; Report exergy chapter | Gouy–Stodola consistency check; P22 | NOT STARTED |  | P§7 |

### A§11 (48)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§11.1 | Select major equipment and auxiliaries with justified materials of construction. | MOC vs medium compatibility at T. | MD-31 | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.2 | Specify design/normal/minimum/maximum capacity. | As stated. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.3 | Specify operating/design pressure and temperature. | SR-4 separation of vessel P vs line ΔP. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.4 | Specify fouling/corrosion allowance. | As stated. | MD-32 | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.5 | Specify cleaning access. | ADAPTED (TI-29): manways, inspection, drain-down access. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-29 |
| A§11.6 | Specify turndown. | As stated. | MD-20 | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.7 | Main vessel: size capacity from throughput and residence time. | ADAPTED (TI-18/41): inventory from power × duration; V = Qᵥτ plus allowances. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | A§5.6b; DR-19 |
| A§11.8 | Main vessel: calculate heat duty. | Charge/discharge duty and heat-loss duty. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.9 | Main vessel: calculate working volume. | As stated. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§6.3 |
| A§11.10 | Main vessel: calculate mixing/drive power (as applicable). | ADAPTED (TI-43): pump drive power; mixing NA unless mixers chosen. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-43 |
| A§11.11 | Main vessel: calculate diameter (as applicable). | Tank D from H/D choice. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.12 | Main vessel: calculate head (as applicable). | Ambiguous: pump head and/or vessel head (end closure/roof). Both addressed (DR-14). | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | DR-14 |
| A§11.13 | Main vessel/line: calculate pressure drop (as applicable). | Line, equipment and bed ΔP (SR-4). | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§6.5 |
| A§11.14 | Ancillaries: size pump/compressor. | Pumps APPLICABLE; compressor ADAPTED conditional (TI-48). | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-48; P§6.6 |
| A§11.15 | Ancillaries: size filters. | Strainers (TI-15). | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-15 |
| A§11.16 | Ancillaries: size heat exchangers. | Discharge HX; charge HX if in boundary. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.17 | Ancillaries: size storage. | Storage tanks (core); drain/melt tank if needed. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.18 | Ancillaries: size ventilation. | ADAPTED (TI-49): foundation cooling air, enclosure ventilation. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-49 |
| A§11.19 | Ancillaries: size waste-treatment equipment. | ADAPTED (TI-50): spill containment/drain tank. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-50 |
| A§11.20 | Ancillaries: calculate utility and power requirements. | As stated. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | utilities_model.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.21 | Control package: feed/ratio loops. | ADAPTED (TI-51): charge-flow control. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | control_logic.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-51 |
| A§11.22 | Control package: temperature loops. | As stated. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | control_logic.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.23 | Control package: pressure loops. | Ullage/blanket pressure. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | control_logic.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.24 | Control package: level loops. | Both tanks. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | control_logic.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.25 | Control package: quality loops. | ADAPTED (TI-51): discharge temperature control. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | control_logic.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-51 |
| A§11.26 | Control package: throughput loops. | ADAPTED (TI-51): discharge power control. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | control_logic.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | TI-51 |
| A§11.27 | Control package with alarms, interlocks and defined safe-state responses. | As stated. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | control_logic.m | 03_calcs/Datasheets/; Equipment_Register.csv | P16 benchmark; P22 independent recompute | NOT STARTED |  | A§14 |
| A§11.28 | Submit a datasheet for each major item. | Union of A§11 and P§10 fields (DR-44). | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§10.1; DR-44 |
| A§11.29 | Datasheet field: tag/service. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.30 | Datasheet field: capacity. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.31 | Datasheet field: phase. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.32 | Datasheet field: normal/design P/T. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.33 | Datasheet field: material. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.34 | Datasheet field: calculated duty/area/volume/diameter/head/power. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.35 | Datasheet field: assumptions/margin. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.36 | Datasheet field: connections. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.37 | Datasheet field: instrumentation. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.38 | Datasheet field: utilities. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.39 | Datasheet field: relief/safeguards. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.40 | Datasheet field: footprint. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.41 | Datasheet field: cleaning/maintenance access. | Mandatory datasheet field. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.42 | Datasheet field: code/standard to verify. | Mandatory datasheet field. Code is 'to verify', no compliance claim (SR-6). | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/Datasheets/ | P16 benchmark; P22 independent recompute | NOT STARTED |  |  |
| A§11.43 | Show equations for each major item. | SR-10 calculation format. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/CALC-07..11 | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§23.1 |
| A§11.44 | Show substituted values for each major item. | SR-10 calculation format. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/CALC-07..11 | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§23.1 |
| A§11.45 | Show intermediate results for each major item. | SR-10 calculation format. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/CALC-07..11 | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§23.1 |
| A§11.46 | Show selected preliminary size for each major item. | SR-10 calculation format. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/CALC-07..11 | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§23.1 |
| A§11.47 | Show normal/upset checks for each major item. | SR-10 calculation format. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/CALC-07..11 | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§23.1 |
| A§11.48 | Show uncertainty for each major item. | SR-10 calculation format. | Sizing calcs CALC-07..09, properties, standards list | Equipment sizing + datasheets (SR-10 format) | equipment_sizing.m | 03_calcs/CALC-07..11 | P16 benchmark; P22 independent recompute | NOT STARTED |  | P§23.1 |

### A§12 (17)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§12.1 | PFD shows feed conditioning. | ADAPTED (TI-53): charge-interface conditioning/diversion; first-fill melting. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PFD.*, PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  | TI-53 |
| A§12.2 | PFD shows core process. | ADAPTED (TI-53): tanks + charge/discharge loops. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PFD.*, PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  | TI-53 |
| A§12.3 | PFD shows separation. | Proposed NOT APPLICABLE (TI-14); strainers shown as equipment. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PFD.*, PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  | TI-14 |
| A§12.4 | PFD shows recycle. | ADAPTED (TI-20): recirculation/bypass lines. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PFD.*, PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  | TI-20 |
| A§12.5 | PFD shows product. | ADAPTED (TI-02): discharge interface. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PFD.*, PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  | TI-02 |
| A§12.6 | PFD shows waste. | ADAPTED: vents, drains, spill containment. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PFD.*, PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  | TI-21..24 |
| A§12.7 | PFD shows utilities. | Electricity, tracing, inert gas, air. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PFD.*, PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.8 | Add a P&ID-level sketch for critical equipment. | Hot tank + pumps + discharge HX (proposed). | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.9 | P&ID shows isolation valves. | As stated. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.10 | P&ID shows control valves. | As stated. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.11 | P&ID shows check valves. | As stated. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.12 | P&ID shows drains/vents. | As stated. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.13 | P&ID shows relief devices. | As stated. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.14 | P&ID shows sample points. | Sample points serve medium-quality testing (TI-36). | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.15 | P&ID shows bypasses. | As stated. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.16 | P&ID shows instrument tags. | As stated. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |
| A§12.17 | P&ID shows safe maintenance boundaries. | As stated. | Equipment register, stream register, loop register | Drawing from editable source | — (drawing) | 04_drawings/PID_Sketch.* | P26 tag/stream consistency audit | NOT STARTED |  |  |

### A§13 (17)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§13.1 | Design a PLC/DCS/SCADA-compatible control philosophy for the named process. | Philosophy per mode for CSP storage. | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | 00_admin/Control_Philosophy.md | P12 review; P22 control tests | NOT STARTED |  |  |
| A§13.2 | Loop register fields: loop ID, PV, sensor, MV, final element, controller, set point/range, alarm limits, interlocks, failure position, operator action. | All 11 fields + safe-state (P§12.2). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | 01_registers/Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | P§12.2 |
| A§13.3 | Process-specific measurement (where relevant): pH. | Proposed NOT APPLICABLE (TI-32). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-32 |
| A§13.4 | Process-specific measurement (where relevant): conductivity. | Proposed NOT APPLICABLE (TI-33). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-33 |
| A§13.5 | Process-specific measurement (where relevant): moisture. | Proposed NOT APPLICABLE online (TI-06). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-06 |
| A§13.6 | Process-specific measurement (where relevant): turbidity. | Proposed NOT APPLICABLE (TI-34). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-34 |
| A§13.7 | Process-specific measurement (where relevant): DO. | Proposed NOT APPLICABLE (TI-35). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-35 |
| A§13.8 | Process-specific measurement (where relevant): composition. | ADAPTED (TI-36): periodic lab sampling. | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-36 |
| A§13.9 | Process-specific measurement (where relevant): current. | APPLICABLE (TI-37): motor/tracing current. | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-37 |
| A§13.10 | Process-specific measurement (where relevant): vibration. | APPLICABLE (TI-38): pumps. | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-38 |
| A§13.11 | Process-specific measurement (where relevant): gas detection. | ADAPTED conditional (TI-39). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-39 |
| A§13.12 | Process-specific measurement (where relevant): differential pressure. | APPLICABLE (TI-40). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | Control_Philosophy.md; Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-40 |
| A§13.13 | Loop table row FIC-101: PV/sensor = Flow transmitter; MV/actuator = Valve/VFD pump; objective = Maintain throughput/ratio; alarm/interlock = Low-low flow; failure response = Hold/close feed safely. | ADAPTED (TI-52); tag kept as mapping anchor; real loop IDs assigned in P12. | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | 01_registers/Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-52; DR-24 |
| A§13.14 | Loop table row TIC-101: PV/sensor = RTD/thermocouple; MV/actuator = Heating/cooling valve; objective = Control temperature; alarm/interlock = High-high T/loss cooling; failure response = Cut heat; safe response. | ADAPTED (TI-52); tag kept as mapping anchor; real loop IDs assigned in P12. | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | 01_registers/Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-52; DR-24 |
| A§13.15 | Loop table row PIC-101: PV/sensor = Pressure transmitter; MV/actuator = Back-pressure valve/compressor; objective = Control pressure; alarm/interlock = High-high P; failure response = Isolate/relieve per design. | ADAPTED (TI-52); tag kept as mapping anchor; real loop IDs assigned in P12. | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | 01_registers/Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-52; DR-24 |
| A§13.16 | Loop table row LIC-101: PV/sensor = Level transmitter; MV/actuator = Outlet valve/pump; objective = Control inventory/interface; alarm/interlock = High-high/low-low level; failure response = Prevent carryover/overflow/dry-run. | ADAPTED (TI-52); tag kept as mapping anchor; real loop IDs assigned in P12. | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | 01_registers/Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-52; DR-24 |
| A§13.17 | Loop table row ESD/SIS: PV/sensor = Independent sensors as required; MV/actuator = Safety-rated final element; objective = Reach defined safe state; alarm/interlock = Cause-and-effect matrix; failure response = Trip/isolate/purge as engineered. | ADAPTED (TI-52); tag kept as mapping anchor; real loop IDs assigned in P12. BPCS vs SIS separation; no SIL (A§14.30). | P&ID tags, operating scenarios | Control philosophy + loop register | control_logic.m | 01_registers/Loop_Register.csv | P12 review; P22 control tests | NOT STARTED |  | TI-52; DR-24 |

### A§14 (30)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§14.1 | Define manual mode (as applicable). | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | DR-03 |
| A§14.2 | Define maintenance mode (as applicable). | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | DR-03 |
| A§14.3 | Define automatic mode (as applicable). | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | DR-03 |
| A§14.4 | Define start-up mode (as applicable). | First fill/preheat + daily start. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | DR-03 |
| A§14.5 | Define normal mode (as applicable). | Union with charging/holding/discharging (P§13.1). | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | DR-03 |
| A§14.6 | Define cleaning/regeneration mode (as applicable). | ADAPTED (TI-29): drain-down/refill/thaw mode. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | DR-03; TI-29 |
| A§14.7 | Define shutdown mode (as applicable). | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | DR-03 |
| A§14.8 | Define emergency mode (as applicable). | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | DR-03 |
| A§14.9 | Create a state/step sequence with permissives, transitions, timeouts, abort and restart conditions. | State machine (P§13.2 adds entry, alarm, interlock, safe-state). | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | P§13.2; A§19.3 |
| A§14.10 | Specify HMI element: HMI overview. | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 00_admin/HMI_Spec.md | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.11 | Specify HMI element: equipment faceplates. | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 00_admin/HMI_Spec.md | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.12 | Specify HMI element: trends. | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 00_admin/HMI_Spec.md | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.13 | Specify HMI element: alarms. | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 00_admin/HMI_Spec.md | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.14 | Specify HMI element: active interlocks. | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 00_admin/HMI_Spec.md | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.15 | Specify HMI element: batch/shift report. | ADAPTED (TI-30): per-cycle/shift report. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 00_admin/HMI_Spec.md | P22 fault-injection test logs | NOT STARTED |  | TI-30 |
| A§14.16 | Specify HMI element: operator guidance. | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 00_admin/HMI_Spec.md | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.17 | Create alarm register with tag, priority, limit, deadband, delay, cause, consequence and action. | As stated. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 01_registers/Alarm_Interlock_Register.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.18 | Avoid alarm flooding. | State-based suppression, first-out, rationalisation. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.19 | Simulate utility loss. | Fault-injection test case in control_logic.m. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 06_tests/Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.20 | Simulate sensor failure. | Fault-injection test case in control_logic.m. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 06_tests/Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.21 | Simulate actuator failure. | Fault-injection test case in control_logic.m. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 06_tests/Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.22 | Simulate communications loss. | Fault-injection test case in control_logic.m. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 06_tests/Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.23 | Simulate off-spec operation. | Fault-injection test case in control_logic.m. Off-spec = delivered T < T_min (TI-03). | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | 06_tests/Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.24 | Define safe responses (for simulated failures). | Expected safe state per fault case. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.25 | Record time-stamped process values, set points, alarms and overrides. | Event/historian log from control_logic.m. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.26 | Record lot identity. | ADAPTED (TI-31): cycle ID + medium batch ID. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | TI-31 |
| A§14.27 | Record KPIs. | Per-cycle KPIs (energy in/out, losses, efficiency). | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.28 | Records with access controls. | Role-based access and audit trail in HMI spec. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.29 | Distinguish basic process control from independent safety functions. | BPCS vs SIS list. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  |  |
| A§14.30 | Do not assign SIL or claim certified safety integrity without formal risk assessment. | Prohibition; audited. | Loop register, scenarios, hazards | State machine, alarm register, HMI spec, fault-injection tests | control_logic.m | Automation_State_Diagram; Alarm_Interlock_Register.csv; HMI_Spec.md; Control_Test_Cases.csv | P22 fault-injection test logs | NOT STARTED |  | P§28.11 |

### A§15 (16)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§15.1 | Quantify utility (as applicable): steam/hot water. | ADAPTED conditional (TI-54); likely zero. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-54 |
| A§15.2 | Quantify utility (as applicable): cooling/refrigeration. | Cooling conditional; refrigeration proposed NOT APPLICABLE (TI-54). | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-54 |
| A§15.3 | Quantify utility (as applicable): electricity. | Pumps, heat tracing, heaters, I&C. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  |  |
| A§15.4 | Quantify utility (as applicable): fuel. | ADAPTED conditional (TI-54). | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-54 |
| A§15.5 | Quantify utility (as applicable): compressed air. | Instrument air. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  |  |
| A§15.6 | Quantify utility (as applicable): water. | As stated. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  |  |
| A§15.7 | Quantify utility (as applicable): inert gas. | Conditional on blanket design. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  |  |
| A§15.8 | Quantify utility (as applicable): solvents. | Proposed NOT APPLICABLE (TI-26). | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-26 |
| A§15.9 | Quantify utility (as applicable): treatment utilities. | Proposed NOT APPLICABLE / zero unless waste system chosen. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-50 |
| A§15.10 | Quantify wastewater. | TI-23 conditional. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-23 |
| A§15.11 | Quantify off-gas. | TI-22. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-22 |
| A§15.12 | Quantify emissions. | Incl. grid-electricity CO₂ (emission factor MD-44). | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  |  |
| A§15.13 | Quantify rejected product. | ADAPTED (TI-25). | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-25 |
| A§15.14 | Quantify solid residues. | TI-24. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | TI-24 |
| A§15.15 | Evaluate reuse/recovery. | e.g., reuse of drained medium, waste-heat use. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | CALC-13; Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  |  |
| A§15.16 | Identify relevant Indian regulatory/standards checks. | Status VERIFY only; no compliance claims. | Balances, pump/tracing power, emission factor | Utility and environmental quantification | utilities_model.m | 00_admin/Regulatory_Checklist.md | P22 recompute; P26 audit | NOT STARTED |  | P§14.4; P§28.12 |

### A§16 (17)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§16.1 | Estimate CAPEX item: major equipment. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.2 | Estimate CAPEX item: installation. | Not in §16 equation — see DR-12. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  | DR-12 |
| A§16.3 | Estimate CAPEX item: piping. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.4 | Estimate CAPEX item: instrumentation/control. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.5 | Estimate CAPEX item: electrical. | Not in §16 equation — see DR-12. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  | DR-12 |
| A§16.6 | Estimate CAPEX item: civil/structural. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.7 | Estimate CAPEX item: engineering. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.8 | Estimate CAPEX item: commissioning. | Not in §16 equation — see DR-12. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  | DR-12 |
| A§16.9 | Estimate CAPEX item: contingency. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.10 | State currency. | INR proposed (MD-45). | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.11 | State estimate year. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.12 | State location factor. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.13 | State source. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.14 | State exclusions. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.15 | State uncertainty. | As stated. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§16.16 | Costs are screening estimates, not quotations. | Prohibition/statement. | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  | P§15.4 |
| A§16.17 | Equation (verbatim): CAPEX = Σ C_equipment,i F_install,i + C_piping + C_I&C + C_civil + C_engineering + C_contingency. | Omits C_electrical, C_commissioning, medium inventory (DR-12). | Equipment list, cost correlations, CEPCI, INR/USD | Factored screening estimate | economics.m | CALC-14 (.xlsx + .md); Report CAPEX | P22 recompute vs spreadsheet | NOT STARTED |  | DR-12 |

### A§17 (12)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§17.1 | Estimate OPEX item: feedstock. | ADAPTED (TI-28): user decision on value of charged heat. | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  | TI-28 |
| A§17.2 | Estimate OPEX item: utilities. | As stated. | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§17.3 | Estimate OPEX item: labour. | As stated. | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§17.4 | Estimate OPEX item: consumables/catalyst/solvent. | Consumables APPLICABLE; catalyst/solvent proposed NOT APPLICABLE (TI-26). | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  | TI-26 |
| A§17.5 | Estimate OPEX item: maintenance. | As stated. | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§17.6 | Estimate OPEX item: waste treatment. | As stated. | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§17.7 | Estimate OPEX item: quality testing. | ADAPTED (TI-56): medium sampling. | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  | TI-56 |
| A§17.8 | Estimate OPEX item: packaging. | Proposed NOT APPLICABLE (TI-55). | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  | TI-55 |
| A§17.9 | Estimate OPEX item: downtime costs. | Not in §17 equation (DR-13). | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  | DR-13 |
| A§17.10 | Separate fixed and variable costs. | As stated. | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  |  |
| A§17.11 | Justify by-product credits. | Credit = 0 with justification (TI-27). | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  | TI-27 |
| A§17.12 | Equation (verbatim): OPEX_annual = C_feed + C_utilities + C_labour + C_consumables + C_maintenance + C_waste - C_byproduct. | Omits quality testing, packaging, downtime; no fixed/variable split (DR-13). | Utilities, tariffs, labour, maintenance % | Annual OPEX build-up | economics.m | CALC-14; Report OPEX | P22 recompute vs spreadsheet | NOT STARTED |  | DR-13 |

### A§18 (16)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§18.1 | Vary at least six parameters over justified ranges. | ≥6 chosen in P15 from union of A§18 and P§16 lists. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  | DR-23; P§16.1 |
| A§18.2 | Candidate sensitivity parameter: throughput. | ADAPTED (TI-41): thermal power. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  | TI-41 |
| A§18.3 | Candidate sensitivity parameter: feed composition. | ADAPTED (TI-42): medium composition/property uncertainty. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  | TI-42 |
| A§18.4 | Candidate sensitivity parameter: temperature. | T_hot/T_cold window, ambient. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.5 | Candidate sensitivity parameter: pressure. | Ullage pressure / allowable ΔP. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.6 | Candidate sensitivity parameter: residence time. | ADAPTED (TI-18): storage duration. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  | TI-18 |
| A§18.7 | Candidate sensitivity parameter: recovery/yield. | ADAPTED (TI-04): storage efficiency. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  | TI-04 |
| A§18.8 | Candidate sensitivity parameter: utility prices. | As stated. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.9 | Candidate sensitivity parameter: downtime. | As stated. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.10 | Candidate sensitivity parameter: efficiency. | Pump/motor/HX efficiency. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.11 | Candidate sensitivity parameter: control set points. | As stated. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.12 | Use one-at-a-time analysis. | As stated. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.13 | Use at least one multivariable method. | e.g., LHS Monte Carlo or 2-D response surface (P15). | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.14 | Enforce quality constraints. | ADAPTED (TI-03): delivered T ≥ T_min. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  | TI-03 |
| A§18.15 | Enforce equipment constraints. | Velocity, fill, NPSH, ΔP, temperature limits. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |
| A§18.16 | Enforce safety constraints. | Freeze margin, max medium T, surface T. | Base case, uncertainty ranges | OAT + multivariable sensitivity with constraints | sensitivity_optimisation.m | Sensitivity_Plan.csv; plots; Report sensitivity | P22 reproducibility (fixed seed) | NOT STARTED |  |  |

### A§19 (10)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§19.1 | Submit process flowchart. | As stated. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/Process_Flowchart.* | P26 inspection | NOT STARTED |  |  |
| A§19.2 | Submit numerical solver/calculation flowchart. | As stated. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/Solver_Flowchart.* | P26 inspection | NOT STARTED |  |  |
| A§19.3 | Submit automation state/sequence diagram. | As stated. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/Automation_State_Diagram.* | P26 inspection | NOT STARTED |  |  |
| A§19.4 | Flowcharts show inputs. | Applies across the three flowcharts as relevant. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/*.mmd/.svg | P26 inspection | NOT STARTED |  |  |
| A§19.5 | Flowcharts show calculations. | Applies across the three flowcharts as relevant. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/*.mmd/.svg | P26 inspection | NOT STARTED |  |  |
| A§19.6 | Flowcharts show decision branches. | Applies across the three flowcharts as relevant. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/*.mmd/.svg | P26 inspection | NOT STARTED |  |  |
| A§19.7 | Flowcharts show convergence checks. | Applies across the three flowcharts as relevant. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/*.mmd/.svg | P26 inspection | NOT STARTED |  |  |
| A§19.8 | Flowcharts show alarms/interlocks. | Applies across the three flowcharts as relevant. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/*.mmd/.svg | P26 inspection | NOT STARTED |  |  |
| A§19.9 | Flowcharts show exception handling. | Applies across the three flowcharts as relevant. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/*.mmd/.svg | P26 inspection | NOT STARTED |  |  |
| A§19.10 | Flowcharts show outputs. | Applies across the three flowcharts as relevant. | Model formulation, control design | Flowchart from editable source | — (drawing) | 04_drawings/*.mmd/.svg | P26 inspection | NOT STARTED |  |  |

### A§20 (17)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§20.1 | Provide input_validation.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | input_validation.m | 05_matlab/src/input_validation.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.2 | Provide property_models.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | property_models.m | 05_matlab/src/property_models.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.3 | Provide material_balance.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | material_balance.m | 05_matlab/src/material_balance.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.4 | Provide energy_balance.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | energy_balance.m | 05_matlab/src/energy_balance.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.5 | Provide entropy_exergy.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | entropy_exergy.m | 05_matlab/src/entropy_exergy.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.6 | Provide equipment_sizing.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | equipment_sizing.m | 05_matlab/src/equipment_sizing.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.7 | Provide utilities_model.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | utilities_model.m | 05_matlab/src/utilities_model.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.8 | Provide control_logic.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | control_logic.m | 05_matlab/src/control_logic.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.9 | Provide economics.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | economics.m | 05_matlab/src/economics.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.10 | Provide sensitivity_optimisation.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | sensitivity_optimisation.m | 05_matlab/src/sensitivity_optimisation.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.11 | Provide validation_checks.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | validation_checks.m | 05_matlab/src/validation_checks.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.12 | Provide reporting_plots.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | reporting_plots.m | 05_matlab/src/reporting_plots.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.13 | Provide main.m. | Required file name preserved exactly. | Architecture (P17) | Modular MATLAB file | main.m | 05_matlab/src/main.m | run_tests.m; P22 | NOT STARTED |  |  |
| A§20.14 | Separate data, model, solver, GUI and reporting. | Layered folders; engine GUI-independent. | Architecture (P17) | Modular MATLAB file | architecture | 05_matlab/docs/Software_Architecture.md | run_tests.m; P22 | NOT STARTED |  | P§18.1 |
| A§20.15 | Document units (in modules). | Module header template. | Architecture (P17) | Modular MATLAB file | all modules | 05_matlab/src/ | run_tests.m; P22 | NOT STARTED |  | P§18.2 |
| A§20.16 | Document inputs/outputs (in modules). | As stated. | Architecture (P17) | Modular MATLAB file | all modules | 05_matlab/src/ | run_tests.m; P22 | NOT STARTED |  | P§18.2 |
| A§20.17 | Document errors (in modules). | Error identifiers + handling. | Architecture (P17) | Modular MATLAB file | all modules | 05_matlab/src/ | run_tests.m; P22 | NOT STARTED |  | P§18.2 |

### A§21 (16)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§21.1 | Create a MATLAB App Designer or equivalent prototype. | Approach decided at P17 (DR-02). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-02 |
| A§21.2 | GUI tab: design basis. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.3 | GUI tab: streams. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.4 | GUI tab: operating conditions. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.5 | GUI tab: equipment. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.6 | GUI tab: balances. | Maps to P§19 'Material and energy balances' + 'Entropy and exergy' tabs (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.7 | GUI tab: utilities. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.8 | GUI tab: economics. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.9 | GUI tab: automation. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.10 | GUI tab: sensitivity. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.11 | GUI tab: reports. | Kept in union tab list (DR-01). | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  | DR-01 |
| A§21.12 | GUI feature: unit-aware inputs. | As stated. | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  |  |
| A§21.13 | GUI feature: validation. | As stated. | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  |  |
| A§21.14 | GUI feature: plots. | As stated. | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  |  |
| A§21.15 | GUI feature: datasheet export. | As stated. | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  |  |
| A§21.16 | GUI feature: warnings for assumed data. | As stated. | Tested engine; GUI approach decision (P17) | GUI tab/feature | GUI layer (calls engine) | 05_matlab/gui/ | GUI smoke test or manual checklist (P21/P22) | NOT STARTED |  |  |

### A§22 (8)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§22.1 | Dictionary row: ṁ, ṁᵢ \| Mass/component flow \| kg·s⁻¹ or kg·h⁻¹ \| Balance results. | SI internally; display units converted. | Equation register | Variable dictionary row | all modules | Variable_Dictionary.csv; Report nomenclature | P06 dimensional check; P24 symbol audit | NOT STARTED |  | DR-16 |
| A§22.2 | Dictionary row: Q̇ \| Heat rate \| W or kW \| Energy balance. | SI internally; display units converted. | Equation register | Variable dictionary row | all modules | Variable_Dictionary.csv; Report nomenclature | P06 dimensional check; P24 symbol audit | NOT STARTED |  |  |
| A§22.3 | Dictionary row: T, P \| Temperature, pressure \| K/°C; Pa/bar(a) \| State points. | SI internally; display units converted. | Equation register | Variable dictionary row | all modules | Variable_Dictionary.csv; Report nomenclature | P06 dimensional check; P24 symbol audit | NOT STARTED |  | DR-16 |
| A§22.4 | Dictionary row: ρ, μ, Cₚ \| Density, viscosity, heat capacity \| kg·m⁻³; Pa·s; J·kg⁻¹·K⁻¹ \| Property source. | SI internally; display units converted. | Equation register | Variable dictionary row | all modules | Variable_Dictionary.csv; Report nomenclature | P06 dimensional check; P24 symbol audit | NOT STARTED |  |  |
| A§22.5 | Dictionary row: A,V,D,H \| Area, volume, diameter, head \| m²,m³,m,m \| Equipment sizing. | SI internally; display units converted. H = head (clash with height/enthalpy). | Equation register | Variable dictionary row | all modules | Variable_Dictionary.csv; Report nomenclature | P06 dimensional check; P24 symbol audit | NOT STARTED |  | DR-14 |
| A§22.6 | Dictionary row: η, φ, α, β, γ \| Efficiency/model factors \| Defined per model \| Retain and define symbols. | SI internally; display units converted. | Equation register | Variable dictionary row | all modules | Variable_Dictionary.csv; Report nomenclature | P06 dimensional check; P24 symbol audit | NOT STARTED |  |  |
| A§22.7 | Dictionary row: Ṡ, Eẋ \| Entropy/exergy rates \| W·K⁻¹; W \| Reference environment. | SI internally; display units converted. 'Eẋ' typographical — Ėx proposed. | Equation register | Variable dictionary row | all modules | Variable_Dictionary.csv; Report nomenclature | P06 dimensional check; P24 symbol audit | NOT STARTED |  | DR-08 |
| A§22.8 | Dictionary row: PV, MV, SP \| Process variable, manipulated variable, setpoint \| Tag-dependent \| Control register. | SI internally; display units converted. | Equation register | Variable dictionary row | all modules | Variable_Dictionary.csv; Report nomenclature | P06 dimensional check; P24 symbol audit | NOT STARTED |  |  |

### A§23 (19)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§23.1 | Unit tests for at least three cases. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.2 | Regression tests for at least three cases. | Benchmark cases A–C (P16). | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.3 | Keep reproducible inputs. | Frozen JSON/CSV case files. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/Benchmark_Cases/ | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.4 | Check mass closure. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.5 | Check energy closure. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.6 | Check dimensions. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.7 | Check physical plausibility. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.8 | Check solver convergence. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.9 | Compare with hand calculation where available. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.10 | Compare with textbook example where available. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.11 | Compare with published data where available. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.12 | Compare with vendor information where available. | Vendor info only if actually sourced (SR-1). | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.13 | Test limiting cases. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.14 | Test expected trends. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.15 | Quantify uncertain-input impact. | As stated. | Benchmark cases, test cases | Verification/validation activity | sensitivity_optimisation.m | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.16 | Test automation logic with disturbances. | As stated. | Benchmark cases, test cases | Verification/validation activity | control_logic.m | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.17 | Test automation logic with failed sensors/actuators. | As stated. | Benchmark cases, test cases | Verification/validation activity | control_logic.m | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.18 | Test automation logic with start-up/shutdown scenarios. | As stated. | Benchmark cases, test cases | Verification/validation activity | control_logic.m | 06_tests/; Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |
| A§23.19 | Maintain a verification matrix: requirement, test, expected/actual result and pass/fail. | As stated. | Benchmark cases, test cases | Verification/validation activity | validation_checks.m; tests/ | 01_registers/Verification_Matrix.csv | Executed test logs (SR-9) | NOT STARTED |  |  |

### A§24 (14)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§24.1 | Keep model code independent of the GUI. | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  | A§20.14 |
| A§24.2 | Map MATLAB modules to Python using NumPy. | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |
| A§24.3 | Map MATLAB modules to Python using SciPy. | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |
| A§24.4 | Map MATLAB modules to Python using pandas. | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |
| A§24.5 | Map MATLAB modules to Python using Matplotlib. | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |
| A§24.6 | Consider CoolProp where suitable and accessible. | Evaluate suitability; do not add for appearance (P§20.2). | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  | P§20.2 |
| A§24.7 | Consider Cantera where suitable and accessible. | Evaluate suitability; do not add for appearance (P§20.2). | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  | P§20.2 |
| A§24.8 | Consider BioSTEAM where suitable and accessible. | Evaluate suitability; do not add for appearance (P§20.2). | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  | P§20.2 |
| A§24.9 | Consider DWSIM where suitable and accessible. | Evaluate suitability; do not add for appearance (P§20.2). | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  | P§20.2 |
| A§24.10 | State licence limitations. | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |
| A§24.11 | State data limitations. | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |
| A§24.12 | Preserve units (in migration). | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |
| A§24.13 | Preserve tests (in migration). | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |
| A§24.14 | Preserve outputs (in migration). | As stated. | Final MATLAB modules | Migration mapping | — (migration note) | 09_python_migration/Migration_Note.md | P25 review; optional port test | NOT STARTED |  |  |

### A§25 (10)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§25.1 | Report section: Executive summary and design basis. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.2 | Report section: Literature/standards review and data provenance. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.3 | Report section: Process description, PFD and stream table. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.4 | Report section: Equations, assumptions and numerical method. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.5 | Report section: Equipment design calculations and datasheets. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.6 | Report section: Material/energy/entropy/exergy balances. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.7 | Report section: Automation philosophy, loop register, sequence and alarm matrix. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.8 | Report section: Utilities, environmental considerations and safety screening. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.9 | Report section: CAPEX/OPEX, sensitivity and optimisation. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |
| A§25.10 | Report section: Validation, limitations and recommendations. | Order preserved; P§24 sub-structure nested (DR-04). | All results | Report section | reporting_plots.m (figures/tables) | 07_report/ENERGY025_Report.docx/.pdf | P24 section checklist | NOT STARTED |  | DR-04; P§24.2 |

### A§26 (26)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§26.1 | Package item: Editable Word report. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.2 | Package item: PDF report. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.3 | Package item: Referenced data and calculation trail. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.4 | Package item: MATLAB source. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.5 | Package item: Input data. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.6 | Package item: README. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.7 | Package item: Reproducible run instructions. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.8 | Package item: GUI prototype. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.9 | Package item: Example input. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.10 | Package item: Result tables. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.11 | Package item: Plots. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.12 | Package item: PFD. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.13 | Package item: P&ID-level sketch. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.14 | Package item: Equipment datasheets. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.15 | Package item: Loop register. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.16 | Package item: Alarm/interlock matrix. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.17 | Package item: Sequence diagram. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.18 | Package item: Balance tables. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.19 | Package item: Utility summary. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.20 | Package item: Cost model. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.21 | Package item: Sensitivity results. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.22 | Package item: Verification matrix. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.23 | Package item: Test cases. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.24 | Package item: Limitations statement. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.25 | Package item: Python migration note. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |
| A§26.26 | Package item: Short presentation summarising key results and recommendations. | As stated. | All deliverables | Package item | — | ENERGY025_Submission.zip | P26 exists/opens/consistent check | NOT STARTED |  | P§25; DR-05 |

### A§27 (9)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A§27.1 | Acceptance check: Process boundary, design basis and assumptions are explicit. | Phase acceptance criterion for Phase 1 (P02–P04). \| P02: boundary, draft design basis and assumptions made explicit (draft, gate pending). | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at Phase 1 (P02–P04) | IN PROGRESS | 00_admin/Design_Basis_Draft.md; 04_drawings/Boundary_Diagram.mmd/.svg |  |
| A§27.2 | Acceptance check: Equations are editable Word Equation objects and symbols are defined. | Phase acceptance criterion for Phase 5 (P24). | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at Phase 5 (P24) | NOT STARTED |  |  |
| A§27.3 | Acceptance check: Material, energy, entropy and exergy balances and closure are reported. | Phase acceptance criterion for Phase 2 (P10) / Phase 4. | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at Phase 2 (P10) / Phase 4 | NOT STARTED |  |  |
| A§27.4 | Acceptance check: Detailed equipment sizing, calculation trail and datasheets are complete. | Phase acceptance criterion for Phase 2 (P07–P11). | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at Phase 2 (P07–P11) | NOT STARTED |  |  |
| A§27.5 | Acceptance check: Sensors, actuators, control loops, HMI, alarms, interlocks and failure responses are documented. | Phase acceptance criterion for Phase 2 (P12). | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at Phase 2 (P12) | NOT STARTED |  |  |
| A§27.6 | Acceptance check: Utilities, waste and screening CAPEX/OPEX are quantified. | Phase acceptance criterion for Phase 2 (P13–P14). | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at Phase 2 (P13–P14) | NOT STARTED |  |  |
| A§27.7 | Acceptance check: At least six sensitivity variables and multiple scenarios are analysed. | Phase acceptance criterion for Phase 2 (P15) / Phase 3 (P20). | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at Phase 2 (P15) / Phase 3 (P20) | NOT STARTED |  |  |
| A§27.8 | Acceptance check: MATLAB architecture, GUI, validation and Python migration are addressed. | Phase acceptance criterion for Phase 3–5 (P17–P25). | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at Phase 3–5 (P17–P25) | NOT STARTED |  |  |
| A§27.9 | Acceptance check: No unsupported claim of regulatory compliance, vendor endorsement or certified safety design is made. | Phase acceptance criterion for All phases; final P26. | All evidence | Acceptance check (phase acceptance criterion) | — | 00_admin/Final_Audit.md | Evidence recorded in Final_Audit.md; gate at All phases; final P26 | NOT STARTED |  |  |

### P§2 (1)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§2.1 | Challenge incorrect assumptions and identify technically weak decisions. | Behavioural rule: flag weak choices in handoffs/discrepancy register. | — | Review at each gate | — | HANDOFF_Pnn.md | Gate reviews | NOT STARTED |  |  |

### P§3 (4)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§3.1 | Create an RTM with the ten specified fields. | This file. | Assignment + Project Instructions | Decomposition | — | 01_registers/RTM.csv | Field check (P01) | NOT STARTED |  |  |
| P§3.2 | Every assignment requirement traceable to an actual deliverable and supporting evidence. | Deliverable column filled now; Evidence filled as work completes. | Per design basis | Per Project Instructions section | — | See interpretation | P26 closure: no blank Evidence on PASS | NOT STARTED |  |  |
| P§3.3 | Maintain a discrepancy and open-issues register; do not silently resolve ambiguity. | Discrepancy_Register.md now; Open_Issues.csv from P04. | Per design basis | Per Project Instructions section | — | 01_registers/Discrepancy_Register.md | P26 RTM audit | NOT STARTED |  |  |
| P§3.4 | Preserve assignment requirements, terminology, sequence and numbering (§1–§27). | A§ IDs mirror assignment numbering. | Per design basis | Per Project Instructions section | — | See interpretation | Per-section count table | NOT STARTED |  |  |

### P§4 (8)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§4.1 | Scope emphasis: Thermal energy storage capacity and operating requirements. | Central-topic emphasis beyond assignment template. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§1.1 |
| P§4.2 | Scope emphasis: Storage medium and heat-transfer fluid selection. | Central-topic emphasis beyond assignment template. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§1.1 |
| P§4.3 | Scope emphasis: Storage vessel configuration, capacity and preliminary sizing. | Central-topic emphasis beyond assignment template. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§1.1 |
| P§4.4 | Scope emphasis: Thermal losses, insulation and operating temperature limits. | Central-topic emphasis beyond assignment template. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§1.1 |
| P§4.5 | Scope emphasis: Hydraulic flow paths and pressure-drop calculations. | Central-topic emphasis beyond assignment template. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§1.1 |
| P§4.6 | Scope emphasis: Pumping requirements, pressure management and auxiliary equipment. | Central-topic emphasis beyond assignment template. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§1.1 |
| P§4.7 | Scope emphasis: Independent verification and validation. | Central-topic emphasis beyond assignment template. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§1.1 |
| P§4.8 | Model must connect the design basis to actual engineering outputs. | No disconnected placeholder outputs. \| P02: KPI chain links design basis to outputs. | Per design basis | Per Project Instructions section | main.m | See interpretation | P22 trace | IN PROGRESS | 00_admin/KPI_Definitions.md |  |

### P§5 (5)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§5.1 | Do not assume the thermal storage technology, medium, HTF, configuration, operating conditions or vendor equipment. | No selection in P01/P02; selection in P03 after comparison. | — | Gate control | — | See interpretation | P03 matrix precedes selection | NOT STARTED |  |  |
| P§5.2 | First establish what the assignment actually specifies. | Done in P01: assignment specifies none of these (see Missing_Data_List.md). \| P02: confirmed again — assignment specifies no medium/HTF/configuration; P02 adds placeholders only. | Per design basis | Per Project Instructions section | — | 00_admin/Missing_Data_List.md | P26 RTM audit | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| P§5.3 | Evaluate candidate technologies: two-tank sensible, single-tank thermocline, molten salt, thermal oil, solid/packed bed, PCM, other. | Candidates only. | Screening data (P03) | Weighted matrix | — | 01_registers/Technology_Selection_Matrix.* | P26 RTM audit | NOT STARTED |  | A§2.9 |
| P§5.4 | Compare using the 16 listed criteria (temperature range … capital and operating cost). | As stated. | Screening data (P03) | Weighted matrix + robustness | — | Technology_Selection_Matrix.* | P26 RTM audit | NOT STARTED |  |  |
| P§5.5 | Select a base-case technology only after presenting the comparison and explaining the decision. | As stated. | Per design basis | Per Project Instructions section | — | 00_admin/Selection_Rationale.md | P03 gate | NOT STARTED |  |  |

### P§6 (77)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§6.1.1 | Establish storage system definition: type/configuration, charging/discharging arrangement, medium & HTF, thermal input/output, rated power, duration, usable energy, operating & design T, operating & design P, normal/min/max flow, cycles, operating hours & availability, thermal & allowable losses, turndown & transients. | Design-basis table (P02/P03). \| P02: system-definition items given placeholder/proposed values except medium, HTF, configuration, design P (P03/P07). | MD-01..MD-30 | Per Project Instructions section | — | 00_admin/Design_Basis_v1.* | P26 RTM audit | IN PROGRESS | 00_admin/Design_Basis_Draft.md | A§4 |
| P§6.1.2 | Define system boundary from heat source/CSP receiver interface through storage to discharge or power-block interface. | As stated. \| P02: boundary from heat-source interface (S-101) to user/product interface (S-302). | Per design basis | Per Project Instructions section | — | 04_drawings/Boundary_Diagram | P26 RTM audit | IN PROGRESS | 04_drawings/Boundary_Diagram.mmd/.svg | A§3.1; DR-18 |
| P§6.1.3 | Show the boundary on the PFD. | As stated. | Per design basis | Per Project Instructions section | — | 04_drawings/PFD.* | P26 RTM audit | NOT STARTED |  | A§12 |
| P§6.2.1 | Sensible storage: Q = m ∫ Cp(T) dT. | Primary energy model. | cp(T) | Numerical integration | energy_balance.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§5.2a; A§8.1 |
| P§6.2.2 | Constant heat-capacity approximation Q = m Cp ΔT with stated justification. | Compared with integral form. | Per design basis | Per Project Instructions section | energy_balance.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§5.2a; DR-21 |
| P§6.2.3 | Latent-heat systems: include phase-change enthalpy plus sensible contributions. | Only if PCM alternative selected. | Per design basis | Per Project Instructions section | energy_balance.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§8.2 |
| P§6.2.4 | Combined sensible+latent: account for each contribution separately. | Conditional. | Per design basis | Per Project Instructions section | energy_balance.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.5 | Calculate required usable energy capacity. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.6 | Calculate required thermal storage mass. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.7 | Calculate operating temperature window. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.8 | Calculate charge and discharge duty. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.9 | Calculate storage duration. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.10 | Calculate thermal efficiency. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.11 | Calculate round-trip efficiency (where applicable). | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.12 | Calculate heat loss during storage. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.13 | Calculate usable versus nominal stored energy. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.2.14 | Do not use constant Cp or constant properties without stating and justifying the approximation. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | Assumptions register audit | NOT STARTED |  |  |
| P§6.3.1 | Calculate vessel dimensions from required inventory and operating conditions. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  | A§11.7–11.11 |
| P§6.3.2 | Vessel sizing addresses storage medium mass. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.3 | Vessel sizing addresses temperature-dependent density. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.4 | Vessel sizing addresses working volume. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.5 | Vessel sizing addresses gross vessel volume. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.6 | Vessel sizing addresses maximum and minimum fill levels. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.7 | Vessel sizing addresses freeboard or ullage. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.8 | Vessel sizing addresses minimum operational inventory. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.9 | Vessel sizing addresses thermal expansion. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.10 | Vessel sizing addresses allowable fill fraction. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.11 | Vessel sizing addresses number of vessels and arrangement. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.12 | Vessel sizing addresses vessel geometry and orientation. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.13 | Vessel sizing addresses insulation thickness and material. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.14 | Vessel sizing addresses external heat loss. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.15 | Vessel sizing addresses nozzle and connection requirements. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.16 | Vessel sizing addresses maintenance and inspection access. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.17 | Vessel sizing addresses foundations and support requirements (preliminary). | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-07/08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.18 | Distinguish nominal storage capacity from usable thermal capacity. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.3.19 | Thermocline/packed-bed: flow distribution, stratification, bed dimensions, bed pressure drop. | Conditional on alternative selection. | Per design basis | Per Project Instructions section | equipment_sizing.m | See interpretation | P26 RTM audit | NOT STARTED |  | TI-08 |
| P§6.4.1 | Determine pressure classification first (atmospheric / low-pressure / pressurised / internal pressurised circuit / vacuum or external pressure). | As stated. | Per design basis | Per Project Instructions section | — | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  | SR-4 |
| P§6.4.2 | Evaluate design P, design T, MOC, corrosion allowance, thermal cycling, thermal stress, nozzle loads and other mechanical considerations. | Preliminary only. | Per design basis | Per Project Instructions section | — | 03_calcs/CALC-07 | P26 RTM audit | NOT STARTED |  |  |
| P§6.4.3 | Identify relevant Indian and international codes/standards needing verification. | Status VERIFY. | Per design basis | Per Project Instructions section | — | 00_admin/Standards_Register.md | P26 RTM audit | NOT STARTED |  |  |
| P§6.4.4 | Distinguish preliminary academic calculation from code-compliant detailed design. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.4.5 | No claim of regulatory compliance, mechanical-integrity certification or pressure-vessel approval. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | P§28.11–28.12 |
| P§6.5.1 | Establish a clear hydraulic network. | Line list + isometric (assumed layout). | Per design basis | Per Project Instructions section | — | 03_calcs/Line_List.csv | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.2 | Consider pipe friction, fittings/bends, valves, tees/reducers, entry/exit, elevation/static head, heat exchangers, filters/strainers, flow distributors, packed beds, vessel inlet/outlet, other equipment. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.3 | Pipe flow: Darcy–Weisbach ΔP = f (L/D)(ρv²/2). | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§5.15 |
| P§6.5.4 | Minor losses: ΔP_minor = ΣK (ρv²/2). | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.5 | Evaluate Reynolds number; select defensible friction-factor correlation for regime and pipe. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.6 | Packed beds: Ergun (or other) only when assumptions applicable. | Conditional. | Per design basis | Per Project Instructions section | equipment_sizing.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.7 | Non-Newtonian, two-phase or strongly T-dependent flows: use appropriate model. | Check fluid behaviour in P05/P06. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.8 | Calculate fluid velocity. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.9 | Calculate Reynolds number. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.10 | Calculate friction factor. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.11 | Calculate major pressure losses. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.12 | Calculate minor pressure losses. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.13 | Calculate equipment pressure losses. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.14 | Calculate total pressure drop. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.15 | Calculate static head. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.16 | Calculate required pump head. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.17 | Calculate pump hydraulic power. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.18 | Calculate pump input power. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.19 | Calculate motor efficiency. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.20 | Calculate service factor. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.21 | Calculate required design margin. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.22 | Check impact of temperature-dependent viscosity, density and other properties. | As stated. | Per design basis | Per Project Instructions section | property_models.m; equipment_sizing.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.5.23 | Distinguish piping-network ΔP, heat-exchanger/storage-medium pressure loss, and vessel internal pressure. | SR-4 table. | Per design basis | Per Project Instructions section | — | 03_calcs/CALC-09 | P26 RTM audit | NOT STARTED |  | P§28.8 |
| P§6.6.1 | Select pumps/flow-driving equipment for actual fluid and conditions. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | Datasheets | P26 RTM audit | NOT STARTED |  |  |
| P§6.6.2 | Consider flow, TDH, fluid T, ρ & μ, efficiency, NPSH, cavitation, minimum-flow protection, seals/materials, operating envelope, turndown, start-up/shutdown. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§6.6.3 | Do not invent vendor curves or claim a vendor selection without evidence. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | P§28.1 |
| P§6.7.1 | Evaluate conduction through walls and insulation. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.2 | Evaluate external convection. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.3 | Evaluate thermal radiation. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.4 | Evaluate thermal bridges. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.5 | Evaluate nozzle and support losses. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.6 | Evaluate top and bottom losses. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.7 | Evaluate heat loss during storage. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.8 | Evaluate temperature reduction over time. | As stated. | Per design basis | Per Project Instructions section | equipment_sizing.m | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.9 | State boundary conditions and heat-transfer correlations used. | As stated. | Per design basis | Per Project Instructions section | — | 03_calcs/CALC-08 | P26 RTM audit | NOT STARTED |  |  |
| P§6.7.10 | Treat insulation thickness as a design variable; include in sensitivity where relevant. | As stated. | Per design basis | Per Project Instructions section | sensitivity_optimisation.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |

### P§7 (7)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§7.1 | Equation register with ID, equation, variable definitions, units, assumptions, source, applicability range, MATLAB module. | As stated. | Per design basis | Per Project Instructions section | — | 01_registers/Equation_Register.csv | P26 RTM audit | NOT STARTED |  | A§5.17–5.19 |
| P§7.2 | Inventory accumulation during transient operation. | As stated. | Per design basis | Per Project Instructions section | material_balance.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§5.1 |
| P§7.3 | Energy balance includes heat-transfer duties and storage charge/discharge. | As stated. | Per design basis | Per Project Instructions section | energy_balance.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§8 |
| P§7.4 | Entropy balance includes storage and discharge effects. | Needs accumulation term (DR-22). | Per design basis | Per Project Instructions section | entropy_exergy.m | See interpretation | P26 RTM audit | NOT STARTED |  | DR-22 |
| P§7.5 | Reference environment includes dead-state pressure P₀ (as well as T₀). | As stated. | MD-35 | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§10.1; DR-43 |
| P§7.6 | Do not use a simplified thermal-exergy expression outside its assumptions. | As stated. | Per design basis | Per Project Instructions section | entropy_exergy.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§7.7 | Recommend at least two credible measures to reduce exergy destruction. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§10.6 |

### P§8 (8)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§8.1 | Design covers operating scenario: charging. | As stated. \| P02: SC-01. | Per design basis | Per Project Instructions section | — | 00_admin/Operating_Scenarios.md | P26 RTM audit | IN PROGRESS | 00_admin/Operating_Scenarios.md | A§3; DR-03 |
| P§8.2 | Design covers operating scenario: holding/storage. | As stated. \| P02: SC-02. | Per design basis | Per Project Instructions section | — | 00_admin/Operating_Scenarios.md | P26 RTM audit | IN PROGRESS | 00_admin/Operating_Scenarios.md | A§3; DR-03 |
| P§8.3 | Design covers operating scenario: discharging. | As stated. \| P02: SC-03. | Per design basis | Per Project Instructions section | — | 00_admin/Operating_Scenarios.md | P26 RTM audit | IN PROGRESS | 00_admin/Operating_Scenarios.md | A§3; DR-03 |
| P§8.4 | Design covers operating scenario: standby or idle (where applicable). | As stated. \| P02: SC-05. | Per design basis | Per Project Instructions section | — | 00_admin/Operating_Scenarios.md | P26 RTM audit | IN PROGRESS | 00_admin/Operating_Scenarios.md | A§3; DR-03 |
| P§8.5 | Design covers operating scenario: utility failure and safe response. | As stated. \| P02: SC-10 loss of power. | Per design basis | Per Project Instructions section | — | 00_admin/Operating_Scenarios.md | P26 RTM audit | IN PROGRESS | 00_admin/Operating_Scenarios.md | A§3; DR-03 |
| P§8.6 | Base vs alternatives comparison uses consistent boundaries, assumptions and KPIs. | As stated. \| P02: common boundary and KPI formulas fixed for all cases. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | IN PROGRESS | 00_admin/KPI_Definitions.md | A§2.9 |
| P§8.7 | KPIs drawn from: capacity, power, duration, charge/discharge & round-trip efficiency, ΔP, pumping power, heat loss, vessel volume, utilisation, water & electricity, CAPEX, OPEX, availability, constraints. | As stated. \| P02: KPI set defined with formulas and units; dimensional check PASS (symbolic). | Per design basis | Per Project Instructions section | — | 00_admin/KPI_Definitions.md | P26 RTM audit | IN PROGRESS | 00_admin/KPI_Definitions.md |  |
| P§8.8 | Operating window satisfies thermal, hydraulic, equipment, material, safety and economic constraints. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§2.10 |

### P§9 (3)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§9.1 | Stream table fields add density, energy flow, entropy flow and exergy flow. | As stated. | Per design basis | Per Project Instructions section | — | Stream_Register.csv | P26 RTM audit | NOT STARTED |  | A§7.8 |
| P§9.2 | Stream tables include storage medium and utilities streams. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§9.3 | Do not conceal a poor balance by rounding or changing the basis. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | P§28.7 |

### P§10 (2)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§10.1 | Datasheet fields add: equipment type; normal/min/max flow; thermal duty & HX area; pressure drop & pump head; insulation & heat-loss assumptions; corrosion/design allowance. | Union with A§11 fields (DR-44). | Per design basis | Per Project Instructions section | — | Datasheets | P26 RTM audit | NOT STARTED |  | A§11.28 |
| P§10.2 | Consider valves, instrumentation and insulation as equipment items. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |

### P§11 (2)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§11.1 | PFD shows heat input/CSP interface, charging path, storage vessels, discharge path, HX, pumps, major valves, recycle/bypass, utilities, product/power-block interface, drains/vents/waste. | As stated. | Per design basis | Per Project Instructions section | — | 04_drawings/PFD.* | P26 RTM audit | NOT STARTED |  | A§12 |
| P§11.2 | PFD and P&ID consistent with calculations, datasheets and control philosophy. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 consistency audit | NOT STARTED |  |  |

### P§12 (3)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§12.1 | Loop register covers ΔP monitoring, charge/discharge sequencing, thermal-performance monitoring, pump protection, vessel protection, utility monitoring, ESD. | As stated. | Per design basis | Per Project Instructions section | control_logic.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§13 |
| P§12.2 | Each loop records safe-state response (in addition to A§13 fields). | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§13.2 |
| P§12.3 | Include temperature profiles and heat-transfer performance measurements. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |

### P§13 (3)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§13.1 | Operation modes include charging, storage/holding and discharging. | Union with A§14 modes (DR-03). | Per design basis | Per Project Instructions section | control_logic.m | See interpretation | P26 RTM audit | NOT STARTED |  | DR-03 |
| P§13.2 | State machine includes entry conditions, alarm conditions, interlock actions and safe-state responses. | As stated. | Per design basis | Per Project Instructions section | control_logic.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§14.9 |
| P§13.3 | HMI includes time-stamped reports. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§14.15 |

### P§14 (4)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§14.1 | Environmental outputs include thermal losses and maintenance waste. | As stated. | Per design basis | Per Project Instructions section | utilities_model.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§15 |
| P§14.2 | Preliminary hazard review: overtemperature, overpressure, underpressure/vacuum, leakage, fluid degradation, freezing, thermal burns, fire, loss of circulation, thermal cycling, technology-specific. | As stated. | Per design basis | Per Project Instructions section | — | 00_admin/Hazard_Screening.md | P26 RTM audit | NOT STARTED |  | A§3.10 |
| P§14.3 | Do not claim complete HAZOP, QRA or certified safety design unless performed. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§14.4 | Distinguish researched regulatory requirements from items requiring professional verification. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§15.16 |

### P§15 (4)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§15.1 | CAPEX considers storage vessels, insulation and heat exchangers explicitly. | As stated. | Per design basis | Per Project Instructions section | economics.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§16; DR-12 |
| P§15.2 | OPEX considers storage-medium replacement/degradation and inspection. | As stated. | Per design basis | Per Project Instructions section | economics.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§17; DR-13 |
| P§15.3 | State escalation assumptions. | As stated. | Per design basis | Per Project Instructions section | economics.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§15.4 | Not vendor quotations or investment-grade estimates. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§16.16 |

### P§16 (3)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§16.1 | Sensitivity candidates include storage T range, duration, medium properties, HTF flow, vessel dimensions, insulation, ambient T, ΔP, pipe diameter, viscosity, pump efficiency, heat loss, charge/discharge efficiency. | Union with A§18 list (DR-23). | Per design basis | Per Project Instructions section | sensitivity_optimisation.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§18 |
| P§16.2 | Each study records 10 items (base, range, step, fixed vars, constraints, metrics, plots, interpretation, implications, limitations). | As stated. | Per design basis | Per Project Instructions section | — | Sensitivity_Plan.csv | P26 RTM audit | NOT STARTED |  |  |
| P§16.3 | Enforce hydraulic constraints during optimisation. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§18.15 |

### P§17 (3)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§17.1 | 13-step reproducible numerical workflow (validate → … → outputs). | Order reconciled with A§6 (DR-06). | Per design basis | Per Project Instructions section | main.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§6; DR-06 |
| P§17.2 | Document solver methods, iteration procedures, tolerances, convergence criteria, failure conditions and diagnostics. | As stated. | Per design basis | Per Project Instructions section | — | 03_calcs/Model_Formulation.md | P26 RTM audit | NOT STARTED |  |  |
| P§17.3 | Numerical convergence does not prove physical validity. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | P§21.2 |

### P§18 (3)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§18.1 | Layers: input/config, property models, engineering calcs, numerical solver, equipment models, control logic, GUI, reporting/exports, tests/validation. | As stated. | Per design basis | Per Project Instructions section | — | 05_matlab/docs/Software_Architecture.md | P26 RTM audit | NOT STARTED |  | A§20.14 |
| P§18.2 | Each module documents purpose, inputs, outputs, units, assumptions, dependencies, error handling, test cases. | As stated. | Per design basis | Per Project Instructions section | all modules | See interpretation | P26 RTM audit | NOT STARTED |  | A§20.15–20.17 |
| P§18.3 | Descriptive names, modular reusable functions; no core calculations hidden in a single script. | As stated. | Per design basis | Per Project Instructions section | all modules | See interpretation | P26 RTM audit | NOT STARTED |  |  |

### P§19 (10)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§19.1 | GUI tab: Storage vessel. | Union tab (DR-01). | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  | DR-01 |
| P§19.2 | GUI tab: Pressure drop and hydraulics. | Union tab (DR-01). | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  | DR-01 |
| P§19.3 | GUI tab: Material and energy balances. | Splits A§21 'balances' (DR-01). | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  | A§21.6; DR-01 |
| P§19.4 | GUI tab: Entropy and exergy. | Splits A§21 'balances' (DR-01). | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  | A§21.6; DR-01 |
| P§19.5 | GUI feature: run/calculate controls. | As stated. | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  |  |
| P§19.6 | GUI feature: reset functionality. | As stated. | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  |  |
| P§19.7 | GUI feature: clear status messages. | As stated. | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  |  |
| P§19.8 | GUI feature: convergence and error reporting. | As stated. | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  |  |
| P§19.9 | GUI feature: results tables. | As stated. | Per design basis | Per Project Instructions section | GUI layer | 05_matlab/gui/ | P26 RTM audit | NOT STARTED |  |  |
| P§19.10 | Do not present unverified calculations as validated results (GUI). | As stated. | Per design basis | Per Project Instructions section | GUI layer | See interpretation | P26 RTM audit | NOT STARTED |  |  |

### P§20 (3)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§20.1 | Select Python libraries by physical-model suitability, availability and licence. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§24 |
| P§20.2 | Do not add dependencies merely to appear sophisticated. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§20.3 | Preserve equations and validation evidence during migration. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | A§24.12–24.14 |

### P§21 (4)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§21.1 | Verification includes pressure-drop, pump-power, vessel-volume, sensitivity and utility-disturbance checks. | As stated. | Per design basis | Per Project Instructions section | validation_checks.m | See interpretation | P26 RTM audit | NOT STARTED |  | A§23 |
| P§21.2 | Distinguish verification from validation; no 'validated' claim from runs/convergence alone. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§21.3 | Use statuses PASS, FAIL, BLOCKED, NOT RUN, NOT APPLICABLE. | Union with P§3 status set (DR-17). | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | DR-17 |
| P§21.4 | Every PASS has evidence; never claim unexecuted tests. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | P§28.3 |

### P§22 (5)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§22.1 | Prioritise source types in stated order (peer-reviewed … cost references). | As stated. | Per design basis | Per Project Instructions section | — | Source_Register.csv | P26 RTM audit | NOT STARTED |  |  |
| P§22.2 | Source register fields: ID, authors, title, year, publisher, DOI/URL, data extracted, T/P range, units, applicability, quality/limitations. | As stated. | Per design basis | Per Project Instructions section | — | 01_registers/Source_Register.csv | P26 RTM audit | NOT STARTED |  | A§0.2 |
| P§22.3 | Use property data at relevant operating conditions. | As stated. | Per design basis | Per Project Instructions section | property_models.m | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§22.4 | Do not fabricate citations, DOIs, vendor data, results, ratings or costs. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | P§28.1 |
| P§22.5 | Distinguish measured, correlation, calculated, assumed and illustrative data. | Provenance labels (SR-2). | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |

### P§23 (2)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§23.1 | Every major calculation provides the 15 documentation items. | SR-10. | Per design basis | Per Project Instructions section | — | 03_calcs/ | P26 RTM audit | NOT STARTED |  | A§11.43–11.48 |
| P§23.2 | Manual calculations first, reproduced by MATLAB, results compared. | As stated. | Per design basis | Per Project Instructions section | — | Comparison tables (P18–P20) | P26 RTM audit | NOT STARTED |  | A§23.9 |

### P§24 (7)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§24.1 | Editable Word report and corresponding PDF. | As stated. | Per design basis | Per Project Instructions section | — | 07_report/ | P26 RTM audit | NOT STARTED |  | A§26.1–26.2 |
| P§24.2 | Report sub-structure of 21 headings (executive summary … recommendations). | Nested under A§25 sections (DR-04). | Per design basis | Per Project Instructions section | — | 07_report/ | P26 RTM audit | NOT STARTED |  | A§25; DR-04 |
| P§24.3 | Numbered equations, figures, tables and equipment tags. | As stated. | Per design basis | Per Project Instructions section | — | 07_report/ | P26 RTM audit | NOT STARTED |  |  |
| P§24.4 | Define every symbol and abbreviation. | As stated. | Per design basis | Per Project Instructions section | — | 07_report/ | P26 RTM audit | NOT STARTED |  | A§27.2 |
| P§24.5 | Consistent SI units unless justified. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | DR-16 |
| P§24.6 | All figures/tables discussed and linked to data/calculation source. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |
| P§24.7 | No page-count filler. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  | P§28.13 |

### P§25 (23)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§25.1 | Package item 1/22: Editable Word report and PDF. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.2 | Package item 2/22: MATLAB source code and project folder. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.3 | Package item 3/22: Input data and property data. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.4 | Package item 4/22: README and reproducible run instructions. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.5 | Package item 5/22: MATLAB GUI prototype. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.6 | Package item 6/22: Example input and output cases. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.7 | Package item 7/22: Results tables and plots. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.8 | Package item 8/22: PFD. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.9 | Package item 9/22: P&ID-level sketch. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.10 | Package item 10/22: Equipment datasheets. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.11 | Package item 11/22: Control-loop register. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.12 | Package item 12/22: Alarm and interlock matrix. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.13 | Package item 13/22: Automation sequence diagram. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.14 | Package item 14/22: Material and energy balance tables. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.15 | Package item 15/22: Entropy and exergy results. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.16 | Package item 16/22: Utility summary. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.17 | Package item 17/22: CAPEX and OPEX model. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.18 | Package item 18/22: Sensitivity and optimisation results. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.19 | Package item 19/22: Verification matrix and test cases. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.20 | Package item 20/22: Limitations statement. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.21 | Package item 21/22: Python migration note. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.22 | Package item 22/22: Short presentation summarising key results and recommendations. | Union with A§26 (DR-05). | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  | A§26; DR-05 |
| P§25.23 | Maintain a final deliverables checklist; confirm every file exists, opens and is consistent with the report. | As stated. | Per design basis | Per Project Instructions section | — | 00_admin/Deliverables_Checklist.md | P26 RTM audit | NOT STARTED |  |  |

### P§26 (22)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§26.1 | Maintain register 1/21: Project charter. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.2 | Maintain register 2/21: Requirements traceability matrix. | Started in P01. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.3 | Maintain register 3/21: Design basis. | Created/structured by P04; populated across phases. \| P02: Design_Basis_Draft created (v0.1). | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | IN PROGRESS | 00_admin/Design_Basis_Draft.md |  |
| P§26.4 | Maintain register 4/21: Technology selection matrix. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.5 | Maintain register 5/21: Source register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.6 | Maintain register 6/21: Property-data register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.7 | Maintain register 7/21: Assumptions register. | Created/structured by P04; populated across phases. \| P02: Assumptions register created. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | IN PROGRESS | 01_registers/Assumptions.csv |  |
| P§26.8 | Maintain register 8/21: Uncertainty register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.9 | Maintain register 9/21: Equation register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.10 | Maintain register 10/21: Calculation register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.11 | Maintain register 11/21: Equipment register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.12 | Maintain register 12/21: Stream register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.13 | Maintain register 13/21: Control-loop register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.14 | Maintain register 14/21: Alarm and interlock register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.15 | Maintain register 15/21: Software architecture. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.16 | Maintain register 16/21: Verification plan. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.17 | Maintain register 17/21: Validation plan. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.18 | Maintain register 18/21: Risk register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.19 | Maintain register 19/21: Open-issues register. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.20 | Maintain register 20/21: Deliverables checklist. | Created/structured by P04; populated across phases. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | NOT STARTED |  |  |
| P§26.21 | Maintain register 21/21: Phase handoff records. | Started in P01. \| P02: HANDOFF_P02 added. | Per design basis | Per Project Instructions section | — | 01_registers/ or 00_admin/ | Exists and current at each gate | IN PROGRESS | 00_admin/HANDOFF_P02.md |  |
| P§26.22 | Record every significant design decision and every change to equations, assumptions, data, methods or equipment. | Change_Log.md (SR-8). | Per design basis | Per Project Instructions section | — | 00_admin/Change_Log.md | P26 RTM audit | NOT STARTED |  |  |

### P§27 (3)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§27.1 | Work through Phases 1–5 in sequence. | Prompts P01–P26. | Per design basis | Per Project Instructions section | — | See interpretation | Handoff records | NOT STARTED |  |  |
| P§27.2 | Deliver Phase 1 handoff and wait for project review before the full engineering model. | P04 gate. | Per design basis | Per Project Instructions section | — | 00_admin/Phase1_Handoff.md | P26 RTM audit | NOT STARTED |  |  |
| P§27.3 | Do not skip a phase or claim it complete when acceptance criteria are not met. | As stated. | Per design basis | Per Project Instructions section | — | See interpretation | P26 RTM audit | NOT STARTED |  |  |

### P§28 (15)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§28.1 | Rule 1: Never fabricate research, measurements, calculations, test results, sources or citations. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.2 | Rule 2: Never present assumed data as actual plant or vendor data. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.3 | Rule 3: Never claim MATLAB execution unless the code was actually run. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.4 | Rule 4: Never claim validation without independent physical evidence. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.5 | Rule 5: Never hide missing data, uncertainty or model limitations. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.6 | Rule 6: Never omit units or variable definitions. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.7 | Rule 7: Never conceal poor mass or energy closure. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.8 | Rule 8: Never confuse vessel pressure with hydraulic pressure drop. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.9 | Rule 9: Never use a pressure-drop correlation outside its applicable range without qualification. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.10 | Rule 10: Never assume a storage medium or configuration without documenting the selection. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.11 | Rule 11: Never claim certified vessel, mechanical or safety design from preliminary calculations. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.12 | Rule 12: Never claim regulatory compliance without evidence and appropriate review. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.13 | Rule 13: Never use report length as a substitute for engineering quality. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.14 | Rule 14: Never silently change the assignment requirements. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |
| P§28.15 | Rule 15: Maintain consistency between report, MATLAB implementation, drawings, datasheets and results. | Standing constraint (cross-cutting). | — | Audit | all | All deliverables | Gate reviews; P26 audit | NOT STARTED |  |  |

### P§29 (1)

| Requirement ID | Requirement | Engineering interpretation | Required input | Method | Software module | Deliverable | Verification | Status | Evidence | Cross-ref / notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P§29.1 | First (Phase 1) response must contain the 13 listed items. | Delivered across P01–P04; consolidated in P04 (DR-25). | Per design basis | Per Project Instructions section | — | 00_admin/Phase1_Handoff.md | P26 RTM audit | NOT STARTED |  | DR-25 |
