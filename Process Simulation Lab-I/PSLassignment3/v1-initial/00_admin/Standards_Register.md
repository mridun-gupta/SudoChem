# ENERGY-025 — Standards and Regulations Register (P05, v0.1)

**Status of every row: VERIFY.** These are scope screens from opened text, summaries or snippets. They are not compliance claims (SR-6). Each row needs professional or authority confirmation before any design is treated as code-based.

Case conditions screened:

| Case | Configuration | Hot T | Pressure |
|---|---|---|---|
| Base (C8) | Pressurised water | 210 °C | design ≈25 bar(g) placeholder; p_sat 19.08 bar(a) |
| Alt-1 (C5) | Therminol 66 + quartzite thermocline | 300 °C | near-atmospheric, N₂ blanket; T66 p_v ≈31 kPa |
| Alt-2 (C7) | Concrete + T66 HTF | 300 °C | atmospheric solid store; tube register and oil buffer tank pressurised by pump head |

## 1. Codes and standards

| ID | Standard | Issuer | Edition seen | Scope (T/P limits) | Base | Alt-1 | Alt-2 | Scope gap | Source |
|---|---|---|---|---|---|---|---|---|---|
| ST-01 | API 650 | API | 12th ed. errata/addenda (current edition NOT ACCESSED) | Near-atmospheric welded tanks; Annex F ≤18 kPa internal pressure; **Annex M: >93 °C to ≤260 °C** | Not applicable (pressure) | **300 °C outside Annex M** | Oil buffer tank: **outside** | **YES (DR-55)**. Historical precedent: the Sandia 2.3 MWh salt tank was built to API 650 App. J at ≈390 °C (SRC-06). That does not extend the current scope | SRC-20 |
| ST-02 | API 620 | API | 12th ed. scope text (secondary) | Metal T ≤250 °F (121 °C); vapour space ≤15 psig | Not applicable | **Outside** (T) | **Outside** (T) | YES | SRC-27 |
| ST-03 | IS 803 | BIS | NOT ACCESSED | Vertical mild-steel oil storage tanks | — | Temperature limit unknown | Unknown | Unknown → VERIFY | — |
| ST-04 | ASME BPVC Sec. VIII Div. 1 | ASME | NOT ACCESSED | Unfired pressure vessels (generally >15 psig) | **Candidate route** | Possible route for 300 °C tank at low pressure (DR-55 option b) | Tube headers/registers | Allowables needed (OI-21) | secondary |
| ST-05 | ASME BPVC Sec. II Part D | ASME | NOT ACCESSED | Allowable stresses vs temperature | Needed | Needed | Needed | **Data gap (OI-21)** | — |
| ST-06 | IS 2825 | BIS | NOT ACCESSED | Unfired pressure vessels (Indian) | Candidate Indian route | — | — | Edition and status to verify | — |
| ST-07 | ASME B31.3 / B31.1 | ASME | NOT ACCESSED | Process / power piping | Applicable (B31.1 only if inside a boiler boundary) | Applicable | Applicable | — | — |
| ST-08 | ASME B36.10M / B36.19M | ASME | NOT ACCESSED | Pipe dimensions (CS / SS) | Applicable | Applicable | Applicable | Dimension tables needed in P09 | — |
| ST-09 | ASTM C680; IS 14164 | ASTM; BIS | NOT ACCESSED | Insulation heat-loss calculation method; industrial insulation practice | Applicable | Applicable | Applicable | Method to be cited in P08 | — |

## 2. Indian statutory screens (definitions only; written determinations required)

| ID | Instrument | Provision seen | Base | Alt-1 / Alt-2 | Action |
|---|---|---|---|---|---|
| RG-01 | Boilers Act 2025 (Act 12 of 2025; Indian Boilers Regulations saved) | s.2(c): "boiler" = pressure vessel in which **steam is generated** for use external to itself; exclusions include water heated below 100 °C; the State may exempt hot-water-supply boilers | A subcooled hot-water store with no steam generation **appears outside**. Any flash/steam generator on the user side may be inside | Not applicable | Written determination from the Chief Inspector of Boilers, Rajasthan (OI-12) |
| RG-02 | Petroleum Act 1934, s.11; Petroleum Rules 2002 | Chapter II does not apply to petroleum with flash point ≥93 °C | n/a | T66 (flash 170–184 °C) **appears exempt** from Ch. II licensing; whether a synthetic terphenyl counts as "petroleum" needs confirmation | PESO confirmation |
| RG-03 | SMPV(U) Rules 2016 | "Pressure vessel" = compressed-gas container >1000 L; excludes vessels in which liquid is heated, heat exchangers, and liquid under an inert-gas blanket | Water store appears outside **unless gas-cushion pressurised** (DBP-43 option). A separate N₂ cushion vessel >1000 L would be inside | N₂-blanketed tank appears outside; a bulk N₂ receiver >1000 L would be inside | PESO confirmation; affects the DBP-43 pressurisation choice (DR-57) |
| RG-04 | Factories Act 1948 s.31 / Rajasthan Factories Rules; OSH Code 2020 | Pressure-plant safety, examination and testing | Applicable | Probably applicable | Verify OSH Code commencement and rules |
| RG-05 | CEA (Measures relating to Safety and Electric Supply) Regs 2023 | Electrical installations | Pumps | Pumps, heat tracing | VERIFY |
| RG-06 | CPCB/RSPCB CTE/CTO; HOWM Rules 2016 | Consents; used/spent oil as hazardous waste | Minor (blowdown water) | Spent T66 disposal | VERIFY in P13 |
| RG-07 | MNRE CST scheme | Support for CST industrial heat | Possible | Possible | VERIFY (SP-01/02/12 not accessed) |

## 3. Consequences for P07 (vessel design)

1. **Base:** pressure-vessel route (ASME VIII-1 / IS 2825), with thickness calculations kept parametric until allowable stresses are obtained (OI-21, A-047). Keep vessel internal pressure (design ≈25 bar(g); operating ≥ p_sat + subcooling margin) separate from line ΔP. Heineken operates at 210 °C to stay within PN40 (SRC-16).
2. **Alt-1 / Alt-2:** no API tank standard covers 300 °C. Options (OI-26, user decision):
   - (a) lower T_hot to ≤260 °C so API 650 Annex M applies. This costs capacity: ΔT falls from 140 K to 100 K.
   - (b) design to ASME VIII-1 rules at near-atmospheric design pressure, for academic screening only.
   - (c) keep 300 °C and state "no applicable tank standard; project-specific basis required".
3. **T66 vapour pressure ≈31 kPa at 300 °C.** The blanket/vent design must address vapour losses and flammable mixtures in the ullage.
