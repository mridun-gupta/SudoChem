"""CALC-07 engine — storage capacity, inventory, vessel geometry, pressure classification.
Generates 03_calcs/CALC-07_Storage_Capacity_and_Vessel.md and CALC-07_results.json.
All inputs are taken from Design_Basis_v1 / Assumptions / processed property data; each is
labelled in the output. Python stands in for hand calculation; every substitution is printed.
"""
import json, math
import CoolProp.CoolProp as CP

R = "/home/claude/ENERGY025/03_calcs"
g = 9.80665
out, res = [], {}
def P(s=""): out.append(s)
def f(x, n=3): return f"{x:,.{n}f}"

# ---------------------------------------------------------------- common inputs
Qdis = 2.0e6; tau = 8 * 3600; E_dis = Qdis * tau          # DBP-03, DBP-04
eta_dis = 0.98                                            # A-049
f_loss_day, t_hold = 0.02, 16                             # DBP-24, DBP-18
f_hold = f_loss_day * t_hold / 24
margin = 0.05                                             # A-050
Qch = 2.406e6                                             # DBP-08
MWh = 3.6e9

# ---------------------------------------------------------------- T66 table helpers (SRC-03)
t66 = [(149, 921, 2.01, 286.6), (160, 914, 2.05, 309.2), (204, 882, 2.21, 403.8), (227, 866, 2.29, 453.8),
       (238, 857, 2.33, 479.6), (293, 814, 2.54, 615.0), (304, 805, 2.59, 643.5), (345, 772, 2.74, 747.0)]
def t66i(T, col):
    for a, b in zip(t66, t66[1:]):
        if a[0] <= T <= b[0]:
            return a[col] + (b[col] - a[col]) * (T - a[0]) / (b[0] - a[0])
    raise ValueError(T)

def section_common(case, f_use, src):
    E_req_use = E_dis / eta_dis
    E_nom = E_dis / (eta_dis * (f_use - f_hold))
    P(f"**C{case}.1 Required energy (nominal vs usable)**\n")
    P("| Step | Content |\n|---|---|")
    P("| 1 Objective | Required nominal stored energy E_nom and usable energy E_use |")
    P(f"| 2 Design basis | Q̇_dis = 2.0 MW_th (DBP-03), τ_dis = 8 h (DBP-04), allowable loss 2 %/day of E_nom (DBP-24), design hold 16 h (DBP-18) |")
    P("| 3 Equations | E_dis = Q̇_dis·τ_dis (delivered at S-302); E_nom = E_dis / [η_dis (f_use − f_hold)]; E_use = f_use·E_nom (EQ-S06); f_hold = f_loss,day·τ_hold/24 h |")
    P("| 4 Variables | η_dis: discharge-path thermal efficiency (storage outlet → S-302); f_use: usable fraction of nominal capacity; f_hold: fraction of E_nom lost during the design hold |")
    P("| 5 Units | J (reported in MWh_th; 1 MWh = 3.6×10⁹ J) |")
    P(f"| 6 Assumptions | η_dis = {eta_dis} (A-049, assumed; P08/P09 compute piping loss); f_use = {f_use} ({src}); hold loss taken at the allowable limit (conservative until P08) |")
    P("| 7 Sources | DBP-03/04/18/24; A-049; f_use source as stated |")
    P(f"| 8 Substitution | E_dis = 2.0×10⁶ W × 28 800 s = {f(E_dis/1e9,1)} GJ = {f(E_dis/MWh,2)} MWh; f_hold = 0.02 × 16/24 = {f(f_hold,5)}; E_nom = 16.00 / [{eta_dis} × ({f_use} − {f(f_hold,5)})] |")
    P(f"| 9 Intermediate | η_dis(f_use − f_hold) = {f(eta_dis*(f_use-f_hold),5)} |")
    P(f"| 10 Result | **E_nom = {f(E_nom/MWh,2)} MWh_th; E_use = f_use·E_nom = {f(f_use*E_nom/MWh,2)} MWh_th; usable after hold = {f((f_use-f_hold)*E_nom/MWh,2)} MWh_th; delivered = {f(E_dis/MWh,2)} MWh_th** |")
    P("| 11 Dimensional check | MWh / (– × –) = MWh ✓ |")
    P(f"| 12 Interpretation | Nominal capacity exceeds delivered energy by {f((E_nom/E_dis-1)*100,1)} % because of the unusable stratification/thermocline zone, hold loss and discharge-path loss |")
    P("| 13 Reasonableness | Ratio E_nom/E_dis is compared across the three cases in §4. No external benchmark for this ratio is claimed; the f_use values carry the uncertainty (P15) |")
    P("| 14 Uncertainty | f_use dominates (U-27); η_dis and f_hold resolved in P08 |")
    P("| 15 Independent check | `independent_checks/CALC07_independent.py` (results in §5 of this file) |\n")
    return E_nom

def thickness_table(rows):
    P("| Item | Formula | Substitution | Result |\n|---|---|---|---|")
    for r in rows: P("| " + " | ".join(r) + " |")
    P()

# ================================================================ BASE — C8 pressurised water
P("# CALC-07 — Storage Capacity, Inventory, Vessel Geometry and Pressure Classification\n")
P("**Status:** DRAFT manual calculation package (P07), 2026-11-21. Computed with `03_calcs/calc07_engine.py` (Python 3.13, CoolProp 8.0.0), which prints every substitution in place of handwriting. The independent re-calculation is in `03_calcs/independent_checks/CALC07_independent.py`.")
P("**Label:** PRELIMINARY ACADEMIC CHECK — NOT CODE-COMPLIANT DESIGN. No vessel here is \"designed to\" any code (SR-6). Code formula forms are used only as screening checks, with VERIFY status.\n")
P("**Gate note:** The P06 decisions were not returned with this prompt. The P06 defaults (G6-1…G6-8) and DR-55 option (b) are applied provisionally.\n")
P("**Common basis:** E_dis = Q̇_dis·τ_dis = 2.0 MW_th × 8 h = 16.00 MWh_th delivered at S-302. The process-side return/supply temperatures are 140/180 °C (DBP-10/11), with a 10 K minimum approach in HX-D (DBP-12).\n")

P("## 1 BASE (C8) — pressurised-water stratified vessels, 150 → 210 °C\n")
Th, Tc, dTsub = 210.0, 150.0, 10.0
p_op = CP.PropsSI("P", "T", Th + dTsub + 273.15, "Q", 0, "Water")
P_d_g = 25e5; P_d_a = P_d_g + 101325
f_use_b = 0.90
E_nom_b = section_common("B", f_use_b, "A-051: multi-vessel stratified water store, ASSUMED 0.90, range 0.80–0.95; computed by the L2 node model in P08")

hh = CP.PropsSI("H", "T", Th + 273.15, "P", p_op, "Water"); hc = CP.PropsSI("H", "T", Tc + 273.15, "P", p_op, "Water")
rh = CP.PropsSI("D", "T", Th + 273.15, "P", p_op, "Water"); rc = CP.PropsSI("D", "T", Tc + 273.15, "P", p_op, "Water")
cpm = CP.PropsSI("C", "T", 0.5 * (Th + Tc) + 273.15, "P", p_op, "Water")
cph = CP.PropsSI("C", "T", Th + 273.15, "P", p_op, "Water"); cpc = CP.PropsSI("C", "T", Tc + 273.15, "P", p_op, "Water")
dh = hh - hc
M_act = E_nom_b / dh
M_cst = E_nom_b / (cpm * (Th - Tc))
M_cst_c = E_nom_b / (cpc * (Th - Tc))
P("**CB.2 Storage-medium mass: integral vs constant cₚ**\n")
P("| Step | Content |\n|---|---|")
P("| 1 Objective | Active water mass M_act that stores E_nom between T_cold and T_hot |")
P(f"| 2 Basis | T_cold = {Tc:.0f} °C, T_hot = {Th:.0f} °C (DBP-13/14); ullage pressure p_op = p_sat(T_hot + ΔT_sub), ΔT_sub = {dTsub:.0f} K (A-053) |")
P("| 3 Equations | EQ-S01: E_nom = M ∫cₚ dT = M [h(T_hot,p) − h(T_cold,p)] (IAPWS-95); EQ-S02: E ≈ M c̄ₚ ΔT |")
P("| 4 Variables | h: specific enthalpy at (T, p_op); c̄ₚ = cₚ(T_mean) |")
P("| 5 Units | J/kg, kg |")
P("| 6 Assumptions | Single-phase compressed liquid (EQ-V06 check below); pressure variation along the height has no effect on h at this precision (<0.1 %) |")
P("| 7 Sources | PR-W01 (IAPWS-95 via CoolProp; NIST agreement ≤0.004 %, P05) |")
P(f"| 8 Substitution | p_op = p_sat(220 °C) = {f(p_op/1e5,3)} bar(a); h(210 °C) = {f(hh/1e3,2)} kJ/kg; h(150 °C) = {f(hc/1e3,2)} kJ/kg |")
P(f"| 9 Intermediate | Δh = {f(dh/1e3,2)} kJ/kg; c̄ₚ(180 °C) = {f(cpm,1)} J/kg·K → c̄ₚΔT = {f(cpm*60/1e3,2)} kJ/kg; cₚ(150 °C)·ΔT = {f(cpc*60/1e3,2)} kJ/kg |")
P(f"| 10 Result | **M_act = {f(E_nom_b,0)} J / {f(dh,0)} J/kg = {f(M_act/1e3,1)} t** (integral). Constant cₚ at T_mean: {f(M_cst/1e3,1)} t (Δ = {f((M_cst/M_act-1)*100,2)} %); constant cₚ at T_cold: {f(M_cst_c/1e3,1)} t (Δ = {f((M_cst_c/M_act-1)*100,2)} %) |")
P("| 11 Dimensional | J ÷ J/kg = kg ✓ |")
P(f"| 12 Interpretation | cₚ rises {f((cph/cpc-1)*100,1)} % over the window, but cₚ(T) is nearly linear, so the mid-point value reproduces the integral closely (EQ-S03 bound). Using cₚ at the cold end would oversize by {f((M_cst_c/M_act-1)*100,1)} % |")
P(f"| 13 Reasonableness | Volumetric capacity ≈ ρ_c·Δh = {f(rc*dh/MWh,4)} MWh/m³ = {f(rc*dh/3.6e6,1)} kWh/m³. Heineken: 68.8 MWh / 814 m³ = {f(68.8e3/814,1)} kWh/m³ over a wider ΔT (lower bound not confirmed, DR-56). Consistent in magnitude |")
P("| 14 Uncertainty | Property uncertainty <0.1 %; dominated by f_use |")
P("| 15 Check | Independent script integrates cₚ numerically (Simpson, 200 panels) |\n")

# inventory
f_dead = 0.05; M_margin = margin * M_act
M_ves = (M_act + M_margin) / (1 - f_dead); M_dead = f_dead * M_ves
V_ext = 3.0
M_ext = V_ext * rc
M_tot = M_ves + M_ext
P("**CB.3 Non-usable inventory**\n")
P("| Item | Value | Basis |\n|---|---|---|")
P(f"| Active (swing) mass M_act | {f(M_act/1e3,1)} t | CB.2 |")
P(f"| Design margin (5 % of M_act) | {f(M_margin/1e3,1)} t | A-050 (assumed) |")
P(f"| Diffuser dead zones (above top / below bottom diffuser) = 5 % of vessel water | {f(M_dead/1e3,1)} t | A-052 (assumed; set by diffuser elevations in P11) |")
P(f"| Heel for pump submergence/vortex | 0 t (separate item not needed) | Vessels run liquid-full under a gas cushion. Suction is from the bottom diffuser and always submerged; NPSH is handled in P09 |")
P(f"| Water in vessels M_ves = (M_act + margin)/(1 − 0.05) | **{f(M_ves/1e3,1)} t** | |")
P(f"| External loop (piping + HX-D shell side) ≈ {V_ext:.1f} m³ at T_cold | {f(M_ext/1e3,1)} t | A-054, placeholder until the P09 line list / P11 HX |")
P(f"| **Total water inventory** | **{f(M_tot/1e3,1)} t** | |\n")

# volumes
V_lh = M_ves / rh; V_lc = M_ves / rc
dV_ves = V_lh - V_lc; dV_ext = M_ext / rh - M_ext / rc; dV = dV_ves + dV_ext
f_ull = 0.05
V_gross_b = (V_lh + dV_ext) / (1 - f_ull)
phi_max = (V_lh + dV_ext) / V_gross_b; phi_min = V_lc / V_gross_b
P("**CB.4 Volumes, thermal expansion and fill fractions**\n")
P("| Step | Content |\n|---|---|")
P("| 1 Objective | Working, expansion and gross volume of the vessel set |")
P("| 3 Equations | EQ-V02 V = M/ρ(T,p); EQ-V04 ΔV = M(1/ρ_h − 1/ρ_c); EQ-V03 V_gross = (V_liq,max)/ϕ_max; EQ-A5.6b check |")
P(f"| 6 Assumptions | Single medium: all water stays in the vessels, so the 'full inventory in one tank' case is the all-hot state (maximum volume). Minimum ullage 5 % of gross at the all-hot state (A-053). Expansion of the external loop returns to the vessels |")
P(f"| 8 Substitution | ρ(210 °C, p_op) = {f(rh,2)}; ρ(150 °C, p_op) = {f(rc,2)} kg/m³ |")
P(f"| 9 Intermediate | V_liq,cold = {f(M_ves,0)}/{f(rc,2)} = {f(V_lc,2)} m³; V_liq,hot = {f(V_lh,2)} m³; ΔV_vessels = {f(dV_ves,2)} m³; ΔV_ext = {f(dV_ext,3)} m³; total expansion ΔV = {f(dV,2)} m³ ({f(dV/V_lc*100,2)} % of cold volume) |")
Qv_dis = (Qdis / eta_dis) / dh / rh
P(f"| 10 Result | **V_gross = ({f(V_lh,2)} + {f(dV_ext,3)})/0.95 = {f(V_gross_b,1)} m³**; ϕ_max = {f(phi_max,3)} (all hot), ϕ_min = {f(phi_min,3)} (all cold); ullage {f((1-phi_max)*V_gross_b,1)}–{f((1-phi_min)*V_gross_b,1)} m³ |")
P(f"| 11 Dimensional | kg ÷ kg/m³ = m³ ✓ |")
P(f"| 12 Interpretation | Thermal expansion ({f(dV,1)} m³) is a large part of the ullage design and drives the pressurisation concept (CB.6) |")
P(f"| 13 Check vs EQ-A5.6b | V_working = Q_v·τ: Q_v = (Q̇_dis/η_dis)/(Δh·ρ_h) = {f(Qv_dis*1e3,2)} L/s → Q_v·τ = {f(Qv_dis*tau,1)} m³, against active hot volume M_act/ρ_h = {f(M_act/rh,1)} m³. The verbatim equation gives the swept volume; the itemised method adds f_use, margin, dead zone and ullage |")
P("| 14 Uncertainty | f_dead and ullage are design choices (P15) |\n")

# pressure classification
P("**CB.5 Pressure classification and design conditions (EQ-V05/V06)**\n")
T_d_b = Th + 20
P("| Item | Value | Basis |\n|---|---|---|")
P(f"| Operating ullage pressure p_op = p_sat(T_hot + 10 K) | {f(p_op/1e5,2)} bar(a) = {f((p_op-101325)/1e5,2)} bar(g) | EQ-V06, A-053 |")
P(f"| Subcooling of hot water at p_op | {f(dTsub,0)} K (T_sat(p_op) = {Th+dTsub:.0f} °C) | phase check PASS: T_hot = T_sat(p_op) − 10 K |")
P(f"| Design pressure at top P_d | 25.0 bar(g) = {f(P_d_a/1e5,2)} bar(a) (DBP-38 placeholder kept) | Margin over p_op: {f((P_d_a-p_op)/1e5,2)} bar = {f((P_d_a/p_op-1)*100,1)} % |")
P(f"| Design temperature | {T_d_b:.0f} °C (T_hot + 20 K, A-055) | |")
P(f"| Phase at P_d / T_d | T_sat(26.0 bar a) = {f(CP.PropsSI('T','P',P_d_a,'Q',0,'Water')-273.15,1)} °C > T_d → liquid ✓ | |")
P("| **Classification** | **PRESSURISED storage — unfired pressure vessel** (internal p ≫ 1 bar(g)) | P§6.4; Standards_Register ST-04/ST-06: ASME VIII-1 / IS 2825 to VERIFY; Boilers Act 2025 appears not applicable (no steam generated for external use, RG-01, VERIFY) |\n")

# pressurisation options
p_min = p_op; T_gas = Th + 273.15
rho_N2 = CP.PropsSI("D", "T", T_gas, "P", p_op, "Nitrogen")
P("**CB.6 Ullage gas / pressurisation concept (vessel pressure, not line ΔP)**\n")
P("The ullage must keep p ≥ p_op at every state of charge, because hot water sits at the top from the start of charging. The expansion ΔV must be absorbed between the all-cold and all-hot states.\n")
P("| Option | Calculation | Result | Assessment |\n|---|---|---|---|")
for Pdg in (25e5, 30e5, 35e5):
    pmax = 0.9 * (Pdg + 101325)
    if pmax <= p_min:
        P(f"| A. Closed N₂ cushion, P_d = {Pdg/1e5:.0f} bar(g) | p_max = 0.9·P_d (relief margin, A-056) = {f(pmax/1e5,2)} bar(a) ≤ p_min = {f(p_min/1e5,2)} | **INFEASIBLE** | No pressure band available |")
    else:
        Vg_c = dV * pmax / (pmax - p_min)
        P(f"| A. Closed N₂ cushion, P_d = {Pdg/1e5:.0f} bar(g) | Isothermal p_min·V_g,c = p_max·(V_g,c − ΔV) → V_g,c = ΔV·p_max/(p_max − p_min) = {f(dV,1)}×{f(pmax/1e5,2)}/({f(pmax/1e5,2)}−{f(p_min/1e5,2)}) | V_g,cold = {f(Vg_c,0)} m³ ({f(Vg_c/V_lc*100,0)} % of liquid volume) | Impractical gas volume, and a higher P_d |")
mN2 = dV * rho_N2
P(f"| **B. Pressure-controlled N₂ cushion** (make-up on cool-down, controlled vent on heat-up) | Gas vented per cycle = ΔV·ρ_N₂(p_op, {Th:.0f} °C) = {f(dV,1)} × {f(rho_N2,2)} | **{f(mN2,0)} kg N₂ per cycle ≈ {f(mN2*300/1e3,0)} t/yr** | Feasible; N₂ supply (PSA + booster) is a utility for P13; dissolved-N₂ release to check in P13. **SELECTED (provisional)** |")
m_spill = dV * rc; Q_spill = m_spill * CP.PropsSI("C", "T", 120 + 273.15, "P", p_op, "Water") * (150 - 90)
P(f"| C. Pressure-holding station: spill to an atmospheric expansion tank via a cooler (≤90 °C) | Heat rejected per cycle = ΔV·ρ_c·cₚ·(150 − 90) | {f(Q_spill/MWh,2)} MWh/cycle ({f(Q_spill/E_dis*100,1)} % of E_dis) | Rejected: thermal penalty |")
P("| D. Steam pad (electrically heated top dome at T_sat(p_op)) | Volume change absorbed by condensation/flashing | Heater duty from conduction into the hot zone; set in P08 | Alternative. Steam generated internally: Boilers Act scope to VERIFY (RG-01) |\n")
res["base_N2_per_cycle_kg"] = mN2

# cool-down vacuum check
Vg_hot = (1 - phi_max) * V_gross_b
rho_amb = CP.PropsSI("D", "T", 25 + 273.15, "P", 5e5, "Water")
V_l_amb = M_ves / rho_amb
Vg_end = V_gross_b - V_l_amb
p_end = p_op * (Vg_hot / Vg_end) * (298.15 / T_gas)
P(f"**Cool-down / draw-down (EQ-V09).** Failure case: N₂ make-up lost after full charge, and the vessel cools to 25 °C with the gas isolated. V_g grows from {f(Vg_hot,1)} to {f(Vg_end,1)} m³ and T_g falls from 483 K to 298 K, so p_end = {f(p_op/1e5,2)} × ({f(Vg_hot,1)}/{f(Vg_end,1)}) × (298.15/483.15) = **{f(p_end/1e5,2)} bar(a)**. Water-vapour partial pressure is neglected, and water at 25 °C is still subcooled. **No vacuum** in this case. Draining the vessel with the vent isolated would create vacuum, so a vacuum breaker and a drain interlock are required (P12). External-pressure design is not required provided these are in place.\n")
res["base_cooldown_p_end_bar"] = p_end / 1e5

# geometry
P("**CB.7 Geometry — vessel count and size (vertical, 2:1 ellipsoidal heads)**\n")
P("Constraints (assumed, A-057): D ≤ 4.0 m (road transport of shop-fabricated vessels in India), overall height ≤ 18 m, 2.5 ≤ H/D ≤ 4.5 (tall vessels favour stratification; Heineken uses ≈100 m³ vertical tanks, SRC-16), all vessels in parallel with balanced manifolds.\n")
S_b = 138e6; E_j = 0.85; CA_b = 1.5e-3; rho_st = 7850
P(f"Thickness screening: EQ-V10 shell t = P·R/(S·E − 0.6P) + CA, head t = P·D/(2S·E − 0.2P) + CA (ASME VIII-1 UG-27/UG-32 forms, **VERIFY**). S = 138 MPa for SA-516 Gr 70 at T_d = 230 °C (≤260 °C). This is the 20.0 ksi Table 1A value from secondary sources (SRC-43, VERIFY in ASME II-D; OI-21). E = 0.85 (spot radiography, A-058); CA = 1.5 mm (A-059). Design pressure at the bottom = P_d + ρ_c·g·H.\n")
P("| N | D (m) | V each (m³) | L_shell (m) | H overall (m) | H/D | t_shell (mm) | t_head (mm) | steel total (t) | Feasible |\n|---|---|---|---|---|---|---|---|---|---|")
best = None
for N in (3, 4, 5, 6, 8):
    for D in (3.2, 3.6, 4.0):
        Vh = V_gross_b / N
        Vheads = 2 * math.pi * D ** 3 / 24
        L = (Vh - Vheads) / (math.pi * D ** 2 / 4)
        H = L + D / 2
        Pb = P_d_g + rc * g * H
        t_s = Pb * (D / 2) / (S_b * E_j - 0.6 * Pb) + CA_b
        t_h = Pb * D / (2 * S_b * E_j - 0.2 * Pb) + CA_b
        A_head = 1.084 * D ** 2   # approx. surface of 2:1 ellipsoidal head (≈1.084·D², screening)
        m_st = N * rho_st * (math.pi * D * L * t_s + 2 * A_head * t_h)
        ok = L > 0 and H <= 18 and 2.5 <= H / D <= 4.5 and D <= 4.0
        P(f"| {N} | {D} | {f(Vh,1)} | {f(L,2)} | {f(H,2)} | {f(H/D,2)} | {f(t_s*1e3,1)} | {f(t_h*1e3,1)} | {f(m_st/1e3,1)} | {'yes' if ok else 'no'} |")
        if ok and (best is None or m_st < best[-1]):
            best = (N, D, Vh, L, H, t_s, t_h, Pb, m_st)
N, D, Vh, L, H, t_s, t_h, Pb, m_st = best
P(f"\n**Selected (minimum steel mass among feasible options, to be optimised in P15): {N} × vertical vessels, D = {D} m, shell length {f(L,2)} m, overall height {f(H,2)} m, {f(Vh,1)} m³ each, total {f(V_gross_b,1)} m³.** At the bottom, P = {f(Pb/1e5,2)} bar(g). Shell {f(t_s*1e3,1)} mm and heads {f(t_h*1e3,1)} mm are required, including CA. Nominal plate selection comes later. Steel ≈ {f(m_st/1e3,1)} t (no nozzles, skirts or internals).")
P(f"Hydrostatic contribution at the bottom ρ_c·g·H = {f(rc*g*H/1e5,3)} bar, which is {f(rc*g*H/Pb*100,1)} % of the bottom design pressure. Vessel pressure is dominated by the ullage pressure, not by the liquid head. This is **vessel internal pressure; the line ΔP is computed in P09** (SR-4).\n")
res["base"] = dict(N=N, D=D, V_each=Vh, L_shell=L, H=H, t_shell_mm=t_s*1e3, t_head_mm=t_h*1e3, steel_t=m_st/1e3,
                   E_nom_MWh=E_nom_b/MWh, M_act_t=M_act/1e3, M_ves_t=M_ves/1e3, M_tot_t=M_tot/1e3, V_gross=V_gross_b,
                   dV=dV, p_op_bar=p_op/1e5, rho_h=rh, rho_c=rc, dh=dh, M_cst_t=M_cst/1e3, phi_max=phi_max, phi_min=phi_min)

# nozzles
mdot_ch = Qch / dh; mdot_dis = Qdis / eta_dis / dh
def dn(mdot, rho, v):  # inner diameter for velocity
    return math.sqrt(4 * mdot / (rho * v * math.pi))
P("**CB.8 Nozzle and connection schedule (per vessel; flows split equally across the vessels)**\n")
P(f"Plant flows on the storage side: charge ṁ_ch = Q̇_ch/Δh = {f(mdot_ch,2)} kg/s; discharge ṁ_dis = (Q̇_dis/η_dis)/Δh = {f(mdot_dis,2)} kg/s. Per vessel: {f(mdot_ch/N,2)} / {f(mdot_dis/N,2)} kg/s. Nozzle velocity limit is 1.5 m/s (A-060). The diffuser outlet velocity must be low enough to preserve stratification; the criterion is set in P11.\n")
P("| Tag | Service | Size basis | Min ID (mm) |\n|---|---|---|---|")
P(f"| N1 | Hot port: top radial diffuser (charge in / discharge out) | max(ṁ_ch, ṁ_dis)/N at ρ_h, 1.5 m/s | {f(dn(max(mdot_ch,mdot_dis)/N, rh, 1.5)*1e3,0)} |")
P(f"| N2 | Cold port: bottom radial diffuser (charge out / discharge return) | same at ρ_c, ≤1.0 m/s (pump suction during charge, DBP-25) | {f(dn(max(mdot_ch,mdot_dis)/N, rc, 1.0)*1e3,0)} |")
P("| N3 | N₂ cushion supply / pressure control (PIC) | P12 | DN25 (placeholder) |")
P("| N4 | Pressure-relief valve(s), set ≤ P_d | relief case (blocked outlet, fire, thermal expansion), P13 | TBD P13 |")
P("| N5 | Vacuum breaker / vent | CB.6 draw-down case | DN50 (placeholder) |")
P("| N6 | Bottom drain to blowdown cooler | maintenance | DN50 |")
P("| N7a/b | Level: DP transmitter taps (top/bottom); independent high/low switches | P12 | DN50 ×2 + 2 |")
P("| N8 | Multipoint thermocouple well (stratification profile, ≥10 points) | P12 | DN80 |")
P("| N9 | Manway (inspection of diffusers and internals) | access | DN500 |")
P("| N10 | Sample point (water chemistry: O₂, pH, conductivity) | P13 | DN15 |")
P(f"| N11 | Gas balance header (common ullage across the {N} vessels) | equalisation | DN50 |\n")
P("**CB.9 Supports, foundation and access (preliminary).** Vertical skirt-supported vessels on reinforced-concrete pads. The operating weight per vessel is the steel share plus water. A skirt needs a hot-box detail, since the shell is at 150–210 °C. Foundation thermal design is limited because the bottom is pressurised and insulated at the skirt; there is no flat hot floor, so no foundation cooling is needed. Access: a ladder or platform to the top nozzles and the manway; 1.5 m clearance between vessels for insulation and maintenance (A-057).\n")
W_op = (m_st / N + M_ves / N) * g
P(f"Operating weight per vessel ≈ ({f(m_st/N/1e3,1)} + {f(M_ves/N/1e3,1)}) t × g = {f(W_op/1e3,0)} kN. The foundation must be sized for this plus wind and seismic loads (P11; not calculated here).\n")
P("**CB.10 Mechanical items not calculated (to be addressed or flagged):** thermal cycling fatigue (daily 150↔210 °C stratified front moving through the shell: through-wall and axial thermal stress, about 300 cycles/yr × 25 yr = 7 500 cycles); nozzle loads from piping thermal expansion; seismic (IS 1893) and wind (IS 875-3) loads on tall vessels; skirt hot-box; hydrotest (water-full plus test pressure on the foundation); PWHT and material toughness; external insulation supports. All VERIFY items for detailed design.\n")

# ================================================================ ALT-1 thermocline
P("## 2 ALT-1 (C5) — single-tank Therminol 66 + quartzite/sand thermocline, 160 → 300 °C\n")
Th1, Tc1 = 300.0, 160.0
f_use_1 = 0.69
E_nom_1 = section_common("A1", f_use_1, "SRC-06: ≈69 % theoretical capacity for a packed-bed thermocline (Pacheco 2002, molten-salt model with outlet-temperature cut-off); applied to oil (A-061), range 0.60–0.80")
eps = 0.25; rho_s = 2500.0
int_cp_s = 0.83 * (Th1 - Tc1) + 5.5e-4 / 2 * (Th1 ** 2 - Tc1 ** 2)
cp_s_m = 0.83 + 5.5e-4 * 0.5 * (Th1 + Tc1); cp_s_room = 0.83
h_o_h, h_o_c = t66i(Th1, 3), t66i(Tc1, 3); dh_o = h_o_h - h_o_c
rho_o_c, rho_o_h = t66i(Tc1, 1), t66i(Th1, 1)
cp_o_m = t66i(0.5 * (Th1 + Tc1), 2)
e_s = (1 - eps) * rho_s * int_cp_s * 1e3; e_o = eps * rho_o_c * dh_o * 1e3; e_v = e_s + e_o
V_bed = E_nom_1 / e_v
e_v_cst = (1 - eps) * rho_s * cp_s_m * 1e3 * 140 + eps * rho_o_c * cp_o_m * 1e3 * 140
e_v_room = (1 - eps) * rho_s * cp_s_room * 1e3 * 140 + eps * rho_o_c * t66i(Tc1, 2) * 1e3 * 140
P("**CA1.2 Storage mass: integral vs constant cₚ (filler + oil, EQ-S04)**\n")
P("| Step | Content |\n|---|---|")
P(f"| 2 Basis | Bed porosity φ = {eps} (A-035r, measured 0.22–0.25, SRC-06); quartzite ρ_s = 2500 kg/m³ (PR-F02); 2:1 quartzite:sand treated as one solid (A-062) |")
P("| 3 Equations | e_v = (1−φ)ρ_s∫cₚ,s dT + φ ρ_o,c [h_o(T_h) − h_o(T_c)]; V_bed = E_nom/e_v |")
P(f"| 8 Substitution | ∫cₚ,s dT = 0.83×140 + 5.5×10⁻⁴/2 × (300² − 160²) = {f(int_cp_s,2)} kJ/kg (PR-F01). Oil h(300 °C) = {f(h_o_h,1)} kJ/kg (interpolated between 293/304 °C rows), h(160 °C) = {f(h_o_c,1)} → Δh_o = {f(dh_o,1)} kJ/kg; ρ_o(160 °C) = {rho_o_c:.0f} kg/m³ |")
P(f"| 9 Intermediate | solid {f(e_s/1e6,1)} MJ/m³ + oil {f(e_o/1e6,1)} MJ/m³ = **e_v = {f(e_v/1e6,1)} MJ/m³ = {f(e_v/3.6e6,1)} kWh/m³ of bed** (solid share {f(e_s/e_v*100,0)} %) |")
P(f"| 10 Result | **V_bed = {f(E_nom_1/MWh,2)} MWh / {f(e_v/3.6e6,2)} kWh/m³ = {f(V_bed,1)} m³ (before the 5 % margin); M_filler = {f((1-eps)*rho_s*V_bed/1e3,0)} t; oil in pores (cold) = {f(eps*rho_o_c*V_bed/1e3,1)} t.** Constant cₚ at T_mean: e_v = {f(e_v_cst/3.6e6,2)} kWh/m³ (Δ = {f((e_v_cst/e_v-1)*100,2)} %). Constant cₚ at room/cold values: {f(e_v_room/3.6e6,2)} kWh/m³ (Δ = {f((e_v_room/e_v-1)*100,1)} %, which would oversize the bed by {f((e_v/e_v_room-1)*100,1)} %) |")
P("| 11 Dimensional | J ÷ J/m³ = m³ ✓ |")
P("| 13 Reasonableness | Solar One: 182 MWh in a 13.3 m × 18.2 m tank (≈3 460 m³ gross) ≈ 53 kWh/m³ gross over 218–302 °C (SRC-06). Our gross figure (CA1.4) uses ΔT = 140 K, so it should be higher. Consistent |")
P("| 14 Uncertainty | φ 0.22–0.30; ρ_s ±5 %; f_use 0.60–0.80 (thermocline degradation, oil instead of salt) |\n")

# inventory & volumes
V_bed_d = V_bed * (1 + margin)
H_pl = 0.5   # each plenum (A-063)
P("**CA1.3–4 Non-usable inventory, volumes, geometry (single flat-bottom vertical tank)**\n")
P(f"Design margin of 5 % on the bed volume: V_bed,d = {f(V_bed_d,1)} m³. Top and bottom distributor plenums of {H_pl} m (oil only, A-063). External oil inventory (piping, HX-D tube side) ≈ 3.0 m³ (A-054). Oil expansion from 160 to 300 °C is absorbed in the freeboard. Minimum ullage 0.5 m above the hot-state oil level (A-053).\n")
P("Constraints: soil bearing ≤ 200 kPa (A-064, no geotech data), roof span D ≤ 12 m (self-supporting cone roof, A-065), 0.7 ≤ H_bed/D ≤ 1.5 (Solar One 0.73, Sandia 2.0, SRC-06).\n")
S_a1 = 129.6e6; CA_1 = 1.0e-3
K_lat = 0.4
G_eff = (rho_o_c + K_lat * (1 - eps) * (rho_s - rho_o_c)) / 1000
P(f"Shell screening by the one-foot method t = 4.9·D·(H − 0.3)·G/S_d + CA (API 650 form, mm/m/MPa, VERIFY; applied outside its 260 °C scope, DR-55). S_d = 129.6 MPa (SA-516 Gr 70, 18.8 ksi at 650 °F, ASME VIII-1 Table 1A 2000 ed., secondary SRC-44, VERIFY; design T 330 °C < 343 °C). G_eff = [ρ_oil + K·(1−φ)(ρ_s − ρ_oil)]/1000 = [{rho_o_c:.0f} + {K_lat}×{1-eps}×({rho_s:.0f}−{rho_o_c:.0f})]/1000 = {f(G_eff,3)}. This combines oil hydrostatic pressure with the buoyant granular lateral pressure at K = 0.4 (A-066), with no wall-friction relief. Thermal ratcheting can raise lateral pressure above this and is **not** covered. CA = 1.0 mm (A-059).\n")
P("| D (m) | H_bed (m) | H_bed/D | Oil above bed: plenums + expansion (m) | H_liq,hot (m) | H_shell (m) | bearing (kPa) | t_bottom course (mm) | Feasible |\n|---|---|---|---|---|---|---|---|---|")
M_oil_bed = eps * V_bed_d * rho_o_c
best1 = None
for D1 in (6.0, 6.5, 7.0, 7.5, 8.0, 9.0, 10.0):
    A1 = math.pi * D1 ** 2 / 4
    Hb = V_bed_d / A1
    M_oil_tank = M_oil_bed + 2 * H_pl * A1 * rho_o_c
    dV1 = M_oil_tank * (1 / rho_o_h - 1 / rho_o_c) + 3.0 * rho_o_c * (1 / rho_o_h - 1 / rho_o_c)
    H_liq = Hb + 2 * H_pl + dV1 / A1
    H_sh = H_liq + 0.5
    q = ((1 - eps) * rho_s * Hb + eps * rho_o_c * Hb + 2 * H_pl * rho_o_c) * g / 1e3 + 5   # +5 kPa steel/floor allowance (A-064)
    t1 = 4.9 * D1 * (H_liq - 0.3) * G_eff / (S_a1 / 1e6) + CA_1 * 1e3
    ok = q <= 200 and D1 <= 12 and 0.7 <= Hb / D1 <= 1.5
    P(f"| {D1} | {f(Hb,2)} | {f(Hb/D1,2)} | {f(2*H_pl,2)} + {f(dV1/A1,2)} | {f(H_liq,2)} | {f(H_sh,2)} | {f(q,0)} | {f(t1,2)} | {'yes' if ok else 'no'} |")
    if ok and (best1 is None or abs(Hb / D1 - 1.0) < abs(best1[1] / best1[0] - 1.0)):
        best1 = (D1, Hb, H_liq, H_sh, q, t1, M_oil_tank, dV1)
D1, Hb, H_liq, H_sh, q, t1, M_oil_tank, dV1 = best1
P(f"\n**Selected: 1 × flat-bottom tank, D = {D1} m, bed height {f(Hb,2)} m (H_bed/D = {f(Hb/D1,2)}, closest to 1.0 among feasible options, P15 to optimise), shell height {f(H_sh,2)} m.** Gross volume {f(math.pi*D1**2/4*H_sh,1)} m³; filler {f((1-eps)*rho_s*V_bed_d/1e3,0)} t; oil in tank {f(M_oil_tank/1e3,1)} t + 3.0 m³ external; oil expansion {f(dV1,2)} m³; floor bearing {f(q,0)} kPa; one-foot bottom-course thickness {f(t1,2)} mm (screening; minimum-thickness rules not accessed). A single tank is preferred over two half-height tanks because thermocline degradation (f_use) worsens in shorter beds; the trade-off goes to P15.\n")
res["alt1"] = dict(D=D1, H_bed=Hb, H_shell=H_sh, V_bed=V_bed_d, e_v_kWh_m3=e_v/3.6e6, E_nom_MWh=E_nom_1/MWh,
                   filler_t=(1-eps)*rho_s*V_bed_d/1e3, oil_t=M_oil_tank/1e3, dV_oil=dV1, bearing_kPa=q, t_one_foot_mm=t1, G_eff=G_eff,
                   e_v_cst=e_v_cst/3.6e6)

# pressure classification alt1
pv300 = math.exp(math.log(26.5) + (1/(Th1+273.15) - 1/(293+273.15)) / (1/(304+273.15) - 1/(293+273.15)) * (math.log(33.9) - math.log(26.5)))
p_blank = 101.325 + 5.0
y_v = pv300 / p_blank
rho_vap = pv300 * 1e3 * 0.252 / (8.314462618 * (Th1 + 273.15))
m_vap = dV1 * y_v * rho_vap
P("**CA1.5 Pressure classification, ullage and vent**\n")
P("| Item | Value | Basis |\n|---|---|---|")
P(f"| Ullage | N₂ blanket at +5 kPa(g) (A-067); pressure/vacuum relief +7.5 / −0.5 kPa(g) placeholders | |")
P(f"| Oil vapour pressure at 300 °C | {f(pv300,1)} kPa (ln p–1/T between 293 and 304 °C rows, PR-T05) | |")
P(f"| Vapour mole fraction at the hot oil surface (saturated ullage) | y = {f(pv300,1)}/{f(p_blank,1)} = {f(y_v,3)} | Ullage is flammable/condensable — vent treatment needed |")
P(f"| Gas displaced per charge (oil expansion) | ΔV = {f(dV1,2)} m³ | CA1.4 |")
P(f"| Oil vapour vented per cycle without a condenser | ΔV·y·ρ_vap = {f(dV1,2)} × {f(y_v,3)} × {f(rho_vap,2)} kg/m³ = **{f(m_vap,1)} kg/cycle ≈ {f(m_vap*300/1e3,2)} t/yr** | Upper bound (saturated ullage); vent condenser/knock-out pot required (P11/P13) |")
P(f"| Hydrostatic at the shell bottom (oil column) | ρ_o·g·H_liq = {f(rho_o_c*g*H_liq/1e3,1)} kPa; with granular lateral load on the wall G_eff = {f(G_eff,2)} | Vessel pressure — not line ΔP |")
P("| **Classification** | **Near-atmospheric storage (+5 / −0.5 kPa(g))**, design T 330 °C (T_hot + 30 K, A-055) | 300 °C is **outside API 650 Annex M (≤260 °C) and API 620 (≤121 °C)**. P06 default route (b), ASME VIII-1 screening, is itself questionable at this pressure: VIII-1 scope at ≤15 psig is to VERIFY (DR-58). Status: **scope gap; project-specific basis needed** |")
P(f"| Vacuum | Cool-down from 300 °C to ambient contracts the oil; N₂ make-up regulator plus vacuum relief. Rapid draw-down by the discharge pump: vent sized for pump-out rate ({f(mdot_dis,1)} kg/s equivalent volumetric) in P13 | |\n")
res["alt1"]["oil_vapour_kg_cycle"] = m_vap

mdot1_ch = Qch / (dh_o * 1e3); mdot1_dis = Qdis / eta_dis / (dh_o * 1e3)
P("**CA1.6 Distributor, nozzles, access**\n")
P(f"Oil flows: charge {f(mdot1_ch,2)} kg/s, discharge {f(mdot1_dis,2)} kg/s (Δh_o basis). Top and bottom distributors: perforated-header or plenum plate distributors over the full cross-section, inside the {H_pl} m plenums, sized in P09/P11 for uniform flow (an Ergun/Wakao validity flag applies, OI-28). Bed pressure drop goes to P09. Interstitial velocity at discharge: u_s/φ = {f(mdot1_dis/rho_o_h/(math.pi*D1**2/4)/eps*1e3,3)} mm/s (low; laminar bed flow expected).\n")
P("| Tag | Service | Min ID (mm) |\n|---|---|---|")
P(f"| N1 | Top distributor (hot oil in/out) | {f(dn(max(mdot1_ch,mdot1_dis), rho_o_h, 1.5)*1e3,0)} |")
P(f"| N2 | Bottom distributor (cold oil in/out; external pump suction ≤1.0 m/s) | {f(dn(max(mdot1_ch,mdot1_dis), rho_o_c, 1.0)*1e3,0)} |")
P("| N3/N4 | N₂ blanket regulator; pressure/vacuum relief | P13 |")
P("| N5 | Vent to condenser / knock-out pot | P11 |")
P("| N6 | Bottom drain (below bed: drain grid) | DN80 |")
P("| N7 | Level (oil above bed, radar) and high/low switches | DN100 |")
P("| N8 | ≥3 multipoint thermocouple strings at different radii (thermocline profile and channelling detection) | DN80 ×3 |")
P("| N9 | Roof manways ×2 and filler-loading hatch; side manway above the bed | DN600 |")
P("| N10 | Oil sample point (degradation monitoring) | DN15 |\n")
P(f"**CA1.7 Thermal ratcheting and foundation.** Filler settles each time the wall expands on heating; on cooling the wall contracts against the settled filler. Over cycles the hoop stress ratchets up (Solar One lessons learned; SRC-06 cites ratcheting as a thermocline design issue). This is not calculated here. Mitigation options: an internal insulating liner between filler and wall, operation with a small wall ΔT, and filler grading. **R-04 stays open.** Foundation: a hot flat floor at up to 160 °C (cold end at the bottom) on insulating concrete or foam glass over a ring wall. Cooling-air ducts or pipes are needed to keep soil temperature low (sized in P08). Seismic sloshing and wind loads are not calculated.\n")

# ================================================================ ALT-2 concrete
P("## 3 ALT-2 (C7) — concrete modules with embedded steel tube register, T66 HTF, 160 → 300 °C\n")
f_use_2 = 0.75
E_nom_2 = section_common("A2", f_use_2, "A-068: ASSUMED 0.75, range 0.60–0.85; temperature drop between concrete and HTF limits extractable energy; computed in P08 with EQ-T04")
rho_cn = 2250.0
cp_cn = lambda T: 1026 + (1181 - 1026) / 200 * (T - 200)
int_cp_cn = 0.5 * (cp_cn(160) + cp_cn(300)) * 140 / 1e3
cpc_200 = 1026.0
e_cn = rho_cn * int_cp_cn * 1e3
# DLR module reference: 20 m3, 132 tubes x 9 m, 18 mm OD (SRC-09); wall 2 mm assumed (A-069)
OD, wt = 0.018, 0.002; ID = OD - 2 * wt
tubes_per_m3 = 132 * 9 / 20      # m tube per m3 concrete
V_st = math.pi / 4 * (OD ** 2 - ID ** 2) * tubes_per_m3
V_oil_t = math.pi / 4 * ID ** 2 * tubes_per_m3
cp_st = 0.50   # kJ/kgK screening (A-070)
e_st = V_st * 7850 * cp_st * 140 * 1e3
e_oil_t = V_oil_t * rho_o_c * dh_o * 1e3
e_mod = (1 - V_st - V_oil_t) * e_cn + e_st + e_oil_t
V_mod_tot = E_nom_2 / e_mod * (1 + margin)
P("**CA2.2 Storage mass: integral vs constant cₚ (concrete + steel + oil hold-up)**\n")
P("| Step | Content |\n|---|---|")
P(f"| 2 Basis | Concrete ρ = 2250 kg/m³, cₚ(T) linear between 1026 J/kg·K (200 °C) and 1181 J/kg·K (400 °C) (PR-C01/C02; 160–200 °C extrapolated, U-10r). Tube register per the DLR module ratio: 132 tubes × 9 m per 20 m³ = {f(tubes_per_m3,1)} m of tube per m³ (SRC-09); tube 18 mm OD (SRC-09) × 2 mm wall (A-069) |")
P(f"| 8 Substitution | ∫cₚ dT = cₚ(230 °C)×140 K = {f(cp_cn(230),1)}×140 = {f(int_cp_cn,2)} kJ/kg (exact for linear cₚ); steel volume fraction = π/4(0.018² − 0.014²)×{f(tubes_per_m3,1)} = {f(V_st*100,2)} %; oil fraction = {f(V_oil_t*100,2)} % |")
P(f"| 9 Intermediate | e_v = concrete {f((1-V_st-V_oil_t)*e_cn/3.6e6,2)} + steel {f(e_st/3.6e6,3)} + oil {f(e_oil_t/3.6e6,3)} = **{f(e_mod/3.6e6,2)} kWh/m³** |")
P(f"| 10 Result | **V_storage = {f(E_nom_2/MWh,2)} MWh / {f(e_mod/3.6e6,2)} kWh/m³ × 1.05 (margin) = {f(V_mod_tot,1)} m³; concrete ≈ {f(V_mod_tot*(1-V_st-V_oil_t)*rho_cn/1e3,0)} t; tube length ≈ {f(V_mod_tot*tubes_per_m3/1e3,1)} km.** Constant cₚ = 1026 J/kg·K (200 °C value): Δ e_v = {f((cpc_200*140/1e3/int_cp_cn-1)*100,1)} % |")
P(f"| 13 Reasonableness | DLR measured 25.6 kWh/m³ at ΔT = 40 K (SRC-09). Scaled ×140/40 → {f(25.6*140/40,1)} kWh/m³, compared with {f(e_mod/3.6e6,1)} kWh/m³ here. Agreement {f((e_mod/3.6e6)/(25.6*140/40)*100-100,1)} %, an independent sanity check from measured data at different temperatures |")
P("| 14 Uncertainty | concrete cₚ ±10 %, k 1.2–2.0 (affects f_use more than capacity) |\n")
Lm, Wm, Hm = 12.0, 2.4, 2.4
V_m = Lm * Wm * Hm
N_m = math.ceil(V_mod_tot / V_m)
q2 = rho_cn * g * Hm / 1e3 * 2   # two-high stack
P(f"**CA2.3–4 Modules and geometry.** Module 12.0 × 2.4 × 2.4 m (≈ ISO-container footprint for transport and handling, A-071) = {f(V_m,1)} m³. N = ⌈{f(V_mod_tot,1)}/{f(V_m,1)}⌉ = **{N_m} modules**, stacked two high in {math.ceil(N_m/2)} columns. Bearing ≈ ρ·g·4.8 m = {f(q2,0)} kPa ≤ 200 ✓. Tube register per module ≈ {f(V_m*tubes_per_m3,0)} m (e.g., {f(V_m*tubes_per_m3/Lm,0)} parallel tubes × {Lm:.0f} m, pitch ≈ {f(math.sqrt(Wm*Hm/(V_m*tubes_per_m3/Lm))*1e3,0)} mm). Headers at each end; modules in parallel. Concrete is cast around the register in a steel-sheet or insulated formwork. Insulation and heat loss are in P08.\n")
oil_reg = V_mod_tot * V_oil_t
oil_tot = oil_reg + 3.0 + 1.0   # + external + headers (A-072)
dV2 = oil_tot * rho_o_c * (1 / rho_o_h - 1 / rho_o_c)
V_et = (dV2 + 0.2 * oil_tot) / 0.8
P(f"**CA2.5 Pressure classification and the vessel for Alt-2.** The concrete store is **atmospheric** (unpressurised solid). The pressure parts are the tube register and headers, under pump pressure: P_d = 10 bar(g) placeholder (A-073, set by P09). Tube hoop check (B31.3 form t = P·D/[2(S·E·W + P·Y)], VERIFY): P·D/(2S) = 10×10⁵ × 0.018/(2 × 100×10⁶) = {f(10e5*0.018/(2*100e6)*1e3,3)} mm at a deliberately low S = 100 MPa (illustrative, not an allowable). This is far below the 2.0 mm wall, so the tube wall is set by fabrication and corrosion, not pressure. **Oil expansion tank TK-302:** oil inventory = register {f(oil_reg,2)} m³ + headers 1.0 m³ (A-072) + external 3.0 m³ (A-054) = {f(oil_tot,2)} m³. Expansion 160→300 °C = {f(dV2,2)} m³. Tank volume = (ΔV + 20 % inventory reserve)/0.8 = **{f(V_et,1)} m³**, N₂-blanketed at +5 kPa(g), 300 °C. The same scope gap as Alt-1 applies (DR-55/58). The same vent-vapour issue as CA1.5 applies, scaled by ΔV.\n")
P("**CA2.6 Nozzles and access.** Per module: oil inlet/outlet header nozzles (sized for flow/N_m), header vents and drains, ≥6 embedded thermocouples at different radii from the tubes, and lifting lugs. TK-302: oil in/out, N₂ regulator, P/V relief, vent to condenser, level, drain. **CA2.7 Mechanical items not calculated:** concrete–tube thermal stress and interface cracking, first-heating moisture release with stepwise heat-up (SRC-09; PR-C04), and header flexibility.\n")
res["alt2"] = dict(E_nom_MWh=E_nom_2/MWh, e_v_kWh_m3=e_mod/3.6e6, V_storage=V_mod_tot, N_modules=N_m, V_module=V_m,
                   concrete_t=V_mod_tot*(1-V_st-V_oil_t)*rho_cn/1e3, tube_km=V_mod_tot*tubes_per_m3/1e3, oil_inventory=oil_tot, V_exp_tank=V_et)

# ================================================================ summary
P("## 4 Summary for P08–P11\n")
b = res["base"]; a1 = res["alt1"]; a2 = res["alt2"]
P("| Quantity | BASE C8 | ALT-1 C5 | ALT-2 C7 |\n|---|---|---|---|")
P(f"| E_nom (MWh_th) | {f(b['E_nom_MWh'],2)} | {f(a1['E_nom_MWh'],2)} | {f(a2['E_nom_MWh'],2)} |")
P(f"| f_use (source) | 0.90 (A-051 assumed) | 0.69 (SRC-06) | 0.75 (A-068 assumed) |")
P(f"| Storage medium | water {f(b['M_tot_t'],0)} t total | filler {f(a1['filler_t'],0)} t + oil {f(a1['oil_t'],0)} t | concrete {f(a2['concrete_t'],0)} t + oil {f(a2['oil_inventory'],1)} m³ |")
P(f"| Energy density (kWh/m³ of store) | {f(b['E_nom_MWh']*1e3/b['V_gross'],1)} (gross vessel) | {f(a1['E_nom_MWh']*1e3/(math.pi*a1['D']**2/4*a1['H_shell']),1)} (gross tank) | {f(a2['e_v_kWh_m3'],1)} (module) |")
P(f"| Vessels | {b['N']} × TK-101A–{chr(64+b['N'])}, D {b['D']} m, H {f(b['H'],1)} m, {f(b['V_each'],0)} m³ each | 1 × TK-201, D {a1['D']} m, shell H {f(a1['H_shell'],1)} m | {a2['N_modules']} × TES-301 modules {f(a2['V_module'],1)} m³ + TK-302 {f(a2['V_exp_tank'],1)} m³ |")
P("| Pressure class | Pressurised, P_d 25 bar(g), T_d 230 °C | Near-atmospheric, T_d 330 °C | Atmospheric store; register 10 bar(g) |")
P("| Standard family (VERIFY) | ASME VIII-1 / IS 2825 | **Gap**: API 650/620 out of scope; VIII-1 low-p scope to verify | Register: B31.3/VIII-1; TK-302: gap as Alt-1 |")
P(f"| Key preliminary thickness | shell {f(b['t_shell_mm'],1)} mm, heads {f(b['t_head_mm'],1)} mm | bottom course {f(a1['t_one_foot_mm'],1)} mm | tube 2.0 mm (pressure-trivial) |")
P(f"| Ullage-related utility | N₂ ≈ {f(res['base_N2_per_cycle_kg'],0)} kg/cycle | oil vapour ≤ {f(a1['oil_vapour_kg_cycle'],1)} kg/cycle without condenser | as Alt-1, smaller |")

open(f"{R}/CALC-07_Storage_Capacity_and_Vessel.md", "w").write("\n".join(out) + "\n")
json.dump(res, open(f"{R}/CALC-07_results.json", "w"), indent=1)
print(json.dumps(res, indent=1))
