# ENERGY-025 — Template Interpretation Table v0.1 (P01)

**Purpose.** `ENERGY_025_Assignment_J24IMT624.docx` reuses a general process-industry template. Many of its terms (feed, product, purity, kinetics, sterility, lot identity…) don't map directly onto CSP thermal storage. This table proposes how each one should be read for this project.

**Classification:**
- **APPLICABLE** — used as written.
- **ADAPTED** — used with the stated CSP-storage meaning.
- **ADAPTED-conditional** — applies only if a design choice, made in P02/P03, brings it in.
- **NOT APPLICABLE (proposed)** — the technical reason is stated.

**Rules (SR-7).**
- Nothing here deletes a requirement.
- Every NOT APPLICABLE row stays in `RTM.csv` with status NOT STARTED until you approve it.
- Once approved, its status becomes NOT APPLICABLE with this table as evidence.
- Every classification is a **proposal awaiting user decision**.
- No storage technology, medium or design value is chosen here. Where a medium is named (nitrate salt, thermal oil), it only shows that the reading holds for every candidate.

| TI | Template term | Where it appears (assignment) | Proposed CSP-storage interpretation | Class | Justification | RTM rows |
|---|---|---|---|---|---|---|
| TI-01 | feed; feed/design basis; feed receipt/conditioning | §2, §3, §4, §6, §7, §12, §13 (FIC-101 "feed"), §17 (C_feed), §18 | Feed = storage medium/HTF entering the storage boundary at the charge interface (hot fluid from the heat source/receiver) together with the charge thermal power. Feed/design basis = application, rated power, duration, temperatures, medium, site. Feed receipt/conditioning = charge-interface temperature check and off-spec diversion, plus receiving and melting the medium at first fill. | ADAPTED | Storage has no raw material. Mass enters as recirculating medium and energy enters as charged heat. | A§2.1, A§3.1, A§4.1, A§7.1, A§12.1 |
| TI-02 | product; ṁ_product; product flow | §1, §2, §3, §5 (ṁ_product), §7, §12 | Product = thermal energy delivered at ≥ T_min at the discharge interface for the required duration. In mass terms, ṁ_product = medium flow leaving the boundary towards the discharge HX or user. | ADAPTED | The service the system sells is heat at a temperature, not a material. | A§2.2, A§5.1, A§7.2, A§12.5 |
| TI-03 | product quality; target product specification; quality constraints; quality loops | §1, §3, §4, §11, §18 | Quality means: delivered temperature ≥ T_min and within a band, delivered power ≥ rated, duration ≥ required, and the medium within its degradation/impurity limits. Off-spec = delivered T < T_min. | ADAPTED | These are the measurable "specification" of stored heat. | A§1.2, A§3.7, A§4.9, A§18.14 |
| TI-04 | yield / recovery | §3, §4, §18 | Storage (thermal) efficiency = energy discharged ÷ energy charged per cycle. Also: usable/nominal capacity fraction, round-trip thermal efficiency, exergy efficiency. | ADAPTED | These are the energy analogue of recovery. | A§3.8, A§4.10, A§18.7 |
| TI-05 | purity | §4 | Chemical quality of the storage medium: impurity/degradation limits (e.g., chloride or nitrite content in nitrate salts; acid number or low-boiler content in thermal oils). Used as corrosion and stability constraints; actual limits to be sourced in P05. | ADAPTED | Medium quality drives corrosion, freezing point and stability. | A§4.11 |
| TI-06 | moisture (feed property; product spec; online measurement) | §4 (twice), §13 | **Feed property:** water content of the as-received medium at first fill, or water ingress — ADAPTED (hygroscopic salts outgas on melting; water in hot oil boils and raises pressure). **Product spec:** NOT APPLICABLE. **Online moisture analyser:** NOT APPLICABLE. | ADAPTED (feed) / NOT APPLICABLE (product, online) | The product is heat. No water is in the process during operation. | A§4.7, A§4.12, A§13.5 |
| TI-07 | solids (moisture/solids) | §4 | Insoluble solids or corrosion products in the medium (they load the strainers); filler solid fraction for a packed-bed alternative. | ADAPTED | Relevant to strainer ΔP and pump wear. | A§4.7 |
| TI-08 | particle size | §4 | Filler particle diameter for thermocline/packed-bed alternatives (Ergun ΔP, heat transfer). NOT APPLICABLE for two-tank liquid storage. | ADAPTED-conditional | Matters only if a packed-bed or thermocline alternative is selected in P03. | A§4.13, P§6.3.19 |
| TI-09 | conversion | §4 | None. | NOT APPLICABLE (proposed) | No chemical conversion is intended. Medium degradation is tracked under TI-05/TI-12. | A§4.14 |
| TI-10 | sterility | §4 | None. | NOT APPLICABLE (proposed) | No biological or hygienic service. Process temperatures are far above sterilisation range, and there is no aseptic product. | A§4.15 |
| TI-11 | energy performance | §4 | Usable capacity, storage/round-trip/exergy efficiency, heat-loss rate, pumping energy per MWh_th. | APPLICABLE | This is the core performance target. Target values are still missing (DR-27). | A§4.16 |
| TI-12 | reaction kinetics; reaction heat/work; reaction irreversibility; reactors/stacks | §5, §8, §9 | No process reaction. Medium thermal decomposition (e.g., nitrate→nitrite, oil cracking) is represented as an **upper stability-temperature constraint**, and optionally as a degradation rate feeding make-up OPEX. Reaction heat = 0 and reaction entropy generation = 0, both stated with justification. | ADAPTED (limited) | Decomposition sets T_hot,max, but a kinetic model isn't needed for sizing unless you ask for one. | A§5.7, A§5.21, A§8.3, A§9.5 |
| TI-13 | phase equilibrium; "relevant phase/property data" | §4, §5 | Solid–liquid equilibrium (freezing/liquidus point) for salts or PCM → freeze margin. Vapour pressure and boiling range of oils → ullage pressure, NPSH, flash risk. | ADAPTED | Phase limits bound the operating window. | A§4.8, A§5.8 |
| TI-14 | separation (equations; PFD block; irreversibility) | §5, §9, §12 | None. Strainers are mechanical protection (TI-15). | NOT APPLICABLE (proposed) | There is no separation unit operation. Separation entropy generation = 0. | A§5.9, A§9.6, A§12.3 |
| TI-15 | filtration; filters | §5, §11 | Pump-suction strainers/filters: ΔP and fouling allowance. | ADAPTED | These protect the pumps; no product filtration takes place. | A§5.10, A§11.15 |
| TI-16a | drying | §5 | None. | NOT APPLICABLE (proposed) | No wet solids to dry. | A§5.11 |
| TI-16b | membrane flux | §5 | None. | NOT APPLICABLE (proposed) | No membranes. | A§5.12 |
| TI-16c | crystallisation | §5 | Not a unit operation here. Solidification of salt or PCM is covered under TI-13 as a freeze constraint (or latent storage for a PCM alternative). | NOT APPLICABLE (proposed) | No crystalliser. The physics is captured elsewhere. | A§5.13 |
| TI-16d | electrochemical conversion | §5 | None. Any electric heaters are resistive electrical work (A§8.4). | NOT APPLICABLE (proposed) | No electrochemical cells. | A§5.14 |
| TI-17 | hydraulics | §5 | Re, Darcy–Weisbach, minor losses, equipment/bed ΔP, static head, system curve, pump head. | APPLICABLE | This is a central project topic. | A§5.15 |
| TI-18 | residence time; τ in V_working = Qᵥτ | §4, §5, §11, §18 | τ = rated discharge (or charge) duration at rated volumetric flow, used for working-volume sizing. Hold time = storage period between end of charge and start of discharge, used for heat-loss/decay calculations. | ADAPTED | These are the storage analogues of residence time. | A§4.21, A§5.6b, A§11.7, A§18.6 |
| TI-19 | cycle time | §4 | Charge/hold/discharge cycle period (e.g., daily). | APPLICABLE | Directly meaningful. The value is missing (MD-14). | A§4.23 |
| TI-20 | recycle; ṁ_recycle; "iterate recycle loops" | §3, §5, §6, §7, §12 | Recycle = pump minimum-flow recirculation, tank recirculation/preheat loop, off-spec diversion back to the cold tank, HX bypass. These are usually internal to the boundary, so ṁ_recycle at the boundary = 0. "Iterate recycle loops" = apply convergence logging to every iterative coupling (T–μ–ΔP, insulation surface temperature, pipe-size selection). | ADAPTED | Same function: internal loops and coupled solves. See DR-09, DR-33. | A§3.1, A§5.1, A§6.3, A§7.3, A§12.4 |
| TI-21 | purge | §7; ESD row "purge" | Ullage vent/breathing gas and inert-gas blanket purge. Line drain-down after shutdown. ESD "purge" = drain/vent to the safe state. | ADAPTED | Vapour-space management is the purge analogue. | A§7.4, A§13.17 |
| TI-22 | off-gas | §7, §15 | Tank vent/breathing emissions: oil vapour or decomposition gases; salt-decomposition gases if overheated. Expected to be small. Quantify, or justify zero. | ADAPTED | Vents are the only gaseous outlet. | A§7.6, A§15.11 |
| TI-23 | wastewater | §7, §15 | No process water. A stream exists only if foundation/equipment cooling water, washdown or hydrotest water is inside the boundary. Otherwise report zero with justification. | ADAPTED-conditional | Molten-salt and oil systems are anhydrous. | A§7.5, A§15.10 |
| TI-24 | solid waste; solid residues | §7, §15 | Degraded, spilled or solidified medium; strainer residues; spent insulation; corrosion products. | ADAPTED | Maintenance/end-of-life solids. | A§7.7, A§15.14 |
| TI-25 | rejected product | §15 | Off-spec discharge (below T_min) diverted back to the cold tank; non-recoverable heel/dead-inventory energy. | ADAPTED | Energy analogue of rejects. | A§15.13 |
| TI-26 | solvent / catalyst (tariffs, utilities, OPEX) | §4, §15, §17 | None. "Consumables" stays APPLICABLE (inert gas, lubricants, medium make-up). | NOT APPLICABLE (proposed) | No solvent or catalyst is used. | A§4.32, A§15.8, A§17.4 |
| TI-27 | by-product credit; C_byproduct | §17 | Credit = 0, with justification written in the OPEX chapter. | NOT APPLICABLE (proposed) — but the A§17.11 justification requirement stays APPLICABLE | No saleable by-product. | A§17.11, A§17.12 |
| TI-28 | feedstock cost; C_feed | §17 | **User decision.** Value of charged heat: (a) zero, since the solar field is outside the boundary and its cost sits elsewhere; (b) levelised cost of collected solar heat; or (c) electricity cost if charged electrically. The initial medium inventory = CAPEX; make-up = consumable. | ADAPTED | Affects OPEX and levelised cost. See MD-46. | A§17.1 |
| TI-29 | cleaning/regeneration mode; cleaning access | §11, §14 | Maintenance drain-down/refill, freeze-recovery (thaw) and line flushing. "Regeneration" = restoring or replacing medium quality. Cleaning access = manways, inspection and drain points. | ADAPTED | Storage needs these instead of CIP. | A§11.5, A§14.6 |
| TI-30 | batch/shift report | §14 | Per-cycle (daily) and per-shift report: energy charged/discharged, losses, min/max temperatures, ΔP, pump hours, alarms. | ADAPTED | A cycle plays the role of a batch. | A§14.15 |
| TI-31 | lot identity | §14 | Charge/discharge cycle ID (date + cycle number), plus a medium inventory/batch ID for fill and make-up traceability. | ADAPTED | Traceability analogue. | A§14.26 |
| TI-32 | pH | §13 | None. Applies only to a cooling-water system, if one lies inside the boundary. | NOT APPLICABLE (proposed) | No aqueous process phase. | A§13.3 |
| TI-33 | conductivity | §13 | As TI-32. | NOT APPLICABLE (proposed) | No aqueous process phase. | A§13.4 |
| TI-34 | turbidity | §13 | None. | NOT APPLICABLE (proposed) | No aqueous process phase. | A§13.6 |
| TI-35 | DO (dissolved oxygen) | §13 | None. Blanket-gas O₂ is covered under TI-36. | NOT APPLICABLE (proposed) | No aqueous process phase. | A§13.7 |
| TI-36 | composition (measurement) | §13 | Periodic lab sampling of the medium via sample points, not an online analyser. Blanket-gas O₂ if an inert blanket is used. | ADAPTED | Medium quality changes slowly. | A§13.8 |
| TI-37 | current | §13 | Pump motor current; heat-tracing circuit current. | APPLICABLE | Used for equipment protection and tracing-failure detection. | A§13.9 |
| TI-38 | vibration | §13 | Pump vibration (long-shaft pumps especially). | APPLICABLE | Used for pump protection. | A§13.10 |
| TI-39 | gas detection | §13 | Flammable-vapour detection for thermal-oil systems; O₂-depletion monitoring if nitrogen blanketing is used. May be NOT APPLICABLE for an air-vented salt system. | ADAPTED-conditional | Depends on the P03 medium choice. | A§13.11 |
| TI-40 | differential pressure | §13 | Across strainers, HX, distributors and packed beds. | APPLICABLE | Central to the pressure-drop topic. | A§13.12 |
| TI-41 | throughput; design throughput | §1, §4, §11, §18 | Rated charge/discharge thermal power (MW_th) and the corresponding medium mass flow. | ADAPTED | Storage throughput is energy rate. | A§1.3, A§4.1, A§18.2 |
| TI-42 | feed composition; composition totals | §4, §6, §18 | Storage-medium composition (e.g., salt mass fractions summing to 1; oil grade) and blanket-gas composition. Sensitivity = property uncertainty due to composition. | ADAPTED | Mixtures need this. Validation checks Σx = 1. | A§4.3, A§5.20, A§6.1, A§18.3 |
| TI-43 | mixing/drive power | §11 | Drive power = pump/motor power. Mechanical mixing NOT APPLICABLE unless the chosen design adds tank mixers or eductors. | ADAPTED | Two-tank designs normally have no agitator. | A§11.10 |
| TI-44 | mixing irreversibility | §9 | Thermal mixing/stratification degradation: thermocline mixing zone, inlet-jet mixing, off-spec returns mixing into a tank. | ADAPTED | A real source of entropy generation in storage. | A§9.4 |
| TI-45 | chemical exergy | §10 | Medium is not consumed or converted, so the change in chemical exergy ≈ 0 (justify). Electrical exergy is APPLICABLE (pumps, tracing, heaters). | ADAPTED | Avoids a meaningless chemical-exergy calculation. | A§10.3 |
| TI-46 | Ex_in, Ex_fuel, Ex_product, Ex_waste (eq. A§5.5b) | §5 | Ex_in = exergy of inlet medium. Ex_fuel = exergy of charging heat/medium from the heat source + electrical work input. Ex_product = exergy delivered at the discharge interface. Ex_waste = exergy of heat losses + vented gas. | ADAPTED | Gives each template term a definite storage meaning. Accumulation issue: DR-07. | A§5.5b |
| TI-47a | heaters (duty table) | §8 | Start-up/immersion heaters, line/tank heat tracing. | ADAPTED | Needed for freeze protection and first fill. | A§8.8 |
| TI-47b | coolers (duty table) | §8 | Foundation/equipment cooling, if used. | ADAPTED-conditional | Hot-tank foundations often need cooling. To be confirmed in P07. | A§8.9 |
| TI-47c | condensers | §8 | None. | NOT APPLICABLE (proposed) | No condensing duty inside the boundary. A steam generator, if any, belongs to the user side. | A§8.10 |
| TI-47d | reboilers | §8 | None. | NOT APPLICABLE (proposed) | No distillation. | A§8.11 |
| TI-47e | dryers | §8 | None. | NOT APPLICABLE (proposed) | See TI-16a. | A§8.12 |
| TI-47f | reactors/stacks | §8 | None. | NOT APPLICABLE (proposed) | No reactor or fuel-cell/electrolyser stack. | A§8.13 |
| TI-48 | compressor | §11, §13 (PIC-101) | Inert-gas/instrument-air supply, or ullage-pressure management. NOT APPLICABLE for an atmospheric vented tank with no blanket. | ADAPTED-conditional | Depends on the vent/blanket concept (P03). | A§11.14, A§13.15 |
| TI-49 | ventilation | §11 | Hot-tank foundation air-cooling ducts; pump/electrical-room ventilation. | ADAPTED | Typical storage auxiliaries. | A§11.18 |
| TI-50 | waste-treatment equipment; treatment utilities | §11, §15 | Spill containment/bund; drain/recovery tank for the medium. No treatment plant expected. | ADAPTED | Containment replaces treatment. | A§11.19, A§15.9 |
| TI-51 | feed/ratio, quality and throughput loops | §11 | Charge-flow control (flow matched to available heat input to hold the hot-tank inlet temperature); discharge-temperature control (quality); discharge-power control (throughput). | ADAPTED | Same control functions, storage variables. | A§11.21, A§11.25, A§11.26 |
| TI-52 | §13 loop-table template wording | §13 table | **FIC-101** "hold/close feed" → stop charge flow / divert to cold tank. **TIC-101** "heating/cooling valve, loss cooling, cut heat" → charge-flow/attemperation or HX-bypass valve and heat tracing; loss of HX heat sink; stop charging / trip heaters. **PIC-101** "back-pressure valve/compressor" → ullage pressure via vent/blanket valves (atmospheric tank). **LIC-101** "interface/carryover" → inventory, overflow and pump dry-run ("interface" NOT APPLICABLE: single liquid phase). **ESD/SIS** "purge" → drain/vent. | ADAPTED | Tags kept as anchors. Real loop IDs come in P12 (DR-24). | A§13.13–A§13.17 |
| TI-53 | PFD "feed conditioning", "core process" | §12 | Feed conditioning = charge-interface conditioning/diversion, strainers, first-fill melting system. Core process = storage tank(s) + charge/discharge loops. | ADAPTED | Maps PFD blocks to storage. | A§12.1, A§12.2 |
| TI-54 | steam/hot water, fuel, cooling/refrigeration utilities and tariffs | §4, §15 | Quantified only if a design element uses them (fuel or steam start-up heater, cooling water for foundations). Otherwise reported as zero with justification. Refrigeration NOT APPLICABLE. | ADAPTED-conditional | Electricity is expected to be the dominant utility. | A§4.26, A§4.27, A§4.29, A§15.1, A§15.2, A§15.4 |
| TI-55 | packaging | §17 | None. | NOT APPLICABLE (proposed) | No packaged product. | A§17.8 |
| TI-56 | quality testing | §17 | Periodic medium sampling and lab analysis. NDT/inspection is costed under inspection (P§15.2). | ADAPTED | Recurring OPEX item. | A§17.7 |

## Summary
| Class (primary) | Term rows |
|---|---|
| APPLICABLE | 6 (TI-11, 17, 19, 37, 38, 40) |
| ADAPTED | 34 (includes TI-06, whose product/online parts are NOT APPLICABLE) |
| ADAPTED-conditional | 6 (TI-08, 23, 39, 47b, 48, 54) |
| NOT APPLICABLE (proposed) | 18 (TI-09, 10, 14, 16a–d, 26, 27, 32–35, 47c–f, 55) |
| **Total** | **64** |

The NOT APPLICABLE proposals (including TI-06's product-moisture and online-moisture parts) correspond to the RTM rows flagged "Proposed NOT APPLICABLE". All are kept, and all await your approval. The count is in `RTM.md`.

## Decisions requested
1. Approve or amend each NOT APPLICABLE proposal.
2. Confirm the core readings: **product** (TI-02), **quality** (TI-03), **yield** (TI-04), **residence time** (TI-18) and **lot identity** (TI-31).
3. Choose the **feedstock-cost** basis (TI-28: a / b / c).
4. Decide whether medium decomposition needs only a temperature limit or also a degradation-rate model (TI-12).
