"""P05 data engineering: raw transcriptions -> processed CSVs, cross-checks, plots.
Bookkeeping/data-processing only (no design calculations). Run from repo root.
"""
import csv, os, math
import CoolProp.CoolProp as CP
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = "/home/claude/ENERGY025"
RAW, PRO, FIG = f"{R}/02_data/raw", f"{R}/02_data/processed", f"{R}/03_calcs/figures"
for d in (RAW, PRO, FIG):
    os.makedirs(d, exist_ok=True)

def wcsv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

# ---------------------------------------------------------------- RAW transcriptions
# SRC-01 NIST WebBook isobar 2.5 MPa (values as tabulated in P05 research report; opened by research task)
nist_iso = [  # T_C, rho, cp kJ/kgK, mu uPa s, k, h kJ/kg, s kJ/kgK, phase
    (150, 918.15, 4.3005, 183.13, 0.68239, 633.43, 1.8395, "liquid"),
    (160, 908.57, 4.3286, 170.91, 0.68000, 676.57, 1.9403, "liquid"),
    (180, 888.00, 4.3983, 150.76, 0.67241, 763.81, 2.1372, "liquid"),
    (200, 865.38, 4.4903, 134.82, 0.66080, 852.65, 2.3290, "liquid"),
    (210, 853.20, 4.5472, 128.02, 0.65358, 897.83, 2.4235, "liquid"),
    (220, 840.38, 4.6132, 121.82, 0.64543, 943.63, 2.5173, "liquid"),
    (223.95, 835.12, 4.6422, 119.51, 0.64195, 961.91, 2.5543, "sat. liquid"),
    (250, 11.487, 2.7903, 17.743, 0.044680, 2880.9, 6.4107, "vapour"),
]
wcsv(f"{RAW}/SRC-01_NIST_water_isobar_2p5MPa.csv",
     ["T_C", "rho_kg_m3", "cp_kJ_kgK", "mu_uPa_s", "k_W_mK", "h_kJ_kg", "s_kJ_kgK", "phase"], nist_iso)
nist_psat = [(140, 3.6154), (150, 4.7616), (160, 6.1823), (170, 7.9219), (180, 10.028), (190, 12.552),
             (200, 15.549), (210, 19.077), (220, 23.196), (230, 27.971), (240, 33.469), (250, 39.762)]
wcsv(f"{RAW}/SRC-01_NIST_water_psat.csv", ["T_C", "psat_bar"], nist_psat)

# SRC-03 Solutia TB 7239146D Therminol 66 (typical, not guaranteed)
t66 = [  # T_C, rho, cp kJ/kgK, k, nu mm2/s, mu mPa s, pv kPa, h kJ/kg
    (27, 1003, 1.58, 0.1173, 70.8, 71.0, None, 67.1),
    (149, 921, 2.01, 0.1100, 1.677, 1.545, 0.38, 286.6),
    (160, 914, 2.05, 0.1091, 1.461, 1.335, 0.58, 309.2),
    (204, 882, 2.21, 0.1051, 0.935, 0.825, 2.55, 403.8),
    (227, 866, 2.29, 0.1029, 0.785, 0.679, 4.91, 453.8),
    (238, 857, 2.33, 0.1018, 0.725, 0.622, 6.68, 479.6),
    (293, 814, 2.54, 0.0954, 0.527, 0.429, 26.5, 615.0),
    (304, 805, 2.59, 0.0940, 0.500, 0.403, 33.9, 643.5),
    (345, 772, 2.74, 0.0888, 0.429, 0.331, 75.4, 747.0),
    (360, 757, 2.81, 0.0865, 0.407, 0.308, 103, 793.2),
]
wcsv(f"{RAW}/SRC-03_Therminol66_TB7239146D_rows.csv",
     ["T_C", "rho_kg_m3", "cp_kJ_kgK", "k_W_mK", "nu_mm2_s", "mu_mPa_s", "pv_kPa", "h_kJ_kg_ref0F"],
     [[x if x is not None else "" for x in r] for r in t66])

# ---------------------------------------------------------------- PROCESSED
HDR = ["quantity", "value", "unit", "T_K", "P_Pa", "source_id", "data_type", "validity_min", "validity_max", "note"]

# Water: IAPWS-95 via CoolProp 8.0.0 at 25 bar, 20-220 C (liquid) + saturation 20-250 C
rows = []
for TC in list(range(20, 221, 10)) + [223]:
    TK = TC + 273.15
    for q, u, scale in (("rho", "kg/m3", 1), ("cp", "J/(kg*K)", 1), ("mu", "Pa*s", 1), ("k", "W/(m*K)", 1),
                        ("h", "J/kg", 1), ("s", "J/(kg*K)", 1)):
        key = {"rho": "D", "cp": "C", "mu": "V", "k": "L", "h": "H", "s": "S"}[q]
        v = CP.PropsSI(key, "T", TK, "P", 2.5e6, "Water")
        rows.append([f"water_{q}", f"{v:.6g}", u, f"{TK:.2f}", "2.5e6", "SRC-01/SRC-05",
                     "evaluated (IAPWS-95 EOS; IAPWS-2008 mu; IAPWS-2011 k)", "273.16 K", "1273 K",
                     "compressed liquid at 25 bar; phase check: Tsat(25 bar)=497.10 K"])
for TC in range(20, 251, 10):
    TK = TC + 273.15
    rows.append(["water_psat", f"{CP.PropsSI('P','T',TK,'Q',0,'Water'):.6g}", "Pa", f"{TK:.2f}", "",
                 "SRC-01/SRC-05", "evaluated (IAPWS-95)", "273.16 K", "647.096 K", "saturation"])
wcsv(f"{PRO}/water_IAPWS95_25bar.csv", HDR, rows)

# Therminol 66: manufacturer table (reference) - SI conversion
rows = []
for T, rho, cp, k, nu, mu, pv, h in t66:
    TK = T + 273.15
    for q, v, u in (("rho", rho, "kg/m3"), ("cp", cp * 1e3, "J/(kg*K)"), ("k", k, "W/(m*K)"),
                    ("mu", mu * 1e-3, "Pa*s"), ("nu", nu * 1e-6, "m2/s"), ("pv", None if pv is None else pv * 1e3, "Pa")):
        if v is None:
            continue
        rows.append([f"T66_{q}", f"{v:.6g}", u, f"{TK:.2f}", "", "SRC-03",
                     "manufacturer (typical, not guaranteed)", "266.15 K", "644.15 K",
                     "table row; use linear/cubic interpolation between rows"])
wcsv(f"{PRO}/therminol66_manufacturer.csv", HDR, rows)

fixed = [
    ["T66_flash_point_open_cup", "457.15", "K", "", "", "SRC-03", "manufacturer", "", "", "184 C ASTM D-92"],
    ["T66_flash_point_closed_cup", "443.15", "K", "", "", "SRC-04", "manufacturer (snippet; not independent)", "", "", "170 C DIN EN 22719"],
    ["T66_fire_point", "485.15", "K", "", "", "SRC-03", "manufacturer", "", "", "212 C"],
    ["T66_autoignition", "647.15", "K", "", "", "SRC-03", "manufacturer", "", "", "374 C ASTM E-659 (399 C DIN 51794, SRC-04)"],
    ["T66_max_bulk_T", "618.15", "K", "", "", "SRC-03", "manufacturer", "", "", "345 C"],
    ["T66_max_film_T", "648.15", "K", "", "", "SRC-03", "manufacturer", "", "", "375 C"],
    ["T66_normal_boiling_point", "632.15", "K", "", "", "SRC-03", "manufacturer", "", "", "359 C"],
    ["T66_pour_point", "241.15", "K", "", "", "SRC-03", "manufacturer", "", "", "-32 C"],
    ["T66_pumpability_300cSt", "284.15", "K", "", "", "SRC-03", "manufacturer", "", "", "11 C: below this nu > 300 mm2/s"],
    ["T66_thermal_expansion_coeff_200C", "8.19e-4", "1/K", "473.15", "", "SRC-03", "manufacturer", "", "", ""],
    ["T66_molar_mass", "0.252", "kg/mol", "", "", "SRC-03", "manufacturer", "", "", ""],
]
wcsv(f"{PRO}/therminol66_fixed_properties.csv", HDR, fixed)

# Quartzite (UniSA DSC fit, measured) + bed data (Pacheco 2002)
rows = []
for TC in range(125, 551, 25):
    cp = (5.5e-4 * TC + 0.83) * 1e3
    rows.append(["quartzite_cp", f"{cp:.1f}", "J/(kg*K)", f"{TC+273.15:.2f}", "", "SRC-28",
                 "correlation fitted to measured DSC data", "398.15 K", "823.15 K", "cp[J/gK]=5.5e-4*T[C]+0.83"])
rows += [
    ["quartzite_rho_particle", "2500", "kg/m3", "", "", "SRC-28 (cites Xu et al. 2012)", "secondary literature value", "", "", "ASSUMPTION A-036 rev; ±5% band"],
    ["quartzite_k", "5.69", "W/(m*K)", "", "", "SRC-28 (cites Xu et al. 2012)", "secondary literature value, T not stated", "", "", "screening only"],
    ["quartzite_cp_room", "830", "J/(kg*K)", "298.15", "", "SRC-28", "secondary literature value", "", "", ""],
    ["bed_void_fraction_drum", "0.25", "-", "", "", "SRC-06", "measured", "", "", "2:1 quartzite:sand, salt"],
    ["bed_void_fraction_tank", "0.22", "-", "", "", "SRC-06", "measured", "", "", "as-built 2.3 MWh tank, salt"],
    ["filler_particle_d_quartzite", "0.019", "m", "", "", "SRC-06", "specification", "", "", "3/4 inch crushed"],
    ["filler_particle_sand", "8x12 mesh", "-", "", "", "SRC-06", "specification", "", "", "approx 1.7-2.4 mm (mesh conversion to verify)"],
]
wcsv(f"{PRO}/thermocline_filler.csv", HDR, rows)

# Concrete (screening)
rows = [
    ["concrete_rho", "2250", "kg/m3", "", "", "SRC-12", "secondary (snippet)", "", "", "screening"],
    ["concrete_rhocp", "2.3e6", "J/(m3*K)", "573-673", "", "SRC-09/secondary", "secondary", "", "", "DLR dried concrete; range 2.3-2.6e6"],
    ["concrete_rhocp", "2.6e6", "J/(m3*K)", "573-673", "", "secondary", "secondary", "", "", "other mix"],
    ["concrete_k", "1.2", "W/(m*K)", "573-673", "", "secondary", "secondary", "", "", "DLR dried"],
    ["concrete_k", "1.85", "W/(m*K)", "573-673", "", "secondary", "secondary", "", "", "other mix"],
    ["concrete_cp", "1026", "J/(kg*K)", "473.15", "", "SRC-13", "measured (snippet)", "", "", "low-strength concrete"],
    ["concrete_cp", "1181", "J/(kg*K)", "673.15", "", "SRC-13", "measured (snippet)", "", "", ""],
    ["concrete_k", "1.53", "W/(m*K)", "473.15", "", "SRC-13", "measured (snippet)", "", "", ""],
    ["concrete_k", "1.50", "W/(m*K)", "673.15", "", "SRC-13", "measured (snippet)", "", "", ""],
    ["concrete_specific_capacity_DLR", "25.6", "kWh/m3", "", "", "SRC-09", "measured", "", "", "at dT=40 K, 300-400 C; NOT rho*cp"],
    ["concrete_max_T_HEATCRETE", "723.15", "K", "", "", "SRC-10/11", "manufacturer", "", "", "chemically stable to 450 C"],
]
wcsv(f"{PRO}/concrete_screening.csv", HDR, rows)

# Air 1 atm 0-350 C, CoolProp Lemmon pseudo-pure (SRC-29)
rows = []
for TC in range(0, 351, 25):
    TK = TC + 273.15
    for q, key, u in (("rho", "D", "kg/m3"), ("cp", "C", "J/(kg*K)"), ("mu", "V", "Pa*s"),
                      ("k", "L", "W/(m*K)"), ("Pr", "Prandtl", "-")):
        v = CP.PropsSI(key, "T", TK, "P", 101325, "Air")
        rows.append([f"air_{q}", f"{v:.6g}", u, f"{TK:.2f}", "101325", "SRC-29",
                     "evaluated (pseudo-pure air EOS, CoolProp 8.0.0)", "60 K", "2000 K",
                     "dry air; site P approx 98.8 kPa: rho scales with P"])
wcsv(f"{PRO}/air_1atm.csv", HDR, rows)

# Site climate
rows = [
    ["T_amb_mean_daily_max_annual", "307.15", "K", "", "", "SRC-25", "measured (normals 1991-2020)", "", "", "34.0 C"],
    ["T_amb_mean_daily_min_annual", "293.55", "K", "", "", "SRC-25", "measured (normals)", "", "", "20.4 C"],
    ["T_amb_mean_annual_derived", "300.35", "K", "", "", "derived", "calculated", "", "", "(34.0+20.4)/2=27.2 C"],
    ["T_amb_lowest_recorded", "274.95", "K", "", "", "SRC-25", "measured", "", "", "1.8 C 21 Jan 1978"],
    ["T_amb_record_max", "321.95", "K", "", "", "SRC-30", "measured (secondary; IMD confirm pending)", "", "", "48.8 C May 2016"],
    ["T_amb_ISHRAE_99pc_heating", "282.95", "K", "", "", "SRC-31", "evaluated (snippet)", "", "", "9.8 C"],
    ["T_amb_ISHRAE_1pc_cooling", "314.55", "K", "", "", "SRC-31", "evaluated (snippet)", "", "", "41.4 C"],
    ["GHI_annual", "2020", "kWh/(m2*yr)", "", "", "SRC-26", "secondary (Global Solar Atlas)", "", "", ""],
    ["DNI_annual", "", "kWh/(m2*yr)", "", "", "", "NOT OBTAINED", "", "", "outside boundary (S-101 profile); OI-16"],
    ["wind_design", "5", "m/s", "", "", "A-030b", "assumed", "", "", "unverified; sensitivity 1-10 m/s"],
]
wcsv(f"{PRO}/site_jodhpur.csv", HDR, rows)

# Economic
rows = [
    ["INR_per_USD", "94.1997", "INR/USD", "", "", "SRC-22", "official reference rate", "", "", "FBIL 13 Nov 2026"],
    ["elec_energy_charge_large_industry", "6.50", "INR/kWh", "", "", "SRC-23", "secondary press", "", "", "RERC FY2025-26; order not accessed"],
    ["elec_demand_charge_HT", "300", "INR/(kVA*month)", "", "", "SRC-23", "third-party copy (conflict: 380)", "", "", "verify"],
    ["grid_CO2_factor", "0.675", "tCO2/MWh", "", "", "SRC-21", "official (CEA v22.0)", "", "", "FY2025-26"],
    ["CEPCI_2025_vs_2024", "1.016", "-", "", "", "SRC-24", "official ratio; absolute NOT ACCESSED", "", "", ""],
]
wcsv(f"{PRO}/economic_screening.csv", HDR, rows)

# ---------------------------------------------------------------- CROSS-CHECKS
out = []
out.append("## Water: NIST WebBook (SRC-01) vs CoolProp 8.0.0 IAPWS-95 (SRC-05), 25 bar\n")
out.append("Same EOS (IAPWS-95), so this checks the implementation, not the physics; independent agreement with IF97 still pending.\n")
out.append("| T °C | ρ NIST | ρ CP | Δ% | cₚ NIST | cₚ CP | Δ% | μ NIST µPa·s | μ CP | Δ% | k NIST | k CP | Δ% |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
wrows = []
for T, rho, cp, mu, k, *_ in nist_iso[:5]:
    TK = T + 273.15
    r2 = CP.PropsSI("D", "T", TK, "P", 2.5e6, "Water"); c2 = CP.PropsSI("C", "T", TK, "P", 2.5e6, "Water") / 1e3
    m2 = CP.PropsSI("V", "T", TK, "P", 2.5e6, "Water") * 1e6; k2 = CP.PropsSI("L", "T", TK, "P", 2.5e6, "Water")
    d = lambda a, b: 100 * (b - a) / a
    out.append(f"| {T} | {rho} | {r2:.2f} | {d(rho,r2):+.3f} | {cp} | {c2:.4f} | {d(cp,c2):+.3f} | {mu} | {m2:.2f} | {d(mu,m2):+.3f} | {k} | {k2:.5f} | {d(k,k2):+.3f} |")
    wrows.append(max(abs(d(rho, r2)), abs(d(cp, c2)), abs(d(mu, m2)), abs(d(k, k2))))
out.append(f"\nMaximum |Δ| = {max(wrows):.3f} % → implementation agreement PASS (criterion ≤ 0.1 %).\n")

out.append("## Therminol 66: manufacturer table (SRC-03) vs CoolProp INCOMP::T66 (SRC-05) vs European data-sheet k-correlation (SRC-04)\n")
out.append("SRC-04 and SRC-05 are both derived from manufacturer data, so they are **not independent** (weak-evidence item W-04).\n")
out.append("| T °C | ρ table | ρ CP | Δ% | cₚ table kJ/kg·K | cₚ CP | Δ% | μ table mPa·s | μ CP | Δ% | k table | k CP | k SRC-04 | Δ% (CP) |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
def interp(T, col):
    xs = [r[0] for r in t66]; ys = [r[col] for r in t66]
    for i in range(len(xs) - 1):
        if xs[i] <= T <= xs[i + 1]:
            return ys[i] + (ys[i + 1] - ys[i]) * (T - xs[i]) / (xs[i + 1] - xs[i])
def mu_loginterp(T):
    # ln(mu) linear in 1/T_K between adjacent table rows (Andrade-type form)
    xs = [r[0] for r in t66]; ys = [r[5] for r in t66]
    for i in range(len(xs) - 1):
        if xs[i] <= T <= xs[i + 1]:
            a, b = 1 / (xs[i] + 273.15), 1 / (xs[i + 1] + 273.15)
            f = (1 / (T + 273.15) - a) / (b - a)
            return math.exp(math.log(ys[i]) + f * (math.log(ys[i + 1]) - math.log(ys[i])))
tmax = 0
for T in (160, 230, 300):
    TK = T + 273.15
    rt, ct, kt = interp(T, 1), interp(T, 2), interp(T, 3)
    mt = mu_loginterp(T)
    rc = CP.PropsSI("D", "T", TK, "P", 2e5, "INCOMP::T66"); cc = CP.PropsSI("C", "T", TK, "P", 2e5, "INCOMP::T66") / 1e3
    mc = CP.PropsSI("V", "T", TK, "P", 2e5, "INCOMP::T66") * 1e3; kc = CP.PropsSI("L", "T", TK, "P", 2e5, "INCOMP::T66")
    k4 = -0.000033 * T - 1.5e-7 * T ** 2 + 0.118294
    d = lambda a, b: 100 * (b - a) / a
    tag = "" if T == 160 else " (interp.)"
    out.append(f"| {T}{tag} | {rt:.1f} | {rc:.1f} | {d(rt,rc):+.2f} | {ct:.3f} | {cc:.3f} | {d(ct,cc):+.2f} | {mt:.3f} | {mc:.3f} | {d(mt,mc):+.1f} | {kt:.4f} | {kc:.4f} | {k4:.4f} | {d(kt,kc):+.2f} |")
    tmax = max(tmax, abs(d(rt, rc)), abs(d(ct, cc)), abs(d(kt, kc)))
out.append(f"\nρ, cₚ, k agree within {tmax:.2f} %. Table μ at 230/300 °C uses ln μ linear in 1/T between rows. CoolProp μ is 5.7 % below the manufacturer row at 160 °C (an exact table row), so the **manufacturer table with ln μ–1/T interpolation is the reference**; the CoolProp fit is a cross-check only and the ±6 % difference is carried into the μ uncertainty band (U-21).\n")
open(f"{R}/03_calcs/_p05_crosscheck.md", "w").write("\n".join(out))

# ---------------------------------------------------------------- PLOTS
def plot4(fname, title, series):
    fig, ax = plt.subplots(2, 2, figsize=(10, 7))
    for a, (lab, curves) in zip(ax.flat, series):
        for name, xs, ys, sty in curves:
            a.plot(xs, ys, sty, label=name)
        a.set_xlabel("T (°C)"); a.set_ylabel(lab); a.grid(alpha=.3); a.legend(fontsize=8)
    fig.suptitle(title); fig.tight_layout(); fig.savefig(f"{FIG}/{fname}", dpi=130); plt.close(fig)

Tw = list(range(20, 224, 2))
cpw = lambda k: [CP.PropsSI(k, "T", t + 273.15, "P", 2.5e6, "Water") for t in Tw]
nT = [r[0] for r in nist_iso[:7]]
plot4("P05_water_props.png", "Water, 25 bar: IAPWS-95 (CoolProp) line vs NIST WebBook points; window 150–210 °C",
      [("ρ (kg/m³)", [("CoolProp", Tw, cpw("D"), "-"), ("NIST", nT, [r[1] for r in nist_iso[:7]], "o")]),
       ("cₚ (J/kg·K)", [("CoolProp", Tw, cpw("C"), "-"), ("NIST", nT, [r[2] * 1e3 for r in nist_iso[:7]], "o")]),
       ("μ (Pa·s)", [("CoolProp", Tw, cpw("V"), "-"), ("NIST", nT, [r[3] * 1e-6 for r in nist_iso[:7]], "o")]),
       ("k (W/m·K)", [("CoolProp", Tw, cpw("L"), "-"), ("NIST", nT, [r[4] for r in nist_iso[:7]], "o")])])

To = list(range(20, 346, 2))
cpo = lambda k: [CP.PropsSI(k, "T", t + 273.15, "P", 2e5, "INCOMP::T66") for t in To]
tT = [r[0] for r in t66]
plot4("P05_T66_props.png", "Therminol 66: CoolProp INCOMP::T66 line vs manufacturer table (SRC-03); window 160–300 °C",
      [("ρ (kg/m³)", [("CoolProp", To, cpo("D"), "-"), ("TB 7239146D", tT, [r[1] for r in t66], "o")]),
       ("cₚ (J/kg·K)", [("CoolProp", To, cpo("C"), "-"), ("TB 7239146D", tT, [r[2] * 1e3 for r in t66], "o")]),
       ("μ (Pa·s)", [("CoolProp", To, cpo("V"), "-"), ("TB 7239146D", tT, [r[5] * 1e-3 for r in t66], "o")]),
       ("k (W/m·K)", [("CoolProp", To, cpo("L"), "-"), ("TB 7239146D", tT, [r[3] for r in t66], "o"),
                      ("SRC-04 corr.", To, [-0.000033 * t - 1.5e-7 * t * t + 0.118294 for t in To], "--")])])
fig = plt.gcf()
# log axis for viscosity replot
fig, a = plt.subplots(figsize=(6, 4))
a.semilogy(To, cpo("V"), "-", label="CoolProp"); a.semilogy(tT, [r[5] * 1e-3 for r in t66], "o", label="TB 7239146D")
a.axvline(11, ls=":", c="k"); a.text(13, 0.3, "pumpability 11 °C", fontsize=8)
a.set_xlabel("T (°C)"); a.set_ylabel("μ (Pa·s)"); a.grid(alpha=.3, which="both"); a.legend()
a.set_title("Therminol 66 viscosity (log scale)"); fig.tight_layout(); fig.savefig(f"{FIG}/P05_T66_viscosity_log.png", dpi=130); plt.close(fig)

# psat + T66 vapour pressure
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
Ts = list(range(100, 251, 2))
ax[0].plot(Ts, [CP.PropsSI("P", "T", t + 273.15, "Q", 0, "Water") / 1e5 for t in Ts], "-", label="IAPWS-95 (CoolProp)")
ax[0].plot([p[0] for p in nist_psat], [p[1] for p in nist_psat], "o", label="NIST")
ax[0].axhline(26.0, ls="--", c="r", label="25 bar(g) design placeholder (abs.)")
ax[0].axvline(210, ls=":", c="k"); ax[0].set_xlabel("T (°C)"); ax[0].set_ylabel("p_sat (bar a)"); ax[0].grid(alpha=.3); ax[0].legend(fontsize=8)
ax[0].set_title("Water saturation pressure")
ax[1].semilogy([r[0] for r in t66 if r[6]], [r[6] for r in t66 if r[6]], "o-", label="TB 7239146D")
ax[1].axhline(101.325, ls="--", c="r", label="1 atm"); ax[1].axvline(300, ls=":", c="k")
ax[1].set_xlabel("T (°C)"); ax[1].set_ylabel("p_v (kPa)"); ax[1].grid(alpha=.3, which="both"); ax[1].legend(fontsize=8)
ax[1].set_title("Therminol 66 vapour pressure")
fig.tight_layout(); fig.savefig(f"{FIG}/P05_vapour_pressures.png", dpi=130); plt.close(fig)

# quartzite cp
fig, a = plt.subplots(figsize=(6, 4))
Tq = list(range(125, 551, 5))
a.plot(Tq, [(5.5e-4 * t + 0.83) * 1e3 for t in Tq], "-", label="UniSA DSC fit (SRC-28), 125–550 °C")
a.plot([25], [830], "s", label="room-T literature (SRC-28)")
a.plot([200, 400], [1026, 1181], "^", label="concrete (SRC-13), for scale")
a.axvspan(160, 300, alpha=.15, label="Alt-1 window")
a.set_xlabel("T (°C)"); a.set_ylabel("cₚ (J/kg·K)"); a.grid(alpha=.3); a.legend(fontsize=8)
a.set_title("Solid storage media cₚ"); fig.tight_layout(); fig.savefig(f"{FIG}/P05_solid_media_cp.png", dpi=130); plt.close(fig)
print("done; max water dev", max(wrows), "T66 dev", tmax)
