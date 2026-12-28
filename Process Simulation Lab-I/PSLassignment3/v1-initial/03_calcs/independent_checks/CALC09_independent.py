"""Independent check — Base discharge circuit (P-201), normal flow.
Differences from calc09_engine.py: water ρ, μ interpolated from 02_data/processed/water_IAPWS95_25bar.csv
(25 bar, not 23.2 bar CoolProp); Swamee–Jain explicit friction (not Colebrook); line data re-read from Line_List.csv;
static term computed as a loop integral written independently; 3-K coefficients re-typed from SRC-48/49.
"""
import csv, json, math
import numpy as np
R = "/home/claude/ENERGY025"
ref = json.load(open(f"{R}/03_calcs/CALC-09_results.json"))
c7 = json.load(open(f"{R}/03_calcs/CALC-07_results.json"))["base"]
w = list(csv.DictReader(open(f"{R}/02_data/processed/water_IAPWS95_25bar.csv")))
def tab(q):
    pts = sorted((float(r["T_K"]) - 273.15, float(r["value"])) for r in w if r["quantity"] == f"water_{q}")
    return [p[0] for p in pts], [p[1] for p in pts]
RHO, MU = tab("rho"), tab("mu")
rho = lambda T: float(np.interp(T, *RHO)); mu = lambda T: float(np.interp(T, *MU))
K3 = {"elbow90": (800, .091, 4.0), "gate": (300, .037, 3.9), "check": (1500, .46, 4.0), "tee_run": (200, .091, 4.0)}
KF = {"tee_branch": 2.0, "entrance": .5, "exit": 1.0}
ll = [r for r in csv.DictReader(open(f"{R}/03_calcs/Line_List.csv")) if r["Case"] == "Base" and r["Line tag"] in ("L-201", "L-202", "L-203")]
m = 2.0e6 / 0.98 / c7["dh"]
g = 9.80665; eps = 4.5e-5
fric = 0.0; stat = 0.0
for r in ll:
    T = float(r["T_nom °C"]); D = float(r["ID mm"]) / 1e3; A = math.pi * D * D / 4
    v = m / (rho(T) * A); Re = rho(T) * v * D / mu(T)
    f = 0.25 / math.log10(eps / (3.7 * D) + 5.74 / Re ** 0.9) ** 2       # Swamee–Jain
    K = 0.0
    for item in r["Fittings/valves"].split("; "):
        k, n = item.split("×"); n = int(n)
        K += n * (K3[k][0] / Re + K3[k][1] * (1 + K3[k][2] / (D / 0.0254) ** 0.3)) if k in K3 else n * KF[k]
    fric += (f * float(r["Length m"]) / D + K) * rho(T) * v * v / 2
    stat += rho(T) * g * float(r["Δz m"])
zt, zb = 1.0 + c7["H"] - 0.5, 1.5
stat += 0.5 * (rho(210) + rho(150)) * g * (zt - zb)              # vessel column bottom→top
Dn = 0.0779; vn = lambda T: m / 4 / (rho(T) * math.pi * Dn ** 2 / 4)
equip = 2 * rho(210) * vn(210) ** 2 / 2 + 2 * rho(150) * vn(150) ** 2 / 2 + 0.5e5 + 0.1e5
dp = fric + stat + equip
d = 100 * (dp / 1e3 - ref["pumps"]["Base P-201"]["dp_kPa"]["normal"]) / ref["pumps"]["Base P-201"]["dp_kPa"]["normal"]
txt = ["# CALC-09 Independent check — Base P-201 discharge circuit, normal flow\n",
       "Differences: water properties from the processed P05 table at 25 bar (vs CoolProp at 23.2 bar); Swamee–Jain explicit friction (vs Colebrook); line data re-read from Line_List.csv; loop static integral written separately.\n",
       "| Term | Independent (kPa) |", "|---|---|", f"| Line friction | {fric/1e3:.2f} |", f"| Equipment (diffusers, HX-D, strainer) | {equip/1e3:.2f} |", f"| Static loop integral | {stat/1e3:.3f} |",
       f"\n| Quantity | Independent | CALC-09 | Δ % | Result (tolerance 3 %) |", "|---|---|---|---|---|",
       f"| Δp_pump normal (kPa) | {dp/1e3:.2f} | {ref['pumps']['Base P-201']['dp_kPa']['normal']:.2f} | {d:+.2f} | {'PASS' if abs(d) <= 3 else 'FAIL'} |"]
open(f"{R}/03_calcs/independent_checks/CALC09_independent_results.md", "w").write("\n".join(txt) + "\n")
print("\n".join(txt))
