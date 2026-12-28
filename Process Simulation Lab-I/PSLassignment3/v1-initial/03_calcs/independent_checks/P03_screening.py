"""
ENERGY-025 P03 — Technology screening: properties, kill criteria, weighted matrix, robustness.
Screening-level only (no equipment sizing). Reproducible: python3 P03_screening.py
Dependencies: Python 3, CoolProp 8.0.0 (IAPWS-95 water; INCOMP::T66, INCOMP::TVP1 manufacturer-data fits).
All property values are [SOURCED-PRELIMINARY] or [UNSOURCED-ESTIMATE]; verify in P05.
"""
import csv, os, random, itertools
from CoolProp.CoolProp import PropsSI as P

ROOT = "/home/claude/ENERGY025"
K = 273.15

# ---------------------------------------------------------------- 1. Property screening
def coolprop_props(fluid, T_c, p_pa):
    Tk = T_c + K
    return dict(rho=P("D", "T", Tk, "P", p_pa, fluid), cp=P("C", "T", Tk, "P", p_pa, fluid),
                mu=P("V", "T", Tk, "P", p_pa, fluid), k=P("L", "T", Tk, "P", p_pa, fluid),
                h=P("H", "T", Tk, "P", p_pa, fluid))

def zavoico(T):  # Solar Salt 60/40, SAND2001-2100 correlations (T in °C) — verify P05
    return dict(rho=2090 - 0.636 * T, cp=1443 + 0.172 * T,
                mu=(22.714 - 0.120 * T + 2.281e-4 * T**2 - 1.474e-7 * T**3) * 1e-3,
                k=0.443 + 1.9e-4 * T)

def hitec(T):  # PMC9926164 Table 2: SG 1.94@200, 1.81@400 °C; cp 0.34 kcal/kg/K; k 0.605; nu 1.1e-6 m2/s @400 °C
    rho = 1940 - 0.65 * (T - 200)
    return dict(rho=rho, cp=0.34 * 4186.8, mu=1.1e-6 * rho if abs(T - 400) < 15 else float("nan"), k=0.605)

rows = []
def add(opt, medium, Tc, Th, src, note, rho_c, rho_h, cp_m, mu_c, mu_h, k_m, dh, vol_factor, extra=""):
    rho_m = (rho_c + rho_h) / 2
    e_med = rho_m * dh / 3.6e6            # kWh_th per m3 of medium over the window
    rows.append(dict(option=opt, medium=medium, T_cold_C=Tc, T_hot_C=Th, dT_K=Th - Tc,
                     rho_cold=round(rho_c, 1), rho_hot=round(rho_h, 1), cp_mean_J_kgK=round(cp_m, 1),
                     mu_cold_mPas=round(mu_c * 1e3, 3) if mu_c == mu_c else "n/a",
                     mu_hot_mPas=round(mu_h * 1e3, 3) if mu_h == mu_h else "n/a",
                     k_W_mK=round(k_m, 3) if isinstance(k_m, float) else k_m,
                     dh_kJ_kg=round(dh / 1e3, 1), e_medium_kWh_m3=round(e_med, 1),
                     vessel_factor=vol_factor, e_vessel_kWh_m3=round(e_med * vol_factor, 1),
                     source=src, note=note + extra))

# C8 pressurised water 150–210 °C at 25 bar (Heineken analogue: 120–210 °C, 25 bar)
pw = 25e5; a = coolprop_props("Water", 150, pw); b = coolprop_props("Water", 210, pw)
add("C8", "Pressurised water", 150, 210, "CoolProp 8.0 IAPWS-95 (computed)",
    f"psat(210 °C)={P('P','T',210+K,'Q',0,'Water')/1e5:.1f} bar; psat(150 °C)={P('P','T',150+K,'Q',0,'Water')/1e5:.2f} bar",
    a["rho"], b["rho"], (b["h"] - a["h"]) / 60, a["mu"], b["mu"], (a["k"] + b["k"]) / 2, b["h"] - a["h"], 1.0,
    "; stratified single-medium tanks")

# Therminol 66 160–300 °C (C3 two-tank, C5 thermocline fluid, C7/C9 HTF)
a = coolprop_props("INCOMP::T66", 160, 2e5); b = coolprop_props("INCOMP::T66", 300, 2e5)
dh66 = b["h"] - a["h"]
add("C3", "Therminol 66 (two-tank)", 160, 300, "CoolProp INCOMP::T66 (manufacturer-data fit); Eastman TF8695 limits",
    "max bulk 345 °C, normal b.p. 359 °C, flash (COC) 184 °C", a["rho"], b["rho"], dh66 / 140, a["mu"], b["mu"],
    (a["k"] + b["k"]) / 2, dh66, 0.5, "; two tanks each sized for full inventory")

# C5 thermocline: T66 + quartzite/sand filler, porosity 0.30 (assumed), rock rho 2640, cp 900 [UNSOURCED-ESTIMATE]
eps, rho_r, cp_r = 0.30, 2640.0, 900.0
rcp_mix = (1 - eps) * rho_r * cp_r + eps * ((a["rho"] + b["rho"]) / 2) * (dh66 / 140)
e_mix = rcp_mix * 140 / 3.6e6
rows.append(dict(option="C5", medium="Therminol 66 + quartzite/sand (thermocline)", T_cold_C=160, T_hot_C=300, dT_K=140,
                 rho_cold="bed", rho_hot="bed", cp_mean_J_kgK="mix", mu_cold_mPas=round(a["mu"]*1e3,3), mu_hot_mPas=round(b["mu"]*1e3,3),
                 k_W_mK="oil 0.10 / rock ~3 (est.)", dh_kJ_kg="—", e_medium_kWh_m3=round(e_mix, 1), vessel_factor=1.0,
                 e_vessel_kWh_m3=round(e_mix, 1), source="T66 as above; rock props and porosity [UNSOURCED-ESTIMATE]",
                 note="single tank; usable fraction <1 due to thermocline zone (P07)"))

# C7 concrete (rho 2250, cp 950, k 1.2 [UNSOURCED-ESTIMATE]); tube-register volume fraction ~10 % → factor 0.9
e_con = 2250 * 950 * 140 / 3.6e6
rows.append(dict(option="C7", medium="Concrete + embedded tube HX (T66 HTF)", T_cold_C=160, T_hot_C=300, dT_K=140,
                 rho_cold=2250, rho_hot=2250, cp_mean_J_kgK=950, mu_cold_mPas="(HTF)", mu_hot_mPas="(HTF)", k_W_mK=1.2,
                 dh_kJ_kg=round(950*140/1e3,1), e_medium_kWh_m3=round(e_con, 1), vessel_factor=0.9, e_vessel_kWh_m3=round(e_con*0.9, 1),
                 source="DLR/Züblin concrete tested 300–400 °C [Laing 2008]; property values [UNSOURCED-ESTIMATE]",
                 note="effective ΔT smaller than HTF ΔT because of conduction-limited discharge"))

# C2 indirect: Solar Salt 290–385 °C (Andasol 292/384), Zavoico
a, b = zavoico(290), zavoico(385)
dh_ss = (1443 * 95 + 0.172 / 2 * (385**2 - 290**2))
add("C2", "Solar Salt 60/40 (indirect, oil field)", 290, 385, "Zavoico SAND2001-2100 correlations (verify P05)",
    "solidification 223–238 °C; field oil VP-1 at ~393 °C needs >9.6 bar (CoolProp)", a["rho"], b["rho"], dh_ss / 95,
    a["mu"], b["mu"], (a["k"] + b["k"]) / 2, dh_ss, 0.5, "; two tanks + oil/salt HX + discharge intermediate loop")

# C4 two-tank Hitec 200–390 °C
a, b = hitec(200), hitec(390)
add("C4", "HITEC (direct, two-tank)", 200, 390, "PMC9926164 Table 2; Coastal Chemical HITEC brochure",
    "m.p. 142 °C; ≤454 °C in air, ≤538 °C closed", a["rho"], b["rho"], 0.34 * 4186.8, float("nan"), 1.1e-6 * b["rho"],
    0.605, 0.34 * 4186.8 * 190, 0.5, "; + discharge intermediate loop (K3)")

# C6 thermocline HITEC + quartzite
rcp6 = (1 - eps) * rho_r * cp_r + eps * 1875 * 0.34 * 4186.8
rows.append(dict(option="C6", medium="HITEC + quartzite (thermocline)", T_cold_C=200, T_hot_C=390, dT_K=190, rho_cold="bed",
                 rho_hot="bed", cp_mean_J_kgK="mix", mu_cold_mPas="n/a", mu_hot_mPas=round(1.1e-6*1813*1e3,2), k_W_mK="salt 0.6 / rock ~3 (est.)",
                 dh_kJ_kg="—", e_medium_kWh_m3=round(rcp6 * 190 / 3.6e6, 1), vessel_factor=1.0, e_vessel_kWh_m3=round(rcp6 * 190 / 3.6e6, 1),
                 source="HITEC as C4; rock [UNSOURCED-ESTIMATE]", note="Sandia 2.3 MWh pilot (solar salt); ratcheting risk"))

# C9 PCM: system-level energy density 110 kWh/m3 (NaNO3 finned-tube rig, TU Wien)
rows.append(dict(option="C9", medium="Nitrate PCM (KNO3–NaNO3 eutectic 222 °C or NaNO3 306 °C), finned tubes", T_cold_C=160, T_hot_C=300,
                 dT_K=140, rho_cold="—", rho_hot="—", cp_mean_J_kgK="latent", mu_cold_mPas="(HTF)", mu_hot_mPas="(HTF)", k_W_mK="~0.5 (needs fins)",
                 dh_kJ_kg="latent: verify P05", e_medium_kWh_m3=110.0, vessel_factor=1.0, e_vessel_kWh_m3=110.0,
                 source="TU Wien NaNO3 test rig: 110 kWh/m3 system level", note="isothermal; steam-generation niche"))

os.makedirs(f"{ROOT}/03_calcs", exist_ok=True)
pcols = list(rows[0].keys())
with open(f"{ROOT}/03_calcs/P03_property_screen.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=pcols); w.writeheader(); w.writerows(rows)
EV = {r["option"]: r["e_vessel_kWh_m3"] for r in rows}

# ---------------------------------------------------------------- 2. Kill criteria
OPTIONS = {
 "C1": "Two-tank direct Solar Salt (salt in solar field, 290–550 °C; Archimede-type)",
 "C2": "Two-tank indirect: synthetic-oil field + Solar Salt storage 290–385 °C (Andasol-type)",
 "C3": "Two-tank direct thermal oil (Therminol 66), 160–300 °C (SEGS I-type)",
 "C4": "Two-tank direct low-melting nitrate salt (HITEC), 200–390 °C",
 "C5": "Single-tank thermocline: thermal oil + quartzite/sand filler, 160–300 °C (Solar One-type)",
 "C6": "Single-tank thermocline: nitrate salt (HITEC) + quartzite, 200–390 °C (Sandia pilot-type)",
 "C7": "Solid-media concrete with embedded tube HX, oil HTF, 160–300 °C (EnergyNest/DLR-type)",
 "C8": "Pressurised-water stratified storage tanks, 150–210 °C, ~25 bar (Heineken Seville-type)",
 "C9": "Latent PCM (nitrate) finned-tube storage, oil or steam HTF (DLR-type)",
 "C10": "Packed rock bed with air HTF (air receiver / tower)",
 "C11": "Receiver-integrated cast-iron storage on Scheffler dishes (India One-type)",
}
KILL = {
 "C1": "KILLED — K2: needs a 550 °C molten-salt trough field; Indian process-heat CST troughs are rated 60–400 °C. Also K3 (salt freezes at 223–238 °C vs 140 °C user return).",
 "C10": "KILLED — K2: requires an air receiver (tower); incompatible with the trough/LFR liquid-HTF heat source assumed at S-101.",
 "C11": "KILLED — K2/boundary: storage is integrated in the receivers (solar field, outside the storage boundary); Indian precedent noted (India One, 16 h).",
 "C2": "PASS with modification — K3: a direct salt-to-user HX-D would freeze (Solar Salt 223–238 °C vs T_ret 140 °C); retained only with an intermediate pressurised-water loop at discharge.",
 "C4": "PASS with modification — K3: HITEC m.p. 142 °C ≈ T_ret 140 °C; retained only with an intermediate loop (or T_ret ≥ 190 °C).",
 "C6": "PASS with modification — K3 as C4.",
}
for c in OPTIONS: KILL.setdefault(c, "PASS")

# ---------------------------------------------------------------- 3. Weighted matrix
CRIT = [  # (id, name, weight)
 ("K01", "Temperature window vs application (and exergy match)", 8), ("K02", "Energy density (vessel-level)", 6),
 ("K03", "Specific heat / latent heat", 3), ("K04", "Density & viscosity (pumping)", 3), ("K05", "Thermal conductivity", 2),
 ("K06", "Operating pressure of storage vessel", 6), ("K07", "Thermal stability / degradation", 5),
 ("K08", "Corrosion / MOC", 4), ("K09", "Freeze / solidification risk", 7), ("K10", "Pressure drop / pumping power", 6),
 ("K11", "Heat-transfer performance (charge/discharge)", 5), ("K12", "Vessel volume & configuration", 6),
 ("K13", "Heat loss", 4), ("K14", "Safety (fire, oxidiser, stored pressure, burns)", 9),
 ("K15", "Operational complexity", 6), ("K16", "Maturity (real-world case studies)", 9),
 ("K17", "Data availability", 4), ("K18", "CAPEX / OPEX (screening)", 7)]
assert sum(w for _, _, w in CRIT) == 100

def ed_score(e):  # vessel-level kWh/m3 bins
    return 1 if e < 40 else 2 if e < 60 else 3 if e < 80 else 4 if e < 110 else 5

SURV = ["C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9"]
S = {  # scores 1 (poor) – 5 (best); K02 from computed energy density
 "C2": [2, None, 2, 3, 4, 5, 5, 4, 1, 2, 3, 1, 2, 2, 1, 5, 5, 2],
 "C3": [5, None, 4, 4, 2, 4, 3, 5, 5, 4, 3, 2, 4, 2, 4, 3, 5, 1],
 "C4": [3, None, 2, 3, 4, 5, 4, 4, 2, 2, 3, 3, 3, 3, 2, 3, 4, 3],
 "C5": [5, None, 3, 4, 3, 4, 3, 5, 5, 3, 3, 4, 4, 3, 3, 3, 4, 4],
 "C6": [3, None, 2, 3, 4, 5, 4, 4, 2, 2, 3, 4, 3, 3, 1, 2, 3, 4],
 "C7": [4, None, 1, 3, 3, 5, 4, 5, 5, 2, 2, 3, 4, 4, 3, 4, 3, 3],
 "C8": [4, None, 5, 5, 4, 1, 5, 3, 5, 5, 5, 2, 5, 3, 4, 5, 5, 3],
 "C9": [4, None, 5, 3, 1, 4, 4, 3, 4, 3, 2, 4, 4, 3, 2, 2, 2, 2],
}
for c in SURV: S[c][1] = ed_score(EV[c])

def totals(weights):
    return {c: sum(w * s for w, s in zip(weights, S[c])) / 5 for c in SURV}  # 0–100 scale

W0 = [w for _, _, w in CRIT]
T0 = totals(W0)
rank0 = sorted(SURV, key=lambda c: -T0[c])

with open(f"{ROOT}/01_registers/Technology_Selection_Matrix.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Criterion ID", "Criterion", "Weight (%)"] + SURV)
    for i, (cid, name, wt) in enumerate(CRIT):
        w.writerow([cid, name, wt] + [S[c][i] for c in SURV])
    w.writerow(["TOTAL", "Weighted score (0–100) = Σ w·s / 5", 100] + [round(T0[c], 1) for c in SURV])
    w.writerow(["RANK", "", ""] + [rank0.index(c) + 1 for c in SURV])
    w.writerow([]); w.writerow(["Option", "Description", "Kill-criteria outcome"])
    for c, d in OPTIONS.items(): w.writerow([c, d, KILL[c]])

# ---------------------------------------------------------------- 4. Robustness
rob = []
for i, (cid, name, wt) in enumerate(CRIT):
    for f_ in (0.75, 1.25):
        Wp = W0.copy(); Wp[i] = wt * f_
        s = sum(Wp); Wp = [x * 100 / s for x in Wp]
        Tp = totals(Wp); r = sorted(SURV, key=lambda c: -Tp[c])
        rob.append([f"{cid} ×{f_}", r[0], r[1], r[2], "SAME" if r[:3] == rank0[:3] else "TOP-3 ORDER CHANGED", " > ".join(r)])
Te = totals([100 / 18] * 18); re_ = sorted(SURV, key=lambda c: -Te[c])
rob.append(["Equal weights", re_[0], re_[1], re_[2], "SAME" if re_[:3] == rank0[:3] else "TOP-3 ORDER CHANGED", " > ".join(re_)])
random.seed(20261121); N = 10000
cnt1 = {c: 0 for c in SURV}; top3 = {c: 0 for c in SURV}; same3 = 0
for _ in range(N):
    Wp = [w * random.uniform(0.75, 1.25) for w in W0]; s = sum(Wp); Wp = [x * 100 / s for x in Wp]
    Tp = totals(Wp); r = sorted(SURV, key=lambda c: -Tp[c])
    cnt1[r[0]] += 1; same3 += r[:3] == rank0[:3]
    for c in r[:3]: top3[c] += 1
with open(f"{ROOT}/03_calcs/P03_robustness.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["Case", "Rank 1", "Rank 2", "Rank 3", "Top-3 vs base", "Full ranking"]); w.writerows(rob)
    w.writerow([]); w.writerow(["Monte Carlo (all weights ×U[0.75,1.25], renormalised, seed 20261121, N=10000)"])
    w.writerow(["Option", "P(rank 1) %", "P(in top 3) %"])
    for c in SURV: w.writerow([c, round(100 * cnt1[c] / N, 1), round(100 * top3[c] / N, 1)])
    w.writerow(["P(top-3 identical to base ranking) %", round(100 * same3 / N, 1)])

print("Energy density (vessel kWh/m3):", EV)
print("Base totals:", {c: round(T0[c], 1) for c in rank0})
print("Base ranking:", " > ".join(rank0))
print("OAT ±25% cases with top-3 change:", sum(r[4] != "SAME" for r in rob[:-1]), "of", len(rob) - 1)
print("Equal weights:", " > ".join(re_), {c: round(Te[c], 1) for c in re_})
print("MC P(rank1):", {c: round(100 * cnt1[c] / N, 1) for c in SURV})
print("MC P(top3):", {c: round(100 * top3[c] / N, 1) for c in SURV}, "P(same top3)", round(100 * same3 / N, 1))
for r in rob:
    if r[4] != "SAME": print("  changed:", r[0], r[5])
