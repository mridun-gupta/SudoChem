# ENERGY-025 — Equation Register (P06, v0.1)

Source of truth: `01_registers/Equation_Register.csv`. Symbols: `Variable_Dictionary.csv`. Dimensional checks were executed with pint 0.26 (`03_calcs/Dimensional_Checks.md`).

**Sign convention (used everywhere):** Q̇ > 0 into the control volume. Ẇ > 0 is work done BY the control volume, so pump work enters as Ẇ < 0. Ṡ_gen ≥ 0 and Ė_D ≥ 0. Exergy is relative to T₀ = 298.15 K, P₀ = 101.325 kPa. Heat lost to ambient is Q̇_loss > 0, entering the balance as −Q̇_loss.


## Mass

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A5.1 | ṁ_in = ṁ_product + ṁ_recycle + ṁ_waste + dM/dt (verbatim A§5.1) | Control volume per tank or plant; no reaction | Assignment A§5.1 | All modes | material_balance.m | PASS |

## Energy

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A5.2a | Q̇ = ṁ Cₚ (T_out − T_in) (verbatim A§5.2) | Constant cₚ over [T_in,T_out]; single phase; see EQ-S03 bound | Assignment A§5.2 | Single-phase liquid | energy_balance.m | PASS |

## HX

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A5.2b | Q̇ = U A ΔT_lm (verbatim A§5.2) | Pure counterflow, or F applied (EQ-X02); constant U | Assignment A§5.2; Incropera et al. | Steady state | equipment_sizing.m | PASS |

## Pump

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A5.3 | P_shaft = ρ g Q_v H / η_p (verbatim A§5.3) | Incompressible liquid | Assignment A§5.3 | η_p from A/U-15 | equipment_sizing.m | PASS |

## Entropy

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A5.4 | Ṡ_gen = ΣṠ_out − ΣṠ_in − Σ(Q̇ₖ/Tₖ) ≥ 0 (verbatim A§5.4); sign: Q̇ₖ positive INTO the CV at boundary temperature Tₖ | Steady state (transient form EQ-E01) | Assignment A§5.4 | All | entropy_exergy.m | PASS |

## Exergy

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A5.5a | Ė_D = T₀ Ṡ_gen (verbatim A§5.5; Gouy–Stodola) | Dead state T₀ | Assignment A§5.5 | All | entropy_exergy.m | PASS |
| EQ-A5.5b | Ex_in + Ex_fuel = Ex_product + Ex_waste + Ė_D (verbatim A§5.5) | Steady/cycle-integrated; heat-loss exergy counted in Ex_waste; accumulation per DR-07 → EQ-X10 | Assignment A§5.5 | Cycle basis | entropy_exergy.m | PASS |

## HX

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A5.6a | A = Q̇ / (U ΔT_lm) (verbatim A§5.6) | As EQ-A5.2b | Assignment A§5.6 | — | equipment_sizing.m | PASS |

## Vessel

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A5.6b | V_working = Q_v τ (verbatim A§5.6); here Q_v = discharge volumetric flow, τ = discharge duration (TI-18) | Constant Q_v; base two-medium-zone tank; superseded by inventory method EQ-V01 for sizing, kept as check | Assignment A§5.6 | Base/Alt-1 | equipment_sizing.m | PASS |

## Mass

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A7.12 | εₘ = 100 (Σṁ_in − Σṁ_out − dM/dt) / max(Σṁ_in, ε_floor) (verbatim A§7.12) | ε_floor > 0 (DR-10, OI-08); cycle-averaged when Σṁ_in → 0 in hold | Assignment A§7.12 | All | validation_checks.m | PASS |

## Energy

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A8.15 | ΣĤ_in + Q̇ − Ẇ = ΣĤ_out + dE_cv/dt (verbatim A§8.15); Q̇ + into CV, Ẇ + done BY CV (pump work enters as Ẇ<0) | KE, PE of streams neglected (check: v²/2 ≪ Δh) | Assignment A§8.15 | All | energy_balance.m | PASS |

## Cost

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-A16.17 | CAPEX = Σ C_equipment,i F_install,i + C_piping + C_I&C + C_civil + C_engineering + C_contingency (verbatim A§16.17) | Screening class; INR 2026 | Assignment A§16.17 | Screening ±30/50 % | economics.m | PASS |
| EQ-A17.12 | OPEX_annual = C_feed + C_utilities + C_labour + C_consumables + C_maintenance + C_waste − C_byproduct (verbatim A§17.12) | C_feed = value of charged heat (TI-28, OI-11); C_byproduct = 0 | Assignment A§17.12 | Annual | economics.m | PASS |

## Storage

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-S01 | Q = m ∫_{T_cold}^{T_hot} cₚ(T) dT  (= m [h(T_hot,p) − h(T_cold,p)] for water via EOS) | Sensible, single phase; p effect via EOS | Project §6.2 | Window of PR-W/T/F/C | energy_balance.m | PASS |
| EQ-S02 | Q ≈ m c̄ₚ ΔT with c̄ₚ = cₚ(T_mean) | Constant-cₚ approximation | Project §6.2 | Only where EQ-S03 bound ≤0.5 % | energy_balance.m | PASS |
| EQ-S03 | Error bound: |m∫cₚdT − m cₚ(T_m)ΔT| = m |cₚ''(ξ)| ΔT³/24 (mid-point rule remainder) | cₚ twice differentiable | Numerical analysis (mid-point rule) | — | energy_balance.m | PASS |
| EQ-S04 | Q = m_s∫cₚ,s dT + m_f∫cₚ,f dT  (thermocline: filler + oil; concrete: concrete + steel + oil hold-up) | Thermal equilibrium at end states | Project §6.2 | Alt-1/Alt-2 | energy_balance.m | PASS |
| EQ-S05 | Q_lat = m [∫_{T_c}^{T_m} cₚ,s dT + Δh_fus + ∫_{T_m}^{T_h} cₚ,l dT]  — PCM; NOT APPLICABLE (no PCM case selected) | Kept for completeness (A§5.21) | Project §6.2 | n/a | energy_balance.m | PASS |
| EQ-S06 | E_use = f_use · E_nom ; E_nom = EQ-S01/S04 between T_hot and T_cold | f_use from stratification/thermocline model or U-11 band | KPI_Definitions | — | energy_balance.m | PASS |
| EQ-S07 | η_st = Q_dis / Q_ch (cycle) ; round-trip η_rt = Q_S302 / Q_S101 | Cycle-integrated | KPI_Definitions | — | energy_balance.m | PASS |

## Vessel

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-V01 | dM_k/dt = Σṁ_in,k − Σṁ_out,k (per tank k) | No reaction | Mass conservation | All | material_balance.m | PASS |
| EQ-V02 | V_liq = M / ρ(T)  (ρ(T,p) for water) ; level h_L = V_liq / (π D²/4) | Vertical cylinder, flat bottom; stratified ρ via node average | Geometry | — | equipment_sizing.m | PASS |
| EQ-V03 | V_gross = (V_work + V_heel) / ϕ_max ; V_heel = ϕ_min V_gross (pump submergence/vortex) | ϕ_max set by thermal expansion + ullage | Project §6.3 | — | equipment_sizing.m | PASS |
| EQ-V04 | ΔV_exp = M [1/ρ(T_hot) − 1/ρ(T_cold)]  (thermal expansion of inventory) | Fixed mass | Project §6.3 | — | equipment_sizing.m | PASS |
| EQ-V05 | p_bottom = p_ullage + ρ g h_L  (vessel internal pressure at shell bottom — NOT line ΔP, SR-4) | Hydrostatic; stratified ρ integrated if needed | Hydrostatics | — | equipment_sizing.m | PASS |
| EQ-V06 | Base: p_ullage ≥ p_sat(T_hot) + Δp_sub,  equivalently T_hot ≤ T_sat(p_ullage) − ΔT_sub | Phase constraint (DR-54) | IAPWS-95 p_sat | Base | input_validation.m | PASS |
| EQ-V07 | Ullage gas: p_g V_g = n_g R_u T_g ; V_g = V_gross − V_liq | Ideal gas (N₂ at ≤30 bar, error <1 % at 300–500 K to verify) | Ideal-gas law | — | material_balance.m | PASS |
| EQ-V08 | Vent/breathing: V̇_vent = dV_liq/dt + (V_g/T_g) dT_g/dt − (V_g/p_g) dp_g/dt  (open vent at constant p_g: last term 0) | Ideal gas; for T66 add vapour partial pressure p_v(T) to p_g | Ideal-gas law | Alt-1/Alt-2 | material_balance.m | PASS |
| EQ-V09 | Cool-down vacuum check: p_g,end = p_g,0 (T_g,end/T_g,0)(V_g,0/V_g,end) (closed vapour space); vacuum if p_g,end < P_atm − p_vac,allow | Closed vent case (failure) | Ideal-gas law | — | equipment_sizing.m | PASS |
| EQ-V10 | Thin-wall hoop stress σ_θ = p D / (2 t); preliminary shell t = p R / (S_a E_j − 0.6 p) + CA  (ASME VIII-1 UG-27(c)(1) form — VERIFY, text not accessed) | p internal design pressure; thin wall (t < R/2); S_a parametric (OI-21) | Mechanics of materials; ASME VIII-1 (VERIFY) | t/R < 0.5 | equipment_sizing.m | PASS |

## Hydraulics

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-H01 | Continuity: v = Q_v / (π D²/4) ; Q_v = ṁ/ρ | Incompressible | Fluid mechanics | — | equipment_sizing.m | PASS |
| EQ-H02 | Re = ρ v D / μ | Newtonian (water, T66 — verify Newtonian at cold start) | Fluid mechanics | — | equipment_sizing.m | PASS |
| EQ-H03 | Laminar: f = 64 / Re | Fully developed, Re < 2300 | Hagen–Poiseuille | Re < 2300 | equipment_sizing.m | PASS |
| EQ-H04 | Colebrook (reference): 1/√f = −2 log₁₀[ ε_r/(3.7 D) + 2.51/(Re √f) ] — solved iteratively (Newton on x = 1/√f), tol |Δx| < 1e-10 | Turbulent, rough/smooth commercial pipe | Colebrook (1939) — standard reference | 4000 ≤ Re ≤ 1e8; 0 ≤ ε_r/D ≤ 0.05 | equipment_sizing.m | PASS |
| EQ-H05 | Haaland (explicit check): 1/√f = −1.8 log₁₀[ (ε_r/D/3.7)^1.11 + 6.9/Re ] | Within ≈2 % of Colebrook (literature claim; verified numerically in P09) | Haaland (1983) — standard reference | 4000 ≤ Re ≤ 1e8; ε_r/D ≤ 0.05 | equipment_sizing.m | PASS |
| EQ-H06 | Transitional 2300 ≤ Re < 4000: Churchill (1977) all-regime f = 8[(8/Re)^12 + (A+B)^−1.5]^(1/12), A = {2.457 ln[1/((7/Re)^0.9 + 0.27 ε_r/D)]}^16, B = (37530/Re)^16; result flagged 'transitional — uncertain' | Interpolating correlation; design avoids this regime where possible | Churchill (1977) — standard reference | All Re (flag 2300–4000) | equipment_sizing.m | PASS |
| EQ-H07 | Major loss: ΔP_major = f (L/D) (ρ v²/2) | Fully developed; uniform properties per segment (evaluate at segment mean T) | Darcy–Weisbach (Project §6.5) | Per regime | equipment_sizing.m | PASS |
| EQ-H08 | Minor loss: ΔP_minor = ΣK (ρ v²/2) ; K by 3-K method K = K₁/Re + K_i (1 + K_d / D_n^0.3) with D_n in inches (Darby); 2-K (Hooper) as check | K-coefficients from Darby/Hooper tables (OI-25, not yet opened) | Darby (1999); Hooper (1981) — standard references | Turbulent and laminar fittings | equipment_sizing.m | PASS |
| EQ-H09 | Static: ΔP_static = ρ g Δz | Hydrostatic | Hydrostatics | — | equipment_sizing.m | PASS |
| EQ-H10 | Equipment: ΔP_eq = K_eq ρ v²/2 (strainer/distributor) or HX shell/tube ΔP correlation (P11); ΔP_eq,ref scaled as (Q_v/Q_v,ref)² | Turbulent scaling | Project §6.5 | — | equipment_sizing.m | PASS |
| EQ-H11 | Ergun: ΔP/L = 150 μ (1−φ)² u_s / (φ³ d_p²) + 1.75 ρ (1−φ) u_s² / (φ³ d_p) ; Re_p = ρ u_s d_p / (μ (1−φ)) | Uniform randomly packed bed, Newtonian, no wall effect (D/d_p > 10), d_p = Sauter-mean with sphericity (W-05) | Ergun (1952) — standard reference | Original data range not opened (OI-28). Applicability to a bimodal rock+sand bed at φ 0.22–0.25 is NOT established → result flagged; ±50 % band and bed-ΔP share of the total reported | equipment_sizing.m | PASS |
| EQ-H12 | System curve: H_sys(Q_v) = Δz + Δp_vessel/(ρ g) + Σ[ΔP_fric(Q_v)]/(ρ g) | Vessel ullage pressure difference between source/destination vessels enters explicitly | Project §6.5 | — | equipment_sizing.m | PASS |
| EQ-H13 | Pump head: H = (p_d − p_s)/(ρ g) + (v_d² − v_s²)/(2 g) + (z_d − z_s) | Incompressible | Bernoulli/energy eq. | — | equipment_sizing.m | PASS |
| EQ-H14 | P_hyd = ρ g Q_v H ; P_shaft = P_hyd/η_p ; P_el = P_shaft/η_m ; P_motor,rated ≥ SF · P_shaft (A§5.22) | Design margin on H and Q_v applied before sizing (stated in P09) | Assignment A§5.3, A§5.22 | — | equipment_sizing.m | PASS |
| EQ-H15 | NPSH_a = (p_surface − p_v(T_s))/(ρ g) + z_s − h_f,s ; require NPSH_a ≥ NPSH_r + margin | Base: p_surface = ullage p, p_v = p_sat(T_cold or T_hot of pumped stream) | Pump practice (HI guidance — to open, R7) | — | equipment_sizing.m | PASS |

## Heat loss

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-L01 | Cylindrical wall: R_cyl = ln(r₂/r₁)/(2π k L) ; plane: R_pl = t/(k A) ; convection R_c = 1/(h_c A) | 1-D steady conduction per layer | Incropera et al. (standard text) | — | equipment_sizing.m | PASS |
| EQ-L02 | Radiation: h_rad = ε_rad σ (T_s² + T_∞²)(T_s + T_∞) | Grey diffuse surface to large surroundings at T_∞ (sky temperature not modelled — conservative?) | Incropera et al. | — | equipment_sizing.m | PASS |
| EQ-L03 | Q̇_loss = (T_i − T_amb) / R_tot ; R_tot = R_wall + R_ins + [1/((h_c + h_rad) A_s)] ; surface T_s solved iteratively (h_c, h_rad depend on T_s) | Series resistances; outer film combined | Incropera et al. | — | equipment_sizing.m | PASS |
| EQ-L04 | Natural convection, vertical surface (Churchill–Chu): Nu_L = {0.825 + 0.387 Ra_L^(1/6) / [1 + (0.492/Pr)^(9/16)]^(8/27)}² ; Ra_L = g β ΔT L³/(ν α) | Vertical cylinder treated as plate if D/L ≥ 35/Gr_L^(1/4) | Churchill & Chu (1975), via Incropera | All Ra_L (correlation range) | equipment_sizing.m | PASS |
| EQ-L05 | Forced convection, cylinder in crossflow (Churchill–Bernstein): Nu_D = 0.3 + 0.62 Re_D^½ Pr^⅓ / [1 + (0.4/Pr)^⅔]^¼ · [1 + (Re_D/282000)^(5/8)]^(4/5) | Uniform wind normal to axis | Churchill & Bernstein (1977), via Incropera | Re_D Pr > 0.2 | equipment_sizing.m | PASS |
| EQ-L06 | Roof, forced (flat plate): Nu_L = 0.664 Re_L^½ Pr^⅓ (Re_L < 5e5); mixed: Nu_L = (0.037 Re_L^0.8 − 871) Pr^⅓ (5e5–1e8) | Flat roof, wind parallel | Incropera et al. | 0.6 ≤ Pr ≤ 60 | equipment_sizing.m | PASS |
| EQ-L07 | Roof, natural (hot surface facing up): Nu_L = 0.54 Ra_L^¼ (1e4–1e7); 0.15 Ra_L^⅓ (1e7–1e11); L = A/P | Horizontal plate | Incropera et al. | Ra ranges stated | equipment_sizing.m | PASS |
| EQ-L08 | Mixed convection: Nu³ = Nu_F³ ± Nu_N³ (+ assisting/transverse) | Approximation | Churchill (standard combining rule), via Incropera | — | equipment_sizing.m | PASS |
| EQ-L09 | Floor/foundation: Q̇_floor = (T_i − T_ground)/(R_steel + R_found,ins + R_ground) ; R_ground screening via semi-infinite medium shape factor S = 2D (disk on semi-infinite medium) → R = 1/(S k_soil) | Steady; T_ground = annual mean; cooling-air ducts (if any) not modelled | Incropera shape-factor table | Screening | equipment_sizing.m | PASS |
| EQ-L10 | Thermal bridges: Q̇_tb = f_tb Q̇_body (allowance; f_tb from nozzle/support count) or ΣQ̇_fin (nozzle as fin) | Screening allowance (assumption to register in P08) | Project §6.7 | — | equipment_sizing.m | PASS |
| EQ-L11 | Cool-down ODE: Σ(m cₚ)_eff dT/dt = −Q̇_loss(T, T_amb(t)) ; analytic check for constant properties: T(t) = T_amb + (T₀ − T_amb) exp(−t / (m cₚ R_tot)) | Lumped (well-mixed) or per node | Energy balance | Bi of tank fluid not limiting (stratified case solved per node) | energy_balance.m | PASS |

## HX

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-X01 | ΔT_lm = (ΔT₁ − ΔT₂)/ln(ΔT₁/ΔT₂); ΔT₁ = T_h,in − T_c,out, ΔT₂ = T_h,out − T_c,in (counterflow); if |ΔT₁−ΔT₂|<1e-6 K use arithmetic mean | Counterflow | Incropera et al. | ΔT₁, ΔT₂ > 0 | equipment_sizing.m | PASS |
| EQ-X02 | Q̇ = U A F ΔT_lm,cf (shell-and-tube with F correction, Bowman charts/equations) | F ≥ 0.8 design rule | Incropera / Kern (standard) | F ≥ 0.8 | equipment_sizing.m | PASS |
| EQ-X03 | ε-NTU (counterflow): ε = [1 − exp(−NTU(1−C_r))]/[1 − C_r exp(−NTU(1−C_r))]; NTU = UA/C_min; C_r = C_min/C_max; C_r = 1: ε = NTU/(1+NTU) | Constant properties | Incropera et al. | — | equipment_sizing.m | PASS |
| EQ-X04 | 1/U = 1/h_h + R_f,h + t_w/k_w + R_f,c + 1/h_c (thin wall, area-referenced) | Fouling factors assumed (P11) | Incropera et al. | — | equipment_sizing.m | PASS |

## Storage model

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-T01 | Alt-1 two-phase (Schumann) model: φ ρ_f cₚ,f (∂T_f/∂t + u_i ∂T_f/∂z) = h_v (T_s − T_f) + ∂/∂z(k_eff ∂T_f/∂z) − Q̇'''_wall ; (1−φ) ρ_s cₚ,s ∂T_s/∂t = h_v (T_f − T_s); u_i = u_s/φ | 1-D, uniform flow distribution, lumped particle (Bi_p < 0.1 to check) | Schumann (1929) — standard reference | Bi_p check | energy_balance.m | PASS |
| EQ-T02 | h_v = a_s h_fs ; a_s = 6(1−φ)/d_p ; Nu_p = h_fs d_p/k_f = 2 + 1.1 Re_p^0.6 Pr^⅓ (Wakao–Kaguei) | Spheres; Re_p range 3–10000 (to verify) | Wakao & Kaguei (1982) — standard reference | Verify range in P07 | energy_balance.m | PASS |
| EQ-T03 | Base stratified water tank: 1-D multi-node plug-flow with effective axial conduction k_eff = k_f + k_mix (inlet mixing factor) ; node energy: ρ cₚ V_n dT_n/dt = ṁ cₚ (T_{n±1} − T_n) + (k_eff A/Δz)(T_{n+1} − 2T_n + T_{n−1}) − U_n A_n (T_n − T_amb) | Diffuser inlets; no buoyant inversion (enforced by mixing T inversion) | Standard stratified-tank node model (textbook; e.g., Duffie & Beckman multi-node) | — | energy_balance.m | PASS |
| EQ-T04 | Alt-2 concrete: per tube-register segment, lumped two-node (HTF ↔ concrete) with effective radial resistance R_c = ln(r_eq/r_o)/(2π k_c L) ; r_eq from tube pitch | Screening (no 2-D FE) | Laing et al. 2008 module geometry; conduction theory | Pitch/geometry from SRC-09 | energy_balance.m | PASS |

## Entropy

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-E01 | Transient: dS_cv/dt = ΣṁS_in − ΣṁS_out + Σ Q̇ₖ/Tₖ + Ṡ_gen (sign as EQ-A5.4) | Accumulation for storage cycles (DR-07/22) | Bejan / Kotas (standard) | — | entropy_exergy.m | PASS |
| EQ-E02 | Liquid: ds = cₚ dT/T − (β/ρ) dP ; T66: Δs = ∫cₚ(T)/T dT (β-term neglected if β Δp/ρ < 1 % of ∫cₚ/T dT — check) ; water: s(T,p) from IAPWS-95 | Incompressible-with-expansion model | Thermodynamic identity | — | entropy_exergy.m | PASS |
| EQ-E03 | Heat transfer across finite ΔT: Ṡ_gen,HT = Q̇ (1/T_c − 1/T_h) ; heat loss to ambient: Ṡ_gen,loss = Q̇_loss (1/T₀ − 1/T_tank) (outside the CV boundary at T₀) | Boundary temperatures defined | Bejan | — | entropy_exergy.m | PASS |
| EQ-E04 | Pressure-drop (adiabatic incompressible flow): Ṡ_gen,ΔP ≈ ṁ ΔP/(ρ T_m) | Incompressible, adiabatic | Bejan | — | entropy_exergy.m | PASS |
| EQ-E05 | Mixing/stratification degradation: S_gen,mix = Σ m_i cₚ ln(T_mix/T_i) (adiabatic mixing of parcels) | Constant cₚ per parcel (or ∫ for T66) | Bejan | — | entropy_exergy.m | PASS |

## Exergy

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-E06 | Specific flow exergy: ex = (h − h₀) − T₀ (s − s₀) ; water from IAPWS-95 h,s at (T,p) and (T₀,P₀) | Physical exergy only; chemical exergy NOT APPLICABLE (no composition change) | Kotas (standard) | — | entropy_exergy.m | PASS |
| EQ-E07 | Constant-cₚ incompressible form: ex = cₚ[(T − T₀) − T₀ ln(T/T₀)] + v(P − P₀). ACCEPTABLE only if (i) cₚ varies <2 % over [T₀,T] or ∫cₚ form used, and (ii) single phase. T66 cₚ varies 1.58→2.57 kJ/kg·K → use ∫ form; water → use EQ-E06 | See acceptability conditions | Kotas / Bejan | Conditions (i),(ii) | entropy_exergy.m | PASS |
| EQ-E08 | Heat exergy: Ėx_Q = Q̇ (1 − T₀/T_b) ; electrical/shaft work: Ėx_W = Ẇ (pure exergy) | T_b boundary temperature | Kotas | — | entropy_exergy.m | PASS |
| EQ-E09 | Exergy efficiencies: η_ex,st = Ex_dis,product / Ex_ch,in ; η_ex,rt = Ėx(S-302)/Ėx(S-101 net) per KPI file | Cycle-integrated | KPI_Definitions | — | entropy_exergy.m | PASS |
| EQ-X10 | Transient exergy balance with accumulation (DR-07): dEx_cv/dt = ΣĖx_in − ΣĖx_out + Σ(1−T₀/Tₖ)Q̇ₖ − Ẇ − Ė_D | Proposed extension of EQ-A5.5b (user decision OI-07) | Kotas | — | entropy_exergy.m | PASS |

## Cost

| ID | Equation | Assumptions | Source | Validity | Module | Dim. |
|---|---|---|---|---|---|---|
| EQ-C01 | Escalation: C₂ = C₁ · (CEPCI₂ / CEPCI₁) ; currency at FBIL rate (dated) | Index applicability (US basis → India location factor to declare) | Turton et al. (standard) | Screening | economics.m | PASS |
| EQ-C02 | Capacity scaling: C = C_ref (S/S_ref)^n_s | n_s from source | Turton/Peters–Timmerhaus (standard) | Within correlation size range | economics.m | PASS |
| EQ-C03 | CRF = i(1+i)^n/[(1+i)^n − 1] | End-of-year payments | Engineering economics (standard) | i > 0 | economics.m | PASS |
| EQ-C04 | LCOH = (CAPEX·CRF + OPEX_annual) / E_delivered,annual | Delivered heat at S-302 | Engineering economics | — | economics.m | PASS |
| EQ-C05 | Extended CAPEX (DR-12): EQ-A16.17 + C_medium + C_insulation + C_electrical + C_commissioning (explicit lines rather than lumped in Σ) | Proposed (OI-09) | Project §15 | — | economics.m | PASS |
| EQ-C06 | Extended OPEX (DR-13): EQ-A17.12 + C_medium_makeup + C_inspection + C_downtime | Proposed (OI-09) | Project §15 | — | economics.m | PASS |
