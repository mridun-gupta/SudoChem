# ENERGY-025 — Phase Handoff Records (index)

| Prompt | Handoff | Gate | User decision recorded? |
|---|---|---|---|
| P01 Requirements & source audit | `00_admin/HANDOFF_P01.md` | ⛔ | No — placeholder left empty; proposals provisional (DR-45) |
| P02 Problem formulation & design-basis options | `00_admin/HANDOFF_P02.md` | ⛔ | No |
| P03 Technology & medium screening | `00_admin/HANDOFF_P03.md` | ⛔ | Partial — instruction to use real-world industrial case studies (DR-50); basis/site not answered |
| P04 Phase 1 consolidation | `00_admin/HANDOFF_P04.md`, `00_admin/Phase1_Handoff.md` | ⛔ Phase 1 review | Pending |
| P05 Literature, standards, property data | `00_admin/HANDOFF_P05.md` | — | Phase 1 approval taken as implied by sending P05 (decision field empty); OI-26 pending |
| P06 Equations & model formulation | `00_admin/HANDOFF_P06.md` | ⛔ (recommended) | Pending |
| P07 Capacity, inventory, vessels | `00_admin/HANDOFF_P07.md` | — | P06 gate not answered; defaults applied; OI-29 pending |
| P08 Heat loss & insulation | `00_admin/HANDOFF_P08.md` | — | P07 decisions not answered; defaults applied |
| P09 Hydraulics & pumping | `00_admin/HANDOFF_P09.md` | — | P08 decisions not answered; defaults applied |
| P10 Stream tables & balances | `00_admin/HANDOFF_P10.md` | — | P09 decisions not answered; defaults applied; OI-29 revised by DR-61 |
| P11 Equipment, datasheets, drawings | `00_admin/HANDOFF_P11.md` | — | P10 decisions not answered; defaults applied (B + M4) |
| P12 Control & automation | `00_admin/HANDOFF_P12.md` | — | P11 decisions not answered; defaults applied |
| P13 Utilities, environment, regulatory, hazards | `00_admin/HANDOFF_P13.md` | — | P12 decisions not answered; defaults applied |
| P14 CAPEX/OPEX screening | `00_admin/HANDOFF_P14.md` | — | P13 decisions not answered; defaults applied |
| P15 Scenarios, sensitivity, optimisation, operating window | `00_admin/HANDOFF_P15.md` | — | P14 decisions not answered; defaults applied |
| P16 Phase 2 audit & benchmark freeze | `00_admin/HANDOFF_P16.md`, `00_admin/Phase2_Audit.md` | ⛔ Phase 2 review before coding | Not answered; P17 prompt taken as acceptance of defaults |
| P17 MATLAB architecture, data schema, APIs, test strategy | `00_admin/HANDOFF_P17.md` | ⛔ Architecture and GUI approach | Not answered (`<…>` placeholder in P18); defaults applied |
| P18 Core MATLAB modules (validation, properties, balances) | `00_admin/HANDOFF_P18.md` | — | P17 defaults applied |
| P19 Equipment, utilities, economics, control logic, validation modules | `00_admin/HANDOFF_P19.md` | — | P17 defaults applied |
| P20 Orchestration (main, START_HERE), reporting, sensitivity and optimisation; final operating window | `00_admin/HANDOFF_P20.md`, `00_admin/Operating_Window_Final.md` | — | P17 defaults applied |
| P21 GUI (programmatic uifigure, presenter layer tested; GUI NOT RUN) | `00_admin/HANDOFF_P21.md` | — | P17 default (programmatic uifigure) applied |
| P22 Independent verification (P22a, P22b) | `00_admin/HANDOFF_P22.md`, `06_tests/Verification_Report.md` | — | n/a |
| P23 Validation, defect resolution, limitations (P23a, P23b) | `00_admin/HANDOFF_P23.md`, `06_tests/Validation_Report.md`, `00_admin/Limitations.md` | ⛔ V&V review | No — OI-87 (IL-07), OI-86 (vacuum), OI-88/U-30 (heat loss) and f_use not answered; P24 prompt taken as proceed |
| P24 Technical report (Word + PDF) | `00_admin/HANDOFF_P24.md`, `07_report/ENERGY025_Report.docx/.pdf` | — | Gate items shown as open in the report |
| P25 Presentation, README, migration note | `00_admin/HANDOFF_P25.md` | — | Deck format: "Both" (Claude Slides + .pptx) — recorded |
| P26 Final integration, audit and packaging | `00_admin/Final_Audit.md`, `01_registers/RTM_Final.csv`, `ENERGY025_Submission.zip` | ⛔ Final review before submission | Pending |
