"""P06 — equation register, variable dictionary and dimensional checks.
Dimensional checks are executed with pint: each side is evaluated with unit-valued
quantities in the declared SI units and the dimensionality of LHS and RHS compared.
No design numbers are produced.
"""
import csv, math
import pint
ureg = pint.UnitRegistry()
Q_ = ureg.Quantity
R = "/home/claude/ENERGY025"

# ------------------------------------------------------------------ variable dictionary
# symbol, meaning, SI unit (pint string), MATLAB name, module, notes, A§22 row
V = [
 ("ṁ","Mass flow rate (general)","kg/s","mdot","material_balance","A§22.1 (kg·s⁻¹)","A§22.1"),
 ("ṁ_in, ṁ_out","Mass flow into/out of control volume","kg/s","mdot_in, mdot_out","material_balance","","A§22.1"),
 ("ṁ_product","Product stream mass flow (S-302 side; TI-02)","kg/s","mdot_product","material_balance","Template term: delivered-heat stream","A§22.1"),
 ("ṁ_recycle","Recirculation R-401","kg/s","mdot_recycle","material_balance","","A§22.1"),
 ("ṁ_waste","Drain/vent/degraded medium W-703, V-702","kg/s","mdot_waste","material_balance","","A§22.1"),
 ("ṁᵢ","Component i mass flow (medium, N₂, make-up)","kg/s","mdot_i","material_balance","","A§22.1"),
 ("M, M_k","Inventory in control volume / tank k","kg","M_inv","material_balance","","—"),
 ("t","Time","s","t_s","energy_balance","","—"),
 ("τ","Residence/discharge duration (TI-18)","s","tau_s","equipment_sizing","","—"),
 ("εₘ","Mass-balance closure error","%","eps_mass_pct","validation_checks","A§7.12","—"),
 ("ε_floor","Small positive floor in εₘ denominator","kg/s","eps_floor","validation_checks","DR-10; value OI-08","—"),
 ("Q̇","Heat rate","W","Qdot_W","energy_balance","A§22.2 (W or kW)","A§22.2"),
 ("Q","Stored/transferred heat (energy)","J","Q_J","energy_balance","","—"),
 ("T, T_in, T_out","Temperature","K","T_K","property_models","°C only for display (A§22.3)","A§22.3"),
 ("P, p","Pressure (absolute unless noted)","Pa","P_Pa","property_models","bar(a) display; vessel P ≠ line ΔP (SR-4)","A§22.3"),
 ("ΔP","Pressure difference/loss in a flow path","Pa","dP_Pa","equipment_sizing","Hydraulic loss, not vessel pressure","—"),
 ("ρ","Density","kg/m**3","rho","property_models","","A§22.4"),
 ("μ","Dynamic viscosity","Pa*s","mu","property_models","","A§22.4"),
 ("ν","Kinematic viscosity","m**2/s","nu","property_models","","—"),
 ("cₚ","Specific heat capacity","J/(kg*K)","cp","property_models","","A§22.4"),
 ("k","Thermal conductivity","W/(m*K)","k_th","property_models","","—"),
 ("h (specific)","Specific enthalpy","J/kg","h_spec","property_models","","—"),
 ("s","Specific entropy","J/(kg*K)","s_spec","property_models","","—"),
 ("β","Volumetric thermal expansion coefficient","1/K","beta_vol","property_models","A§22.6 model factor","A§22.6"),
 ("Pr","Prandtl number","dimensionless","Pr","property_models","","—"),
 ("A","Area","m**2","A_m2","equipment_sizing","","A§22.5"),
 ("V","Volume","m**3","V_m3","equipment_sizing","","A§22.5"),
 ("D","Diameter","m","D_m","equipment_sizing","","A§22.5"),
 ("H","Pump head / height","m","H_m","equipment_sizing","Head (pump) or vessel height — distinguished by subscript","A§22.5"),
 ("Q_v","Volumetric flow","m**3/s","Qv","equipment_sizing","","—"),
 ("U","Overall heat-transfer coefficient","W/(m**2*K)","U_W_m2K","equipment_sizing","","—"),
 ("ΔT_lm","Log-mean temperature difference","K","dTlm","equipment_sizing","","—"),
 ("F","LMTD correction factor","dimensionless","F_lmtd","equipment_sizing","","—"),
 ("η_p, η_m","Pump, motor efficiency","dimensionless","eta_pump, eta_motor","equipment_sizing","A§22.6","A§22.6"),
 ("SF","Motor service factor","dimensionless","SF_motor","equipment_sizing","A§5.22","A§22.6"),
 ("g","Gravitational acceleration","m/s**2","g","input_validation","9.80665","—"),
 ("v","Mean flow velocity","m/s","v_ms","equipment_sizing","","—"),
 ("Re","Reynolds number","dimensionless","Re","equipment_sizing","","—"),
 ("f","Darcy friction factor","dimensionless","f_D","equipment_sizing","Darcy (not Fanning)","—"),
 ("ε_r","Absolute pipe roughness","m","eps_rough","property_models","A-045","—"),
 ("L","Length (pipe, bed)","m","L_m","equipment_sizing","","—"),
 ("K","Minor-loss coefficient","dimensionless","K_minor","equipment_sizing","","—"),
 ("φ (bed)","Bed void fraction ε_b","dimensionless","eps_bed","equipment_sizing","Symbol φ used to avoid clash with εₘ","A§22.6"),
 ("d_p","Particle (Sauter-mean) diameter","m","d_p","equipment_sizing","W-05","—"),
 ("u_s","Superficial velocity in bed","m/s","u_sup","equipment_sizing","","—"),
 ("NPSH_a, NPSH_r","Net positive suction head available/required","m","NPSHa, NPSHr","equipment_sizing","","—"),
 ("Ṡ, Ṡ_gen","Entropy flow / generation rate","W/K","Sdot, Sgen","entropy_exergy","A§22.7","A§22.7"),
 ("Ėx, Ė_D","Exergy rate / exergy destruction","W","Exdot, ExD","entropy_exergy","A§22.7","A§22.7"),
 ("ex","Specific flow exergy","J/kg","ex_spec","entropy_exergy","","—"),
 ("T₀, P₀","Dead-state temperature/pressure","K; Pa","T0, P0","entropy_exergy","298.15 K, 101325 Pa (DBP-31)","A§22.7"),
 ("Ẇ","Work/power rate (shaft, electrical)","W","Wdot","energy_balance","Sign: + done BY system","—"),
 ("E_cv","Energy content of control volume","J","E_cv","energy_balance","","—"),
 ("Ḣ","Enthalpy flow ṁh","W","Hdot","energy_balance","","—"),
 ("σ","Stefan–Boltzmann constant","W/(m**2*K**4)","sigma_SB","property_models","5.670374419e-8","—"),
 ("ε_rad","Surface emissivity","dimensionless","emis","property_models","A-043","—"),
 ("h_c","Convective heat-transfer coefficient","W/(m**2*K)","h_conv","equipment_sizing","","—"),
 ("Nu, Ra, Gr","Nusselt, Rayleigh, Grashof numbers","dimensionless","Nu, Ra","equipment_sizing","","—"),
 ("α_th","Thermal diffusivity","m**2/s","alpha_th","property_models","","—"),
 ("R_th","Thermal resistance","K/W","R_th","equipment_sizing","","—"),
 ("t_w","Wall/insulation thickness","m","t_wall, t_ins","equipment_sizing","","—"),
 ("S_a","Allowable stress","Pa","S_allow","equipment_sizing","OI-21 — parametric","—"),
 ("E_j","Weld joint efficiency","dimensionless","E_joint","equipment_sizing","","—"),
 ("f_use","Usable fraction of nominal capacity","dimensionless","f_use","energy_balance","U-11","A§22.6"),
 ("ϕ_max, ϕ_min","Maximum/minimum fill fraction","dimensionless","fill_max, fill_min","equipment_sizing","","A§22.6"),
 ("C_x","Cost item","INR","C_*","economics","INR 2026","—"),
 ("F_install","Installation factor","dimensionless","F_install","economics","","—"),
 ("CEPCI","Chemical Engineering Plant Cost Index","dimensionless","CEPCI","economics","","—"),
 ("i, n","Discount rate, life","1/yr; yr","i_disc, n_life","economics","","—"),
 ("CRF","Capital recovery factor","1/yr","CRF","economics","","—"),
 ("LCOH","Levelised cost of delivered heat","INR/J","LCOH","economics","Displayed INR/kWh_th","—"),
 ("PV, MV, SP","Process variable, manipulated variable, set point","tag-dependent","PV, MV, SP","control_logic","A§22.8","A§22.8"),
 ("h_v","Volumetric fluid–solid heat-transfer coefficient","W/(m**3*K)","h_vol","energy_balance","Alt-1 thermocline","—"),
 ("a_s","Specific surface area of bed","1/m","a_s","energy_balance","6(1−φ)/d_p","—"),
 ("ΔT_sub","Subcooling margin below T_sat","K","dT_sub","input_validation","Base case","—"),
 ("z","Elevation","m","z_m","equipment_sizing","","—"),
 ("n_g","Moles of gas in ullage","mol","n_gas","material_balance","","—"),
 ("R_u","Universal gas constant","J/(mol*K)","R_u","property_models","8.314462618","—"),
]

# ------------------------------------------------------------------ equations
# id, group, equation text, assumptions, source, validity, module, lhs, rhs (pint exprs using sym dict)
U = lambda s: Q_(1, s)
sym = dict(
 mdot=U("kg/s"), M=U("kg"), t=U("s"), Qdot=U("W"), Q=U("J"), cp=U("J/(kg*K)"), T=U("K"), P=U("Pa"),
 dP=U("Pa"), rho=U("kg/m**3"), mu=U("Pa*s"), nu=U("m**2/s"), k=U("W/(m*K)"), h=U("J/kg"), s=U("J/(kg*K)"),
 beta=U("1/K"), A=U("m**2"), V=U("m**3"), D=U("m"), H=U("m"), Qv=U("m**3/s"), Uht=U("W/(m**2*K)"),
 g=U("m/s**2"), v=U("m/s"), L=U("m"), eps=U("m"), dp_=U("m"), us=U("m/s"), Sdot=U("W/K"), Ex=U("W"),
 ex=U("J/kg"), W=U("W"), E=U("J"), sigma=U("W/(m**2*K**4)"), hc=U("W/(m**2*K)"), alpha=U("m**2/s"),
 Rth=U("K/W"), tw=U("m"), Sa=U("Pa"), C=U("dimensionless")*1, CRF=U("1/yr"), i=U("1/yr"), n=U("yr"),
 hv=U("W/(m**3*K)"), a_s=U("1/m"), z=U("m"), ng=U("mol"), Ru=U("J/(mol*K)"), Ey=U("J/yr"),
 one=U("dimensionless"), pct=U("percent"), INR=U("dimensionless"), INRyr=U("1/yr"),
)
EQ = [
# --- assignment verbatim
("EQ-A5.1","Mass","ṁ_in = ṁ_product + ṁ_recycle + ṁ_waste + dM/dt (verbatim A§5.1)","Control volume per tank or plant; no reaction","Assignment A§5.1","All modes","material_balance","mdot","mdot+mdot+mdot+M/t"),
("EQ-A5.2a","Energy","Q̇ = ṁ Cₚ (T_out − T_in) (verbatim A§5.2)","Constant cₚ over [T_in,T_out]; single phase; see EQ-S03 bound","Assignment A§5.2","Single-phase liquid","energy_balance","Qdot","mdot*cp*T"),
("EQ-A5.2b","HX","Q̇ = U A ΔT_lm (verbatim A§5.2)","Pure counterflow, or F applied (EQ-X02); constant U","Assignment A§5.2; Incropera et al.","Steady state","equipment_sizing","Qdot","Uht*A*T"),
("EQ-A5.3","Pump","P_shaft = ρ g Q_v H / η_p (verbatim A§5.3)","Incompressible liquid","Assignment A§5.3","η_p from A/U-15","equipment_sizing","W","rho*g*Qv*H/one"),
("EQ-A5.4","Entropy","Ṡ_gen = ΣṠ_out − ΣṠ_in − Σ(Q̇ₖ/Tₖ) ≥ 0 (verbatim A§5.4); sign: Q̇ₖ positive INTO the CV at boundary temperature Tₖ","Steady state (transient form EQ-E01)","Assignment A§5.4","All","entropy_exergy","Sdot","Sdot-Sdot-Qdot/T"),
("EQ-A5.5a","Exergy","Ė_D = T₀ Ṡ_gen (verbatim A§5.5; Gouy–Stodola)","Dead state T₀","Assignment A§5.5","All","entropy_exergy","Ex","T*Sdot"),
("EQ-A5.5b","Exergy","Ex_in + Ex_fuel = Ex_product + Ex_waste + Ė_D (verbatim A§5.5)","Steady/cycle-integrated; heat-loss exergy counted in Ex_waste; accumulation per DR-07 → EQ-X10","Assignment A§5.5","Cycle basis","entropy_exergy","Ex+Ex","Ex+Ex+Ex"),
("EQ-A5.6a","HX","A = Q̇ / (U ΔT_lm) (verbatim A§5.6)","As EQ-A5.2b","Assignment A§5.6","—","equipment_sizing","A","Qdot/(Uht*T)"),
("EQ-A5.6b","Vessel","V_working = Q_v τ (verbatim A§5.6); here Q_v = discharge volumetric flow, τ = discharge duration (TI-18)","Constant Q_v; base two-medium-zone tank; superseded by inventory method EQ-V01 for sizing, kept as check","Assignment A§5.6","Base/Alt-1","equipment_sizing","V","Qv*t"),
("EQ-A7.12","Mass","εₘ = 100 (Σṁ_in − Σṁ_out − dM/dt) / max(Σṁ_in, ε_floor) (verbatim A§7.12)","ε_floor > 0 (DR-10, OI-08); cycle-averaged when Σṁ_in → 0 in hold","Assignment A§7.12","All","validation_checks","pct","100*pct*(mdot-mdot-M/t)/mdot"),
("EQ-A8.15","Energy","ΣĤ_in + Q̇ − Ẇ = ΣĤ_out + dE_cv/dt (verbatim A§8.15); Q̇ + into CV, Ẇ + done BY CV (pump work enters as Ẇ<0)","KE, PE of streams neglected (check: v²/2 ≪ Δh)","Assignment A§8.15","All","energy_balance","W+Qdot-W","W+E/t"),
("EQ-A16.17","Cost","CAPEX = Σ C_equipment,i F_install,i + C_piping + C_I&C + C_civil + C_engineering + C_contingency (verbatim A§16.17)","Screening class; INR 2026","Assignment A§16.17","Screening ±30/50 %","economics","C","C*one+C+C+C+C+C"),
("EQ-A17.12","Cost","OPEX_annual = C_feed + C_utilities + C_labour + C_consumables + C_maintenance + C_waste − C_byproduct (verbatim A§17.12)","C_feed = value of charged heat (TI-28, OI-11); C_byproduct = 0","Assignment A§17.12","Annual","economics","INRyr","INRyr+INRyr+INRyr+INRyr+INRyr+INRyr-INRyr"),
# --- storage energy
("EQ-S01","Storage","Q = m ∫_{T_cold}^{T_hot} cₚ(T) dT  (= m [h(T_hot,p) − h(T_cold,p)] for water via EOS)","Sensible, single phase; p effect via EOS","Project §6.2","Window of PR-W/T/F/C","energy_balance","Q","M*cp*T"),
("EQ-S02","Storage","Q ≈ m c̄ₚ ΔT with c̄ₚ = cₚ(T_mean)","Constant-cₚ approximation","Project §6.2","Only where EQ-S03 bound ≤0.5 %","energy_balance","Q","M*cp*T"),
("EQ-S03","Storage","Error bound: |m∫cₚdT − m cₚ(T_m)ΔT| = m |cₚ''(ξ)| ΔT³/24 (mid-point rule remainder)","cₚ twice differentiable","Numerical analysis (mid-point rule)","—","energy_balance","Q","M*cp/(T*T)*T**3"),
("EQ-S04","Storage","Q = m_s∫cₚ,s dT + m_f∫cₚ,f dT  (thermocline: filler + oil; concrete: concrete + steel + oil hold-up)","Thermal equilibrium at end states","Project §6.2","Alt-1/Alt-2","energy_balance","Q","M*cp*T+M*cp*T"),
("EQ-S05","Storage","Q_lat = m [∫_{T_c}^{T_m} cₚ,s dT + Δh_fus + ∫_{T_m}^{T_h} cₚ,l dT]  — PCM; NOT APPLICABLE (no PCM case selected)","Kept for completeness (A§5.21)","Project §6.2","n/a","energy_balance","Q","M*(cp*T+h+cp*T)"),
("EQ-S06","Storage","E_use = f_use · E_nom ; E_nom = EQ-S01/S04 between T_hot and T_cold","f_use from stratification/thermocline model or U-11 band","KPI_Definitions","—","energy_balance","E","one*E"),
("EQ-S07","Storage","η_st = Q_dis / Q_ch (cycle) ; round-trip η_rt = Q_S302 / Q_S101","Cycle-integrated","KPI_Definitions","—","energy_balance","one","Q/Q"),
# --- inventory / vessel
("EQ-V01","Vessel","dM_k/dt = Σṁ_in,k − Σṁ_out,k (per tank k)","No reaction","Mass conservation","All","material_balance","M/t","mdot-mdot"),
("EQ-V02","Vessel","V_liq = M / ρ(T)  (ρ(T,p) for water) ; level h_L = V_liq / (π D²/4)","Vertical cylinder, flat bottom; stratified ρ via node average","Geometry","—","equipment_sizing","V","M/rho"),
("EQ-V03","Vessel","V_gross = (V_work + V_heel) / ϕ_max ; V_heel = ϕ_min V_gross (pump submergence/vortex)","ϕ_max set by thermal expansion + ullage","Project §6.3","—","equipment_sizing","V","(V+V)/one"),
("EQ-V04","Vessel","ΔV_exp = M [1/ρ(T_hot) − 1/ρ(T_cold)]  (thermal expansion of inventory)","Fixed mass","Project §6.3","—","equipment_sizing","V","M/rho-M/rho"),
("EQ-V05","Vessel","p_bottom = p_ullage + ρ g h_L  (vessel internal pressure at shell bottom — NOT line ΔP, SR-4)","Hydrostatic; stratified ρ integrated if needed","Hydrostatics","—","equipment_sizing","P","P+rho*g*H"),
("EQ-V06","Vessel","Base: p_ullage ≥ p_sat(T_hot) + Δp_sub,  equivalently T_hot ≤ T_sat(p_ullage) − ΔT_sub","Phase constraint (DR-54)","IAPWS-95 p_sat","Base","input_validation","P","P+P"),
("EQ-V07","Vessel","Ullage gas: p_g V_g = n_g R_u T_g ; V_g = V_gross − V_liq","Ideal gas (N₂ at ≤30 bar, error <1 % at 300–500 K to verify)","Ideal-gas law","—","material_balance","P*V","ng*Ru*T"),
("EQ-V08","Vessel","Vent/breathing: V̇_vent = dV_liq/dt + (V_g/T_g) dT_g/dt − (V_g/p_g) dp_g/dt  (open vent at constant p_g: last term 0)","Ideal gas; for T66 add vapour partial pressure p_v(T) to p_g","Ideal-gas law","Alt-1/Alt-2","material_balance","V/t","V/t+V/T*T/t-V/P*P/t"),
("EQ-V09","Vessel","Cool-down vacuum check: p_g,end = p_g,0 (T_g,end/T_g,0)(V_g,0/V_g,end) (closed vapour space); vacuum if p_g,end < P_atm − p_vac,allow","Closed vent case (failure)","Ideal-gas law","—","equipment_sizing","P","P*one"),
("EQ-V10","Vessel","Thin-wall hoop stress σ_θ = p D / (2 t); preliminary shell t = p R / (S_a E_j − 0.6 p) + CA  (ASME VIII-1 UG-27(c)(1) form — VERIFY, text not accessed)","p internal design pressure; thin wall (t < R/2); S_a parametric (OI-21)","Mechanics of materials; ASME VIII-1 (VERIFY)","t/R < 0.5","equipment_sizing","tw","P*L/(Sa*one-P)+tw"),
# --- hydraulics
("EQ-H01","Hydraulics","Continuity: v = Q_v / (π D²/4) ; Q_v = ṁ/ρ","Incompressible","Fluid mechanics","—","equipment_sizing","v","Qv/A"),
("EQ-H02","Hydraulics","Re = ρ v D / μ","Newtonian (water, T66 — verify Newtonian at cold start)","Fluid mechanics","—","equipment_sizing","one","rho*v*D/mu"),
("EQ-H03","Hydraulics","Laminar: f = 64 / Re","Fully developed, Re < 2300","Hagen–Poiseuille","Re < 2300","equipment_sizing","one","64/one"),
("EQ-H04","Hydraulics","Colebrook (reference): 1/√f = −2 log₁₀[ ε_r/(3.7 D) + 2.51/(Re √f) ] — solved iteratively (Newton on x = 1/√f), tol |Δx| < 1e-10","Turbulent, rough/smooth commercial pipe","Colebrook (1939) — standard reference","4000 ≤ Re ≤ 1e8; 0 ≤ ε_r/D ≤ 0.05","equipment_sizing","one","eps/D+one/one"),
("EQ-H05","Hydraulics","Haaland (explicit check): 1/√f = −1.8 log₁₀[ (ε_r/D/3.7)^1.11 + 6.9/Re ]","Within ≈2 % of Colebrook (literature claim; verified numerically in P09)","Haaland (1983) — standard reference","4000 ≤ Re ≤ 1e8; ε_r/D ≤ 0.05","equipment_sizing","one","(eps/D)**1.11+one"),
("EQ-H06","Hydraulics","Transitional 2300 ≤ Re < 4000: Churchill (1977) all-regime f = 8[(8/Re)^12 + (A+B)^−1.5]^(1/12), A = {2.457 ln[1/((7/Re)^0.9 + 0.27 ε_r/D)]}^16, B = (37530/Re)^16; result flagged 'transitional — uncertain'","Interpolating correlation; design avoids this regime where possible","Churchill (1977) — standard reference","All Re (flag 2300–4000)","equipment_sizing","one","8*((8/one)**12)**(1/12)"),
("EQ-H07","Hydraulics","Major loss: ΔP_major = f (L/D) (ρ v²/2)","Fully developed; uniform properties per segment (evaluate at segment mean T)","Darcy–Weisbach (Project §6.5)","Per regime","equipment_sizing","dP","one*L/D*rho*v**2"),
("EQ-H08","Hydraulics","Minor loss: ΔP_minor = ΣK (ρ v²/2) ; K by 3-K method K = K₁/Re + K_i (1 + K_d / D_n^0.3) with D_n in inches (Darby); 2-K (Hooper) as check","K-coefficients from Darby/Hooper tables (OI-25, not yet opened)","Darby (1999); Hooper (1981) — standard references","Turbulent and laminar fittings","equipment_sizing","dP","one*rho*v**2"),
("EQ-H09","Hydraulics","Static: ΔP_static = ρ g Δz","Hydrostatic","Hydrostatics","—","equipment_sizing","dP","rho*g*z"),
("EQ-H10","Hydraulics","Equipment: ΔP_eq = K_eq ρ v²/2 (strainer/distributor) or HX shell/tube ΔP correlation (P11); ΔP_eq,ref scaled as (Q_v/Q_v,ref)²","Turbulent scaling","Project §6.5","—","equipment_sizing","dP","one*rho*v**2"),
("EQ-H11","Hydraulics","Ergun: ΔP/L = 150 μ (1−φ)² u_s / (φ³ d_p²) + 1.75 ρ (1−φ) u_s² / (φ³ d_p) ; Re_p = ρ u_s d_p / (μ (1−φ))","Uniform randomly packed bed, Newtonian, no wall effect (D/d_p > 10), d_p = Sauter-mean with sphericity (W-05)","Ergun (1952) — standard reference","Original data range not opened (OI-28). Applicability to a bimodal rock+sand bed at φ 0.22–0.25 is NOT established → result flagged; ±50 % band and bed-ΔP share of the total reported","equipment_sizing","dP/L","mu*us/dp_**2+rho*us**2/dp_"),
("EQ-H12","Hydraulics","System curve: H_sys(Q_v) = Δz + Δp_vessel/(ρ g) + Σ[ΔP_fric(Q_v)]/(ρ g)","Vessel ullage pressure difference between source/destination vessels enters explicitly","Project §6.5","—","equipment_sizing","H","z+P/(rho*g)+dP/(rho*g)"),
("EQ-H13","Hydraulics","Pump head: H = (p_d − p_s)/(ρ g) + (v_d² − v_s²)/(2 g) + (z_d − z_s)","Incompressible","Bernoulli/energy eq.","—","equipment_sizing","H","P/(rho*g)+v**2/g+z"),
("EQ-H14","Hydraulics","P_hyd = ρ g Q_v H ; P_shaft = P_hyd/η_p ; P_el = P_shaft/η_m ; P_motor,rated ≥ SF · P_shaft (A§5.22)","Design margin on H and Q_v applied before sizing (stated in P09)","Assignment A§5.3, A§5.22","—","equipment_sizing","W","rho*g*Qv*H/one/one"),
("EQ-H15","Hydraulics","NPSH_a = (p_surface − p_v(T_s))/(ρ g) + z_s − h_f,s ; require NPSH_a ≥ NPSH_r + margin","Base: p_surface = ullage p, p_v = p_sat(T_cold or T_hot of pumped stream)","Pump practice (HI guidance — to open, R7)","—","equipment_sizing","H","P/(rho*g)+z-H"),
# --- heat loss
("EQ-L01","Heat loss","Cylindrical wall: R_cyl = ln(r₂/r₁)/(2π k L) ; plane: R_pl = t/(k A) ; convection R_c = 1/(h_c A)","1-D steady conduction per layer","Incropera et al. (standard text)","—","equipment_sizing","Rth","one/(k*L)"),
("EQ-L02","Heat loss","Radiation: h_rad = ε_rad σ (T_s² + T_∞²)(T_s + T_∞)","Grey diffuse surface to large surroundings at T_∞ (sky temperature not modelled — conservative?)","Incropera et al.","—","equipment_sizing","hc","sigma*T**3"),
("EQ-L03","Heat loss","Q̇_loss = (T_i − T_amb) / R_tot ; R_tot = R_wall + R_ins + [1/((h_c + h_rad) A_s)] ; surface T_s solved iteratively (h_c, h_rad depend on T_s)","Series resistances; outer film combined","Incropera et al.","—","equipment_sizing","Qdot","T/Rth"),
("EQ-L04","Heat loss","Natural convection, vertical surface (Churchill–Chu): Nu_L = {0.825 + 0.387 Ra_L^(1/6) / [1 + (0.492/Pr)^(9/16)]^(8/27)}² ; Ra_L = g β ΔT L³/(ν α)","Vertical cylinder treated as plate if D/L ≥ 35/Gr_L^(1/4)","Churchill & Chu (1975), via Incropera","All Ra_L (correlation range)","equipment_sizing","one","g*beta*T*L**3/(nu*alpha)"),
("EQ-L05","Heat loss","Forced convection, cylinder in crossflow (Churchill–Bernstein): Nu_D = 0.3 + 0.62 Re_D^½ Pr^⅓ / [1 + (0.4/Pr)^⅔]^¼ · [1 + (Re_D/282000)^(5/8)]^(4/5)","Uniform wind normal to axis","Churchill & Bernstein (1977), via Incropera","Re_D Pr > 0.2","equipment_sizing","one","rho*v*D/mu"),
("EQ-L06","Heat loss","Roof, forced (flat plate): Nu_L = 0.664 Re_L^½ Pr^⅓ (Re_L < 5e5); mixed: Nu_L = (0.037 Re_L^0.8 − 871) Pr^⅓ (5e5–1e8)","Flat roof, wind parallel","Incropera et al.","0.6 ≤ Pr ≤ 60","equipment_sizing","one","rho*v*L/mu"),
("EQ-L07","Heat loss","Roof, natural (hot surface facing up): Nu_L = 0.54 Ra_L^¼ (1e4–1e7); 0.15 Ra_L^⅓ (1e7–1e11); L = A/P","Horizontal plate","Incropera et al.","Ra ranges stated","equipment_sizing","one","g*beta*T*L**3/(nu*alpha)"),
("EQ-L08","Heat loss","Mixed convection: Nu³ = Nu_F³ ± Nu_N³ (+ assisting/transverse)","Approximation","Churchill (standard combining rule), via Incropera","—","equipment_sizing","one","one+one"),
("EQ-L09","Heat loss","Floor/foundation: Q̇_floor = (T_i − T_ground)/(R_steel + R_found,ins + R_ground) ; R_ground screening via semi-infinite medium shape factor S = 2D (disk on semi-infinite medium) → R = 1/(S k_soil)","Steady; T_ground = annual mean; cooling-air ducts (if any) not modelled","Incropera shape-factor table","Screening","equipment_sizing","Qdot","T/Rth"),
("EQ-L10","Heat loss","Thermal bridges: Q̇_tb = f_tb Q̇_body (allowance; f_tb from nozzle/support count) or ΣQ̇_fin (nozzle as fin)","Screening allowance (assumption to register in P08)","Project §6.7","—","equipment_sizing","Qdot","one*Qdot"),
("EQ-L11","Heat loss","Cool-down ODE: Σ(m cₚ)_eff dT/dt = −Q̇_loss(T, T_amb(t)) ; analytic check for constant properties: T(t) = T_amb + (T₀ − T_amb) exp(−t / (m cₚ R_tot))","Lumped (well-mixed) or per node","Energy balance","Bi of tank fluid not limiting (stratified case solved per node)","energy_balance","M*cp*T/t","T/Rth"),
# --- HX
("EQ-X01","HX","ΔT_lm = (ΔT₁ − ΔT₂)/ln(ΔT₁/ΔT₂); ΔT₁ = T_h,in − T_c,out, ΔT₂ = T_h,out − T_c,in (counterflow); if |ΔT₁−ΔT₂|<1e-6 K use arithmetic mean","Counterflow","Incropera et al.","ΔT₁, ΔT₂ > 0","equipment_sizing","T","T/one"),
("EQ-X02","HX","Q̇ = U A F ΔT_lm,cf (shell-and-tube with F correction, Bowman charts/equations)","F ≥ 0.8 design rule","Incropera / Kern (standard)","F ≥ 0.8","equipment_sizing","Qdot","Uht*A*one*T"),
("EQ-X03","HX","ε-NTU (counterflow): ε = [1 − exp(−NTU(1−C_r))]/[1 − C_r exp(−NTU(1−C_r))]; NTU = UA/C_min; C_r = C_min/C_max; C_r = 1: ε = NTU/(1+NTU)","Constant properties","Incropera et al.","—","equipment_sizing","one","Uht*A/(mdot*cp)"),
("EQ-X04","HX","1/U = 1/h_h + R_f,h + t_w/k_w + R_f,c + 1/h_c (thin wall, area-referenced)","Fouling factors assumed (P11)","Incropera et al.","—","equipment_sizing","1/Uht","1/hc+tw/k+1/hc"),
# --- thermocline / stratification
("EQ-T01","Storage model","Alt-1 two-phase (Schumann) model: φ ρ_f cₚ,f (∂T_f/∂t + u_i ∂T_f/∂z) = h_v (T_s − T_f) + ∂/∂z(k_eff ∂T_f/∂z) − Q̇'''_wall ; (1−φ) ρ_s cₚ,s ∂T_s/∂t = h_v (T_f − T_s); u_i = u_s/φ","1-D, uniform flow distribution, lumped particle (Bi_p < 0.1 to check)","Schumann (1929) — standard reference","Bi_p check","energy_balance","rho*cp*T/t","hv*T"),
("EQ-T02","Storage model","h_v = a_s h_fs ; a_s = 6(1−φ)/d_p ; Nu_p = h_fs d_p/k_f = 2 + 1.1 Re_p^0.6 Pr^⅓ (Wakao–Kaguei)","Spheres; Re_p range 3–10000 (to verify)","Wakao & Kaguei (1982) — standard reference","Verify range in P07","energy_balance","hv","one/dp_*k/dp_"),
("EQ-T03","Storage model","Base stratified water tank: 1-D multi-node plug-flow with effective axial conduction k_eff = k_f + k_mix (inlet mixing factor) ; node energy: ρ cₚ V_n dT_n/dt = ṁ cₚ (T_{n±1} − T_n) + (k_eff A/Δz)(T_{n+1} − 2T_n + T_{n−1}) − U_n A_n (T_n − T_amb)","Diffuser inlets; no buoyant inversion (enforced by mixing T inversion)","Standard stratified-tank node model (textbook; e.g., Duffie & Beckman multi-node)","—","energy_balance","rho*cp*V*T/t","mdot*cp*T+k*A/L*T-Uht*A*T"),
("EQ-T04","Storage model","Alt-2 concrete: per tube-register segment, lumped two-node (HTF ↔ concrete) with effective radial resistance R_c = ln(r_eq/r_o)/(2π k_c L) ; r_eq from tube pitch","Screening (no 2-D FE)","Laing et al. 2008 module geometry; conduction theory","Pitch/geometry from SRC-09","energy_balance","Rth","one/(k*L)"),
# --- entropy / exergy
("EQ-E01","Entropy","Transient: dS_cv/dt = ΣṁS_in − ΣṁS_out + Σ Q̇ₖ/Tₖ + Ṡ_gen (sign as EQ-A5.4)","Accumulation for storage cycles (DR-07/22)","Bejan / Kotas (standard)","—","entropy_exergy","Sdot","mdot*s-mdot*s+Qdot/T+Sdot"),
("EQ-E02","Entropy","Liquid: ds = cₚ dT/T − (β/ρ) dP ; T66: Δs = ∫cₚ(T)/T dT (β-term neglected if β Δp/ρ < 1 % of ∫cₚ/T dT — check) ; water: s(T,p) from IAPWS-95","Incompressible-with-expansion model","Thermodynamic identity","—","entropy_exergy","s","cp*T/T-beta/rho*P"),
("EQ-E03","Entropy","Heat transfer across finite ΔT: Ṡ_gen,HT = Q̇ (1/T_c − 1/T_h) ; heat loss to ambient: Ṡ_gen,loss = Q̇_loss (1/T₀ − 1/T_tank) (outside the CV boundary at T₀)","Boundary temperatures defined","Bejan","—","entropy_exergy","Sdot","Qdot/T-Qdot/T"),
("EQ-E04","Entropy","Pressure-drop (adiabatic incompressible flow): Ṡ_gen,ΔP ≈ ṁ ΔP/(ρ T_m)","Incompressible, adiabatic","Bejan","—","entropy_exergy","Sdot","mdot*dP/(rho*T)"),
("EQ-E05","Entropy","Mixing/stratification degradation: S_gen,mix = Σ m_i cₚ ln(T_mix/T_i) (adiabatic mixing of parcels)","Constant cₚ per parcel (or ∫ for T66)","Bejan","—","entropy_exergy","Sdot*t","M*cp"),
("EQ-E06","Exergy","Specific flow exergy: ex = (h − h₀) − T₀ (s − s₀) ; water from IAPWS-95 h,s at (T,p) and (T₀,P₀)","Physical exergy only; chemical exergy NOT APPLICABLE (no composition change)","Kotas (standard)","—","entropy_exergy","ex","h-T*s"),
("EQ-E07","Exergy","Constant-cₚ incompressible form: ex = cₚ[(T − T₀) − T₀ ln(T/T₀)] + v(P − P₀). ACCEPTABLE only if (i) cₚ varies <2 % over [T₀,T] or ∫cₚ form used, and (ii) single phase. T66 cₚ varies 1.58→2.57 kJ/kg·K → use ∫ form; water → use EQ-E06","See acceptability conditions","Kotas / Bejan","Conditions (i),(ii)","entropy_exergy","ex","cp*T+P/rho"),
("EQ-E08","Exergy","Heat exergy: Ėx_Q = Q̇ (1 − T₀/T_b) ; electrical/shaft work: Ėx_W = Ẇ (pure exergy)","T_b boundary temperature","Kotas","—","entropy_exergy","Ex","Qdot*one"),
("EQ-E09","Exergy","Exergy efficiencies: η_ex,st = Ex_dis,product / Ex_ch,in ; η_ex,rt = Ėx(S-302)/Ėx(S-101 net) per KPI file","Cycle-integrated","KPI_Definitions","—","entropy_exergy","one","Ex/Ex"),
("EQ-X10","Exergy","Transient exergy balance with accumulation (DR-07): dEx_cv/dt = ΣĖx_in − ΣĖx_out + Σ(1−T₀/Tₖ)Q̇ₖ − Ẇ − Ė_D","Proposed extension of EQ-A5.5b (user decision OI-07)","Kotas","—","entropy_exergy","Ex","Ex-Ex+Qdot-W-Ex"),
# --- economics
("EQ-C01","Cost","Escalation: C₂ = C₁ · (CEPCI₂ / CEPCI₁) ; currency at FBIL rate (dated)","Index applicability (US basis → India location factor to declare)","Turton et al. (standard)","Screening","economics","C","C*one/one"),
("EQ-C02","Cost","Capacity scaling: C = C_ref (S/S_ref)^n_s","n_s from source","Turton/Peters–Timmerhaus (standard)","Within correlation size range","economics","C","C*one"),
("EQ-C03","Cost","CRF = i(1+i)^n/[(1+i)^n − 1]","End-of-year payments","Engineering economics (standard)","i > 0","economics","CRF","i"),
("EQ-C04","Cost","LCOH = (CAPEX·CRF + OPEX_annual) / E_delivered,annual","Delivered heat at S-302","Engineering economics","—","economics","INR/E","(INR*CRF+INRyr)/Ey"),
("EQ-C05","Cost","Extended CAPEX (DR-12): EQ-A16.17 + C_medium + C_insulation + C_electrical + C_commissioning (explicit lines rather than lumped in Σ)","Proposed (OI-09)","Project §15","—","economics","C","C+C+C+C+C"),
("EQ-C06","Cost","Extended OPEX (DR-13): EQ-A17.12 + C_medium_makeup + C_inspection + C_downtime","Proposed (OI-09)","Project §15","—","economics","INRyr","INRyr+INRyr+INRyr+INRyr"),
]

def check(lhs, rhs):
    try:
        # subtraction replaced by addition: identical dimensional test, avoids 0/0 with unit magnitudes
        L = eval(lhs.replace("-", "+"), {}, sym); Rr = eval(rhs.replace("-", "+"), {}, sym)
        L = L if hasattr(L, "dimensionality") else Q_(L, "dimensionless")
        Rr = Rr if hasattr(Rr, "dimensionality") else Q_(Rr, "dimensionless")
        ok = L.dimensionality == Rr.dimensionality
        return ("PASS" if ok else "FAIL"), str(L.to_base_units().units), str(Rr.to_base_units().units)
    except pint.errors.DimensionalityError as e:
        return "FAIL", "inconsistent terms", str(e)[:80]

# extra dimensionless-argument checks for transcendental functions
ARG = [
 ("EQ-H04","Colebrook log argument ε_r/(3.7D)","eps/D"),
 ("EQ-H04","Colebrook log argument 2.51/(Re√f)","one/one"),
 ("EQ-H05","Haaland log argument","(eps/D)**1.11"),
 ("EQ-H06","Churchill 7/Re, ε_r/D","eps/D"),
 ("EQ-H08","3-K D_n in inches — dimensional empirical: D_n must be passed as number in inches","one"),
 ("EQ-H11","Ergun (1−φ), φ³","one"),
 ("EQ-L01","ln(r₂/r₁)","D/D"),
 ("EQ-L04","Ra_L","g*beta*T*L**3/(nu*alpha)"),
 ("EQ-X03","exp(−NTU)","Uht*A/(mdot*cp)"),
 ("EQ-E07","ln(T/T₀)","T/T"),
 ("EQ-C03","(1+i)^n","i*n"),
]

# ---- write outputs
with open(f"{R}/01_registers/Variable_Dictionary.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Symbol/tag", "Meaning", "SI unit", "MATLAB variable", "MATLAB module", "Notes", "A§22 row"])
    for r in V: w.writerow(r)

rows, fails = [], 0
for e in EQ:
    st, lu, ru = check(e[7], e[8])
    fails += st != "PASS"
    rows.append((e, st, lu, ru))
argrows = []
for eid, desc, ex in ARG:
    val = eval(ex, {}, sym)
    ok = val.dimensionless if hasattr(val, "dimensionless") else True
    argrows.append((eid, desc, "PASS" if ok else "FAIL"))
    fails += not ok

with open(f"{R}/01_registers/Equation_Register.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Eq ID","Group","Equation","Variable definitions","Units","Assumptions","Source","Applicability range","MATLAB module","Dimensional check","Status"])
    for e, st, lu, ru in rows:
        w.writerow([e[0], e[1], e[2], "see Variable_Dictionary.csv", f"LHS [{lu}]", e[3], e[4], e[5], e[6] + ".m", st, "DRAFT — awaiting P06 gate"])

md = ["# ENERGY-025 — Equation Register (P06, v0.1)\n",
      "Source of truth: `01_registers/Equation_Register.csv`. Symbols: `Variable_Dictionary.csv`. Dimensional checks were executed with pint 0.26 (`03_calcs/Dimensional_Checks.md`).\n",
      "**Sign convention (used everywhere):** Q̇ > 0 into the control volume. Ẇ > 0 is work done BY the control volume, so pump work enters as Ẇ < 0. Ṡ_gen ≥ 0 and Ė_D ≥ 0. Exergy is relative to T₀ = 298.15 K, P₀ = 101.325 kPa. Heat lost to ambient is Q̇_loss > 0, entering the balance as −Q̇_loss.\n"]
grp = None
for e, st, lu, ru in rows:
    if e[1] != grp:
        grp = e[1]; md.append(f"\n## {grp}\n\n| ID | Equation | Assumptions | Source | Validity | Module | Dim. |\n|---|---|---|---|---|---|---|")
    md.append(f"| {e[0]} | {e[2]} | {e[3]} | {e[4]} | {e[5]} | {e[6]}.m | {st} |")
open(f"{R}/01_registers/Equation_Register.md", "w").write("\n".join(md) + "\n")

dc = ["# ENERGY-025 — Dimensional Checks (P06)\n",
      "**Method.** Each variable is assigned a pint quantity of magnitude 1 in its declared SI unit (`Variable_Dictionary.csv`). The LHS and RHS expressions of every equation are evaluated, and their dimensionalities are compared. A sum of terms with different dimensions raises an error and counts as FAIL. Pure numbers and dimensionless groups are treated as dimensionless. This tests **dimensional consistency only**; it does not test coefficients or correctness.\n",
      "Script: `03_calcs/independent_checks/P06_equation_register.py`. Executed 2026-11-21 with Python 3.13 and pint 0.26.2.\n",
      "| Eq ID | LHS units (SI base) | RHS units (SI base) | Result |", "|---|---|---|---|"]
for e, st, lu, ru in rows:
    dc.append(f"| {e[0]} | {lu} | {ru} | {st} |")
dc += ["\n## Transcendental-function arguments (must be dimensionless)\n", "| Eq ID | Argument | Result |", "|---|---|---|"]
for a in argrows:
    dc.append(f"| {a[0]} | {a[1]} | {a[2]} |")
dc.append(f"\n**Summary:** {len(rows)} equations and {len(argrows)} argument checks; FAIL count = {fails}.\n")
dc.append("**Note on dimensional-empirical forms.** EQ-H08 (3-K method, D_n in inches) and the numeric constants in EQ-H05/H06/L04–L07 are empirical. Their units are enforced in code: inputs are converted before the call and unit tests are written in P18. The constant term '871' in EQ-L06 is dimensionless (Nu).\n")
open(f"{R}/03_calcs/Dimensional_Checks.md", "w").write("\n".join(dc))
print("equations", len(rows), "args", len(argrows), "fails", fails, "vars", len(V))
