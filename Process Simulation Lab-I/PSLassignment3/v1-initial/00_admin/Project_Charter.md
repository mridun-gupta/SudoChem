# ENERGY-025 — Project Charter v0.1 (P04)

| Item | Content |
|---|---|
| Project | ENERGY-025 — CSP Thermal Storage: Storage Vessel and Pressure Drop |
| Governing document | `ENERGY_025_Assignment_J24IMT624.docx` (§1–§27), plus the PSLassignment3 Project Instructions |
| Nature | Preliminary academic engineering design, Indian manufacturing/process-industry context. **Not a certified plant design** (A§0.4) |
| Objective | A reproducible, independently checked engineering design and modular MATLAB package for CSP thermal storage. It emphasises storage-vessel engineering and hydraulic pressure drop, and links design basis → capacity → vessel → hydraulics → balances → equipment → utilities → economics → automation → sensitivity → operating window |
| Provisional working basis (awaiting the Phase 1 gate) | Industrial process heat; DB-2 (2 MW_th × 8 h = 16 MWh_th); Jodhpur, Rajasthan; T_min 180 °C; T_ret 140 °C |
| Provisional technology selection | **Base** C8 pressurised-water stratified storage (210/150 °C); **Alt-1** C5 Therminol 66 + quartzite thermocline (300/160 °C); **Alt-2** C7 concrete solid media + T66 HTF (300/160 °C) |
| In scope | Everything inside the boundary S-101/S-102 → S-301/S-302 (`04_drawings/Boundary_Diagram`): storage vessels, charge/discharge pumps and piping, HX-D (and HX-C if indirect), auxiliaries, I&C, utilities, wastes, costs |
| Out of scope | Solar field and receiver (boundary condition only), the user's process/steam system, grid, land. Detailed code-compliant mechanical design, HAZOP/QRA, SIL assignment, vendor selection |
| Deliverables | 30 items, `00_admin/Deliverables_Checklist.md` (union of A§26 and P§25) |
| Phases and gates | Phase 1 (P01–P04) ⛔ → Phase 2 (P05–P16; gates after P06, P16) → Phase 3 (P17–P21; gate after P17) → Phase 4 (P22–P23; gate after P23) → Phase 5 (P24–P26; final gate) |
| Standing rules | SR-1…SR-12 (`claude/ENERGY025_Phase_Prompts.md`); Project Instructions §28 rules 1–15 (RTM P§28.1–28.15) |
| Success criteria | Every RTM row (686) closed with evidence or approved NOT APPLICABLE; the nine A§27 acceptance checks evidenced; three or more benchmark cases verified; no unsupported compliance, vendor or certification claims |
| Roles | **User/student**: owner and decision-maker at every gate. **Claude**: execution team; challenges weak assumptions (P§2) |
| Change control | Versioned files plus `00_admin/Change_Log.md` (SR-8); decisions recorded in handoffs and the Open_Issues register |
| Key registers | RTM, Design_Basis_v1, Technology_Selection_Matrix, Source, Property, Assumptions, Uncertainty, Equation, Calc, Equipment, Stream, Loop, Alarm/Interlock, Software Architecture, Verification Matrix, Validation Plan, Risk, Open Issues, Deliverables Checklist, Phase handoffs, Discrepancy |
| Evidence principle | Real-world industrial case studies are used wherever choices are made (your instruction at P03; DR-50) |
