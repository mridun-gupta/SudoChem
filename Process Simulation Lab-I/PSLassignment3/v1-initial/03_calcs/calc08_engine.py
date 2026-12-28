"""CALC-08 engine — vessel/piping heat loss, insulation, cool-down. Generates
03_calcs/CALC-08_Heat_Loss_Insulation.md, CALC-08_results.json and figures.
Correlations: EQ-L01..L11 (Equation_Register). Inputs: CALC-07_results.json, Design_Basis_v1,
assumptions as labelled.
"""
import json, math
import numpy as np
import CoolProp.CoolProp as CP
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = "/home/claude/ENERGY025/03_calcs"
c7 = json.load(open(f"{R}/CALC-07_results.json"))
SIG, G, P_SITE = 5.670374419e-8, 9.80665, 98.8e3
EPS_CLAD = 0.15                      # A-043
DT_SKY = 20.0                        # A-079: sky temperature = T_amb − 20 K for upward-facing surfaces
AMB = {"min": 2.0, "mean": 27.0, "max": 46.0}    # DBP-27/28/29
WIND = 5.0                           # DBP-30
# mineral wool k(T_mean) — JM MinWool-1200 pipe, ASTM C335 (SRC-45); PAROC cross-check (SRC-46)
KT = [(24, .032), (38, .033), (93, .040), (149, .049), (204, .058), (260, .069), (316, .081), (371, .094)]
def k_ins(Tm, scale=1.0):
    xs, ys = zip(*KT)
    return scale * float(np.interp(Tm, xs, ys))

def air(Tf):
    T = Tf + 273.15
    rho = CP.PropsSI("D", "T", T, "P", P_SITE, "Air"); mu = CP.PropsSI("V", "T", T, "P", P_SITE, "Air")
    k = CP.PropsSI("L", "T", T, "P", P_SITE, "Air"); cp = CP.PropsSI("C", "T", T, "P", P_SITE, "Air")
    return rho, mu, k, cp, mu / rho, k / (rho * cp), cp * mu / k

flags = []
def h_conv(kind, Ts, Ta, Lnat, Lforce, wind):
    """Return h, diagnostics. kind: vcyl, vplate, hup, hdown, hcyl."""
    Tf = 0.5 * (Ts + Ta); rho, mu, k, cp, nu, al, Pr = air(Tf)
    dT = abs(Ts - Ta); beta = 1 / (Tf + 273.15)
    Ra = G * beta * dT * Lnat ** 3 / (nu * al) if dT > 1e-6 else 0.0
    if kind in ("vcyl", "vplate"):
        NuN = (0.825 + 0.387 * Ra ** (1 / 6) / (1 + (0.492 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2   # EQ-L04
        rng = "Churchill–Chu, all Ra"
    elif kind == "hcyl":
        NuN = (0.60 + 0.387 * Ra ** (1 / 6) / (1 + (0.559 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
        rng = "Churchill–Chu horizontal cylinder, Ra ≤ 1e12" + (" OUT" if Ra > 1e12 else "")
    elif kind == "hup":
        NuN = 0.54 * Ra ** 0.25 if Ra < 1e7 else 0.15 * Ra ** (1 / 3)                            # EQ-L07
        rng = "hot-up plate 1e4–1e11" + (" OUT" if (Ra > 1e11 or (0 < Ra < 1e4)) else "")
    else:
        NuN = 0.52 * Ra ** 0.2
        rng = "hot-down plate 1e4–1e9" + (" OUT" if (Ra > 1e9 or (0 < Ra < 1e4)) else "")
    hN = NuN * k / Lnat
    if wind <= 0:
        return hN, dict(Ra=Ra, Re=0, rng=rng, hN=hN, hF=0)
    Re = wind * Lforce / nu
    if kind in ("vcyl", "hcyl"):
        NuF = 0.3 + 0.62 * Re ** 0.5 * Pr ** (1 / 3) / (1 + (0.4 / Pr) ** (2 / 3)) ** 0.25 * (1 + (Re / 282000) ** 0.625) ** 0.8  # EQ-L05
        rf = "Churchill–Bernstein Re·Pr>0.2"
    else:
        NuF = 0.664 * Re ** 0.5 * Pr ** (1 / 3) if Re < 5e5 else (0.037 * Re ** 0.8 - 871) * Pr ** (1 / 3)               # EQ-L06
        rf = "flat plate" + (" OUT(Re>1e8)" if Re > 1e8 else "")
    hF = NuF * k / Lforce
    h = (hN ** 3 + hF ** 3) ** (1 / 3)                                                                                    # EQ-L08
    return h, dict(Ra=Ra, Re=Re, rng=rng + "; " + rf, hN=hN, hF=hF)

def surface(Ti, Ta, s, t_ins, wind, kscale=1.0, eps=EPS_CLAD, sky=True):
    """Solve outer surface temperature; returns dict. s: geometry dict."""
    Tsur = Ta - DT_SKY if (sky and s["kind"] == "hup") else Ta
    def parts(Ts):
        km = k_ins(0.5 * (Ti + Ts), kscale)
        if s["geo"] == "cyl":
            r1 = s["Do"] / 2; r2 = r1 + t_ins
            Rins = math.log(r2 / r1) / (2 * math.pi * km * s["L"]); Aout = 2 * math.pi * r2 * s["L"]; Dout = 2 * r2
        else:
            Rins = t_ins / (km * s["A"]); Aout = s["A"]; Dout = None
        Lf = Dout if s["kind"] in ("vcyl", "hcyl") else s["Lf"]
        Ln = s["Ln"] if s["kind"] != "hcyl" else Dout
        h, d = h_conv(s["kind"], Ts, Ta, Ln, Lf, wind)
        qc = (Ti - Ts) / Rins
        qo = h * Aout * (Ts - Ta) + eps * SIG * Aout * ((Ts + 273.15) ** 4 - (Tsur + 273.15) ** 4)
        return qc, qo, h, d, Rins, Aout, km
    f = lambda Ts: parts(Ts)[0] - parts(Ts)[1]
    Ts = brentq(f, Tsur - 5, Ti, xtol=1e-10)
    qc, qo, h, d, Rins, Aout, km = parts(Ts)
    hr = eps * SIG * ((Ts + 273.15) ** 2 + (Tsur + 273.15) ** 2) * ((Ts + 273.15) + (Tsur + 273.15))
    return dict(Q=qc, Ts=Ts, resid=abs(qc - qo) / max(qc, 1e-9), h=h, hr=hr, Rins=Rins, Aout=Aout, k=km, **d)

def foundation(Tfl, Dq, t_f, k_f=0.15, k_soil=1.0, Tg=27.0):
    A = math.pi * Dq ** 2 / 4
    R1 = t_f / (k_f * A); Rs = 1 / (2 * Dq * k_soil)     # EQ-L09 disk on semi-infinite medium, S = 2D
    Q = (Tfl - Tg) / (R1 + Rs)
    return dict(Q=Q, T_if=Tg + Q * Rs, R1=R1, Rs=Rs)

# ---------------------------------------------------------------- geometries
b = c7["base"]; a1 = c7["alt1"]; a2 = c7["alt2"]
Do_b = b["D"] + 2 * b["t_shell_mm"] / 1e3
CASES = {
 "Base": dict(N=b["N"], Ti=210.0, Tc=150.0, E_nom=b["E_nom_MWh"], ftb=0.15, surf=[
     dict(name="shell", geo="cyl", kind="vcyl", Do=Do_b, L=b["L_shell"], Ln=b["H"]),
     dict(name="top head", geo="pl", kind="hup", A=1.084 * Do_b ** 2, Ln=Do_b / 4, Lf=Do_b),
     dict(name="bottom head", geo="pl", kind="hdown", A=1.084 * Do_b ** 2, Ln=Do_b / 4, Lf=Do_b)],
     found=None,
     C=(b["M_ves_t"] / b["N"] * 1e3 * 4400 + b["steel_t"] / b["N"] * 1e3 * 500)),
 "Alt-1": dict(N=1, Ti=300.0, Tc=160.0, E_nom=a1["E_nom_MWh"], ftb=0.10, surf=[
     dict(name="shell", geo="cyl", kind="vcyl", Do=a1["D"], L=a1["H_shell"], Ln=a1["H_shell"]),
     dict(name="roof", geo="pl", kind="hup", A=math.pi * a1["D"] ** 2 / 4, Ln=a1["D"] / 4, Lf=a1["D"])],
     found=dict(D=a1["D"]),
     C=(a1["filler_t"] * 1e3 * 957 + a1["oil_t"] * 1e3 * 2300 + 15e3 * 500)),
 "Alt-2": dict(N=1, Ti=300.0, Tc=160.0, E_nom=a2["E_nom_MWh"], ftb=0.10, surf=[
     dict(name="long sides (2)", geo="pl", kind="vplate", A=2 * 12 * 4.8, Ln=4.8, Lf=12.0),
     dict(name="ends (2)", geo="pl", kind="vplate", A=2 * 4.8 * 4.8, Ln=4.8, Lf=4.8),
     dict(name="top", geo="pl", kind="hup", A=12 * 4.8, Ln=12 * 4.8 / (2 * (12 + 4.8)), Lf=12.0)],
     found=dict(D=math.sqrt(4 * 12 * 4.8 / math.pi)),
     C=(a2["concrete_t"] * 1e3 * 1050 + 0.006 * a2["V_storage"] * 7850 * 500 + a2["oil_inventory"] * 900 * 2300)),
}
T_FOUND = 0.5   # m foundation insulation (A-075)

def case_loss(cn, t_ins, Ta, wind=WIND, Ti=None, kscale=1.0, eps=EPS_CLAD):
    c = CASES[cn]; Ti = c["Ti"] if Ti is None else Ti
    rows = [dict(name=s["name"], **surface(Ti, Ta, s, t_ins, wind, kscale, eps)) for s in c["surf"]]
    body = sum(r["Q"] for r in rows)
    tb = c["ftb"] * body
    fnd = None
    if c["found"]:
        Tfl = 0.5 * (c["Ti"] + c["Tc"]) if Ti == c["Ti"] else Ti
        fnd = foundation(Tfl, c["found"]["D"], T_FOUND)
    Qunit = body + tb + (fnd["Q"] if fnd else 0)
    return dict(rows=rows, body=body, tb=tb, fnd=fnd, Qunit=Qunit, Qtot=Qunit * c["N"])

out = []; res = {}
def P(s=""): out.append(s)
def f(x, n=1): return f"{x:,.{n}f}"

P("# CALC-08 — Vessel and Piping Heat Loss, Insulation, Cool-down\n")
P("**Status:** DRAFT (P08), 2026-11-21. Computed with `03_calcs/calc08_engine.py` (Python 3.13, CoolProp 8.0.0, SciPy 1.18). The independent check is `independent_checks/CALC08_independent.py`.")
P("**Gate note:** The P07 decisions (OI-29, OI-26) were not returned with this prompt. Defaults apply: N₂ pressure-control cushion (B) for the base; a project-specific basis for the 300 °C tanks.\n")
P("## 1 Thermal model and boundary conditions\n")
P("| Item | Basis |\n|---|---|")
P("| Paths | Base: cylindrical shell, top and bottom 2:1 heads (vessel elevated on a skirt, so the bottom head is exposed to air). Alt-1: shell, roof and flat floor on the foundation. Alt-2: 4 modules treated as one insulated block 12.0 × 4.8 × 4.8 m (2 × 2 stack): long sides, ends, top, and floor on the foundation |")
P("| Internal temperature | Design (conservative) case: the whole store at T_hot (base 210 °C; Alt 300 °C) for walls and roof. Floor (Alt-1/2) at the cycle mean (T_hot + T_cold)/2, because the bottom is the cold end of the store |")
P("| Layers | Steel wall (k ≈ 45 W/m·K) and the internal film are negligible (§1.1). Mineral wool, k(T_mean) from the JM MinWool-1200 ASTM C335 data (SRC-45): 0.032 at 24 °C to 0.094 W/m·K at 371 °C, interpolated at the layer mean temperature. Aluminium cladding ε = 0.15 (A-043) |")
P("| Heads/roof | Conduction as a plane layer over the head area (2:1 head ≈ 1.084·D²) or roof area; convection as a horizontal plate with L = A/P (natural) or L = D (wind). Screening simplification |")
P(f"| Ambient | min 2 / mean 27 / max 46 °C (DBP-27…29; IMD record min 1.8 °C, SRC-25); extreme max 49 °C for surface checks (A-046). Air properties at film temperature and site pressure 98.8 kPa (CoolProp, SRC-29) |")
P(f"| Wind | 5 m/s design (DBP-30, unverified, U-26). Mixed convection Nu³ = Nu_F³ + Nu_N³ (EQ-L08). Calm (0 m/s) used for personnel-protection checks |")
P(f"| Radiation | Grey surface to surroundings at T_amb (vertical surfaces); upward surfaces see a sky at T_amb − {DT_SKY:.0f} K (A-079, assumed) |")
P("| Correlations | Vertical: Churchill–Chu (EQ-L04), cylinder in crossflow: Churchill–Bernstein (EQ-L05), roof forced: flat plate (EQ-L06), roof natural hot-up: 0.54/0.15 forms (EQ-L07), hot surface facing down: Nu = 0.52 Ra^0.2 (Incropera, SRC-32, not opened, flagged), horizontal pipe natural: Churchill–Chu horizontal form |")
P("| Foundation (Alt-1/2) | 0.5 m insulating foundation layer, k = 0.15 W/m·K (A-075, assumed), on soil k = 1.0 W/m·K (A-076, assumed). Soil resistance from the disk-on-semi-infinite-medium shape factor S = 2D (EQ-L09; equivalent diameter for Alt-2). Deep soil at the 27 °C annual mean |")
P("| Thermal bridges | Allowance on body loss: base 15 % (4 small vessels each with a skirt, 11 nozzles and a manway); Alt-1 10 %; Alt-2 10 % (A-078, assumed). Not computed nozzle by nozzle |")
P("| Surface iteration | Brent's method on T_s with residual r = |Q̇_cond − Q̇_surf|/Q̇_cond, tolerance x_tol 1e-10 K (EQ-L03) |\n")

# internal film check
P("### 1.1 Internal film and steel wall — negligible\n")
t_test = 0.20
r0 = surface(210, 27, CASES["Base"]["surf"][0], t_test, WIND)
A_in = math.pi * b["D"] * b["L_shell"]
R_film = 1 / (50 * A_in); R_steel = math.log(Do_b / b["D"]) / (2 * math.pi * 45 * b["L_shell"])
P(f"Base shell with 200 mm insulation: R_ins = {r0['Rins']:.4e} K/W. With a deliberately low internal film coefficient h_i = 50 W/m²·K (free convection of water inside a large vessel is generally higher; A-074), R_film = 1/(h_i·A_i) = {R_film:.3e} K/W = **{R_film/r0['Rins']*100:.2f} %** of R_ins. Steel wall R = ln(D_o/D_i)/(2πkL) = {R_steel:.3e} K/W = {R_steel/r0['Rins']*100:.3f} %. Both are omitted; the error is about 0.5 % and conservative, so loss is slightly overstated. The oil and filler cases have higher insulation resistance relative to these terms, so the conclusion holds.\n")

# ---------------------------------------------------------------- thickness study
ths = np.arange(0.05, 0.501, 0.025)
CRF = 0.10 * 1.10 ** 25 / (1.10 ** 25 - 1)
c_heat, c_ins, t_op = 4.0, 25000.0, 7200.0       # A-080, A-081, A-083
P("## 2 Insulation thickness study and selection\n")
P(f"Selection rule (per case, same thickness on all walls and roof): t_sel = max(t_PP, t_loss, t_econ), rounded up to a 25 mm step.\n- **t_PP:** outer surface ≤ 60 °C at the 49 °C extreme ambient, calm. ASTM C1055 basis: about 60 °C for a 5 s industrial contact (SRC-47).\n- **t_loss:** daily loss ≤ 2 % of E_nom at mean ambient (DBP-24).\n- **t_econ:** minimum of [insulation annualised cost + value of lost heat]. Screening inputs: c_ins = ₹{c_ins:,.0f}/m³ installed incl. cladding (A-081), c_heat = ₹{c_heat}/kWh_th displaced heat (A-080), 7 200 h/yr hot (A-083), CRF(10 %, 25 yr) = {CRF:.4f}. **These cost inputs are illustrative; P14/P15 replace them.**\n")
study = {}
sel = {}
for cn, c in CASES.items():
    Ls, Ts_pp, losses, costs = [], [], [], []
    for t in ths:
        r_mean = case_loss(cn, t, AMB["mean"])
        r_pp = case_loss(cn, t, 49.0, wind=0.0)
        V_ins = sum(rr["Aout"] * t for rr in r_mean["rows"]) * c["N"]   # approx outer area × t
        Ls.append(r_mean["Qtot"]); Ts_pp.append(max(rr["Ts"] for rr in r_pp["rows"]))
        losses.append(r_mean["Qtot"] * 24 / 1e6 / c["E_nom"] * 100)
        costs.append(c_ins * V_ins * CRF + r_mean["Qtot"] / 1e3 * t_op * c_heat)
    t_pp = next((t for t, Ts in zip(ths, Ts_pp) if Ts <= 60.0), None)
    t_loss = next((t for t, l in zip(ths, losses) if l <= 2.0), None)
    t_econ = ths[int(np.argmin(costs))]
    t_sel = max(x for x in (t_pp, t_loss, t_econ) if x is not None)
    study[cn] = dict(t=ths.tolist(), Q=Ls, Tspp=Ts_pp, loss=losses, cost=costs)
    sel[cn] = dict(t_pp=t_pp, t_loss=t_loss, t_econ=t_econ, t_sel=t_sel)
P("| Case | t_PP (mm) | t_loss (mm) | t_econ (mm, illustrative costs) | **Selected (mm)** | Governing |\n|---|---|---|---|---|---|")
for cn, s in sel.items():
    gov = [k for k, v in (("personnel protection", s["t_pp"]), ("2 %/day loss", s["t_loss"]), ("economic", s["t_econ"])) if v == s["t_sel"]]
    P(f"| {cn} | {f(s['t_pp']*1e3,0) if s['t_pp'] else '>500'} | {f(s['t_loss']*1e3,0) if s['t_loss'] else '>500'} | {f(s['t_econ']*1e3,0)} | **{f(s['t_sel']*1e3,0)}** | {', '.join(gov)} |")
P()
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
for cn in CASES:
    s = study[cn]; tt = np.array(s["t"]) * 1e3
    ax[0].plot(tt, np.array(s["Q"]) / 1e3, label=cn); ax[1].plot(tt, s["Tspp"], label=cn); ax[2].plot(tt, s["loss"], label=cn)
ax[0].set_ylabel("Total steady loss at 27 °C, 5 m/s (kW)"); ax[1].set_ylabel("Max surface T at 49 °C, calm (°C)"); ax[1].axhline(60, ls="--", c="r")
ax[2].set_ylabel("Daily loss (% of E_nom)"); ax[2].axhline(2, ls="--", c="r")
for a in ax: a.set_xlabel("Insulation thickness (mm)"); a.grid(alpha=.3); a.legend()
fig.tight_layout(); fig.savefig(f"{R}/figures/P08_loss_vs_thickness.png", dpi=130); plt.close(fig)
P("Figure: `03_calcs/figures/P08_loss_vs_thickness.png` (loss, surface temperature and daily loss against thickness).\n")

# ---------------------------------------------------------------- results at selected thickness
P("## 3 Steady heat loss at the selected thickness (all three ambients, 5 m/s)\n")
res["cases"] = {}
for cn, c in CASES.items():
    t = sel[cn]["t_sel"]
    P(f"### {cn} — {f(t*1e3,0)} mm mineral wool, T_i = {c['Ti']:.0f} °C, {c['N']} unit(s)\n")
    P("| Ambient | Surface | T_s (°C) | h_c (W/m²K) | h_rad | k_ins | Ra | Re | Correlation range | Q̇ (kW) | Residual |\n|---|---|---|---|---|---|---|---|---|---|---|")
    rc = {}
    for an, Ta in AMB.items():
        r = case_loss(cn, t, Ta)
        for rr in r["rows"]:
            P(f"| {an} {Ta:.0f} °C | {rr['name']} | {f(rr['Ts'],2)} | {f(rr['h'],2)} | {f(rr['hr'],2)} | {rr['k']:.4f} | {rr['Ra']:.2e} | {rr['Re']:.2e} | {rr['rng']} | {f(rr['Q']/1e3,2)} | {rr['resid']:.1e} |")
        fd = r["fnd"]
        fs = f"; foundation {f(fd['Q']/1e3,2)} kW (soil interface {f(fd['T_if'],1)} °C)" if fd else ""
        P(f"| {an} | **per unit: body {f(r['body']/1e3,2)} + bridges {f(r['tb']/1e3,2)}{fs} = {f(r['Qunit']/1e3,2)} kW; total {f(r['Qtot']/1e3,2)} kW** | | | | | | | | | |")
        rc[an] = dict(Qtot=r["Qtot"], Qunit=r["Qunit"], loss_pct_day=r["Qtot"] * 24 / 1e6 / c["E_nom"] * 100,
                      Ts_max=max(rr["Ts"] for rr in r["rows"]), resid_max=max(rr["resid"] for rr in r["rows"]),
                      T_if=(fd["T_if"] if fd else None))
    res["cases"][cn] = dict(t_ins=t, ambient=rc)
    P()
P("### 3.1 Summary\n")
P("| Case | Thickness | Q̇ total min / mean / max ambient (kW) | Daily loss at mean (% E_nom) | Max surface T at design ambients (°C) | Max iteration residual |\n|---|---|---|---|---|---|")
for cn, d in res["cases"].items():
    a = d["ambient"]
    P(f"| {cn} | {f(d['t_ins']*1e3,0)} mm | {f(a['min']['Qtot']/1e3,1)} / {f(a['mean']['Qtot']/1e3,1)} / {f(a['max']['Qtot']/1e3,1)} | {f(a['mean']['loss_pct_day'],2)} % (min amb {f(a['min']['loss_pct_day'],2)} %) | {f(max(x['Ts_max'] for x in a.values()),1)} | {max(x['resid_max'] for x in a.values()):.1e} |")
P()
for cn in ("Alt-1", "Alt-2"):
    Tif = res["cases"][cn]["ambient"]["mean"]["T_if"]
    P(f"**{cn} foundation:** soil interface ≈ {f(Tif,1)} °C under the cycle-mean floor temperature. Criterion: ≤ 90 °C to avoid soil drying and concrete degradation (A-077, assumed). → {'**foundation cooling (air ducts) or a thicker foundation insulation layer required**' if Tif > 90 else 'no active foundation cooling required at screening level'}.")
P()

# ---------------------------------------------------------------- cool-down
P("## 4 Cool-down (EQ-L11) — lumped store temperature\n")
P("Model: C·dT/dt = −Q̇_unit(T, T_amb), with Q̇ re-evaluated at each T (k_ins and h depend on T). Integrated with `solve_ivp` (LSODA, rtol 1e-8). C per unit: water/oil/solids + steel (cₚ values from PR registers; steel 500 J/kg·K, A-070).\n**Limitation:** this is a lumped mean temperature. In a stratified or thermocline store the hot zone loses heat mainly through its own share of the wall, so the time for the *outlet* temperature to cross a threshold is longer than shown. The results are conservative indicators. Stratification degradation by conduction inside the store is in P15/L2.\n")
def Qfun(cn, t, Ta):
    Tg = np.linspace(Ta + 1, CASES[cn]["Ti"], 25)
    Qg = [case_loss(cn, t, Ta, Ti=float(T))["Qunit"] for T in Tg]
    return lambda T: float(np.interp(T, Tg, Qg)) if T > Ta + 1 else Qg[0] * (T - Ta)
thresholds = {"Base": [(190, "outlet ≥ T_min + ΔT_app (usefulness indicator)"), (150, "T_cold"), (100, "atmospheric boiling margin"), (0, "freezing")],
              "Alt-1": [(190, "usefulness indicator"), (160, "T_cold"), (60, "start-up viscosity region"), (11, "T66 pumpability (A-048)")],
              "Alt-2": [(190, "usefulness indicator"), (160, "T_cold"), (60, "start-up viscosity region"), (11, "T66 pumpability (oil in tubes)")]}
res["cooldown"] = {}
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
for i, (cn, c) in enumerate(CASES.items()):
    t = sel[cn]["t_sel"]; C = c["C"]
    P(f"### {cn} (C = {C/1e6:.1f} MJ/K per unit, start {c['Ti']:.0f} °C)\n")
    P("| Ambient | ΔT after 16 h hold (K) | Energy lost in 16 h (% E_nom) | ΔT after 72 h outage (K) | Time to thresholds |\n|---|---|---|---|---|")
    rcd = {}
    for an, Ta in AMB.items():
        Q = Qfun(cn, t, Ta)
        tend = 3600 * 24 * 365 * 3
        evs = []
        for Tth, _ in thresholds[cn]:
            ev = (lambda Tth: (lambda tt, y: y[0] - Tth))(Tth); ev.terminal = False; ev.direction = -1; evs.append(ev)
        sol = solve_ivp(lambda tt, y: [-Q(y[0]) / C], (0, tend), [c["Ti"]], method="LSODA", rtol=1e-8, atol=1e-6, events=evs, dense_output=True)
        T16 = sol.sol(16 * 3600)[0]; T72 = sol.sol(72 * 3600)[0]
        E16 = C * (c["Ti"] - T16) * c["N"] / 3.6e9 / c["E_nom"] * 100
        tt = []
        for (Tth, lab), te in zip(thresholds[cn], sol.t_events):
            if Tth <= Ta:
                tt.append(f"{Tth} °C ({lab}): never (≤ ambient)")
            else:
                tt.append(f"{Tth} °C: {te[0]/3600/24:.1f} d" if len(te) else f"{Tth} °C: > 3 yr")
        P(f"| {an} {Ta:.0f} °C | {f(c['Ti']-T16,2)} | {f(E16,2)} | {f(c['Ti']-T72,2)} | {'; '.join(tt)} |")
        rcd[an] = dict(dT16=c["Ti"] - T16, dT72=c["Ti"] - T72, E16_pct=E16)
        if an in ("min", "mean"):
            th = np.linspace(0, 60 * 24 * 3600, 400)
            ax[i].plot(th / 86400, sol.sol(th)[0], label=f"T_amb {Ta:.0f} °C")
    res["cooldown"][cn] = rcd
    ax[i].set_title(f"{cn} lumped cool-down ({f(t*1e3,0)} mm)"); ax[i].set_xlabel("days"); ax[i].set_ylabel("T (°C)"); ax[i].grid(alpha=.3)
    for Tth, _ in thresholds[cn][:2]: ax[i].axhline(Tth, ls=":", c="k")
    ax[i].legend()
    P()
fig.tight_layout(); fig.savefig(f"{R}/figures/P08_cooldown.png", dpi=130); plt.close(fig)
P("Figure: `03_calcs/figures/P08_cooldown.png` (60-day lumped cool-down at min and mean ambient).\n")
P("**Freeze/solidification margin.** No case contains a freezing medium in the storage. Base water freezes at 0 °C, and the minimum design and recorded ambients are 2.0 and 1.8 °C, so the stores never reach 0 °C (they approach ambient only asymptotically). Oil stores fall to the 11 °C pumpability limit only when ambient is below 11 °C, and the lumped times above show this takes more than 3 years. **Lines are the controlling item (§5).**\n")

# ---------------------------------------------------------------- piping
P("## 5 Piping heat loss and heat tracing\n")
OD = 0.1143   # NPS 4 standard OD (ASME B36.10 dimension, VERIFY in P09)
Lp = 120.0    # A-082: 60 m hot + 60 m cold line per case (until P09 line list)
tp = 0.075
pipe = dict(name="pipe", geo="cyl", kind="hcyl", Do=OD, L=1.0, Ln=None)
P(f"Basis: NPS 4 (OD {OD*1e3:.1f} mm, VERIFY P09), {tp*1e3:.0f} mm mineral wool, aluminium cladding, horizontal, 5 m/s wind. Line length 60 m hot + 60 m cold per case (A-082, placeholder until the P09 line list).\n")
P("| Case | Line T (°C) | q' at min / mean / max ambient (W/m) | Total line loss at mean (kW) | Surface T (°C, mean) |\n|---|---|---|---|---|")
res["pipe"] = {}
for cn, (Th, Tc) in {"Base": (210, 150), "Alt-1": (300, 160), "Alt-2": (300, 160)}.items():
    qs = {an: surface(Th, Ta, pipe, tp, WIND)["Q"] for an, Ta in AMB.items()}
    qc = surface(Tc, AMB["mean"], pipe, tp, WIND)["Q"]
    tot = (qs["mean"] + qc) * Lp / 2
    P(f"| {cn} | {Th}/{Tc} | hot: {f(qs['min'],1)} / {f(qs['mean'],1)} / {f(qs['max'],1)}; cold (mean): {f(qc,1)} | {f(tot/1e3,2)} | {f(surface(Th, 27, pipe, tp, WIND)['Ts'],1)} |")
    res["pipe"][cn] = dict(q_hot_mean=qs["mean"], q_cold_mean=qc, total_kW=tot / 1e3)
# tracing for oil lines
T_maint = 20.0
qtr = surface(T_maint, AMB["min"], pipe, tp, WIND)["Q"] * 1.2
m_oil = math.pi / 4 * (OD - 2 * 0.006) ** 2 * t66_rho if (t66_rho := 1003) else 0
C_line = m_oil * 1580 + math.pi / 4 * (OD ** 2 - (OD - 2 * 0.006) ** 2) * 7850 * 480
def line_cool(T0, Ta, Tend):
    tt, T, dt = 0.0, T0, 60.0
    while T > Tend and tt < 30 * 86400:
        q = surface(T, Ta, pipe, tp, WIND)["Q"]
        T -= q / C_line * dt; tt += dt
    return tt / 3600
t_cool = line_cool(160.0, AMB["min"], 11.0)
P(f"\n**Oil lines (Alt-1/Alt-2) — tracing.** Maintain ≥ {T_maint:.0f} °C (11 °C pumpability + 9 K margin, A-084) at 2 °C ambient and 5 m/s. Tracing duty = q'(20 °C) × 1.2 safety factor (A-084) = **{f(qtr,1)} W/m → {f(qtr*Lp/1e3,2)} kW for {Lp:.0f} m** (feeds P13). An idle oil-filled line at 2 °C ambient cools from 160 °C to 11 °C in ≈ **{f(t_cool,1)} h** (lumped oil + steel; wall 6 mm assumed). Normal daily idle periods (≤16 h) therefore do not approach the pumpability limit. **Tracing (or drain-back) is needed only for outages longer than about {f(t_cool,0)} h when ambient is below 11 °C (Jan mean min 9.6 °C, SRC-25), and for restart after a long outage.** Start-up viscosity is a separate issue for P09: below about 60 °C, T66 viscosity rises steeply (P05 figure), so pump and line sizing at cold restart must be checked.")
P("**Recommendation:** drain-back of the oil loop to the store during long outages, with self-regulating tracing on drain-incapable sections (pump casings, valve bodies, instrument legs).\n")
P(f"**Base water lines:** 0 °C freezing against the 1.8 °C recorded minimum. Insulated water lines cannot freeze from air temperature alone. Uninsulated small-bore instrument and drain legs exposed to a clear night sky could locally fall below air temperature (sky radiation), so low-wattage freeze-protection tracing is recommended on dead legs only (A-085). No continuous tracing is needed on main lines.\n")
res["tracing"] = dict(q_W_per_m=qtr, total_kW=qtr * Lp / 1e3, t_cool_h=t_cool, L=Lp)

# ---------------------------------------------------------------- plausibility
P("## 6 Plausibility comparison with published data (not validation)\n")
sand = dict(name="Sandia shell", geo="cyl", kind="vcyl", Do=3.0, L=6.1, Ln=6.1)
sroof = dict(name="Sandia roof", geo="pl", kind="hup", A=math.pi * 3.0 ** 2 / 4, Ln=0.75, Lf=3.0)
qs = surface(340, 20, sand, 0.23, 2.0)["Q"] + surface(340, 20, sroof, 0.20, 2.0)["Q"]
ratio_p, ratio_m = qs / 12e3, qs / 20e3
P(f"**Sandia 2.3 MWh thermocline (SRC-06).** Tank 3.0 m dia × 6.1 m (dimensions as read in P05, VERIFY), 23 cm fibreglass sides, 20 cm calcium silicate top, salt ≈290–390 °C. The authors report ≈20 kW measured against 12 kW predicted over 41 h. This model, using mineral-wool k as a proxy for both insulations, 340 °C, 20 °C ambient, 2 m/s wind, **walls and roof only**, gives **{f(qs/1e3,1)} kW**. That is {f(ratio_p*100,0)} % of the authors' prediction and {f(ratio_m*100,0)} % of the measurement.")
P("**Interpretation.** (i) Part of the gap is the floor/foundation path, which is excluded here. The authors' prediction basis was not accessed, so its share is unknown. (ii) Fibreglass and calcium silicate k differ from the mineral-wool proxy. (iii) The authors' own prediction was 40 % below their measurement, and they note large measurement uncertainty. **Conclusion:** in this single comparison, the idealised wall/roof model gives 26–43 % of the reported values. The 10–15 % thermal-bridge allowance is therefore probably optimistic. The computed losses are treated as **lower-bound estimates**, and P15 applies a loss multiplier band of ×1–3 (U-30). The selected thicknesses keep daily loss ≤ 2 % only at a multiplier of 1; at ×2–3, the base case would exceed DBP-24 (see §7). This is not validation (P23).\n")
res["sandia_model_kW"] = qs / 1e3
P(f"**Allowable-loss check:** daily losses at mean ambient are within the DBP-24 target of 2 %/day by construction of t_sel. Heineken and Prieto tank heat-loss figures were not accessed (SP-08 NOT ACCESSED), so there is no further comparison.\n")

# ---------------------------------------------------------------- handoff table
P("## 7 Results for P10, P13, P14, P15\n")
P("| Item | Base | Alt-1 | Alt-2 |\n|---|---|---|---|")
P("| Insulation (walls/roof) | " + " | ".join(f"{f(sel[c]['t_sel']*1e3,0)} mm mineral wool + Al cladding" for c in CASES) + " |")
P("| Steady loss, storage, min/mean/max ambient (kW) | " + " | ".join(f"{f(res['cases'][c]['ambient']['min']['Qtot']/1e3,1)} / {f(res['cases'][c]['ambient']['mean']['Qtot']/1e3,1)} / {f(res['cases'][c]['ambient']['max']['Qtot']/1e3,1)}" for c in CASES) + " |")
P("| Daily loss at mean (% E_nom) | " + " | ".join(f"{f(res['cases'][c]['ambient']['mean']['loss_pct_day'],2)}" for c in CASES) + " |")
P("| Daily loss at mean with loss multiplier ×2 / ×3 (U-30) | " + " | ".join(f"{f(2*res['cases'][c]['ambient']['mean']['loss_pct_day'],2)} / {f(3*res['cases'][c]['ambient']['mean']['loss_pct_day'],2)}" for c in CASES) + " |")
P("| 16 h hold, energy lost at min ambient (% E_nom) | " + " | ".join(f"{f(res['cooldown'][c]['min']['E16_pct'],2)}" for c in CASES) + " |")
P("| Piping loss at mean (kW, 120 m) | " + " | ".join(f"{f(res['pipe'][c]['total_kW'],2)}" for c in CASES) + " |")
P(f"| Heat tracing (kW) | dead legs only (small) | {f(res['tracing']['total_kW'],2)} (120 m oil lines) | {f(res['tracing']['total_kW'],2)} |")
P(f"| Replaces CALC-07 f_hold (2 %/day assumed) by | {f(res['cooldown']['Base']['mean']['E16_pct'],2)} % per 16 h | {f(res['cooldown']['Alt-1']['mean']['E16_pct'],2)} % | {f(res['cooldown']['Alt-2']['mean']['E16_pct'],2)} % |")
open(f"{R}/CALC-08_Heat_Loss_Insulation.md", "w").write("\n".join(out) + "\n")
res["sel"] = {k: {kk: (float(vv) if vv is not None else None) for kk, vv in v.items()} for k, v in sel.items()}
json.dump(res, open(f"{R}/CALC-08_results.json", "w"), indent=1, default=float)
print(json.dumps(res["sel"], indent=1)); print({c: res["cases"][c]["ambient"]["mean"] for c in CASES}); print(res["tracing"], res["sandia_model_kW"])
