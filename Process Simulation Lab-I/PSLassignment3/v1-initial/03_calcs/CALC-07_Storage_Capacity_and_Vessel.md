# CALC-07 — Storage Capacity, Inventory, Vessel Geometry and Pressure Classification

**Status:** DRAFT manual calculation package (P07), 2026-11-21. Computed with `03_calcs/calc07_engine.py` (Python 3.13, CoolProp 8.0.0), which prints every substitution in place of handwriting. The independent re-calculation is in `03_calcs/independent_checks/CALC07_independent.py`.
**Label:** PRELIMINARY ACADEMIC CHECK — NOT CODE-COMPLIANT DESIGN. No vessel here is "designed to" any code (SR-6). Code formula forms are used only as screening checks, with VERIFY status.

**Gate note:** The P06 decisions were not returned with this prompt. The P06 defaults (G6-1…G6-8) and DR-55 option (b) are applied provisionally.

**Common basis:** E_dis = Q̇_dis·τ_dis = 2.0 MW_th × 8 h = 16.00 MWh_th delivered at S-302. The process-side return/supply temperatures are 140/180 °C (DBP-10/11), with a 10 K minimum approach in HX-D (DBP-12).

## 1 BASE (C8) — pressurised-water stratified vessels, 150 → 210 °C

**CB.1 Required energy (nominal vs usable)**

| Step | Content |
|---|---|
| 1 Objective | Required nominal stored energy E_nom and usable energy E_use |
| 2 Design basis | Q̇_dis = 2.0 MW_th (DBP-03), τ_dis = 8 h (DBP-04), allowable loss 2 %/day of E_nom (DBP-24), design hold 16 h (DBP-18) |
| 3 Equations | E_dis = Q̇_dis·τ_dis (delivered at S-302); E_nom = E_dis / [η_dis (f_use − f_hold)]; E_use = f_use·E_nom (EQ-S06); f_hold = f_loss,day·τ_hold/24 h |
| 4 Variables | η_dis: discharge-path thermal efficiency (storage outlet → S-302); f_use: usable fraction of nominal capacity; f_hold: fraction of E_nom lost during the design hold |
| 5 Units | J (reported in MWh_th; 1 MWh = 3.6×10⁹ J) |
| 6 Assumptions | η_dis = 0.98 (A-049, assumed; P08/P09 compute piping loss); f_use = 0.9 (A-051: multi-vessel stratified water store, ASSUMED 0.90, range 0.80–0.95; computed by the L2 node model in P08); hold loss taken at the allowable limit (conservative until P08) |
| 7 Sources | DBP-03/04/18/24; A-049; f_use source as stated |
| 8 Substitution | E_dis = 2.0×10⁶ W × 28 800 s = 57.6 GJ = 16.00 MWh; f_hold = 0.02 × 16/24 = 0.01333; E_nom = 16.00 / [0.98 × (0.9 − 0.01333)] |
| 9 Intermediate | η_dis(f_use − f_hold) = 0.86893 |
| 10 Result | **E_nom = 18.41 MWh_th; E_use = f_use·E_nom = 16.57 MWh_th; usable after hold = 16.33 MWh_th; delivered = 16.00 MWh_th** |
| 11 Dimensional check | MWh / (– × –) = MWh ✓ |
| 12 Interpretation | Nominal capacity exceeds delivered energy by 15.1 % because of the unusable stratification/thermocline zone, hold loss and discharge-path loss |
| 13 Reasonableness | Ratio E_nom/E_dis is compared across the three cases in §4. No external benchmark for this ratio is claimed; the f_use values carry the uncertainty (P15) |
| 14 Uncertainty | f_use dominates (U-27); η_dis and f_hold resolved in P08 |
| 15 Independent check | `independent_checks/CALC07_independent.py` (results in §5 of this file) |

**CB.2 Storage-medium mass: integral vs constant cₚ**

| Step | Content |
|---|---|
| 1 Objective | Active water mass M_act that stores E_nom between T_cold and T_hot |
| 2 Basis | T_cold = 150 °C, T_hot = 210 °C (DBP-13/14); ullage pressure p_op = p_sat(T_hot + ΔT_sub), ΔT_sub = 10 K (A-053) |
| 3 Equations | EQ-S01: E_nom = M ∫cₚ dT = M [h(T_hot,p) − h(T_cold,p)] (IAPWS-95); EQ-S02: E ≈ M c̄ₚ ΔT |
| 4 Variables | h: specific enthalpy at (T, p_op); c̄ₚ = cₚ(T_mean) |
| 5 Units | J/kg, kg |
| 6 Assumptions | Single-phase compressed liquid (EQ-V06 check below); pressure variation along the height has no effect on h at this precision (<0.1 %) |
| 7 Sources | PR-W01 (IAPWS-95 via CoolProp; NIST agreement ≤0.004 %, P05) |
| 8 Substitution | p_op = p_sat(220 °C) = 23.196 bar(a); h(210 °C) = 897.77 kJ/kg; h(150 °C) = 633.32 kJ/kg |
| 9 Intermediate | Δh = 264.45 kJ/kg; c̄ₚ(180 °C) = 4,399.1 J/kg·K → c̄ₚΔT = 263.94 kJ/kg; cₚ(150 °C)·ΔT = 258.07 kJ/kg |
| 10 Result | **M_act = 66,288,169,403 J / 264,453 J/kg = 250.7 t** (integral). Constant cₚ at T_mean: 251.1 t (Δ = 0.19 %); constant cₚ at T_cold: 256.9 t (Δ = 2.47 %) |
| 11 Dimensional | J ÷ J/kg = kg ✓ |
| 12 Interpretation | cₚ rises 5.7 % over the window, but cₚ(T) is nearly linear, so the mid-point value reproduces the integral closely (EQ-S03 bound). Using cₚ at the cold end would oversize by 2.5 % |
| 13 Reasonableness | Volumetric capacity ≈ ρ_c·Δh = 0.0674 MWh/m³ = 67.4 kWh/m³. Heineken: 68.8 MWh / 814 m³ = 84.5 kWh/m³ over a wider ΔT (lower bound not confirmed, DR-56). Consistent in magnitude |
| 14 Uncertainty | Property uncertainty <0.1 %; dominated by f_use |
| 15 Check | Independent script integrates cₚ numerically (Simpson, 200 panels) |

**CB.3 Non-usable inventory**

| Item | Value | Basis |
|---|---|---|
| Active (swing) mass M_act | 250.7 t | CB.2 |
| Design margin (5 % of M_act) | 12.5 t | A-050 (assumed) |
| Diffuser dead zones (above top / below bottom diffuser) = 5 % of vessel water | 13.9 t | A-052 (assumed; set by diffuser elevations in P11) |
| Heel for pump submergence/vortex | 0 t (separate item not needed) | Vessels run liquid-full under a gas cushion. Suction is from the bottom diffuser and always submerged; NPSH is handled in P09 |
| Water in vessels M_ves = (M_act + margin)/(1 − 0.05) | **277.0 t** | |
| External loop (piping + HX-D shell side) ≈ 3.0 m³ at T_cold | 2.8 t | A-054, placeholder until the P09 line list / P11 HX |
| **Total water inventory** | **279.8 t** | |

**CB.4 Volumes, thermal expansion and fill fractions**

| Step | Content |
|---|---|
| 1 Objective | Working, expansion and gross volume of the vessel set |
| 3 Equations | EQ-V02 V = M/ρ(T,p); EQ-V04 ΔV = M(1/ρ_h − 1/ρ_c); EQ-V03 V_gross = (V_liq,max)/ϕ_max; EQ-A5.6b check |
| 6 Assumptions | Single medium: all water stays in the vessels, so the 'full inventory in one tank' case is the all-hot state (maximum volume). Minimum ullage 5 % of gross at the all-hot state (A-053). Expansion of the external loop returns to the vessels |
| 8 Substitution | ρ(210 °C, p_op) = 853.06; ρ(150 °C, p_op) = 918.05 kg/m³ |
| 9 Intermediate | V_liq,cold = 277,047/918.05 = 301.78 m³; V_liq,hot = 324.77 m³; ΔV_vessels = 22.99 m³; ΔV_ext = 0.229 m³; total expansion ΔV = 23.22 m³ (7.70 % of cold volume) |
| 10 Result | **V_gross = (324.77 + 0.229)/0.95 = 342.1 m³**; ϕ_max = 0.950 (all hot), ϕ_min = 0.882 (all cold); ullage 17.1–40.3 m³ |
| 11 Dimensional | kg ÷ kg/m³ = m³ ✓ |
| 12 Interpretation | Thermal expansion (23.2 m³) is a large part of the ullage design and drives the pressurisation concept (CB.6) |
| 13 Check vs EQ-A5.6b | V_working = Q_v·τ: Q_v = (Q̇_dis/η_dis)/(Δh·ρ_h) = 9.05 L/s → Q_v·τ = 260.5 m³, against active hot volume M_act/ρ_h = 293.8 m³. The verbatim equation gives the swept volume; the itemised method adds f_use, margin, dead zone and ullage |
| 14 Uncertainty | f_dead and ullage are design choices (P15) |

**CB.5 Pressure classification and design conditions (EQ-V05/V06)**

| Item | Value | Basis |
|---|---|---|
| Operating ullage pressure p_op = p_sat(T_hot + 10 K) | 23.20 bar(a) = 22.18 bar(g) | EQ-V06, A-053 |
| Subcooling of hot water at p_op | 10 K (T_sat(p_op) = 220 °C) | phase check PASS: T_hot = T_sat(p_op) − 10 K |
| Design pressure at top P_d | 25.0 bar(g) = 26.01 bar(a) (DBP-38 placeholder kept) | Margin over p_op: 2.82 bar = 12.1 % |
| Design temperature | 230 °C (T_hot + 20 K, A-055) | |
| Phase at P_d / T_d | T_sat(26.0 bar a) = 226.1 °C > T_d → liquid ✓ | |
| **Classification** | **PRESSURISED storage — unfired pressure vessel** (internal p ≫ 1 bar(g)) | P§6.4; Standards_Register ST-04/ST-06: ASME VIII-1 / IS 2825 to VERIFY; Boilers Act 2025 appears not applicable (no steam generated for external use, RG-01, VERIFY) |

**CB.6 Ullage gas / pressurisation concept (vessel pressure, not line ΔP)**

The ullage must keep p ≥ p_op at every state of charge, because hot water sits at the top from the start of charging. The expansion ΔV must be absorbed between the all-cold and all-hot states.

| Option | Calculation | Result | Assessment |
|---|---|---|---|
| A. Closed N₂ cushion, P_d = 25 bar(g) | Isothermal p_min·V_g,c = p_max·(V_g,c − ΔV) → V_g,c = ΔV·p_max/(p_max − p_min) = 23.2×23.41/(23.41−23.20) | V_g,cold = 2,516 m³ (834 % of liquid volume) | Impractical gas volume, and a higher P_d |
| A. Closed N₂ cushion, P_d = 30 bar(g) | Isothermal p_min·V_g,c = p_max·(V_g,c − ΔV) → V_g,c = ΔV·p_max/(p_max − p_min) = 23.2×27.91/(27.91−23.20) | V_g,cold = 137 m³ (46 % of liquid volume) | Impractical gas volume, and a higher P_d |
| A. Closed N₂ cushion, P_d = 35 bar(g) | Isothermal p_min·V_g,c = p_max·(V_g,c − ΔV) → V_g,c = ΔV·p_max/(p_max − p_min) = 23.2×32.41/(32.41−23.20) | V_g,cold = 82 m³ (27 % of liquid volume) | Impractical gas volume, and a higher P_d |
| **B. Pressure-controlled N₂ cushion** (make-up on cool-down, controlled vent on heat-up) | Gas vented per cycle = ΔV·ρ_N₂(p_op, 210 °C) = 23.2 × 16.03 | **372 kg N₂ per cycle ≈ 112 t/yr** | Feasible; N₂ supply (PSA + booster) is a utility for P13; dissolved-N₂ release to check in P13. **SELECTED (provisional)** |
| C. Pressure-holding station: spill to an atmospheric expansion tank via a cooler (≤90 °C) | Heat rejected per cycle = ΔV·ρ_c·cₚ·(150 − 90) | 1.51 MWh/cycle (9.4 % of E_dis) | Rejected: thermal penalty |
| D. Steam pad (electrically heated top dome at T_sat(p_op)) | Volume change absorbed by condensation/flashing | Heater duty from conduction into the hot zone; set in P08 | Alternative. Steam generated internally: Boilers Act scope to VERIFY (RG-01) |

**Cool-down / draw-down (EQ-V09).** Failure case: N₂ make-up lost after full charge, and the vessel cools to 25 °C with the gas isolated. V_g grows from 17.1 to 64.3 m³ and T_g falls from 483 K to 298 K, so p_end = 23.20 × (17.1/64.3) × (298.15/483.15) = **3.81 bar(a)**. Water-vapour partial pressure is neglected, and water at 25 °C is still subcooled. **No vacuum** in this case. Draining the vessel with the vent isolated would create vacuum, so a vacuum breaker and a drain interlock are required (P12). External-pressure design is not required provided these are in place.

**CB.7 Geometry — vessel count and size (vertical, 2:1 ellipsoidal heads)**

Constraints (assumed, A-057): D ≤ 4.0 m (road transport of shop-fabricated vessels in India), overall height ≤ 18 m, 2.5 ≤ H/D ≤ 4.5 (tall vessels favour stratification; Heineken uses ≈100 m³ vertical tanks, SRC-16), all vessels in parallel with balanced manifolds.

Thickness screening: EQ-V10 shell t = P·R/(S·E − 0.6P) + CA, head t = P·D/(2S·E − 0.2P) + CA (ASME VIII-1 UG-27/UG-32 forms, **VERIFY**). S = 138 MPa for SA-516 Gr 70 at T_d = 230 °C (≤260 °C). This is the 20.0 ksi Table 1A value from secondary sources (SRC-43, VERIFY in ASME II-D; OI-21). E = 0.85 (spot radiography, A-058); CA = 1.5 mm (A-059). Design pressure at the bottom = P_d + ρ_c·g·H.

| N | D (m) | V each (m³) | L_shell (m) | H overall (m) | H/D | t_shell (mm) | t_head (mm) | steel total (t) | Feasible |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 3.2 | 114.0 | 13.11 | 14.71 | 4.60 | 37.9 | 37.5 | 137.2 | no |
| 3 | 3.6 | 114.0 | 10.00 | 11.80 | 3.28 | 42.0 | 41.6 | 139.5 | yes |
| 3 | 4.0 | 114.0 | 7.74 | 9.74 | 2.44 | 46.2 | 45.7 | 143.2 | no |
| 4 | 3.2 | 85.5 | 9.57 | 11.17 | 3.49 | 37.5 | 37.1 | 138.9 | yes |
| 4 | 3.6 | 85.5 | 7.20 | 9.00 | 2.50 | 41.6 | 41.2 | 142.8 | yes |
| 4 | 4.0 | 85.5 | 5.47 | 7.47 | 1.87 | 45.9 | 45.4 | 148.4 | no |
| 5 | 3.2 | 68.4 | 7.44 | 9.04 | 2.83 | 37.2 | 36.8 | 141.2 | yes |
| 5 | 3.6 | 68.4 | 5.52 | 7.32 | 2.03 | 41.4 | 41.0 | 146.6 | no |
| 5 | 4.0 | 68.4 | 4.11 | 6.11 | 1.53 | 45.6 | 45.2 | 154.0 | no |
| 6 | 3.2 | 57.0 | 6.02 | 7.62 | 2.38 | 37.0 | 36.6 | 143.8 | no |
| 6 | 3.6 | 57.0 | 4.40 | 6.20 | 1.72 | 41.2 | 40.8 | 150.7 | no |
| 6 | 4.0 | 57.0 | 3.20 | 5.20 | 1.30 | 45.5 | 45.0 | 159.8 | no |
| 8 | 3.2 | 42.8 | 4.25 | 5.85 | 1.83 | 36.8 | 36.4 | 149.4 | no |
| 8 | 3.6 | 42.8 | 3.00 | 4.80 | 1.33 | 41.0 | 40.6 | 159.1 | no |
| 8 | 4.0 | 42.8 | 2.07 | 4.07 | 1.02 | 45.3 | 44.8 | 171.7 | no |

**Selected (minimum steel mass among feasible options, to be optimised in P15): 4 × vertical vessels, D = 3.2 m, shell length 9.57 m, overall height 11.17 m, 85.5 m³ each, total 342.1 m³.** At the bottom, P = 26.01 bar(g). Shell 37.5 mm and heads 37.1 mm are required, including CA. Nominal plate selection comes later. Steel ≈ 138.9 t (no nozzles, skirts or internals).
Hydrostatic contribution at the bottom ρ_c·g·H = 1.005 bar, which is 3.9 % of the bottom design pressure. Vessel pressure is dominated by the ullage pressure, not by the liquid head. This is **vessel internal pressure; the line ΔP is computed in P09** (SR-4).

**CB.8 Nozzle and connection schedule (per vessel; flows split equally across the vessels)**

Plant flows on the storage side: charge ṁ_ch = Q̇_ch/Δh = 9.10 kg/s; discharge ṁ_dis = (Q̇_dis/η_dis)/Δh = 7.72 kg/s. Per vessel: 2.27 / 1.93 kg/s. Nozzle velocity limit is 1.5 m/s (A-060). The diffuser outlet velocity must be low enough to preserve stratification; the criterion is set in P11.

| Tag | Service | Size basis | Min ID (mm) |
|---|---|---|---|
| N1 | Hot port: top radial diffuser (charge in / discharge out) | max(ṁ_ch, ṁ_dis)/N at ρ_h, 1.5 m/s | 48 |
| N2 | Cold port: bottom radial diffuser (charge out / discharge return) | same at ρ_c, ≤1.0 m/s (pump suction during charge, DBP-25) | 56 |
| N3 | N₂ cushion supply / pressure control (PIC) | P12 | DN25 (placeholder) |
| N4 | Pressure-relief valve(s), set ≤ P_d | relief case (blocked outlet, fire, thermal expansion), P13 | TBD P13 |
| N5 | Vacuum breaker / vent | CB.6 draw-down case | DN50 (placeholder) |
| N6 | Bottom drain to blowdown cooler | maintenance | DN50 |
| N7a/b | Level: DP transmitter taps (top/bottom); independent high/low switches | P12 | DN50 ×2 + 2 |
| N8 | Multipoint thermocouple well (stratification profile, ≥10 points) | P12 | DN80 |
| N9 | Manway (inspection of diffusers and internals) | access | DN500 |
| N10 | Sample point (water chemistry: O₂, pH, conductivity) | P13 | DN15 |
| N11 | Gas balance header (common ullage across the 4 vessels) | equalisation | DN50 |

**CB.9 Supports, foundation and access (preliminary).** Vertical skirt-supported vessels on reinforced-concrete pads. The operating weight per vessel is the steel share plus water. A skirt needs a hot-box detail, since the shell is at 150–210 °C. Foundation thermal design is limited because the bottom is pressurised and insulated at the skirt; there is no flat hot floor, so no foundation cooling is needed. Access: a ladder or platform to the top nozzles and the manway; 1.5 m clearance between vessels for insulation and maintenance (A-057).

Operating weight per vessel ≈ (34.7 + 69.3) t × g = 1,020 kN. The foundation must be sized for this plus wind and seismic loads (P11; not calculated here).

**CB.10 Mechanical items not calculated (to be addressed or flagged):** thermal cycling fatigue (daily 150↔210 °C stratified front moving through the shell: through-wall and axial thermal stress, about 300 cycles/yr × 25 yr = 7 500 cycles); nozzle loads from piping thermal expansion; seismic (IS 1893) and wind (IS 875-3) loads on tall vessels; skirt hot-box; hydrotest (water-full plus test pressure on the foundation); PWHT and material toughness; external insulation supports. All VERIFY items for detailed design.

## 2 ALT-1 (C5) — single-tank Therminol 66 + quartzite/sand thermocline, 160 → 300 °C

**CA1.1 Required energy (nominal vs usable)**

| Step | Content |
|---|---|
| 1 Objective | Required nominal stored energy E_nom and usable energy E_use |
| 2 Design basis | Q̇_dis = 2.0 MW_th (DBP-03), τ_dis = 8 h (DBP-04), allowable loss 2 %/day of E_nom (DBP-24), design hold 16 h (DBP-18) |
| 3 Equations | E_dis = Q̇_dis·τ_dis (delivered at S-302); E_nom = E_dis / [η_dis (f_use − f_hold)]; E_use = f_use·E_nom (EQ-S06); f_hold = f_loss,day·τ_hold/24 h |
| 4 Variables | η_dis: discharge-path thermal efficiency (storage outlet → S-302); f_use: usable fraction of nominal capacity; f_hold: fraction of E_nom lost during the design hold |
| 5 Units | J (reported in MWh_th; 1 MWh = 3.6×10⁹ J) |
| 6 Assumptions | η_dis = 0.98 (A-049, assumed; P08/P09 compute piping loss); f_use = 0.69 (SRC-06: ≈69 % theoretical capacity for a packed-bed thermocline (Pacheco 2002, molten-salt model with outlet-temperature cut-off); applied to oil (A-061), range 0.60–0.80); hold loss taken at the allowable limit (conservative until P08) |
| 7 Sources | DBP-03/04/18/24; A-049; f_use source as stated |
| 8 Substitution | E_dis = 2.0×10⁶ W × 28 800 s = 57.6 GJ = 16.00 MWh; f_hold = 0.02 × 16/24 = 0.01333; E_nom = 16.00 / [0.98 × (0.69 − 0.01333)] |
| 9 Intermediate | η_dis(f_use − f_hold) = 0.66313 |
| 10 Result | **E_nom = 24.13 MWh_th; E_use = f_use·E_nom = 16.65 MWh_th; usable after hold = 16.33 MWh_th; delivered = 16.00 MWh_th** |
| 11 Dimensional check | MWh / (– × –) = MWh ✓ |
| 12 Interpretation | Nominal capacity exceeds delivered energy by 50.8 % because of the unusable stratification/thermocline zone, hold loss and discharge-path loss |
| 13 Reasonableness | Ratio E_nom/E_dis is compared across the three cases in §4. No external benchmark for this ratio is claimed; the f_use values carry the uncertainty (P15) |
| 14 Uncertainty | f_use dominates (U-27); η_dis and f_hold resolved in P08 |
| 15 Independent check | `independent_checks/CALC07_independent.py` (results in §5 of this file) |

**CA1.2 Storage mass: integral vs constant cₚ (filler + oil, EQ-S04)**

| Step | Content |
|---|---|
| 2 Basis | Bed porosity φ = 0.25 (A-035r, measured 0.22–0.25, SRC-06); quartzite ρ_s = 2500 kg/m³ (PR-F02); 2:1 quartzite:sand treated as one solid (A-062) |
| 3 Equations | e_v = (1−φ)ρ_s∫cₚ,s dT + φ ρ_o,c [h_o(T_h) − h_o(T_c)]; V_bed = E_nom/e_v |
| 8 Substitution | ∫cₚ,s dT = 0.83×140 + 5.5×10⁻⁴/2 × (300² − 160²) = 133.91 kJ/kg (PR-F01). Oil h(300 °C) = 633.1 kJ/kg (interpolated between 293/304 °C rows), h(160 °C) = 309.2 → Δh_o = 323.9 kJ/kg; ρ_o(160 °C) = 914 kg/m³ |
| 9 Intermediate | solid 251.1 MJ/m³ + oil 74.0 MJ/m³ = **e_v = 325.1 MJ/m³ = 90.3 kWh/m³ of bed** (solid share 77 %) |
| 10 Result | **V_bed = 24.13 MWh / 90.31 kWh/m³ = 267.2 m³ (before the 5 % margin); M_filler = 501 t; oil in pores (cold) = 61.1 t.** Constant cₚ at T_mean: e_v = 90.19 kWh/m³ (Δ = -0.13 %). Constant cₚ at room/cold values: 78.74 kWh/m³ (Δ = -12.8 %, which would oversize the bed by 14.7 %) |
| 11 Dimensional | J ÷ J/m³ = m³ ✓ |
| 13 Reasonableness | Solar One: 182 MWh in a 13.3 m × 18.2 m tank (≈3 460 m³ gross) ≈ 53 kWh/m³ gross over 218–302 °C (SRC-06). Our gross figure (CA1.4) uses ΔT = 140 K, so it should be higher. Consistent |
| 14 Uncertainty | φ 0.22–0.30; ρ_s ±5 %; f_use 0.60–0.80 (thermocline degradation, oil instead of salt) |

**CA1.3–4 Non-usable inventory, volumes, geometry (single flat-bottom vertical tank)**

Design margin of 5 % on the bed volume: V_bed,d = 280.5 m³. Top and bottom distributor plenums of 0.5 m (oil only, A-063). External oil inventory (piping, HX-D tube side) ≈ 3.0 m³ (A-054). Oil expansion from 160 to 300 °C is absorbed in the freeboard. Minimum ullage 0.5 m above the hot-state oil level (A-053).

Constraints: soil bearing ≤ 200 kPa (A-064, no geotech data), roof span D ≤ 12 m (self-supporting cone roof, A-065), 0.7 ≤ H_bed/D ≤ 1.5 (Solar One 0.73, Sandia 2.0, SRC-06).

Shell screening by the one-foot method t = 4.9·D·(H − 0.3)·G/S_d + CA (API 650 form, mm/m/MPa, VERIFY; applied outside its 260 °C scope, DR-55). S_d = 129.6 MPa (SA-516 Gr 70, 18.8 ksi at 650 °F, ASME VIII-1 Table 1A 2000 ed., secondary SRC-44, VERIFY; design T 330 °C < 343 °C). G_eff = [ρ_oil + K·(1−φ)(ρ_s − ρ_oil)]/1000 = [914 + 0.4×0.75×(2500−914)]/1000 = 1.390. This combines oil hydrostatic pressure with the buoyant granular lateral pressure at K = 0.4 (A-066), with no wall-friction relief. Thermal ratcheting can raise lateral pressure above this and is **not** covered. CA = 1.0 mm (A-059).

| D (m) | H_bed (m) | H_bed/D | Oil above bed: plenums + expansion (m) | H_liq,hot (m) | H_shell (m) | bearing (kPa) | t_bottom course (mm) | Feasible |
|---|---|---|---|---|---|---|---|---|
| 6.0 | 9.92 | 1.65 | 1.00 + 0.47 | 11.39 | 11.89 | 219 | 4.50 | no |
| 6.5 | 8.45 | 1.30 | 1.00 + 0.42 | 9.87 | 10.37 | 188 | 4.27 | yes |
| 7.0 | 7.29 | 1.04 | 1.00 + 0.38 | 8.67 | 9.17 | 164 | 4.08 | yes |
| 7.5 | 6.35 | 0.85 | 1.00 + 0.35 | 7.70 | 8.20 | 145 | 3.92 | yes |
| 8.0 | 5.58 | 0.70 | 1.00 + 0.32 | 6.90 | 7.40 | 129 | 3.78 | no |
| 9.0 | 4.41 | 0.49 | 1.00 + 0.28 | 5.69 | 6.19 | 105 | 3.55 | no |
| 10.0 | 3.57 | 0.36 | 1.00 + 0.25 | 4.82 | 5.32 | 88 | 3.38 | no |

**Selected: 1 × flat-bottom tank, D = 7.0 m, bed height 7.29 m (H_bed/D = 1.04, closest to 1.0 among feasible options, P15 to optimise), shell height 9.17 m.** Gross volume 352.9 m³; filler 526 t; oil in tank 99.3 t + 3.0 m³ external; oil expansion 14.60 m³; floor bearing 164 kPa; one-foot bottom-course thickness 4.08 mm (screening; minimum-thickness rules not accessed). A single tank is preferred over two half-height tanks because thermocline degradation (f_use) worsens in shorter beds; the trade-off goes to P15.

**CA1.5 Pressure classification, ullage and vent**

| Item | Value | Basis |
|---|---|---|
| Ullage | N₂ blanket at +5 kPa(g) (A-067); pressure/vacuum relief +7.5 / −0.5 kPa(g) placeholders | |
| Oil vapour pressure at 300 °C | 31.0 kPa (ln p–1/T between 293 and 304 °C rows, PR-T05) | |
| Vapour mole fraction at the hot oil surface (saturated ullage) | y = 31.0/106.3 = 0.292 | Ullage is flammable/condensable — vent treatment needed |
| Gas displaced per charge (oil expansion) | ΔV = 14.60 m³ | CA1.4 |
| Oil vapour vented per cycle without a condenser | ΔV·y·ρ_vap = 14.60 × 0.292 × 1.64 kg/m³ = **7.0 kg/cycle ≈ 2.10 t/yr** | Upper bound (saturated ullage); vent condenser/knock-out pot required (P11/P13) |
| Hydrostatic at the shell bottom (oil column) | ρ_o·g·H_liq = 77.7 kPa; with granular lateral load on the wall G_eff = 1.39 | Vessel pressure — not line ΔP |
| **Classification** | **Near-atmospheric storage (+5 / −0.5 kPa(g))**, design T 330 °C (T_hot + 30 K, A-055) | 300 °C is **outside API 650 Annex M (≤260 °C) and API 620 (≤121 °C)**. P06 default route (b), ASME VIII-1 screening, is itself questionable at this pressure: VIII-1 scope at ≤15 psig is to VERIFY (DR-58). Status: **scope gap; project-specific basis needed** |
| Vacuum | Cool-down from 300 °C to ambient contracts the oil; N₂ make-up regulator plus vacuum relief. Rapid draw-down by the discharge pump: vent sized for pump-out rate (7.7 kg/s equivalent volumetric) in P13 | |

**CA1.6 Distributor, nozzles, access**

Oil flows: charge 7.43 kg/s, discharge 6.30 kg/s (Δh_o basis). Top and bottom distributors: perforated-header or plenum plate distributors over the full cross-section, inside the 0.5 m plenums, sized in P09/P11 for uniform flow (an Ergun/Wakao validity flag applies, OI-28). Bed pressure drop goes to P09. Interstitial velocity at discharge: u_s/φ = 0.810 mm/s (low; laminar bed flow expected).

| Tag | Service | Min ID (mm) |
|---|---|---|
| N1 | Top distributor (hot oil in/out) | 88 |
| N2 | Bottom distributor (cold oil in/out; external pump suction ≤1.0 m/s) | 102 |
| N3/N4 | N₂ blanket regulator; pressure/vacuum relief | P13 |
| N5 | Vent to condenser / knock-out pot | P11 |
| N6 | Bottom drain (below bed: drain grid) | DN80 |
| N7 | Level (oil above bed, radar) and high/low switches | DN100 |
| N8 | ≥3 multipoint thermocouple strings at different radii (thermocline profile and channelling detection) | DN80 ×3 |
| N9 | Roof manways ×2 and filler-loading hatch; side manway above the bed | DN600 |
| N10 | Oil sample point (degradation monitoring) | DN15 |

**CA1.7 Thermal ratcheting and foundation.** Filler settles each time the wall expands on heating; on cooling the wall contracts against the settled filler. Over cycles the hoop stress ratchets up (Solar One lessons learned; SRC-06 cites ratcheting as a thermocline design issue). This is not calculated here. Mitigation options: an internal insulating liner between filler and wall, operation with a small wall ΔT, and filler grading. **R-04 stays open.** Foundation: a hot flat floor at up to 160 °C (cold end at the bottom) on insulating concrete or foam glass over a ring wall. Cooling-air ducts or pipes are needed to keep soil temperature low (sized in P08). Seismic sloshing and wind loads are not calculated.

## 3 ALT-2 (C7) — concrete modules with embedded steel tube register, T66 HTF, 160 → 300 °C

**CA2.1 Required energy (nominal vs usable)**

| Step | Content |
|---|---|
| 1 Objective | Required nominal stored energy E_nom and usable energy E_use |
| 2 Design basis | Q̇_dis = 2.0 MW_th (DBP-03), τ_dis = 8 h (DBP-04), allowable loss 2 %/day of E_nom (DBP-24), design hold 16 h (DBP-18) |
| 3 Equations | E_dis = Q̇_dis·τ_dis (delivered at S-302); E_nom = E_dis / [η_dis (f_use − f_hold)]; E_use = f_use·E_nom (EQ-S06); f_hold = f_loss,day·τ_hold/24 h |
| 4 Variables | η_dis: discharge-path thermal efficiency (storage outlet → S-302); f_use: usable fraction of nominal capacity; f_hold: fraction of E_nom lost during the design hold |
| 5 Units | J (reported in MWh_th; 1 MWh = 3.6×10⁹ J) |
| 6 Assumptions | η_dis = 0.98 (A-049, assumed; P08/P09 compute piping loss); f_use = 0.75 (A-068: ASSUMED 0.75, range 0.60–0.85; temperature drop between concrete and HTF limits extractable energy; computed in P08 with EQ-T04); hold loss taken at the allowable limit (conservative until P08) |
| 7 Sources | DBP-03/04/18/24; A-049; f_use source as stated |
| 8 Substitution | E_dis = 2.0×10⁶ W × 28 800 s = 57.6 GJ = 16.00 MWh; f_hold = 0.02 × 16/24 = 0.01333; E_nom = 16.00 / [0.98 × (0.75 − 0.01333)] |
| 9 Intermediate | η_dis(f_use − f_hold) = 0.72193 |
| 10 Result | **E_nom = 22.16 MWh_th; E_use = f_use·E_nom = 16.62 MWh_th; usable after hold = 16.33 MWh_th; delivered = 16.00 MWh_th** |
| 11 Dimensional check | MWh / (– × –) = MWh ✓ |
| 12 Interpretation | Nominal capacity exceeds delivered energy by 38.5 % because of the unusable stratification/thermocline zone, hold loss and discharge-path loss |
| 13 Reasonableness | Ratio E_nom/E_dis is compared across the three cases in §4. No external benchmark for this ratio is claimed; the f_use values carry the uncertainty (P15) |
| 14 Uncertainty | f_use dominates (U-27); η_dis and f_hold resolved in P08 |
| 15 Independent check | `independent_checks/CALC07_independent.py` (results in §5 of this file) |

**CA2.2 Storage mass: integral vs constant cₚ (concrete + steel + oil hold-up)**

| Step | Content |
|---|---|
| 2 Basis | Concrete ρ = 2250 kg/m³, cₚ(T) linear between 1026 J/kg·K (200 °C) and 1181 J/kg·K (400 °C) (PR-C01/C02; 160–200 °C extrapolated, U-10r). Tube register per the DLR module ratio: 132 tubes × 9 m per 20 m³ = 59.4 m of tube per m³ (SRC-09); tube 18 mm OD (SRC-09) × 2 mm wall (A-069) |
| 8 Substitution | ∫cₚ dT = cₚ(230 °C)×140 K = 1,049.2×140 = 146.90 kJ/kg (exact for linear cₚ); steel volume fraction = π/4(0.018² − 0.014²)×59.4 = 0.60 %; oil fraction = 0.91 % |
| 9 Intermediate | e_v = concrete 90.42 + steel 0.911 + oil 0.752 = **92.09 kWh/m³** |
| 10 Result | **V_storage = 22.16 MWh / 92.09 kWh/m³ × 1.05 (margin) = 252.7 m³; concrete ≈ 560 t; tube length ≈ 15.0 km.** Constant cₚ = 1026 J/kg·K (200 °C value): Δ e_v = -2.2 % |
| 13 Reasonableness | DLR measured 25.6 kWh/m³ at ΔT = 40 K (SRC-09). Scaled ×140/40 → 89.6 kWh/m³, compared with 92.1 kWh/m³ here. Agreement 2.8 %, an independent sanity check from measured data at different temperatures |
| 14 Uncertainty | concrete cₚ ±10 %, k 1.2–2.0 (affects f_use more than capacity) |

**CA2.3–4 Modules and geometry.** Module 12.0 × 2.4 × 2.4 m (≈ ISO-container footprint for transport and handling, A-071) = 69.1 m³. N = ⌈252.7/69.1⌉ = **4 modules**, stacked two high in 2 columns. Bearing ≈ ρ·g·4.8 m = 106 kPa ≤ 200 ✓. Tube register per module ≈ 4,106 m (e.g., 342 parallel tubes × 12 m, pitch ≈ 130 mm). Headers at each end; modules in parallel. Concrete is cast around the register in a steel-sheet or insulated formwork. Insulation and heat loss are in P08.

**CA2.5 Pressure classification and the vessel for Alt-2.** The concrete store is **atmospheric** (unpressurised solid). The pressure parts are the tube register and headers, under pump pressure: P_d = 10 bar(g) placeholder (A-073, set by P09). Tube hoop check (B31.3 form t = P·D/[2(S·E·W + P·Y)], VERIFY): P·D/(2S) = 10×10⁵ × 0.018/(2 × 100×10⁶) = 0.090 mm at a deliberately low S = 100 MPa (illustrative, not an allowable). This is far below the 2.0 mm wall, so the tube wall is set by fabrication and corrosion, not pressure. **Oil expansion tank TK-302:** oil inventory = register 2.31 m³ + headers 1.0 m³ (A-072) + external 3.0 m³ (A-054) = 6.31 m³. Expansion 160→300 °C = 0.83 m³. Tank volume = (ΔV + 20 % inventory reserve)/0.8 = **2.6 m³**, N₂-blanketed at +5 kPa(g), 300 °C. The same scope gap as Alt-1 applies (DR-55/58). The same vent-vapour issue as CA1.5 applies, scaled by ΔV.

**CA2.6 Nozzles and access.** Per module: oil inlet/outlet header nozzles (sized for flow/N_m), header vents and drains, ≥6 embedded thermocouples at different radii from the tubes, and lifting lugs. TK-302: oil in/out, N₂ regulator, P/V relief, vent to condenser, level, drain. **CA2.7 Mechanical items not calculated:** concrete–tube thermal stress and interface cracking, first-heating moisture release with stepwise heat-up (SRC-09; PR-C04), and header flexibility.

## 4 Summary for P08–P11

| Quantity | BASE C8 | ALT-1 C5 | ALT-2 C7 |
|---|---|---|---|
| E_nom (MWh_th) | 18.41 | 24.13 | 22.16 |
| f_use (source) | 0.90 (A-051 assumed) | 0.69 (SRC-06) | 0.75 (A-068 assumed) |
| Storage medium | water 280 t total | filler 526 t + oil 99 t | concrete 560 t + oil 6.3 m³ |
| Energy density (kWh/m³ of store) | 53.8 (gross vessel) | 68.4 (gross tank) | 92.1 (module) |
| Vessels | 4 × TK-101A–D, D 3.2 m, H 11.2 m, 86 m³ each | 1 × TK-201, D 7.0 m, shell H 9.2 m | 4 × TES-301 modules 69.1 m³ + TK-302 2.6 m³ |
| Pressure class | Pressurised, P_d 25 bar(g), T_d 230 °C | Near-atmospheric, T_d 330 °C | Atmospheric store; register 10 bar(g) |
| Standard family (VERIFY) | ASME VIII-1 / IS 2825 | **Gap**: API 650/620 out of scope; VIII-1 low-p scope to verify | Register: B31.3/VIII-1; TK-302: gap as Alt-1 |
| Key preliminary thickness | shell 37.5 mm, heads 37.1 mm | bottom course 4.1 mm | tube 2.0 mm (pressure-trivial) |
| Ullage-related utility | N₂ ≈ 372 kg/cycle | oil vapour ≤ 7.0 kg/cycle without condenser | as Alt-1, smaller |
