# ENERGY-025 — Discrepancy and Ambiguity Register v0.1 (P01)

Scope: conflicts and overlaps between the assignment (A§) and the Project Instructions (P§), unclear terms, typographical or notation issues in the assignment equations, and gaps in the numerical data.

- Equations are recorded **verbatim** in the RTM. Nothing has been corrected silently (SR-7).
- All numerical gaps are itemised in `00_admin/Missing_Data_List.md`. The DR rows below cover the structural ones.
- Status of every row: OPEN.
- "Needs user decision": **Y** = you must choose. **N** = proposed resolution will be applied unless you object.

**Note on the source text.** The assignment was read through the Projects tool, which returns extracted text. The equations came back inside `$…$` delimiters, with `\_` before subscripts and `\&` for ampersands. These are extraction artefacts, so the RTM writes them as plain text (`ṁ_in`, `C_I&C`). Whether the source .docx uses native Word equation objects can't be confirmed from the extracted text (DR-26).

| ID | Location | Issue | Options | Proposed resolution | User decision? |
|---|---|---|---|---|---|
| DR-01 | A§21 vs P§19 | **GUI tab lists differ.** A§21 has 10 tabs: design basis, streams, operating conditions, equipment, balances, utilities, economics, automation, sensitivity, reports. P§19 has 13 and adds *Storage vessel* and *Pressure drop and hydraulics*. P§19 also splits "balances" into *Material and energy balances* and *Entropy and exergy*. P§19 adds run/reset/status/convergence/results-table features. | (a) A§21 only; (b) P§19 only; (c) union. | **(c) Union = 13 tabs:** Design basis; Streams; Operating conditions; Storage vessel; Pressure drop and hydraulics; Equipment; Material and energy balances; Entropy and exergy; Utilities; Economics; Automation; Sensitivity; Reports. A§21 "balances" is traced to the two balance tabs. Features: union of A§21.12–16 and P§19.5–10. | **Y** |
| DR-02 | A§21.1 / P§19 | **"MATLAB App Designer or equivalent."** App Designer `.mlapp` files are binary (zip+XML). They can't be reliably authored, diffed or reviewed as text in an AI workspace. Runtime testing needs MATLAB, whose availability in the execution environment is unknown (DR-40). | (a) `.mlapp` App Designer; (b) programmatic `uifigure` app in `.m` files (counts as "equivalent"); (c) both (programmatic app, plus an `.mlapp` shell the user builds locally). | Recommend **(b)**, pending the environment check in P17. It is text-based, diffable and testable from scripts. The engine stays GUI-independent either way. | **Y** (at P17) |
| DR-03 | A§14.1–14.8 vs P§13 | **Operating-mode lists differ.** A§14: manual, maintenance, automatic, start-up, normal, cleaning/regeneration, shutdown, emergency ("as applicable"). P§13: adds charging, storage/holding, discharging; omits cleaning/regeneration and lists "normal operation". | Union vs either list. | **Union:** manual, maintenance, automatic, start-up (incl. first fill/preheat), normal operation → {charging, holding, discharging, standby}, cleaning/regeneration → drain-down/refill/thaw (TI-29), shutdown, emergency. | N |
| DR-04 | A§25 vs P§24 | **Report structure.** A§25 lists 10 combined sections. P§24 lists 21 finer headings covering the same content. | Use one or the other; or nest. | Keep the A§25 order as top-level chapters. Nest the P§24 headings as sections under them. Storage vessel and pressure drop get major sections in the equipment chapter (P§6). | N |
| DR-05 | A§26 vs P§25 | **Package lists overlap but differ.** P§25 (22 items) doesn't list the A§19 *process flowchart* and *solver flowchart* separately (only the "automation sequence diagram"). A§26 bundles items in 7 lines. | Union. | **Union** in `Deliverables_Checklist.md` (P04): the 26 atomic A§26 items, all 22 P§25 items, plus the three A§19 flowcharts as explicit deliverables. | N |
| DR-06 | A§6 vs P§17 | **Algorithm order differs.** A§6 (7 steps): validate → material balances → recycle iteration → energy/entropy/exergy → sizing → utilities/economics/sensitivity → export. P§17 (13 steps) puts *hydraulics/pressure drop (5)* **before** *storage capacity and vessel dimensions (6)*. But static head, nozzle elevations and in-tank pump suction depend on vessel geometry. P§17 also puts entropy/exergy (8) after sizing, whereas A§6 does balances before sizing. | (a) A§6 order; (b) P§17 order; (c) A§6 as top level, with P§17 sub-steps reordered inside A§6 step 5. | **(c).** `main.m` follows A§6. Inside A§6.5 the order is: capacity → vessel geometry → heat loss → hydraulics → pumps → HX. Entropy/exergy balances (A§6.4) are re-evaluated after sizing because losses and ΔP are needed (documented as one iteration pass). | **Y** |
| DR-07 | A§5.5b | **Exergy balance has no accumulation term and mixes notation.** `Ex_in + Ex_fuel = Ex_product + Ex_waste + Ė_D` is a steady-flow form. Storage is inherently transient: exergy accumulates in the tanks during charging and is withdrawn on discharge. The terms are written `Ex` (no rate dot) next to `Ė_D` (rate). There is no explicit heat-loss or work term (meanings proposed in TI-46). | (a) Apply verbatim per steady interval only; (b) apply verbatim over a full periodic cycle (net accumulation ≈ 0) and add a documented extended form `Ėx_in + Ėx_fuel = Ėx_product + Ėx_waste + Ė_D + dEx_cv/dt` for charge/hold/discharge intervals. | **(b).** The verbatim equation is kept in the register and used for the cycle-integrated balance. The extended transient form is added as a separate, labelled equation (not a replacement). | **Y** |
| DR-08 | A§22.7 vs A§5.5 | **Typographical issue.** The dictionary writes "Eẋ" (dot over x). §5 uses "Ex" and "Ė_D". | Keep as is; normalise. | Record verbatim in the RTM. Use **Ėx** (W) for exergy rates and **Ex** (J) for exergy quantities in the variable dictionary, with a note mapping the A§22 spelling. | N |
| DR-09 | A§5.1 | **Mass balance form.** `ṁ_in = ṁ_product + ṁ_recycle + ṁ_waste + dM/dt` puts the recycle only on the outlet side, and §7 uses Σ forms. For storage, recirculation is internal to the boundary (TI-20). | Interpret at the boundary vs per unit. | Apply per tank and overall at the storage boundary. ṁ_recycle = 0 at the outer boundary unless a recycle stream actually crosses it. Per-tank balances include recirculation explicitly. | N |
| DR-10 | A§7.12 | **Closure metric εₘ is ill-conditioned for storage.** During holding (Σṁ_in = 0) the denominator becomes ε and the percentage is meaningless. The value of ε isn't defined, and ε is overloaded (see DR-15). | (a) Verbatim per instantaneous interval; (b) verbatim on cycle-integrated masses (kg per cycle) plus an absolute residual in kg; (c) both. | **(c):** report εₘ verbatim with a declared small ε, evaluated on cycle-integrated quantities. Also report the absolute residual for every interval. ε value to be decided (MD-49). | **Y** |
| DR-11 | A§5.4, A§8.15 | **Sign conventions aren't declared.** A§8 `ΣĤ_in + Q̇ − Ẇ = ΣĤ_out + dE_cv/dt` implies Ẇ > 0 when work is done *by* the control volume (so pump work into the fluid is negative). A§5.4 implies Q̇ₖ > 0 *into* the system. | — | Declare once in the equation register (P06): Q̇ > 0 into the CV; Ẇ > 0 out of the CV; pump/electrical input enters as −Ẇ. Use the same convention in every module. | N |
| DR-12 | A§16.17 vs A§16.1–9, P§15 | **CAPEX equation omits items listed in the text.** Missing: C_electrical, C_commissioning, and the storage-medium initial inventory (a major TES cost). "Installation" appears both as F_install,i and as a listed item. Applying F_install to equipment *and* adding C_piping/C_I&C risks double counting if a Lang/Hand-type factor already includes them. | (a) Verbatim only; (b) verbatim + extended equation with C_electrical, C_commissioning, C_medium, and F_install defined to exclude separately counted items. | **(b).** Keep the verbatim equation and add a documented extended form. Define F_install scope explicitly (P14). | **Y** |
| DR-13 | A§17.12 vs A§17.1–11, P§15 | **OPEX equation omits items listed in the text.** Missing: quality testing, packaging, downtime costs, and the fixed/variable split. Also missing medium make-up/degradation, inspection and insurance (P§15). | (a) Verbatim only; (b) verbatim + extended equation. | **(b):** `OPEX_annual = C_fixed + C_variable`, mapped term-by-term to the verbatim equation. Packaging = 0 (TI-55); C_byproduct = 0 (TI-27). | **Y** |
| DR-14 | A§5.3, A§22.5, A§11.12, A§8.15, P§6.3 | **Symbol clash on H.** H = pump head (A§5.3, A§22); Ĥ = enthalpy flow (A§8); H also needed for tank height (P§6.3) and appears in "diameter/head" for the main vessel (A§11.12 — pump head or vessel end head?). | — | Use `H_p` (pump total dynamic head, m), `H_t` (tank height), `Ḣ` or `Ĥ` (enthalpy flow, W). Read A§11.12 "head" as covering pump head **and** vessel roof/bottom head geometry. | N |
| DR-15 | A§7.12 and later equations | **Symbol ε overloaded:** closure %, small number, plus HX effectiveness, emissivity and bed porosity to come. | — | Subscripts: εₘ (closure), ε_tol (small number), ε_HX, ε_rad, ε_bed. | N |
| DR-16 | A§22.1–4 vs P§24 | **Non-SI display units** (kg·h⁻¹, °C, bar(a), kW) next to SI. | — | SI internally (kg·s⁻¹, K, Pa, W). Display conversions only in the GUI and reports, labelled. | N |
| DR-17 | P§3 vs P§21 | **Status vocabularies differ.** P§3: NOT STARTED, IN PROGRESS, BLOCKED, PASS, FAIL, NOT APPLICABLE. P§21: PASS, FAIL, BLOCKED, NOT RUN, NOT APPLICABLE. | — | Union (SR-9): NOT STARTED, IN PROGRESS, BLOCKED, PASS, FAIL, NOT RUN, NOT APPLICABLE. | N |
| DR-18 | A§3.1 vs P§6.1.2 | **Boundary wording.** A§3: "feed receipt/conditioning to product, recycle, waste and utilities". P§6.1: "heat source/CSP receiver interface … to discharge or power-block interface". These are equivalent under TI-01/02, but the discharge side depends on the application, which is undecided. | Process-heat interface vs power-block interface. | Decide in P02 together with the application (MD-01). | **Y** (P02) |
| DR-19 | A§5.6b, A§11.7 vs P§6.3 | **V_working = Qᵥτ is incomplete for storage.** It gives the working (swing) volume at the discharge flow and duration. It omits heel/minimum inventory, thermal expansion, ullage, the hot-vs-cold density difference and piping inventory. For thermocline/packed beds, bed volume ≠ Qᵥτ (porosity, filler, usable fraction). | — | Keep the verbatim equation as the working-volume term. Gross volume = working + itemised allowances (P§6.3). Bed relations are added only if such an alternative is chosen. | N |
| DR-20 | A§5.22 | **Motor efficiency and service factor are required but not defined.** | — | Propose `P_in = P_shaft / η_motor` and motor rating ≥ SF × P_shaft (rounded up to a standard rating). Definitions confirmed in P06 with a source. | N |
| DR-21 | A§5.2a vs P§6.2.1–2, P§6.2.14 | **Constant-cp equation** in the assignment vs the Project requirement for a temperature-dependent ∫cp dT. | — | Verbatim equation kept as the approximation. The primary model uses the integral. The difference is reported (P07). | N |
| DR-22 | A§5.4 vs P§7.4 | **Entropy inequality has no accumulation term**, yet storage/discharge effects are required (same issue as DR-07). | As DR-07. | As DR-07: verbatim for steady intervals/cycle; extended form with dS_cv/dt added and labelled. | **Y** (with DR-07) |
| DR-23 | A§18.2–11 vs P§16.1 | **Sensitivity candidate lists differ.** The A§18 list contains template terms (feed composition, residence time, recovery/yield); P§16 has storage-specific ones. | — | Union candidate list. ≥6 chosen in P15, each mapped back to an A§18 term via the TI table. | N |
| DR-24 | A§13.13–17 | **Loop-table rows are generic templates** (PIC "back-pressure valve/compressor", LIC "interface/carryover"). | — | Keep the five tags as mapping anchors (TI-52). Real loop IDs are assigned in P12, and each real loop records which anchor row it satisfies. | N |
| DR-25 | P§29 vs Phase_Prompts P01–P04 | **First-response requirement.** P§29 asks for the 13 Phase 1 items in the *first response*. The prompt sequence splits Phase 1 into P01–P04, and this P01 response covers RTM/registers only. | Single response vs staged. | Staged, as you designed it. P04 consolidates all 13 items into `Phase1_Handoff.md`. | N |
| DR-26 | A§27.2 | **"Equations are editable Word Equation objects."** The source equations were only seen as extracted text (see the note above). Report tooling must produce native OMML equations, which common Python .docx libraries don't create natively. | — | Plan OMML generation and verify `m:oMath` element counts in P24. No effect on Phase 1. | N |
| DR-27 | A§4.16 | **"Energy performance" target is undefined.** No target efficiency, loss limit or delivered-temperature specification is given. | Propose illustrative targets in P02. | Register as MD-23/MD-24; propose values at the P02 gate. | **Y** (P02) |
| DR-28 | A§4.1, A§18.2 | **"Design throughput" has no unit or basis.** It could be thermal power (MW_th), energy (MWh_th) or mass flow. | — | Throughput = rated discharge thermal power. Charge power is derived from the charge window (TI-41, MD-03/04). | **Y** (P02) |
| DR-29 | A§4 (all) | **No numerical design data are given** — none of power, duration, temperatures, medium, site, costs. | — | `Missing_Data_List.md` (50 items). Resolved via an illustrative basis at the P02/P03 gates (A§4.39). | **Y** |
| DR-30 | Title, A§0.1 vs CSP | **Application context is ambiguous.** "CSP thermal storage" usually means power-block storage, but the brief specifies an "Indian manufacturing/process-industry context". This could be CSP process heat (e.g., industrial steam/hot fluid) or CSP power. It determines temperatures, medium and scale. | (a) Industrial process heat; (b) power block; (c) other. | Evaluate in P02 and decide at the gate. | **Y** (P02) |
| DR-31 | A§11.7–13 | **"Main vessel/reactor/line" is generic.** It doesn't say whether the hot tank, the cold tank or both are "main". | — | Both storage tanks are main vessels (single tank if thermocline); the main discharge line is the critical line. | N |
| DR-32 | A§26.1–2 | **"Editable Word/PDF report"** — the slash could be read as either format. | — | Both Word (.docx) **and** PDF (consistent with P§24.1). | N |
| DR-33 | A§6.3 | **"Iterate recycle loops" may be vacuous** if the chosen design has no material recycle. | — | Apply convergence logging to every iterative solve (property–ΔP coupling, surface-temperature iteration, pipe-size selection). If there is no recycle loop, say so explicitly rather than omitting the step. | N |
| DR-34 | A§23.1–2 | **"Unit and regression tests for at least three cases"** — unit tests are normally per function, not per case. | — | Unit tests per function (incl. limiting cases); regression/integration tests on ≥3 frozen benchmark cases (P16). | N |
| DR-35 | A§15 vs P§14 | **Utility/environment lists differ.** A§15 has cooling/refrigeration, solvents, treatment utilities; P§14 has thermal losses, maintenance waste, heating utilities. | — | Union; template items classified via the TI table. | N |
| DR-36 | A§21.12–16 vs P§19.5–10 | **GUI feature lists differ.** | — | Union (see DR-01). | N |
| DR-37 | A§3.10 vs P§14.2 | **Hazard scope.** A§3 says only "process hazards"; P§14 lists specific hazards. | — | Union. Hazard screening covers the P§14.2 list plus technology-specific hazards found in P03/P05. | N |
| DR-38 | A§16.10–11 | **Currency and estimate year not specified.** | — | INR, with USD rate and date; estimate year 2026 (MD-45). | N |
| DR-39 | Project folder vs workspace | **Persistence.** Project docs live at Project paths (e.g., `claude/…`); the cloud workspace isn't shared between sessions. | — | P01 registers are saved to the Project under `ENERGY025/…` and also sent as files. Each later prompt must re-read them from the Project or have them attached. | N |
| DR-40 | A§20–21, A§23 | **Execution environment.** MATLAB/Octave availability in the AI workspace is unknown. Runtime and GUI tests may end up NOT RUN there. | — | Check in P17. If unavailable, provide exact local run instructions; you run the tests and attach the logs (SR-1: no execution claims without logs). | **Y** (P17) |
| DR-41 | A§20.14 vs P§18.1 | **Layering differs.** A§20 names 5 layers (data, model, solver, GUI, reporting); P§18 names 9. | — | Use the P§18 nine layers, traced to the A§20 five. | N |
| DR-42 | A§10.6 vs P§7.7 | **Number of measures.** "Propose two improvement measures" vs "at least two". | — | ≥2, quantified. | N |
| DR-43 | A§10.1 vs P§7.5 | **Dead state P₀.** A§10 defines T₀ and "reference environment"; P§7 explicitly requires P₀ too. | — | Declare both T₀ and P₀ (MD-35). | N |
| DR-44 | A§11.28–42 vs P§10.1 | **Datasheet fields differ.** A§11 includes "phase"; P§10 adds equipment type, min/max flow, HX area, ΔP & head, insulation/heat-loss basis, corrosion allowance. | — | Union field set in the datasheet template (P11). | N |

## Decisions required from you (Y rows)
DR-01, DR-02 (confirm at P17), DR-06, DR-07 + DR-22, DR-10, DR-12, DR-13, DR-18, DR-27, DR-28, DR-29, DR-30, DR-40 (confirm at P17).


## P02 update (2026-11-21)

| ID | Change | Status |
|---|---|---|
| DR-18 | Boundary drawn: from S-101/S-102 (heat-source interface) to S-301/S-302 (user side). Discharge HX inside the boundary, so the product is user-side heat at ≥ T_min. | Proposed — confirm at P02 gate |
| DR-27 | Energy-performance targets: loss target DBP-24 and design η_st = 0.95 proposed; efficiency targets deferred to P15 (KPIs defined). | Partly resolved |
| DR-28 | Throughput = rated discharge thermal power Q̇_dis (DBP-03); charge power derived (DBP-08). | Proposed — confirm |
| DR-29 | Missing data: every MD item has a proposed value or an owning phase (Missing_Data_List.md, P02 disposition). | Partly resolved |
| DR-30 | Application compared in Design_Basis_Draft §1; (a) industrial process heat recommended. | Proposed — **USER DECISION** |
| DR-45 (new) | P01 gate decisions were not supplied with P02 (placeholder left empty). P02 proceeded on the P01 proposals as provisional. | Needs user decision (re-listed in HANDOFF_P02) |
| DR-46 (new) | P02 instruction 3 asks for a solar multiple, but the solar field is outside the storage boundary. SM is therefore not a storage design variable; the heat source enters only through the S-101 profile (DBP-09). | Proposed (N) — object if the solar field should be inside the boundary |

## P03 update (2026-11-21)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-47 | DBP-11 (T_ret) vs medium screen | The 140 °C user return temperature (an assumption) is what excludes direct salt discharge (K3). A different user process could reverse this. | Keep 140 °C. Re-screen salts if the user confirms T_ret ≥ 250 °C (R-10). | Y — confirm T_ret |
| DR-48 | Selection robustness | Weights don't change the ranking, but base (C8) vs Alt-1 (C5) flips under two judgement stress tests (Heineken credit; pressure-vessel penalty). | Carry both with identical boundary; you choose the base at the P03 gate. | **Y** |
| DR-49 | Base case vs Indian regulation | Pressurised hot-water storage at ~19–25 bar may fall under state pressure-vessel rules (Factories Act/state rules); IBR applicability must be checked rather than assumed. | Register as VERIFY in P05 Standards_Register; no compliance claim (SR-6). | N |
| DR-50 | User instruction (P03 Q&A) | "For every such conditions, consider industry-level real-world case studies and suitable applications and examples." | Applied as a case-study evidence table plus maturity weight 9 (joint highest); to be applied in later phases (validation data, cost references). | N (recorded) |
| DR-51 | DBP-14 placeholder (P02) | P02 placeholder T_cold 200 °C replaced by 150 °C (base) / 160 °C (alternatives). | Versioned in Design_Basis_v1; logged in Change_Log. | N |

## P05 update (2026-11-21)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-52 | DBP-42 (Alt freeze protection) | DBP-42 said "T66 pumpable to −3 °C". The bulletin (SRC-03) gives pumpability (300 mm²/s) at **11 °C** and a pour point of −32 °C. Below about 11 °C, cold oil lines are not reliably pumpable. | Corrected by A-048: keep-warm or heat tracing for Alt lines when ambient is below 11 °C (Jodhpur Jan mean min 9.6 °C). The Design_Basis_v1 row is kept unchanged and superseded by A-048. | N |
| DR-53 | A-035 (porosity 0.30) | Measured void fraction is 0.22–0.25 (SRC-06). | A-035r: 0.25 base, range 0.22–0.30. | N |
| DR-54 | P05 instruction window (water 20–250 °C at 1–30 bar) | At 25 bar water boils at 223.95 °C. The window includes two-phase and vapour states. | Properties are evaluated only in the liquid region. Every water state point gets a phase/subcooling check (P06 Eq. register). The base T_hot 210 °C has 13.95 K subcooling at 25 bar. | N |
| DR-55 | Alt-1/Alt-2 hot tank at 300 °C | Outside API 650 Annex M (≤260 °C) and API 620 (≤121 °C). | Options (a) ≤260 °C, (b) ASME VIII-1 low-pressure screening, (c) project-specific basis. Recommend **(b)** for the academic calculation, with (a) as a sensitivity case. OI-26. | **Y** |
| DR-56 | Heineken analogue volume | P03 capacity check used 800 m³; Solarlite gives 814 m³ / 68.8 MWh_th. The minimum temperature of 120 °C is not confirmed; the consumer line is ≈110/145 °C. | Re-run the usable-fraction check in P07 with 814 m³ and state the temperature uncertainty. | N |
| DR-57 | DBP-43 base pressurisation (N₂ cushion vs steam pad) | A gas cushion with a separate N₂ receiver >1000 L may bring that receiver under SMPV(U) 2016. A water vessel with an inert-gas blanket appears excluded. | Evaluate in P07; record both options; prefer an integrated cushion with no separate receiver for the screening design (VERIFY with PESO). | N |

## P07 update (2026-11-21)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-58 | DR-55 option (b) for Alt-1 / TK-302 | The P06 default "ASME VIII-1 low-pressure screening" is itself questionable. The Alt-1 tank's design pressure is +5–7.5 kPa(g), and VIII-1 scope at ≤15 psig is to be verified (secondary indication in P05 that it covers vessels generally above 15 psig). | Report the Alt-1 shell by the one-foot method as a screening number only. State "no applicable tank standard identified at 300 °C; project-specific basis required" (option c), with ≤260 °C/API 650 Annex M kept as the P15 sensitivity. | **Y** (with OI-26) |
| DR-59 | DBP-38/43 vs pressurisation physics | With design 25 bar(g), a closed gas cushion cannot absorb the 23.2 m³ expansion within a usable pressure band (CB.6 option A infeasible). | Pressure-controlled N₂ cushion (option B) provisional; steam pad (D) as alternative (OI-29). | Y (OI-29) |

## P10 update (2026-11-21)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-61 | CALC-07 CB.6 (base N₂ cushion) | The cushion is assumed to be pure N₂ at 23.2 bar (372 kg N₂/cycle). In phase equilibrium with 210 °C water it is ≈82 mol % steam. CALC-10 gives 73 kg N₂ + 217 kg steam vented per cycle, ≈166 kWh/cycle energy loss and ≈68 t/yr make-up | Vent condenser on the cold leg (M4) or cold-side cushion vessel (M3); revise OI-29; P13 uses CALC-10 values | Y (OI-29) |
| DR-62 | CALC-08 §5 piping loss | 120 m placeholder at steady flow. Line_List gives 225/131/135 m, and idle-line cool-down adds 59–63 % to the piping loss (142–179 kWh/cycle) | Use CALC-10 values in P13; idle-loss mitigation in P15 (OI-39) | N |
| DR-63 | CALC-07 CA1.5 oil vapour | ΔV·y·ρ_vap double-counts y (ρ_vap is already at p_v). Correct design bound ≈24 kg/cycle; CALC-10 dynamic 12.6 kg/cycle (3.8 t/yr) | Correct in CALC-07 revision; vent condenser mandatory (OI-38) | N |
| DR-64 | Thermocline two-zone idealisation (Alt-1) | δ = 0 violates the second law in discharge because T66 and the quartzite composite have different cₚ(T) shapes (internal pinch −1.7 K) | δ = 3 K (A-108); 1-D model in P17 (OI-36) | N |
| DR-65 | Alt-2 line temperatures | CALC-10 return 170 °C (charge) and 150 °C (discharge inlet) vs Line_List T_nom 160 °C | Accept (hydraulic sensitivity < 1 %); align at P11 | N |

## P13 update (2026-11-21)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-66 | RG-04 (Standards_Register), DS PK-601 field 22 | Factories Act 1948 repealed by the OSH Code 2020, in force 21-11-2025 [SRC-55, SRC-62]. P05/P11 still cite the Factories Act | Replace with OSH Code 2020 + OSH (Central) Rules 2026 / Rajasthan rules (RC-05); datasheet text to update in P14 | N |
| DR-67 | A-077 foundation criterion | 90 °C assumed vs 75 °C soil limit used for commercial salt-tank foundations [SRC-61] | Size cooling for both (OI-52); adopt 75 °C if no better source | N |
| DR-68 | CALC-10 base run vs M4 default | CALC-10 base design has no E-701; CALC-13 applies the E-701 vent residual by post-processing (−117.8 kWh/cycle, make-up 26.8 kg) | Model E-701 explicitly in MATLAB energy_balance.m (P19) | N |

## P14 update (2026-11-21)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-69 | Location factor | Towler India LF 1.02 (2003 data) applied at 2026 FX gives TK-101 ≈₹1,090/kg; Indian market bottom-up ≈₹319/kg → calibrated LF 0.30. Base vs Alt-1 ranking flips | Carry both (base 1.02, low 0.30) into P15; obtain current LF or quotes (OI-54) | Y |
| DR-70 | A-081 (P08 insulation cost) | P08 economic-thickness study used ₹25,000/m³ installed; CALC-14 bottom-up gives ≈₹12,100/m³ (SRC-70) | Re-run economic thickness in P15 with CALC-14 rates | N |
| DR-71 | Pipe lengths | Line_List sums (180/146/150 m) differ from CALC-10/13 totals (225/131/135 m) | CALC-14 uses CALC-10 totals split by Line_List NPS proportions; reconcile Line_List in P15 | N |
| DR-72 | Vessel correlation input | Towler vessel correlation excludes heads/ports (note 4); CALC-14 uses shell + heads mass (34.7 t) as S | Slight overestimate (heads 19 % of mass) accepted at Class 4; note in report | N |

## P15 update (2026-11-22)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-73 | LAH-101 set point | Alarm register LAH-101 = 95 % equals normal all-hot level φ_max = 0.95 (CALC-07) — alarm would stand every full charge | Propose 95.5 %; fix in P16 audit (OI-59) | N |
| DR-74 | DR-70 follow-up (P15) | Economic thickness re-run with CALC-14 rates: Alt optimum 300 mm (lost heat ₹0) to 525/575 mm (₹4/kWh_th); CALC-08 375/400 mm lie between, within 4.5–5.6 % of TAC optimum at ₹4 | DR-70 closed by CALC-15 §5.1; selection kept (D-15.1, OI-57) | Y |
| DR-75 | FAL-201 set point | 2.3 kg/s = 0.30 × base flow; Alt 30 % flow = 1.89 kg/s, so the alarm stands inside the Alt turndown band | Case-specific FAL-201 = 0.30 × design flow; fix in P16 | N |

## P16 update (2026-11-22)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-71 | Pipe lengths | Resolved by INC-04 (single basis, pipe_lengths.py) | CLOSED | N |
| DR-73 | LAH-101 | Retracted (INC-02): CALC-10 peak level 93.9 % | CLOSED — no change | N |
| DR-75 | FAL-201 | Fixed (INC-03): case-specific set points | CLOSED | N |
| DR-65 | Alt-2 line temperatures | Hydraulic basis fixed at CALC-09 160 °C in CALC-11 rated point (INC-07); CALC-10 keeps 150 °C discharge inlet (< 1 % effect) | Accepted, documented | N |
| DR-76 | Pump Δp basis (INC-01) | CALC-10…15 used the A-088 HX allowance after CALC-11 computed the HX ΔP | Fixed; chain rerun | N |
| DR-77 | T66 inventory basis (INC-05) | CALC-14 at 25 °C density vs CALC-10 at 160 °C | Fixed (CALC-10 basis) | N |
| DR-78 | Pump rated point (INC-07) | CALC-11 rated-point approximation and Alt-2 suction density | Fixed; motors retained (D-16.1) | N (confirm D-16.1) |

## P17 update (2026-11-23)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-79 | `06_tests/Benchmark_Cases/Case_*_inputs.json` properties.water | Text says "CoolProp 6.x"; the environment that produced the frozen values has CoolProp 8.0.0 | Leave frozen file unchanged; record version in config_used/manifest; correct the text only with a Change_Log entry at P22 | N |
| DR-80 | Risk R-35 | "IF97 vs IAPWS-95 < 0.05 %" is wrong for cₚ (0.081 % measured) | R-35 mitigation rewritten; IAPWS-95 tables primary (OI-66) | Y (OI-66, gate) |
| DR-81 | `04_drawings/Solver_Flowchart.mmd` (P06 v0.1) | Order (HX after simulation) and integrator (ode15s) differ from the as-built Phase 2 chain that produced the benchmarks | Flowchart revised to v1.0; P06 version kept as Solver_Flowchart_pre_P17.mmd/svg | N |

## P18 update (2026-11-23)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-82 | Python reference (calc10_props `np.interp`) vs MATLAB range policy | Python clamps silently outside tables (e.g. T66 p_v below 422.15 K = 380 Pa constant; cp above 633.15 K). MATLAB raises `outOfRange` | Kept the strict MATLAB policy; gas table for oil starts at 422.15 K. No benchmark value is affected (70/70 PASS) | N |
| DR-83 | Limiting_Cases.csv LT-04 tolerance "≥ −1e-9 kWh" for an entropy-generation test | Mixed quantity: entropy test stated in exergy units | Applied as S_gen,min ≥ −1e-9 kWh × 3.6e6 / T₀ (J/K) per period, which is stricter than per cycle; frozen file unchanged | N |
| DR-84 | Software_Architecture v1.0 package name `+props` | A variable `props` shadows the package in MATLAB/Octave | Renamed `+ptab` (Software_Architecture v1.1 §15) | N |
| DR-85 | Limiting_Cases.csv LT-14/LT-15 "NOT RUN (specification for MATLAB)" | Now executed | Results recorded in V-18.03 and OI-62; frozen file unchanged | N |

## P19 update (2026-11-25)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-86 | calc09_engine.py `z_surf1 = 0.3 + 8.67` (typed) | Alt-1 liquid-surface elevation typed from the CALC-07 result | Engine computes 0.3 m + H_liq (8.669 m); effect < 1e-4 on Alt-1 Δp; all H rows PASS | N |
| DR-87 | calc09/11 `dh_o = 323.9 kJ/kg` (rounded) | T66 Δh 160 → 300 °C rounded in the Python flows | Engine computes 323.936 kJ/kg from the SRC-03 h rows; Alt flows differ by 1.1e-4 (inside tolerance) | N |
| DR-88 | calc14_model.py HEATUP / INSPHEAT | Python uses CoolProp INCOMP::T66 / typed 526 346 J/kg | Engine uses the SRC-03 T66 h rows and IAPWS-95 tables; both items are multiplied by C_heat = 0 in the base selection (no benchmark effect); memo values differ by < 2 % | N |
| DR-89 | CALC-09 NPSHa for T66 below 149 °C | p_v held at the 149 °C value (380 Pa) at lower temperatures | Kept (conservative: overstates p_v, understates NPSHa); flagged in hydraulics.pv | N |
| DR-90 | Cause_Effect_Matrix IL-07 vs Alarm_Interlock_Register FALL-201/PALL-201 vs CT-09 | C&E: "Open FV-401" only; register and CT-09: trip the running pump and HOLD | control_logic applies the C&E as written (data-driven); CT-09 reports the gap (OI-72/73) | Y |
| DR-91 | Alarm_Interlock_Register XA-COM (2 s / 10 s) vs C&E | The heat-source heartbeat branch has no C&E row | Derived IL-16b from CT-12 expected action (close XV-101/103, SP → 0, HOLD), labelled DERIVED in control_config.json (OI-74) | Y |
| DR-92 | Control_Test_Cases.csv "Max allowed time to safe state" | Reference instant not stated; for slow faults (level, temperature ramps) the condition develops long after injection | Measured from the onset of the condition that caused the first interlock (alarm time − alarm delay); CT-24 from the TAHH-FND alarm as its pass criterion states | N |
| DR-93 | CT-19 "no flashing" criterion | Base cushion gas = N₂ + saturated steam; the proxy keeps p = p_sat(T_gas) + p_N₂ | Evaluated as PT-601 ≥ p_sat(T_top) + 1 bar over a 6 h discharge with no N₂ make-up (PASS, min margin reported) | N |
| DR-94 | Test_Matrix.csv planned unit-test IDs (UT-HY/TH/HX/CO/SE) | Implemented with the P19 IDs UT-ES-01…11, UT-CO-01/02, UT-CL-01, UT-VC-01/02 | Mapping recorded in Test_Matrix Status_P19; UT-SE-01 (sensitivity) remains for P20 | N |
| DR-95 | calc14_model.py quantities typed from CALC-09/11 (QP201, KWP201, QP101, KWP101, AE701) | Static in the cost model, not linked to the engine | Kept static to reproduce CALC-14 exactly; the engine values agree (P-201 motor 4.0 kW Base, E-701 area) — link them in P20 (sensitivity runs) | N |

## P20 update (2026-11-25)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-96 | P20 prompt "fmincon if Optimization Toolbox is verified available" | fmincon absent (Octave 8.4, exist = 0); sqp is Octave-only; decision vector mixed-integer | Documented block-coordinate grid + compass pattern search with feasibility filter (sens.optimise); active constraints and finite-difference shadow prices from rejected improving poll steps | N |
| DR-97 | CON-15c (E-201 storage-side ΔP ≤ 0.5 bar) applied at off-design flow | First P20 sweep flagged r > 1.05 as infeasible because ΔP ∝ r² exceeds the design budget | CON-15c is a CALC-11 design criterion: evaluated at design flow (ΔP/r²); S-13 and M-2 recomputed (block FIX), superseded files kept | N |
| DR-98 | CON-06/07/08 at operating flow r | Design checks are defined at 1.25 × design flow; applying them at 1.25 × r double-counts the margin | For operation at r on the as-built lines: velocity at r and NPSH at the normal case; S-13/M-2 recomputed (FIX2/FIX4), superseded files kept | N |
| DR-99 | S-01/S-03 surrogate vs full chain | The full-chain cycle keeps the 8 h discharge schedule and the design charge rate; changing Q_dis or τ alone over-discharges the store (property table exit) | Tier-2 limited to insulation, window and pump-efficiency points; A-187; OI-77 | Y |
| DR-100 | cost_model.json W2–W5 | No pipe price rows for NPS 2.5 and 6 | Economics reported NOT AVAILABLE for those points (never extrapolated); OI-78 | Y |
| DR-101 | Octave 8.4 graphics in this workspace | ft_text_renderer error; no figure can be drawn by the engine | Plot data always written; figures NOT RUN in engine; tools/render_plotdata.py (matplotlib) renders off-engine; XLSX via tools/csv_to_xlsx.py | N |
| DR-102 | cost_model.json TES-301 register count | Count fixed at 4 while the register area per module divides by N_modules: a 5-module point was costed as 4 smaller registers (−20 % register cost); found when the optimiser moved Alt-2 T_cold to 175 °C | Count linked to quantity NMOD (static 4, = N_modules in sensitivity runs) in tools/make_p19_config.py; anchor unchanged; affected studies recomputed (FIX4) | N |
| DR-104 | tests/test_p20.m MA-05 order | MA-05 removes src/ from the path for the copied-folder run; on restore Octave reloads property_models and invalidates subfunction handles (water_psat) held by the cached Case A results, so the anchor tests run after it failed in run_tests('all') 20261125_054845 | MA-05 moved to the end of the P20 list; P20 set re-run 20261125_071555 47/47 PASS; full suite not re-run (≈ 1 h) | N |
| DR-103 | tier-2 point A, T_hot 200 °C | Surrogate keeps the E-201 geometry (area by duty/LMTD, ΔP constant); the full chain redesigns E-201: LCOH −2.7 %, FCI −2.7 %, P_el +11 % outside tolerance | Reported FAIL for that point; Base window conclusions unchanged (210 °C remains the LCOH minimum); T-window results carry ≈ 3 % LCOH uncertainty | N |

## P21 update (2026-11-25)

| ID | Location | Issue | Proposed resolution | User decision? |
|---|---|---|---|---|
| DR-105 | P21 prompt "GUI approach decision: <…>" | Placeholder not answered | P17 default applied: programmatic uifigure app (Software_Architecture §9, G17-2) | Y |
| DR-106 | P21 prompt "smoke test … launch, load Case A, run" | uifigure cannot run under Octave and MATLAB is unavailable | Presenter layer (gui/+guictl) carries all logic the GUI triggers and is tested headless (GM-01…12 PASS); uifigure layer + GT-01 NOT RUN with a manual checklist (OI-84) | N |
| DR-107 | main.m input | GUI edits are a decoded struct, main accepted only files | main accepts a case struct: written to a temporary JSON, validated as a file, copied to <run>/case_input.json, id '<case>-edit', no benchmark comparison; P20 set re-run 47/47 | N |
