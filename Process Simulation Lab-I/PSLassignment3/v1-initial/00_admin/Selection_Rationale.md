# ENERGY-025 — Storage Technology & Medium Selection Rationale v0.1 (P03)

**Status:** DRAFT for the ⛔ P03 gate. Screening-level only; no equipment is sized.

**Reproducibility.** All numbers come from `03_calcs/independent_checks/P03_screening.py` (Python 3, CoolProp 8.0.0; seed 20261121). Its outputs are:
- `03_calcs/P03_property_screen.csv`
- `01_registers/Technology_Selection_Matrix.csv`
- `03_calcs/P03_robustness.csv`
- `03_calcs/P03_stress_tests.txt`

Every property value is `[SOURCED-PRELIMINARY]` (to verify in P05) or `[UNSOURCED-ESTIMATE]` where flagged.

## 0. Basis and decisions applied
- **No P02 gate decisions were given.** When asked, you said every such decision should rest on *industry-level real-world case studies and suitable applications*. That instruction is applied here in two ways:
  - a case-study table (section 1);
  - **maturity proven by real plants** as one of the two heaviest criteria (K16, weight 9).
- **Provisional working basis** (stated, not approved):
  - application (a) industrial process heat;
  - scale DB-2 (2 MW_th × 8 h = 16 MWh_th);
  - site Jodhpur;
  - T_min = 180 °C delivered; T_ret = 140 °C; ΔT_app = 10 K;
  - heat source = concentrating collectors (trough/LFR) with a liquid HTF, ≤400 °C [SP-02].
- P01/P02 proposals remain **provisional** (not accepted).

## 1. Real-world case studies used as evidence

| Case | Configuration / medium | Key facts (screening) | Relevance to this project | Ref |
|---|---|---|---|---|
| **Heineken brewery, Seville (2023)** — Europe's largest solar *process-heat* plant | Parabolic trough, pressurised-water HTF; **eight stratified pressurised steel tanks, ~800 m³** | 30 MW_th; storage 68 MWh_th; field water 120–210 °C at 25 bar; plant hot-water grid 160 °C / 9.5 bar; water chosen to avoid synthetic-oil risks. | Closest industrial analogue to DB-2 process heat. **Our cross-check:** 800 m³ heated from 120 to 210 °C at 25 bar holds 82.3 MWh_th in theory (CoolProp), so the reported 68 MWh implies ~83 % usable | SP-16 |
| **SEGS I (1985)** | Two-tank direct mineral oil (Caloria) | 120 MWh_th, 3 h; ~175–295 °C; atmospheric tanks. Later trough plants dropped oil storage because hotter oils need pressurised tanks | Analogue for C3 (two-tank oil) | SP-17 |
| **Solar One (1982–88)** | Single-tank **oil–rock thermocline** | 182 MWh_th; 218–302 °C; 6,170 t rock + sand and 906 m³ Caloria; tank 13.3 m tall × 18.2 m dia. Lessons-learned report records a hot-oil explosion event | Analogue for C5 | SP-18 |
| **Sandia thermocline pilot** | Molten salt + quartzite/sand | 2.3 MWh pilot. Dual-media tank ≈ 2/3 the cost of two-tank salt; risk of wall thermal ratcheting | Analogue for C6; risk R-04 | SP-21 |
| **Archimede, Priolo (2010)** | Two-tank **direct** Solar Salt; salt in the trough field | 4.7 MW; 290 → 550 °C; 8 h, 100 MWh_th; 1,580 t salt | Analogue for C1, which fails K2 here | SP-22 |
| **Andasol (2008–09)** | Two-tank **indirect** (oil field + Solar Salt) | 7.5 h, 1,010 MWh_th; 292/384 °C | Analogue for C2 | SP-13 |
| **EnergyNest ThermalBattery** | Concrete with embedded tube HX, thermal-oil/steam HTF | 1 MWh pilot at Masdar (2015); 4–5 MWh at Yara (charged 380 °C / discharged 310 °C, since 2022–23); 30 MWh at Peter Greven; a CST-coupled demonstration at Avery Dennison with Azteq | Analogue for C7; commercial in industry | SP-20 |
| **DLR latent-heat storage** | Nitrate PCM (NaNO₃ 306 °C; KNO₃–NaNO₃ 222 °C), finned tubes | NaNO₃ module ran 172 cycles without degradation. A finned-tube rig reached ~110 kWh/m³. MW-scale latent unit reported for industrial steam | Analogue for C9 | SP-23 |
| **India One, Abu Road, Rajasthan (2017)** | Distributed **cast-iron receiver storage** on 770 Scheffler dishes | 1 MW_e, 16 h, ≈1 lakh kWh_th; iron to 450 °C; direct superheated steam | Indian solid-media precedent. Storage is integrated into the receivers (outside our boundary), so it is listed as C11 and excluded under K2 | SP-24 |
| **Tata Steel / Kraftblock, Jamshedpur** | Solid "stone-like" storage, waste-heat charged | 20 MWh, ≤1.8 MW discharge, ≤500 °C | Indian industrial TES scale reference (DB-2) | SP-11 |

## 2. Candidates (instruction 1) and kill criteria (instruction 4)

| Kill criterion | Test |
|---|---|
| **K1** Temperature window | The medium can hold T_hot ≥ T_min + ΔT_app (190 °C) with ≥50 K usable ΔT, and its lowest allowed temperature (freeze point + ~50 K) stays below the source limit |
| **K2** Heat-source compatibility | Must work with a liquid-HTF trough/LFR field at ≤400 °C (MNRE ranges for Indian process-heat CST [SP-02]) |
| **K3** Discharge-HX freezing | If the medium solidifies above T_ret (140 °C), a direct medium-to-user HX-D would freeze. The option survives only with an intermediate loop, which is penalised in the matrix |
| **K4** Hazard | Unmitigable hazard (none found; oil fire and stored pressure are both mitigable by standard practice) |
| **K5** Maturity | No demonstration at ≥100 kWh scale |

| Option | Description | Outcome |
|---|---|---|
| C1 | Two-tank direct Solar Salt, salt in the field (290–550 °C) | **KILLED — K2** (needs a 550 °C salt trough field; process-heat CST is ≤400 °C), plus K3 |
| C2 | Two-tank indirect: oil field + Solar Salt 290–385 °C | Pass **with intermediate loop** (K3: salt solidifies at 223–238 °C [SP-09] vs T_ret 140 °C). VP-1 field at ~393 °C needs >9.6 bar to stay liquid (CoolProp) |
| C3 | Two-tank direct Therminol 66, 160–300 °C | Pass |
| C4 | Two-tank direct HITEC, 200–390 °C | Pass **with intermediate loop** (m.p. 142 °C ≈ T_ret) |
| C5 | Thermocline: T66 + quartzite/sand, 160–300 °C | Pass |
| C6 | Thermocline: HITEC + quartzite, 200–390 °C | Pass with intermediate loop |
| C7 | Concrete + embedded tubes, T66 HTF, 160–300 °C | Pass |
| C8 | Pressurised-water stratified tanks, 150–210 °C, ~25 bar | Pass |
| C9 | Nitrate PCM, finned tubes | Pass (K5 met: MW-scale demonstration reported) |
| C10 | Rock bed with air HTF | **KILLED — K2** (needs an air receiver/tower) |
| C11 | Receiver-integrated cast-iron storage (India One) | **KILLED — K2/boundary** (storage sits inside the receiver, outside the storage boundary) |

That leaves 8 survivors. Together with the 3 killed options, 11 configurations were evaluated (≥5 required).

## 3. Screening properties (instruction 2)

Values from `P03_property_screen.csv`. Windows are those fixed for each option. e_vessel = medium energy density × vessel factor (two-tank 0.5, because each tank holds the full inventory; single tank 1.0; concrete 0.9).

| Option | Medium | Window °C | ρ cold/hot kg/m³ | c̄_p J/(kg·K) | μ cold/hot mPa·s | k W/(m·K) | e_vessel kWh/m³ | Source / flag |
|---|---|---|---|---|---|---|---|---|
| C8 | Water @25 bar | 150–210 | 918 / 853 | 4,407 | 0.183 / 0.128 | 0.67 | 65.0 | CoolProp IAPWS-95 (computed); p_sat(210 °C) = 19.1 bar |
| C3 | Therminol 66 | 160–300 | 914 / 808 | 2,306 | 1.26 / 0.42 | 0.10 | 38.6 | CoolProp INCOMP::T66. Max bulk 345 °C, b.p. 359 °C, flash (COC) 184 °C [SP-19] |
| C5 | T66 + quartzite (ε = 0.30) | 160–300 | bed | mix | 1.26 / 0.42 (oil) | oil 0.10 / rock ~3 | 87.8 | Rock and porosity **[UNSOURCED-ESTIMATE]** |
| C7 | Concrete | 160–300 | 2,250 | 950 | (HTF) | 1.2 | 74.8 | DLR/Züblin concrete tested at 300–400 °C [SP-25]; values **[UNSOURCED-ESTIMATE]** |
| C2 | Solar Salt | 290–385 | 1,906 / 1,845 | 1,501 | 3.50 / 1.91 | 0.51 | 37.1 | Zavoico SAND2001-2100 correlations [SP-26] (verify P05) |
| C4 | HITEC | 200–390 | 1,940 / 1,817 | 1,424 | n/a / 2.0 | 0.61 | 70.6 | SG 1.94 @ 200 °C, 1.81 @ 400 °C; k 0.605; c_p 0.34 kcal/(kg·K) [SP-27] |
| C6 | HITEC + quartzite | 200–390 | bed | mix | — / 2.0 | — | 130.0 | Rock **[UNSOURCED-ESTIMATE]** |
| C9 | Nitrate PCM | latent ~222 or 306 | — | latent | (HTF) | ~0.5 | 110 (system) | 110 kWh/m³ system-level rig [SP-23]; eutectic latent heat → P05 |

Other sourced properties:
- HITEC: limit ≈454 °C in air and ≤538 °C in a closed system [SP-27].
- Solar Salt: usable 290–565 °C; solidifies 223–238 °C [SP-09].
- Volumetric heat capacity: Solar Salt ≈2.49 vs VP-1 ≈1.87 MJ/(m³·K) [SP-28].
- Media cost: salt ~$800/t vs sand/rock ~$70/t (1999-era USD, indicative only) [SP-21].
- Frenell direct-salt storage: €15–25/kWh_th [SP-29].
- Thermal-oil price not found → P05.

## 4. Weighted decision matrix (instructions 3–4)

**Scoring.** Each option gets 1 (poor) to 5 (best) per criterion. Total = Σ(weight × score)/5, giving 0–100.
- K02 (energy density) is computed from e_vessel: <40 → 1; 40–60 → 2; 60–80 → 3; 80–110 → 4; ≥110 → 5.
- All other scores are documented judgements against the case studies and properties above.

**Weights (sum 100).** Rationale:
- **Safety (9) and maturity (9)** are highest: your instruction to rely on real-world precedents, plus the industrial-site context.
- **Temperature fit (8)** and **freeze risk (7)** follow: they decided the kill criteria and dominate process-heat practicality.
- **Pressure (6), ΔP/pumping (6) and vessel volume/configuration (6)** are the project's central topics.
- Cost 7; complexity 6; energy density 6; stability 5; HT performance 5; corrosion 4; heat loss 4; data 4; c_p 3; ρ/μ 3; k 2.

| ID | Criterion | W | C2 | C3 | C4 | C5 | C6 | C7 | **C8** | C9 |
|---|---|---|---|---|---|---|---|---|---|---|
| K01 | Temperature window / exergy match | 8 | 2 | 5 | 3 | 5 | 3 | 4 | 4 | 4 |
| K02 | Energy density (computed) | 6 | 1 | 1 | 3 | 4 | 5 | 3 | 3 | 5 |
| K03 | Specific / latent heat | 3 | 2 | 4 | 2 | 3 | 2 | 1 | 5 | 5 |
| K04 | ρ & μ (pumping) | 3 | 3 | 4 | 3 | 4 | 3 | 3 | 5 | 3 |
| K05 | Thermal conductivity | 2 | 4 | 2 | 4 | 3 | 4 | 3 | 4 | 1 |
| K06 | Vessel operating pressure | 6 | 5 | 4 | 5 | 4 | 5 | 5 | **1** | 4 |
| K07 | Stability / degradation | 5 | 5 | 3 | 4 | 3 | 4 | 4 | 5 | 4 |
| K08 | Corrosion / MOC | 4 | 4 | 5 | 4 | 5 | 4 | 5 | 3 | 3 |
| K09 | Freeze risk | 7 | 1 | 5 | 2 | 5 | 2 | 5 | 5 | 4 |
| K10 | ΔP / pumping power | 6 | 2 | 4 | 2 | 3 | 2 | 2 | 5 | 3 |
| K11 | Heat-transfer performance | 5 | 3 | 3 | 3 | 3 | 3 | 2 | 5 | 2 |
| K12 | Vessel volume & configuration | 6 | 1 | 2 | 3 | 4 | 4 | 3 | 2 | 4 |
| K13 | Heat loss | 4 | 2 | 4 | 3 | 4 | 3 | 4 | 5 | 4 |
| K14 | Safety | 9 | 2 | 2 | 3 | 3 | 3 | 4 | 3 | 3 |
| K15 | Operational complexity | 6 | 1 | 4 | 2 | 3 | 1 | 3 | 4 | 2 |
| K16 | Maturity (real plants) | 9 | 5 | 3 | 3 | 3 | 2 | 4 | 5 | 2 |
| K17 | Data availability | 4 | 5 | 5 | 4 | 4 | 3 | 3 | 5 | 2 |
| K18 | CAPEX / OPEX (screening) | 7 | 2 | 1 | 3 | 4 | 4 | 3 | 3 | 2 |
| | **Total (0–100)** | 100 | 53.4 | 66.2 | 61.0 | **74.8** | 62.2 | **70.4** | **78.0** | 63.8 |
| | **Rank** | | 8 | 4 | 7 | **2** | 6 | **3** | **1** | 5 |

**Key score justifications (abridged — full rows in the CSV):**
- **C8, pressurised water.**
  - Pressure scores 1: p_sat is 19.1 bar(a) at 210 °C, so these are true pressure vessels.
  - Maturity scores 5: Heineken (68 MWh, 2023) is a direct industrial analogue, and steam/pressurised-water accumulators are standard industrial practice.
  - Safety scores 3: no fire load, but large stored pressure energy and flash-steam burn risk.
  - Water has the best c_p, viscosity and HX performance, and no freezing at the design ambient.
- **C5, oil–rock thermocline.** One tank and cheap filler. It operates above the oil's flash point (fire risk, as at Solar One) and needs bed ΔP and stratification management. Ratcheting risk is in the risk register.
- **C7, concrete.** Commercial in industry (EnergyNest), with a small oil inventory, so safety scores 4. HT performance and ΔP score 2: conduction-limited discharge, and long small-bore tube registers.
- **C3, two-tank oil.** Familiar Indian thermic-fluid practice, but the worst energy density (two tanks full of oil) and the highest medium cost. SEGS I-style oil storage was not repeated commercially.
- **C2, C4, C6 (salts).** Each needs an intermediate loop for the 140 °C user return (K3). That hurts complexity, ΔP and cost, and C2 also needs a ~393 °C pressurised oil field.

## 5. Robustness (instruction 4)

| Test | Result |
|---|---|
| One-at-a-time ±25 % on each of the 18 weights (36 cases, renormalised) | Ranking of the top 3 (C8 > C5 > C7) **unchanged in 36/36 cases** |
| Equal weights | C8 (80.0) > C5 (74.4) > **C3 = C7 (67.8, tie)** > … — rank 3 becomes a tie |
| Monte Carlo: all weights × U[0.75, 1.25] simultaneously, N = 10,000, seed 20261121 | P(C8 rank 1) = **99.9 %**; P(C8, C5, C7 in top 3) = **100 %** each; P(top-3 order identical) = 99.9 % |
| **Score stress tests** (judgement inputs, `P03_stress_tests.txt`) | No Heineken maturity credit for C8 (K16 = 3): **C5 74.8 > C8 74.4**. Pessimistic C8 safety/cost/complexity/vessel: **C5 74.8 > C8 72.4**. Pessimistic C5 (safety 2, stability 2): C8 still first. In **every** stress test the top-3 set stays {C8, C5, C7} |

**Interpretation (honest).**
- The **weights are not decisive**. The **choice between C8 and C5 for base case turns on two judgements**:
  - how much credit the Heineken precedent earns;
  - how heavily the pressure-vessel safety and cost penalty is weighed.
- The **set of three** is robust.
- **C3 is the runner-up for Alt-2**: it ties C7 under equal weights.

## 6. Concepts for the surviving options (instruction 5)

| Option | Tank arrangement | Pump type | HX-D type | Freeze protection | Ullage / vent |
|---|---|---|---|---|---|
| **C8 (BASE)** | 2–4 vertical cylindrical **pressure vessels** in parallel, internal stratification diffusers (count/size in P07) | Horizontal centrifugal hot-water pumps below the tank outlet; NPSH governed by subcooling | Plate or shell-and-tube water/water (or kettle steam generator if the user needs steam) | Not needed at ≥2 °C ambient; drain idle lines | N₂ cushion or steam pad keeps pressure above p_sat; safety valves; no free surface open to air |
| **C5 (ALT-1)** | One vertical flat-bottom near-atmospheric tank, top/bottom distributors, quartzite/sand bed; optional internal insulation against ratcheting | Thermic-fluid centrifugal (in-tank vertical or horizontal) | Shell-and-tube oil/water | Not needed (T66 pumpable to −3 °C) | N₂ blanket; breather with vent condenser; oil-mist and fire protection |
| **C7 (ALT-2)** | Stacked concrete modules with embedded steel tube registers in an insulated enclosure | Thermic-fluid centrifugal | Shell-and-tube oil/water | Not needed | HTF expansion vessel with N₂; enclosure vent |
| C3 | Two vertical flat-bottom near-atmospheric tanks | Thermic-fluid centrifugal | Oil/water S&T | Not needed | N₂ blanket |
| C2 | Two flat-bottom salt tanks + oil/salt HX + water intermediate loop | Vertical long-shaft submerged salt pumps | Salt/water via intermediate loop | Heat tracing + immersion heaters, drain-back | Air or dry-air ullage, vents |
| C4 / C6 | As C2/C5 with HITEC | Long-shaft submerged | Via intermediate loop | Tracing (m.p. 142 °C) | N₂ blanket (nitrite oxidation) |
| C9 | Shell with finned tube bundle, PCM in shell | HTF or water/steam pumps | Integral (tubes are the HX) | PCM solidifies by design; HTF no freeze issue | Atmospheric shell, inert cover |

## 7. Selection (instruction 6)

All three use the same boundary (S-101 → S-302), the same KPI definitions (`KPI_Definitions.md`), DB-2 scale and the same T_min/T_ret.

| | **BASE: C8 — pressurised-water stratified storage** | **ALT-1: C5 — oil–rock thermocline** | **ALT-2: C7 — concrete solid media, oil HTF** |
|---|---|---|---|
| Why | Highest score (78.0); the nearest real industrial analogue (Heineken 2023); no fire load; best hydraulics; no freezing | Robust #2 (74.8); single near-atmospheric tank; cheap filler; packed-bed ΔP makes the project's pressure-drop topic richer | Robust #3; commercial industrial deployments; small fluid inventory |
| T_hot / T_cold | **210 / 150 °C** (ΔT 60 K) | **300 / 160 °C** (ΔT 140 K) | **300 / 160 °C** HTF (effective solid ΔT smaller) |
| Vessel pressure class | **Pressurised** (p_sat 19.1 bar(a); design ≈25 bar(g) placeholder) | Near-atmospheric + N₂ | Atmospheric solid store; tubes at oil-loop pressure |
| Differs from base in | — | Technology, medium, pressure class, configuration | Technology (solid, indirect), configuration |

**Engineering consequence.** The base case makes the **storage vessel a genuine pressure vessel** (P§6.4) and makes **NPSH/flash margins** central to the pressure-drop work (P§6.5–6.6). Alt-1 brings **Ergun packed-bed ΔP** and atmospheric tank design. The project's two central topics are therefore exercised in different ways across the cases.

## 8. Limitations
- Scores are screening judgements; five property groups are unsourced estimates (rock, porosity, concrete, PCM latent heat, oil price).
- Case-study facts come from search results/abstracts. Primary documents are to be opened in P05.
- The result depends on T_ret = 140 °C. If the user's return is ≥250 °C, salt options must be re-screened (R-10).
- Re-run `P03_screening.py` after P05 data verification.

## 9. New preliminary sources (P03; verify in P05)

| ID | Source |
|---|---|
| SP-16 | DLR "Practical example: Heineken in Seville"; IEA SHC Task 64 news (2023-11-08); pv magazine (2023-10-03); Azteq REX slides (ATEE, 2025-10-07) |
| SP-17 | NREL TroughNet "Parabolic Trough Thermal Energy Storage Technology" (archived); Herrmann, Kelly, Price, *Energy* 29 (2004) 883–893 |
| SP-18 | Pacheco et al. (2002) ASME J. Sol. Energy Eng. (via Scribd); Kolb, SAND90-3142C; EBSCO research starter (Solar One) |
| SP-19 | Eastman Therminol 66 technical bulletin TF8695 |
| SP-20 | ENERGYNEST project pages; Solarthermalworld (2023 systems); CORDIS project 859232 |
| SP-21 | Sandia OSTI 761869 (thermocline cost); SAND2004-3207; Purdue CTRC thermocline studies (ratcheting) |
| SP-22 | SolarPACES/NREL Archimede project page |
| SP-23 | DLR core.ac.uk 11137799 (NaNO₃ 306 °C, 172 cycles); TU Wien thesis (110 kWh/m³); Johnson dissertation (MW-scale) |
| SP-24 | india-one.net; atmosfair project page; Yale FORE summary |
| SP-25 | Laing et al. 2008, DLR concrete storage (elib.dlr.de 57976) |
| SP-26 | Zavoico, SAND2001-2100 (correlations; cited via MathWorks XSolarSalt description) |
| SP-27 | PMC9926164 Table 2 (HITEC properties); Coastal Chemical HITEC brochure (via Scribd) |
| SP-28 | Solar Energy 108 (2014) 390–402, packed-bed vs structured thermocline |
| SP-29 | Solarthermalworld (2018) — Frenell direct molten-salt storage €15–25/kWh_th |
