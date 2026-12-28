# ENERGY-025 — Limitations Statement (P23 Rev B)

This is a **preliminary academic design and model**. It is **verified** (the code solves the stated equations and reproduces the frozen benchmarks, P22b). It is **not validated** as a whole against plant data, **not code-compliant** and **not certified** (SR-6). Read every result together with the limitations below.

*Rev B, 2026-11-25. Supersedes Rev A (P23a), which was written without the engine.*

## 1 Modelling simplifications

- **Storage model.**
  - The engine uses **two well-mixed zones per store plus a gas space** (EQ-T00, `+cycle/build.m`).
  - The registered thermocline PDE (EQ-T01/T02) and the multi-node stratified tank (EQ-T03) are **not implemented** (P22b-02).
  - The usable fraction f_use is therefore an **input**, not a result: Base 0.90, Alt-1 0.69, Alt-2 0.75. Base f_use is above the single published Heineken point (≈ 0.83).
  - Mixing exergy destruction is an add-on (EQ-E05).
- **Heat loss.**
  - The model is a steady surface model: conduction through the insulation, convection and radiation.
  - Heads are modelled as plane walls with one area (D22-11, OI-88).
  - Thermal bridges are a 10–15 % allowance.
  - Workmanship, moisture and ageing are not modelled.
  - **Applied to the Sandia tank (§3 of the Validation Report), the engine gives 28–41 % of the measured loss.**
- **Hydraulics.**
  - The model is 1-D steady Darcy–Weisbach: Colebrook for turbulent flow, Churchill for transitional flow (flagged), 64/Re for laminar flow. Fittings use 3-K values, and equipment terms scale with Q².
  - The layout, lengths and fittings are illustrative (A-086).
  - E-201 is rated with Kern and Gnielinski methods (±25 %), not Bell–Delaware or a vendor rating.
  - Ergun is applied to a bimodal bed outside its established range (OI-28).
  - The Alt-1/2 HX term is scaled by (μ/μ_ref)^0.2.
- **Coupling.** The E-201 ΔP ↔ cycle fixed point is now iterated to 100 Pa. Cases A–D converge after 2 passes, with changes of ≤ 0.02 Pa.
- **Mass closure for Alt-1/Alt-2.** The medium term is computed from boundary flows, not from an inventory state (P22b-08). Closure is a bookkeeping check for these cases.
- **Control.** The control model is a logic model on a first-order plant proxy. It contains no validated process dynamics.
- **Exergy.** The dead state is T0 = 25 °C, while heat loss leaves at T_amb = 27 °C. Chemical exergy is not applicable.

## 2 Data gaps

| Gap | Effect |
|---|---|
| No site, geotechnical or vendor data | Every layout, fitting, efficiency (η_p 0.60) and NPSH3 value is assumed |
| T66 viscosity from the manufacturer only. CoolProp's fit differs by up to 6.0 % but has the same origin. Aged-oil properties are unknown. | Alt-1/2 cold-restart margins |
| Quartzite and concrete properties are partly secondary sources | Alt-1/2 capacity |
| Insulation k(T) comes from one manufacturer's table. Fibreglass and calcium-silicate data are not held. | Heat loss; Sandia comparison uses a proxy |
| Allowable stress (SA-516 Gr 70) comes from secondary sources. ASME II-D was not accessed. | Thickness screening |
| India location factor dates from 2003, and the market calibration rests on one item | Cost ±3× on the dominant item |
| Published tank heat-loss data: one usable dataset (Sandia, SRC-06). Prieto et al. 2016 report 61–80 W/m², but the operating conditions were not accessed. | Heat-loss validation |
| No published pump-loop ΔP data for this layout | ΔP not validated |

## 3 Correlation ranges (SR-5)

Correlations are used inside their stated ranges, except:

- **Ergun** for the Alt-1 bed. Its validity for this bed is not established, and in Case B the bed ΔP is only 0.48 kPa.
- **Churchill in the transitional regime** at the Alt-1/2 cold restart (flagged in the run output).
- **The API 650 one-foot method** at 300 °C, which is outside its scope (DR-55). It is a scope gap, not a design check.
- **Convection correlations** for some surfaces, outside their Ra/Re range (flagged per surface).
- **EQ-V09 vacuum screening.** It uses a fixed end-state water density (999.9 kg/m³) and the T66 density at 27 °C (the table limit).

## 4 Mechanical and safety status

- **Vessel thicknesses** use ASME VIII-1 UG-27/UG-32 *forms* only, as screening checks (VERIFY). The code text was not accessed.
- **Not evaluated:**
  - fatigue (about 7,500 cycles);
  - nozzle loads;
  - seismic (IS 1893) and wind (IS 875) loads;
  - PWHT, toughness and hydrotest;
  - Alt-1 thermal ratcheting.
- **Relief devices** were not sized (OI-41).
- **Vacuum on cool-down (new in P23b, EQ-V09 screening).** If the N₂ supply is lost and the store cools to 2 °C closed:
  - Base reaches about 0.62 bar(a);
  - Alt-1 reaches about 0.16 bar(a).

  The vessels therefore need reliable N₂ make-up, vacuum relief or an external-pressure rating (OI-86). This is a screening result, not a design.
- **Safety screening.**
  - The hazard screening is not a HAZOP.
  - No SIL has been assigned.
  - The regulatory items are all VERIFY.
- **Control.** CT-09 now passes after the P23b fix. The IL-07 action change (HOLD plus user-backup signal) awaits user approval (OI-87).

## 5 Cost accuracy

- **Estimate class.** AACE Class 4 methodology (−30 %/+50 %). Class 5 ranges cannot be excluded.
- **Location factor.** LCOH changes by about 2.7× between the two location factors (Base 12.20 vs 4.47 INR/kWh_th).
- **M-1 bands.** See Validation_Report §4.1.
- **Packages and exclusions.** Lump-sum packages and unit rates are assumptions. Taxes, land and the heat-source plant are excluded.
- **Charged heat** is valued at zero, so the LCOH is a storage cost adder only.

## 6 Software, runtime and GUI

- **Engine.** Executed under GNU Octave 8.4.0 only. **MATLAB has never been run.**
- **GUI.** The `uifigure` GUI has never been rendered (GT-01 NOT RUN, OI-84). The GUI presenter logic passes 12/12 tests in Octave.
- **Figures.** Engine figure rendering fails under Octave; figures are drawn off-engine from the plot data (DR-101).
- **Sensitivity.** The PRCC convergence criterion is not met (OI-81), although the ranking is stable.
- **Code audit.** 11 equation bodies are located but not line-audited (P22b audit).

## 7 Needed for detailed design

1. Site and process data: user heat demand, return temperatures, layout and geotechnical data.
2. Vendor data: TK-101 and E-201 quotations and ratings, pump curves with efficiency and NPSH3, strainer ΔP, insulation system data including k(T).
3. Code design by a qualified engineer:
   - ASME VIII-1/IS 2825 vessels, **including external pressure/vacuum** and fatigue;
   - B31.1/B31.3 piping with stress analysis;
   - relief and vacuum-relief sizing (API 520/521, API 2000 for Alt-1);
   - an Indian Boiler Regulations applicability ruling.
4. A validated transient stratification and thermocline model, and **heat loss calibrated by measurement** (commissioning cool-down test).
5. HAZOP, LOPA/SIL assessment, an independent SIS design, and FAT/SAT of the PLC logic, including the revised IL-07.
6. A Class 3 cost estimate from quotations with a current India location factor.
7. A MATLAB run of the engine and GUI (GT-01 and the manual checklist).
