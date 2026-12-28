"""Independent check of one tank's heat loss (Base TK-101A shell + heads, mean ambient, selected thickness).
Different from calc08_engine.py: air properties interpolated from 02_data/processed/air_1atm.csv
(scaled to site pressure), surface temperature by fixed-point iteration with under-relaxation (not Brent),
insulation k by integrating k(T) across the layer (ASTM C680-style k-integral) instead of k at mean T.
"""
import csv, json, math
import numpy as np

R = "/home/claude/ENERGY025"
ref = json.load(open(f"{R}/03_calcs/CALC-08_results.json"))
c7 = json.load(open(f"{R}/03_calcs/CALC-07_results.json"))["base"]
rows = list(csv.DictReader(open(f"{R}/02_data/processed/air_1atm.csv")))
def tab(q):
    pts = sorted((float(r["T_K"]) - 273.15, float(r["value"])) for r in rows if r["quantity"] == f"air_{q}")
    return [p[0] for p in pts], [p[1] for p in pts]
TT = {q: tab(q) for q in ("rho", "cp", "mu", "k", "Pr")}
def air(Tf):
    g = {q: float(np.interp(Tf, *TT[q])) for q in TT}
    g["rho"] *= 98.8e3 / 101325
    return g
KT = [(24, .032), (38, .033), (93, .040), (149, .049), (204, .058), (260, .069), (316, .081), (371, .094)]
def k_int(T1, T2):  # mean of k over [T2, T1] (k-integral)
    Ts = np.linspace(T2, T1, 401); xs, ys = zip(*KT)
    return float(np.trapezoid(np.interp(Ts, xs, ys), Ts) / (T1 - T2))
SIG, Ti, Ta, w, eps = 5.670374419e-8, 210.0, 27.0, 5.0, 0.15
t = ref["sel"]["Base"]["t_sel"]
D = c7["D"] + 2 * c7["t_shell_mm"] / 1e3
def h_vcyl(Ts, H, Do):
    a = air(0.5 * (Ts + Ta)); nu = a["mu"] / a["rho"]; al = a["k"] / (a["rho"] * a["cp"]); Pr = a["Pr"]
    Ra = 9.80665 / (0.5 * (Ts + Ta) + 273.15) * (Ts - Ta) * H ** 3 / (nu * al)
    hN = (0.825 + 0.387 * Ra ** (1/6) / (1 + (0.492/Pr) ** (9/16)) ** (8/27)) ** 2 * a["k"] / H
    Re = w * Do / nu
    hF = (0.3 + 0.62*Re**0.5*Pr**(1/3)/(1+(0.4/Pr)**(2/3))**0.25*(1+(Re/282000)**0.625)**0.8) * a["k"] / Do
    return (hN**3 + hF**3) ** (1/3)
def h_plate(Ts, A, D_, up, sky):
    a = air(0.5 * (Ts + Ta)); nu = a["mu"] / a["rho"]; al = a["k"] / (a["rho"] * a["cp"]); Pr = a["Pr"]
    L = D_ / 4
    Ra = 9.80665 / (0.5 * (Ts + Ta) + 273.15) * (Ts - Ta) * L ** 3 / (nu * al)
    NuN = (0.54 * Ra ** 0.25 if Ra < 1e7 else 0.15 * Ra ** (1/3)) if up else 0.52 * Ra ** 0.2
    Re = w * D_ / nu
    NuF = 0.664*Re**0.5*Pr**(1/3) if Re < 5e5 else (0.037*Re**0.8-871)*Pr**(1/3)
    return ((NuN*a["k"]/L)**3 + (NuF*a["k"]/D_)**3) ** (1/3)
def solve(kind):
    Ts = Ta + 5
    for it in range(500):
        k = k_int(Ti, Ts)
        if kind == "shell":
            r1 = D/2; r2 = r1 + t; L = c7["L_shell"]; A = 2*math.pi*r2*L
            Rins = math.log(r2/r1)/(2*math.pi*k*L); h = h_vcyl(Ts, c7["H"], 2*r2); Tsur = Ta
        else:
            A = 1.084 * D**2; Rins = t/(k*A); up = kind == "top"
            h = h_plate(Ts, A, D, up, up); Tsur = Ta - 20 if up else Ta
        hr = eps*SIG*((Ts+273.15)**2+(Tsur+273.15)**2)*((Ts+273.15)+(Tsur+273.15))
        # linearised outer: q = A[h(Ts−Ta) + hr(Ts−Tsur)] ; series with Rins → new Ts
        Ts_new = (Ti/Rins + A*(h*Ta + hr*Tsur)) / (1/Rins + A*(h+hr))
        if abs(Ts_new - Ts) < 1e-9: break
        Ts = 0.5*Ts + 0.5*Ts_new
    return (Ti - Ts)/Rins, Ts, it
Q = {k: solve(k) for k in ("shell", "top", "bottom")}
body = sum(v[0] for v in Q.values()); unit = body * 1.15
mine = unit; theirs = ref["cases"]["Base"]["ambient"]["mean"]["Qunit"]
d = 100 * (mine - theirs) / theirs
lines = ["# CALC-08 Independent check — Base vessel TK-101A, mean ambient 27 °C, 5 m/s\n",
         "Method differences: air properties from the processed P05 table (not CoolProp at runtime); fixed-point iteration with 0.5 under-relaxation (not Brent); insulation k by k-integral over the layer (ASTM C680-style) instead of k at the mean temperature.\n",
         "| Surface | Q̇ (W) | T_s (°C) | iterations |", "|---|---|---|---|"]
for k, v in Q.items():
    lines.append(f"| {k} | {v[0]:.1f} | {v[1]:.3f} | {v[2]} |")
lines += [f"\n| Quantity | Independent | CALC-08 | Δ % | Result (tolerance 3 %) |", "|---|---|---|---|---|",
          f"| Q̇ per vessel incl. 15 % bridges (W) | {mine:.1f} | {theirs:.1f} | {d:+.2f} | {'PASS' if abs(d) <= 3 else 'FAIL'} |"]
lines.append("\nThe 3 % tolerance allows for the k-integral vs mean-temperature k (k is convex in T, so the k-integral gives a slightly higher effective k) and for table vs EOS air properties.")
open(f"{R}/03_calcs/independent_checks/CALC08_independent_results.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
