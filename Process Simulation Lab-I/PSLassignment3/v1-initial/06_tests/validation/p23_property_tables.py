#!/usr/bin/env python3
"""P23b property validation of the tables the ENGINE actually reads (05_matlab/data/tables), against alternative
formulations/datasets:
  water_liquid.csv (IAPWS-95 via CoolProp HEOS, bilinear in T and dP as property_models) vs IAPWS-IF97 (CoolProp IF97)
  water_sat.csv psat vs IF97
  t66_src03.csv (manufacturer SRC-03) vs CoolProp INCOMP::T66 (fit of manufacturer data: plausibility only, not independent)
Run: python3 -I p23_property_tables.py -> p23_property_tables.csv"""
import csv, os, numpy as np
from CoolProp.CoolProp import PropsSI
H = os.path.dirname(os.path.abspath(__file__)); T_ = os.path.join(H, "../../05_matlab/data/tables")
def table(f):
    L = [l.strip().split(",") for l in open(os.path.join(T_, f)) if l[:1].isdigit()]
    return np.array(L, dtype=float)
W = table("water_liquid.csv")                     # T, dP, P, rho, h, s, cp, mu, k (rows dP-major, T fastest)
Tg = np.unique(W[:, 0]); dPg = np.unique(W[:, 1])
grid = {c: W[:, i].reshape(len(dPg), len(Tg)).T for i, c in enumerate(["T", "dP", "P", "rho", "h", "s", "cp", "mu", "k"])}
S = table("water_sat.csv")
def psat_tab(T): return np.interp(T, S[:, 0], S[:, 1])
def bilin(c, T, dP):
    i = np.searchsorted(Tg, T) - 1; j = np.searchsorted(dPg, dP) - 1
    i = min(max(i, 0), len(Tg) - 2); j = min(max(j, 0), len(dPg) - 2)
    a = (T - Tg[i]) / (Tg[i + 1] - Tg[i]); b = (dP - dPg[j]) / (dPg[j + 1] - dPg[j]); g = grid[c]
    return (1 - a) * (1 - b) * g[i, j] + a * (1 - b) * g[i + 1, j] + (1 - a) * b * g[i, j + 1] + a * b * g[i + 1, j + 1]
rows = []
P = 23.2e5
for Tc in np.arange(140, 216, 5.0):
    T = Tc + 273.15; dP = P - psat_tab(T)
    for c, q in (("rho", "D"), ("cp", "C")):
        e = bilin(c, T, dP); r = PropsSI(q, "T", T, "P", P, "IF97::Water")
        rows.append(dict(table="water_liquid", T_C=Tc, prop=c, engine=e, reference=r, ref_name="IAPWS-IF97", rel_dev_pct=100 * (e - r) / r))
    e = bilin("h", T, dP) - bilin("h", 150 + 273.15, P - psat_tab(423.15))
    r = PropsSI("H", "T", T, "P", P, "IF97::Water") - PropsSI("H", "T", 423.15, "P", P, "IF97::Water")
    if Tc != 150: rows.append(dict(table="water_liquid", T_C=Tc, prop="h-h(150C)", engine=e, reference=r, ref_name="IAPWS-IF97", rel_dev_pct=100 * (e - r) / r))
for Tc in np.arange(100, 226, 5.0):
    T = Tc + 273.15; e = psat_tab(T); r = PropsSI("P", "T", T, "Q", 0, "IF97::Water")
    rows.append(dict(table="water_sat", T_C=Tc, prop="psat", engine=e, reference=r, ref_name="IAPWS-IF97", rel_dev_pct=100 * (e - r) / r))
O = table("t66_src03.csv")                        # T, rho, cp, k, mu, pv, h
for r_ in O:
    T = r_[0]
    if T < 300 or T > 633: continue
    for c, q, v in (("rho", "D", r_[1]), ("cp", "C", r_[2]), ("k", "L", r_[3]), ("mu", "V", r_[4])):
        try: ref = PropsSI(q, "T", T, "P", 2e5, "INCOMP::T66")
        except Exception: continue
        rows.append(dict(table="t66_src03", T_C=round(T - 273.15, 2), prop=c, engine=v, reference=ref, ref_name="CoolProp INCOMP::T66 (same-origin fit)", rel_dev_pct=100 * (v - ref) / ref))
with open(os.path.join(H, "p23_property_tables.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
summ = {}
for r in rows:
    k = (r["table"], r["prop"]); summ[k] = max(summ.get(k, 0), abs(r["rel_dev_pct"]))
for k, v in sorted(summ.items()): print(f"{k[0]:<14s} {k[1]:<10s} max |dev| = {v:.4f} %")
