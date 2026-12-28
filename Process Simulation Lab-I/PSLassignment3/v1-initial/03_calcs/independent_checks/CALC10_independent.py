"""Independent check of CALC-10 (base case, discharge circuit and daily cycle) — written without importing
calc10_engine / calc10_props. Uses CoolProp directly, CALC-07/08/09 JSON and hand-calculation forms
(constant-rate, time-averaged). Purpose: catch modelling/bookkeeping errors in the time-stepped engine.
Agreement targets are screening-level (stated per item)."""
import json, math
import numpy as np
import CoolProp.CoolProp as CP

R = "/home/claude/ENERGY025/03_calcs"
C7 = json.load(open(f"{R}/CALC-07_results.json")); C8 = json.load(open(f"{R}/CALC-08_results.json"))
C9 = json.load(open(f"{R}/CALC-09_results.json")); C10 = json.load(open(f"{R}/CALC-10_results.json"))["results"]
B = C10["Base|design"]; A1 = C10["Alt-1|design"]
K = 3.6e6; T0 = 298.15; P0 = 101325.0; Ta = 300.15
p = C7["base"]["p_op_bar"] * 1e5
H = lambda T, pp: CP.PropsSI("H", "T", T, "P", pp, "Water"); S = lambda T, pp: CP.PropsSI("S", "T", T, "P", pp, "Water")
out = []; P = out.append
rows = []
def chk(item, hand, model, tol, note=""):
    d = (model - hand) / hand * 100 if hand else float("nan")
    rows.append((item, hand, model, d, tol, "PASS" if abs(d) <= tol else "FAIL", note))

# 1 Product: user duty and product exergy over 8 h (CoolProp at 15 bar, 140 -> 180 C)
pu = 15e5; mu = 2.0e6 / (H(453.15, pu) - H(413.15, pu))
Xu = mu * ((H(453.15, pu) - H(413.15, pu)) - T0 * (S(453.15, pu) - S(413.15, pu))) * 8 * 3600
Wuser = mu * 0.30e5 / CP.PropsSI("D", "T", 433.15, "P", pu, "Water") * 8 * 3600
chk("Product exergy X_use (kWh/cycle)", (Xu - Wuser) / K, B["X_use"] / K, 0.5, "hand: ṁ_u[(Δh) − T₀Δs]·8 h − user-side flow work")

# 2 HX-D exergy destruction, storage 209.3 -> 150 C (T_a at HX inlet from model range), constant duty
Tin = B["Th_range"][1] - 0.9   # hot-leg loss ≈ 0.9 K (model) — rounded hand value
Qs = 2.0e6 - Wuser / (8 * 3600) + 2.0e3
ms = Qs / (H(Tin, p) - H(423.15, p))
Sg = ms * (S(423.15, p) - S(Tin, p)) + mu * (S(453.15, pu) - S(413.15, pu)) + 2.0e3 / Ta
chk("HX-D exergy destruction (kWh/cycle)", T0 * Sg * 8 * 3600 / K, B["XD"]["hxd"] / K, 2.0, "hand: steady HX at mean inlet T, 8 h")

# 3 Discharge storage-side flow (kg/s) vs P09 design flow 7.717 (η_dis = 0.98 margin)
chk("Discharge storage flow (kg/s, normal)", ms, 7.7129, 1.0, "engine D2 average 7.7129 kg/s (Stream_Register)")

# 4 Vented gas per cycle from the liquid volume swing (independent of the time stepping)
rh, rc = CP.PropsSI("D", "T", 482.0, "P", p, "Water"), CP.PropsSI("D", "T", 422.6, "P", p, "Water")
swing = B["Mh_max"] - B["Mh_min"]
dV = swing * (1 / rh - 1 / rc)
rv = CP.PropsSI("D", "T", 482.0, "Q", 1, "Water"); psat = CP.PropsSI("P", "T", 482.0, "Q", 1, "Water")
rN = CP.PropsSI("D", "T", 482.0, "P", p - psat, "Nitrogen")
chk("Steam vented per cycle (kg) — first-pass (volume swing only)", dV * rv, B["m_V702v"], 3.0, f"ΔV = swing {swing/1e3:.1f} t × (1/ρ_h − 1/ρ_c) = {dV:.2f} m³ × ρ_g,sat")
chk("N₂ vented per cycle (kg) — first-pass (volume swing only)", dV * rN, B["m_V702N"], 3.0, "ΔV × ρ_N₂(T_h, p − p_sat)")

# 4b revised: gas space at the start of charge (V_g,max, T_h,min) vs end of charge (V_g,min, T_h,max) under pressure
#    control — the steam partial pressure rises with T_h, so N2 is also vented at constant volume
Thn, Thx = B["Th_range"]; Vmx, Vmn = B["Vg_range"][1], B["Vg_range"][0]
def gasN(T, V):
    ps = CP.PropsSI("P", "T", T, "Q", 1, "Water"); return V * CP.PropsSI("D", "T", T, "P", p - ps, "Nitrogen"), V * CP.PropsSI("D", "T", T, "Q", 1, "Water")
N1, v1 = gasN(Thn, Vmx); N2_, v2 = gasN(Thx, Vmn)
dN = N1 - N2_; ratio = 0.5 * (v1 / N1 + v2 / N2_)
chk("N₂ vented per cycle (kg) — revised (volume + T_h effect)", dN, B["m_V702N"], 5.0, "N₂ in gas space at start minus end of charge (pressure-controlled)")
chk("Steam vented per cycle (kg) — revised", dN * ratio, B["m_V702v"], 5.0, "vented N₂ × mean vapour/N₂ mass ratio of the gas space")

# 5 Tank heat loss per cycle: CALC-08 all-hot loss scaled by mean excess temperature (hot share from swing average)
Qhot = C8["cases"]["Base"]["ambient"]["mean"]["Qtot"]
xh = np.mean([B["Mh_min"], B["Mh_max"]]) / B["M_store"]    # crude mean hot share
Tm = xh * (B["Th_range"][1]) + (1 - xh) * B["Tc_range"][1]
Qt = Qhot * (Tm - Ta) / (483.15 - Ta) * 86400
chk("Storage heat loss (kWh/cycle)", Qt / K, B["Q_tank"] / K, 10.0, "linear-in-ΔT scaling of CALC-08 all-hot loss; crude hot share")

# 6 Daily energy balance: E_ch = E_use + losses + vent − pump heat − field work − make-up (hand)
hN = lambda T, pp: CP.PropsSI("H", "T", T, "P", pp, "Nitrogen")
vent_E = B["m_V702v"] * (CP.PropsSI("H", "T", 482.4, "Q", 1, "Water") - H(T0, P0)) + B["m_V702N"] * (hN(482.4, p - psat) - hN(T0, P0))
drain_E = B["m_W703"] * (H(422.6, p) - H(T0, P0))
E_hand = 16.0e6 * 3600 - Wuser + B["Q_tank"] + B["Q_line"] + B["Q_hx"] + B["Q_drive"] + vent_E + drain_E - B["W_el"]
chk("Charge energy E_ch (kWh/cycle)", E_hand / K, B["E_ch"] / K, 0.2, "hand first-law sum: E_use − W_user + losses + vent (209 °C) + drain − W_el")

# 7 EQ-E05 stratification add-on, constant cp (hand)
Mtz = 0.10 * C7["base"]["M_act_t"] * 1e3; cp = 4450.0
Th, Tc = B["strat"]["Th"], B["strat"]["Tc"]; Tmx = 0.5 * (Th + Tc)
Sg_mix = Mtz / 2 * cp * (math.log(Tmx / Th) + math.log(Tmx / Tc))
chk("Stratification add-on Ex_D (kWh/cycle)", T0 * Sg_mix / K, B["strat"]["XD"] / K, 3.0, "constant cₚ = 4.45 kJ/kg·K vs IAPWS in engine")

# 8 Alt-1 second-law feasibility of δ = 0 discharge (entropic mean temperatures, manufacturer cp table, quartzite fit)
cpo = [(300.15, 1580), (422.15, 2010), (433.15, 2050), (477.15, 2210), (500.15, 2290), (511.15, 2330), (566.15, 2540), (577.15, 2590), (618.15, 2740)]
Tg = np.linspace(433.15, 573.15, 4001)
co = np.interp(Tg, [a for a, _ in cpo], [b for _, b in cpo])
cq = 0.55 * (Tg - 273.15) + 830.0
wq = C7["alt1"]["filler_t"] / (C7["alt1"]["filler_t"] + C7["alt1"]["oil_t"])
cm = wq * cq + (1 - wq) * co
Tbar = lambda c: np.trapezoid(c, Tg) / np.trapezoid(c / Tg, Tg)
To_b, Tm_b = Tbar(co), Tbar(cm)
Q = 1.0
Sg_dis = Q / To_b - Q / Tm_b     # oil absorbs at T̄_o, material releases at T̄_m
P("# CALC-10 independent check — results\n")
P("Script: `independent_checks/CALC10_independent.py` (does not import the engine). Tolerances are screening-level and stated per item.\n")
P("| # | Item | Hand / independent | Engine | Δ % | Tolerance % | Status | Method |\n|---|---|---|---|---|---|---|---|")
for i, r in enumerate(rows, 1):
    P(f"| {i} | {r[0]} | {r[1]:,.3f} | {r[2]:,.3f} | {r[3]:+.2f} | ±{r[4]} | {r[5]} | {r[6]} |")
P(f"\n**Item 11 — Alt-1 δ = 0 feasibility (independent of the pinch routine):** entropic mean temperature of oil T̄_o = {To_b:.2f} K, "
  f"of the bed composite T̄_m = {Tm_b:.2f} K over 160–300 °C. Discharge with zero approach at both ends gives S_gen per J = 1/T̄_o − 1/T̄_m = {Sg_dis:.3e} J/K per J "
  f"→ {'NEGATIVE: infeasible, confirms the engine pinch result' if Sg_dis < 0 else 'non-negative'}.\n")
open(f"{R}/independent_checks/CALC10_independent_results.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
