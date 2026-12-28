"""Independent re-calculation of CALC-07 key results using different routes:
- water energy by Simpson integration of cp(T) (not the enthalpy difference),
- T66 energy by trapezoid integration of the manufacturer cp column (not the h column),
- quartzite/concrete integrals numerically,
- vessel length by bisection on the volume function, thickness in US customary units.
Reads only CALC-07_results.json for comparison. Tolerance: 1 % (different property routes).
"""
import json, math
import CoolProp.CoolProp as CP

ref = json.load(open("/home/claude/ENERGY025/03_calcs/CALC-07_results.json"))
rows = []
def cmp(name, mine, theirs, tol=1.0):
    d = 100 * (mine - theirs) / theirs
    rows.append((name, mine, theirs, d, "PASS" if abs(d) <= tol else "FAIL"))

MWh = 3.6e9; E_dis = 2e6 * 8 * 3600
# --- base
p = CP.PropsSI("P", "T", 493.15, "Q", 0, "Water")
def cpw(T): return CP.PropsSI("C", "T", T + 273.15, "P", p, "Water")
n = 200; hstep = 60 / n
simp = cpw(150) + cpw(210) + sum((4 if i % 2 else 2) * cpw(150 + i * hstep) for i in range(1, n))
dh = simp * hstep / 3
Enom = E_dis / (0.98 * (0.90 - 0.02 * 16 / 24))
Mact = Enom / dh
cmp("Base E_nom (MWh)", Enom / MWh, ref["base"]["E_nom_MWh"], 0.01)
cmp("Base Δh water (J/kg) — Simpson ∫cp vs h-difference", dh, ref["base"]["dh"], 0.1)
cmp("Base M_act (t)", Mact / 1e3, ref["base"]["M_act_t"], 0.1)
Mves = Mact * 1.05 / 0.95
rh = CP.PropsSI("D", "T", 483.15, "P", p, "Water"); rc = CP.PropsSI("D", "T", 423.15, "P", p, "Water")
Vext_exp = 3.0 * rc * (1 / rh - 1 / rc)
Vg = (Mves / rh + Vext_exp) / 0.95
cmp("Base V_gross (m³)", Vg, ref["base"]["V_gross"], 0.1)
cmp("Base expansion ΔV (m³)", Mves * (1 / rh - 1 / rc) + Vext_exp, ref["base"]["dV"], 0.1)
N, D = ref["base"]["N"], ref["base"]["D"]
vol = lambda L: math.pi * D ** 2 / 4 * L + math.pi * D ** 3 / 12
lo, hi = 0.0, 50.0
for _ in range(100):
    mid = 0.5 * (lo + hi)
    lo, hi = (mid, hi) if vol(mid) < Vg / N else (lo, mid)
L = 0.5 * (lo + hi)
cmp("Base L_shell by bisection (m)", L, ref["base"]["L_shell"], 0.1)
# thickness in psi / inch
H = L + D / 2
Pb_psi = (25e5 + rc * 9.80665 * H) / 6894.757
R_in = D / 2 / 0.0254
S_psi = 20000.0
t_in = Pb_psi * R_in / (S_psi * 0.85 - 0.6 * Pb_psi) + 1.5 / 25.4
cmp("Base shell t (mm) in US units", t_in * 25.4, ref["base"]["t_shell_mm"], 0.1)
# --- alt1
cp_rows = [(160, 2.05), (204, 2.21), (227, 2.29), (238, 2.33), (293, 2.54), (304, 2.59)]
def cpo(T):
    for a, b in zip(cp_rows, cp_rows[1:]):
        if a[0] <= T <= b[0]:
            return a[1] + (b[1] - a[1]) * (T - a[0]) / (b[0] - a[0])
Ts = [160 + 0.1 * i for i in range(1401)]
dh_o = sum(0.5 * (cpo(Ts[i]) + cpo(Ts[i + 1])) * 0.1 for i in range(1400))  # kJ/kg
cs = sum(0.5 * ((0.83 + 5.5e-4 * Ts[i]) + (0.83 + 5.5e-4 * Ts[i + 1])) * 0.1 for i in range(1400))
ev = (0.75 * 2500 * cs + 0.25 * 914 * dh_o) * 1e3 / 3.6e6
cmp("Alt-1 e_v (kWh/m³) via ∫cp of oil (cp column)", ev, ref["alt1"]["e_v_kWh_m3"], 1.0)
Enom1 = E_dis / (0.98 * (0.69 - 0.02 * 16 / 24))
cmp("Alt-1 E_nom (MWh)", Enom1 / MWh, ref["alt1"]["E_nom_MWh"], 0.01)
cmp("Alt-1 V_bed incl. 5 % (m³)", Enom1 / (ev * 3.6e6) * 1.05, ref["alt1"]["V_bed"], 1.0)
# --- alt2
cc = sum(0.5 * ((1026 + 0.775 * (Ts[i] - 200)) + (1026 + 0.775 * (Ts[i + 1] - 200))) * 0.1 for i in range(1400))
e_c = 2250 * cc / 3.6e6
cmp("Alt-2 concrete-only e_v (kWh/m³) vs module e_v", e_c, ref["alt2"]["e_v_kWh_m3"], 2.0)
cmp("Alt-2 e_v vs DLR measured 25.6 kWh/m³ × 140/40", 25.6 * 140 / 40, ref["alt2"]["e_v_kWh_m3"], 5.0)

out = ["# CALC-07 Independent check — results\n", "Executed with Python 3.13 + CoolProp 8.0.0. Script: `CALC07_independent.py`.\n",
       "| Quantity | Independent | CALC-07 | Δ % | Tolerance result |", "|---|---|---|---|---|"]
for r in rows:
    out.append(f"| {r[0]} | {r[1]:.4g} | {r[2]:.4g} | {r[3]:+.3f} | {r[4]} |")
open("/home/claude/ENERGY025/03_calcs/independent_checks/CALC07_independent_results.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
