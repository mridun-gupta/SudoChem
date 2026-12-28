# ENERGY-025 — KPI Definitions DRAFT v0.1 (P02)

All KPIs are defined **at the boundary in `04_drawings/Boundary_Diagram`**. The same formulas apply to the base case and both alternatives (P§8.6), so the comparison is consistent. Values are computed later (P07–P15, then MATLAB).

**Integration and sign conventions**
- Cycle quantities are integrals over one full daily cycle (t₀ → t₀ + 24 h) that **returns to the same stored state**, so ΔE_stored = 0 over the cycle unless stated.
- Heat into the control volume is positive (DR-11).
- Ėx denotes exergy rate (W) and Ex exergy (J) (DR-08).
- Internal units are SI. Reporting units (MWh_th, kWh_el, INR) are conversions only.

## 1. Definitions

| KPI | Symbol | Formula | Unit (SI → report) | Notes |
|---|---|---|---|---|
| Nominal stored energy | E_nom | E_nom = Σ_k M_k ∫_{T_cold}^{T_hot} c_p,k(T) dT  (+ M·Δh_fus for latent media) | J → MWh_th | k = storage media (fluid, filler). Uses the temperature-dependent c_p (P§6.2.1). Constant-c_p form reported for comparison only (DR-21) |
| Usable stored energy | E_use | E_use = ∫_{discharge} Q̇_S302(t) dt, counted only while T_S302 ≥ T_min | J → MWh_th | Product-side (user) energy. Excludes heel/dead inventory and the thermocline-degraded fraction |
| Usable fraction | f_use | f_use = E_use / E_nom | – | Nominal vs usable distinction (P§6.3.18) |
| Charge energy (storage side) | E_ch | E_ch = ∫_{charge} ṁ_S101 (h_S101 − h_S102) dt | J | Heat entering the boundary from the heat source |
| Discharge energy (storage side) | E_dis | E_dis = ∫_{discharge} ṁ_S201 (h_S201 − h_S202) dt | J | Heat leaving the storage medium into HX-D |
| Storage (thermal) efficiency | η_st | η_st = E_dis / E_ch (cycle, ΔE_stored = 0) | – | Captures storage heat loss and charge-HX loss |
| Round-trip thermal efficiency | η_rt | η_rt = E_use / (E_ch + E_aux,th) | – | E_aux,th = heat added by tracing/immersion heaters to keep the medium above its freeze margin. Captures storage + HX-D + parasitic heat |
| Discharge-HX effectiveness (diagnostic) | η_HXD | η_HXD = E_use / E_dis | – | Separates HX losses from storage losses |
| Exergy efficiency | η_ex | η_ex = Ex_use / (Ex_ch + W_el + Ex_aux) | – | Ex_use = ∫ ṁ_user [(h_S302 − h_S301) − T₀(s_S302 − s_S301)] dt; Ex_ch = ∫ ṁ_S101 [(h_S101 − h_S102) − T₀(s_S101 − s_S102)] dt; W_el = pump electrical energy (pure exergy, TI-45); Ex_aux = electrical heater/tracing energy. Dead state T₀, P₀ per DBP-31 |
| Exergy destruction | Ex_D | Ex_D = T₀ · S_gen (cycle) | J | A§5.5a, integrated over the cycle |
| Heat-loss rate | Q̇_loss | Q̇_loss = Σ_surfaces Q̇_i (shell, roof, floor, nozzles, supports) | W | At design ambient (DBP-27/28/29) and wind (DBP-30); evaluated in P08 |
| Daily loss fraction | f_loss | f_loss = 100 · Q̇_loss · 86 400 / E_nom | % per day | Compared with DBP-24 |
| Daily temperature decay (hold) | ΔT_day | ΔT_day = Q̇_loss · 86 400 / (Σ_k M_k c̄_p,k) | K per day | c̄_p = mean over the holding temperature. For a sealed tank with no flow, from m c_p dT/dt = −Q̇_loss (P08) |
| Total circuit pressure drop | ΔP_tot,c | ΔP_tot,c = ΔP_major + ΔP_minor + ΔP_equip (+ ΔP_bed) | Pa → bar | Per circuit c ∈ {charge, discharge}. **Excludes** static head and vessel internal pressure, which are reported separately (SR-4) |
| Pump electrical power | P_el | P_el = ρ g Q_v H_p / (η_p η_m) | W | A§5.3 with motor efficiency (DR-20). H_p includes static head |
| Specific pumping energy | e_pump | e_pump = W_el,pump / E_use, with W_el,pump = ∫ P_el dt | J_el/J_th → kWh_el/MWh_th | Cycle basis |
| Gross vessel volume | V_gross | V_gross = Σ tanks (V_working + V_heel + V_expansion + V_ullage) | m³ | P07 (DR-19) |
| Specific volume | v_E | v_E = V_gross / E_use | m³/J → m³/MWh_th | |
| Plot footprint | A_plot | A_plot = Σ tank footprints incl. foundation and ring-wall clearance + pump/HX area | m² | Preliminary layout (P11) |
| Specific CAPEX | c_CAPEX | c_CAPEX = CAPEX / E_use | INR/J → INR/kWh_th | Storage-boundary CAPEX only (solar field excluded) |
| Annual OPEX | OPEX_a | Extended §17 form (DR-13): fixed + variable | INR/yr | Includes medium make-up, inspection, tracing/pump electricity, labour, maintenance, downtime |
| Capital recovery factor | CRF | CRF = i(1+i)ⁿ / ((1+i)ⁿ − 1) | 1/yr | i = discount rate (MD-48), n = DBP-22 |
| Levelised cost of delivered heat (storage adder) | LCOH_st | LCOH_st = (CAPEX · CRF + OPEX_a + C_heat,a) / E_use,a | INR/yr ÷ J/yr → INR/kWh_th | E_use,a = N_cyc · E_use · A. C_heat,a = value of charged heat (TI-28; 0 under option a) |
| Availability | A | A = t_available / t_required over the year | – | t_required = storage-service hours (300 × 8 h for DB-2). Planned downtime outside operating days is excluded |
| Constraint margins (operating window) | m_j | e.g., T_cold − (T_freeze + ΔT_margin); T_max,medium − T_hot; NPSHa − NPSHr; v_max − v | K, m, m/s | Reported per constraint for the operating-window recommendation (A§2.10) |

## 2. Dimensional check (P02 acceptance)

| KPI | LHS unit | RHS unit | Result |
|---|---|---|---|
| E_nom | J | kg · J kg⁻¹ K⁻¹ · K = J | PASS |
| E_use, E_ch, E_dis | J | W · s = J; kg s⁻¹ · J kg⁻¹ · s = J | PASS |
| η_st, η_rt, η_HXD, f_use | – | J / J | PASS |
| η_ex | – | J / (J + J + J), each Ex term = kg s⁻¹ · (J kg⁻¹ − K · J kg⁻¹ K⁻¹) · s = J | PASS |
| Ex_D | J | K · J K⁻¹ | PASS |
| f_loss | % day⁻¹ | W · (s day⁻¹) / J = day⁻¹ (× 100) | PASS |
| ΔT_day | K day⁻¹ | W · s day⁻¹ / (kg · J kg⁻¹ K⁻¹) = K day⁻¹ | PASS |
| ΔP_tot | Pa | f(–)·(L/D)(–)·ρv²/2 (kg m⁻³ · m² s⁻² = Pa); ΣK · ρv²/2 = Pa | PASS |
| P_el | W | kg m⁻³ · m s⁻² · m³ s⁻¹ · m / (–) = kg m² s⁻³ = W | PASS |
| e_pump | – (J/J) | J / J | PASS |
| v_E | m³ J⁻¹ | m³ / J | PASS |
| c_CAPEX | INR J⁻¹ | INR / J | PASS |
| CRF | yr⁻¹ | (yr⁻¹ · –)/(–), with i in yr⁻¹ | PASS |
| LCOH_st | INR J⁻¹ | (INR · yr⁻¹ + INR yr⁻¹ + INR yr⁻¹) / (J yr⁻¹) | PASS |
| A | – | h / h | PASS |

These checks are symbolic (by inspection). The numeric checks in code come in P06 (`Dimensional_Checks.md`) and P22.

## 3. KPI set for the base vs alternatives comparison (P03, P15)
Primary: E_use, f_use, η_st, η_rt, η_ex, f_loss, ΔP_tot (discharge), e_pump, V_gross, A_plot, c_CAPEX, LCOH_st.
Secondary: ΔT_day, A, constraint margins, OPEX_a.
