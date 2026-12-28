"""CALC-10 report writer: stream tables (CSV), Stream_Register, figures, compact JSON and CALC-10_Balances.md
from CALC-10_results_full.json (written by calc10_run.py)."""
import json, math, csv, os, sys
import numpy as np
import CoolProp.CoolProp as CP
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "/home/claude/ENERGY025/03_calcs")
from calc10_props import T0, P0, OIL, rho_oil, H_W0, S_W0, H_N2_0, S_N2_0, Composite, QTZ, CONC, STEEL
import calc10_engine as E

R = "/home/claude/ENERGY025/03_calcs"; REG = "/home/claude/ENERGY025/01_registers"
J = json.load(open(f"{R}/CALC-10_results_full.json"))
K = 3.6e6
CASES = ["Base", "Alt-1", "Alt-2"]
COL = {"Base": "#2a78d6", "Alt-1": "#eb6834", "Alt-2": "#1baf7a"}     # dataviz reference palette slots 1–3
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
def f(x, n=1): return f"{x:,.{n}f}"
def fe(x): return f"{x:.2e}"
D = {cn: J[f"{cn}|design"] for cn in CASES}
CFG = {cn: E.build(cn) for cn in CASES}
out = []; P = out.append

# ================================================================ second-law pinch check (thermocline / register exchange)
def pinch(M, Tlo, Thi, dl, dh, mode):
    xs = np.linspace(0, 1, 2001)
    if mode == "dis":
        ho = OIL.H(Tlo) + xs * (OIL.H(Thi - dh) - OIL.H(Tlo)); hm = M.H(Tlo + dl) + xs * (M.H(Thi) - M.H(Tlo + dl))
        To = np.array([OIL.T_of_h(h) for h in ho]); Tm = np.array([M.T_of_h(h) for h in hm]); d = Tm - To
    else:
        ho = OIL.H(Tlo + dl) + xs * (OIL.H(Thi) - OIL.H(Tlo + dl)); hm = M.H(Tlo) + xs * (M.H(Thi - dh) - M.H(Tlo))
        To = np.array([OIL.T_of_h(h) for h in ho]); Tm = np.array([M.T_of_h(h) for h in hm]); d = To - Tm
    i = int(d.argmin()); return float(d.min()), float(To[i])
PIN = {}
for dlt in [0, 1, 2, 3, 5]:
    PIN[("Alt-1", dlt)] = (pinch(CFG["Alt-1"]["mat"], 433.15, 573.15, dlt, dlt, "ch"), pinch(CFG["Alt-1"]["mat"], 433.15, 573.15, dlt, dlt, "dis"))
PIN[("Alt-2", 10)] = (pinch(CFG["Alt-2"]["mat"], 433.15, 583.15, 10, 10, "ch"), pinch(CFG["Alt-2"]["mat"], 423.15, 573.15, 10, 10, "dis"))

# ================================================================ stream tables
PRESS = {  # Pa — CALC-09 segment ΔP allocated by line length (approximate, for reporting)
 "Base": {"S-101": CFG["Base"]["p"] + 21.59e3, "S-103": CFG["Base"]["p"], "S-104": CFG["Base"]["p"], "S-102": CFG["Base"]["p"],
          "S-201": CFG["Base"]["p"] - 36.12e3 * 30 / 65, "S-202": CFG["Base"]["p"], "U-601": CFG["Base"]["p"], "M-704": CFG["Base"]["p"]},
 "Alt-1": {"S-101": P0 + 5e3 + 106.94e3, "S-103": P0 + 5e3, "S-104": P0 + 5e3, "S-102": P0 + 5e5,
           "S-201": P0 + 5e3 - 17.23e3 * 20 / 45, "S-202": P0 + 5e3, "U-601": P0 + 5e3, "M-704": P0 + 5e3},
 "Alt-2": {"S-101": 3.0e5 + 55.30e3, "S-103": 3.0e5 + 55.30e3 - 18.9e3, "S-104": 3.0e5 + 18.9e3, "S-102": 3.0e5,
           "S-201": P0 + 5e3 + 101.35e3 - 19.85e3 * 25 / 55 - 80.0e3, "S-202": P0 + 5e3 + 20e3, "U-601": P0 + 5e3, "M-704": P0 + 5e3}}
for cn in CASES:
    PRESS[cn].update({"S-301": E.A["p_u"], "S-302": E.A["p_u"] - E.A["dp_u"], "V-702": P0, "W-703": P0})

DESC = {"S-101": "Hot medium from heat source (charge supply)", "S-102": "Cold medium returned to heat source",
        "S-103": "Hot medium entering storage (charge)", "S-104": "Cold medium leaving storage (charge return)",
        "S-201": "Hot medium to HX-D (discharge)", "S-202": "Cooled medium from HX-D returned to storage (after P-201)",
        "S-301": "User return to HX-D (pressurised hot water)", "S-302": "PRODUCT — user heat at ≥ T_min",
        "R-401": "Min-flow recirculation (0 at rated flow)", "E-501": "Pump electricity (P-201; Alt-1 also P-101)",
        "E-502": "Heat-tracing electricity", "U-601": "N₂ make-up to gas space", "L-701a": "Heat loss — storage vessel(s)",
        "L-701b": "Heat loss — piping (flowing + idle-line restart)", "L-701c": "Heat loss — HX-D casing",
        "L-701d": "Heat loss — motors and VFDs", "V-702": "Vent gas after vent valve (N₂ + vapour)",
        "W-703": "Drain: sampling / degraded medium", "M-704": "Medium make-up"}

def medium(cn): return "water (IAPWS-95)" if cn == "Base" else "Therminol 66"

def stream_rows(cn, o, pnames, label):
    """Rows for the scenario made of the periods in pnames (rates = totals / scenario duration)."""
    cfg = CFG[cn]; water = cn == "Base"
    pers = [o["periods"][n] for n in pnames]
    dt = sum(p["dt"] for p in pers)
    g = lambda k: sum(p["acc"].get(k, 0.0) for p in pers)
    h0m, s0m = (H_W0, S_W0) if water else (0.0, 0.0)
    rows = []
    def liq(sid, mk, Hk, Sk, Tk, h0=h0m, s0=s0m, mech=0.0, fluid=None, Wt=None):
        m = g(mk)
        if m <= 0:
            rows.append(dict(id=sid, desc=DESC[sid], type="", phase="no flow in scenario", mdot=0.0)); return
        T = g(Tk) / m; p = PRESS[cn].get(sid, P0)
        if fluid == "user":
            rho = E.WU.rho(T); tsat = CP.PropsSI("T", "P", p, "Q", 0, "Water"); ph = f"liquid, subcooled {f(tsat - T, 1)} K"
            comp = "water (IAPWS-95)"
        elif water:
            rho = cfg["W"].rho(T); tsat = CP.PropsSI("T", "P", p, "Q", 0, "Water"); ph = f"liquid, subcooled {f(tsat - T, 1)} K"
            comp = "water (IAPWS-95)"
        else:
            rho = rho_oil(T); ph = f"liquid (p_v = {f(E.pv_oil(T) / 1e3, 1)} kPa)"; comp = "Therminol 66"
        H, S = g(Hk), g(Sk)
        X = H - T0 * S - m * (h0 - T0 * s0) + mech
        rows.append(dict(id=sid, desc=DESC[sid], type="", phase=ph, comp=comp, mdot=m / dt, T=T, p=p, rho=rho,
                         Edot=(H - m * h0 + mech) / dt, Sdot=(S - m * s0) / dt, Xdot=X / dt, m=m, E=H - m * h0 + mech, S=S - m * s0, X=X))
    if "C" in pnames or label == "daily":
        liq("S-101", "m_S101", "H_S101", "S_S101", "mT_S101", mech=g("W_field"))
        liq("S-103", "m_S103", "H_S103", "S_S103", "mT_S103")
        liq("S-104", "m_S104", "H_S104", "S_S104", "mT_S104")
        liq("S-102", "m_S102", "H_S102", "S_S102", "mT_S102", mech=g("W_out_S102"))
    if any(n in pnames for n in ("D1", "D2")) or label == "daily":
        liq("S-201", "m_S201", "H_S201", "S_S201", "mT_S201")
        liq("S-202", "m_S202", "H_S202", "S_S202", "mT_S202")
        # user side: temperature fixed
        for sid, mk, Hk, Sk, T in [("S-301", "m_S301", "H_S301", "S_S301", E.A["T301"]), ("S-302", "m_S302", "H_S302", "S_S302", E.A["T302"])]:
            m = g(mk)
            if m <= 0: continue
            p = PRESS[cn][sid]; mech = -g("W_user") if sid == "S-302" else 0.0
            H, S = g(Hk), g(Sk); X = H - T0 * S - m * (H_W0 - T0 * S_W0) + mech
            tsat = CP.PropsSI("T", "P", p, "Q", 0, "Water")
            rows.append(dict(id=sid, desc=DESC[sid], type="", phase=f"liquid, subcooled {f(tsat - T, 1)} K", comp="water (IAPWS-95)",
                             mdot=m / dt, T=T, p=p, rho=E.WU.rho(T), Edot=(H - m * H_W0 + mech) / dt, Sdot=(S - m * S_W0) / dt,
                             Xdot=X / dt, m=m, E=H - m * H_W0 + mech, S=S - m * S_W0, X=X))
    rows.append(dict(id="R-401", desc=DESC["R-401"], phase="no flow at rated duty (opens at < 30 % flow)", mdot=0.0))
    # gas and utilities
    mN, mv = g("m_U601"), 0.0
    if mN > 0:
        H, S = g("H_U601"), g("S_U601")
        X = H - T0 * S - mN * (H_N2_0 - T0 * S_N2_0)
        rows.append(dict(id="U-601", desc=DESC["U-601"], phase="gas", comp="N₂", mdot=mN / dt, T=T0, p=PRESS[cn]["U-601"],
                         rho=CP.PropsSI("D", "T", T0, "P", PRESS[cn]["U-601"], "Nitrogen"),
                         Edot=(H - mN * H_N2_0) / dt, Sdot=(S - mN * S_N2_0) / dt, Xdot=X / dt, m=mN, E=H - mN * H_N2_0, S=S - mN * S_N2_0, X=X))
    mvN, mvv = g("m_V702N"), g("m_V702v")
    if mvN + mvv > 0:
        Xv = sum((p["vent"]["X"] if p["vent"] else 0.0) for p in pers)
        Sv = sum((p["vent"]["S"] if p["vent"] else 0.0) for p in pers)
        Tv = np.average([p["vent"]["Tv"] for p in pers if p["vent"]], weights=[p["acc"].get("m_V702N", 0) + p["acc"].get("m_V702v", 0) for p in pers if p["vent"]])
        yv = [p["vent"]["yv"] for p in pers if p["vent"]][0]
        h0v, s0v = (H_W0, S_W0) if water else (0.0, 0.0)
        Erel = g("H_V702") - mvN * H_N2_0 - mvv * h0v; Srel = Sv - mvN * S_N2_0 - mvv * s0v
        rows.append(dict(id="V-702", desc=DESC["V-702"], phase=f"gas, y_vap = {f(yv, 3)} (mole)",
                         comp=f"N₂ {f(mvN, 2)} kg + {'H₂O' if water else 'T66'} vapour {f(mvv, 2)} kg", mdot=(mvN + mvv) / dt, T=Tv, p=P0,
                         rho=float("nan"), Edot=Erel / dt, Sdot=Srel / dt, Xdot=Xv / dt, m=mvN + mvv, E=Erel, S=Srel, X=Xv))
    liq("M-704", "m_M704", "H_M704", "S_M704", None) if False else None
    for sid, mk, Hk, Sk in [("M-704", "m_M704", "H_M704", "S_M704"), ("W-703", "m_W703", "H_W703", "S_W703")]:
        m = g(mk)
        if m <= 0: continue
        H, S = g(Hk), g(Sk); X = H - T0 * S - m * (h0m - T0 * s0m)
        T = E.A["T_mu"] if sid == "M-704" else np.mean([p["stA"]["Tc"] for p in pers])
        rows.append(dict(id=sid, desc=DESC[sid], phase="liquid", comp=medium(cn), mdot=m / dt, T=T, p=PRESS[cn][sid],
                         rho=(cfg["W"].rho(T) if water else rho_oil(T)), Edot=(H - m * h0m) / dt, Sdot=(S - m * s0m) / dt, Xdot=X / dt,
                         m=m, E=H - m * h0m, S=S - m * s0m, X=X))
    Ta = J[f"{cn}|design"]["cfg_info"]["Ta"]
    Eel = g("E_P201") + g("E_P101")
    rows.append(dict(id="E-501", desc=DESC["E-501"], phase="electricity", comp="—", mdot=0.0, T=None, Edot=Eel / dt, Sdot=0.0, Xdot=Eel / dt, m=0, E=Eel, S=0, X=Eel))
    rows.append(dict(id="E-502", desc=DESC["E-502"], phase="electricity — 0 at mean ambient (thermostat off; lines stay ≥ 20 °C)", comp="—", mdot=0.0, Edot=0.0, Sdot=0.0, Xdot=0.0, m=0, E=0, S=0, X=0))
    for sid, k in [("L-701a", "Q_tank"), ("L-701b", "Q_line"), ("L-701c", "Q_hx_shell"), ("L-701d", "Q_drive")]:
        Q = g(k)
        rows.append(dict(id=sid, desc=DESC[sid], phase=f"heat to ambient at T_b = {f(Ta - 273.15, 0)} °C", comp="—", mdot=0.0, T=Ta,
                         Edot=Q / dt, Sdot=Q / Ta / dt, Xdot=Q * (1 - T0 / Ta) / dt, m=0, E=Q, S=Q / Ta, X=Q * (1 - T0 / Ta)))
    return rows, dt

SCEN = {"charge": ["C"], "hold": ["H2"], "discharge": ["D2"]}
os.makedirs(f"{R}/stream_tables", exist_ok=True)
HDR = ["Stream ID", "Description", "Phase / state", "Composition / material", "Mass flow kg/s", "T K", "T °C", "P Pa(a)", "ρ kg/m³",
       "Energy flow W (rel. T0,P0)", "Entropy flow W/K (rel. T0,P0)", "Exergy flow W"]
ST = {}
for cn in CASES:
    for sc, pn in SCEN.items():
        rows, dt = stream_rows(cn, D[cn], pn, sc); ST[(cn, sc)] = rows
        with open(f"{R}/stream_tables/Streams_{cn}_{sc}.csv", "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(HDR)
            for r in rows:
                w.writerow([r["id"], r["desc"], r.get("phase", ""), r.get("comp", ""), f"{r.get('mdot', 0):.6g}",
                            "" if r.get("T") is None else f"{r['T']:.3f}", "" if r.get("T") is None else f"{r['T'] - 273.15:.2f}",
                            "" if r.get("p") is None else f"{r['p']:.0f}", "" if r.get("rho") is None or (isinstance(r.get('rho'), float) and math.isnan(r['rho'])) else f"{r['rho']:.2f}",
                            f"{r.get('Edot', 0):.6g}", f"{r.get('Sdot', 0):.6g}", f"{r.get('Xdot', 0):.6g}"])
    rows, dt = stream_rows(cn, D[cn], ["D1", "C", "H1", "D2", "H2"], "daily"); ST[(cn, "daily")] = rows
    with open(f"{R}/stream_tables/Streams_{cn}_daily_cycle.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["Stream ID", "Description", "Mass kg/cycle", "Energy kWh/cycle (rel. T0,P0)", "Entropy kJ/K per cycle (rel.)", "Exergy kWh/cycle"])
        for r in rows:
            w.writerow([r["id"], r["desc"], f"{r.get('m', 0):.6g}", f"{r.get('E', 0) / K:.6g}", f"{r.get('S', 0) / 1e3:.6g}", f"{r.get('X', 0) / K:.6g}"])

# ---------------- Stream_Register.csv (01_registers)
old_reg = list(csv.reader(open(f"{REG}/Stream_Register.csv")))
os.system(f"cp {REG}/Stream_Register.csv {REG}/Stream_Register_pre_P10.csv")
TYPE = {r[0]: r[2] for r in old_reg[1:]}
TYPE.update({"L-701a": "energy out", "L-701b": "energy out", "L-701c": "energy out", "L-701d": "energy out"})
with open(f"{REG}/Stream_Register.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["Stream ID", "Description", "Type", "Phase", "Mass flow kg/s", "Composition", "T K", "P Pa", "ρ kg/m³", "Energy flow W", "Entropy flow W/K", "Exergy flow W", "Case", "Source calc"])
    for cn in CASES:
        pick = {}
        for sc in ["charge", "discharge", "hold"]:
            for r in ST[(cn, sc)]:
                if r["id"] not in pick and (r.get("mdot", 0) > 0 or r["id"].startswith(("E-", "L-")) and sc == "discharge"):
                    pick[r["id"]] = (r, sc)
        for sid in ["S-101", "S-102", "S-103", "S-104", "S-201", "S-202", "S-301", "S-302", "R-401", "E-501", "E-502", "U-601",
                    "L-701a", "L-701b", "L-701c", "L-701d", "V-702", "W-703", "M-704"]:
            if sid in pick:
                r, sc = pick[sid]
                w.writerow([sid, DESC[sid], TYPE.get(sid, TYPE.get(sid[:5], "")), r.get("phase", ""), f"{r.get('mdot', 0):.5g}", r.get("comp", ""),
                            "" if r.get("T") is None else f"{r['T']:.2f}", "" if r.get("p") is None else f"{r['p']:.0f}",
                            "" if r.get("rho") is None or (isinstance(r.get('rho'), float) and math.isnan(r['rho'])) else f"{r['rho']:.1f}",
                            f"{r.get('Edot', 0):.5g}", f"{r.get('Sdot', 0):.5g}", f"{r.get('Xdot', 0):.5g}", f"{cn} — {sc} scenario (period-average rate)", "CALC-10"])
            else:
                w.writerow([sid, DESC[sid], TYPE.get(sid, ""), "no flow in normal daily cycle", 0, "", "", "", "", 0, 0, 0, f"{cn}", "CALC-10"])

# ================================================================ figures
os.makedirs(f"{R}/figures", exist_ok=True)
# Fig 1 — daily cycle states
fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
for cn in CASES:
    L = np.array(D[cn]["log"]); t = L[:, 0]
    ax[0].plot(t, L[:, 1] - 273.15, color=COL[cn], lw=2, label=f"{cn} hot zone")
    ax[0].plot(t, L[:, 2] - 273.15, color=COL[cn], lw=2, ls="--", label=f"{cn} cold zone")
    ax[1].plot(t, L[:, 3] / (L[:, 3] + L[:, 4]) * 100, color=COL[cn], lw=2, label=cn)
    ax[2].plot(t, L[:, 5], color=COL[cn], lw=2, label=cn)
for a, yl, ti in zip(ax, ["Zone temperature (°C)", "Hot-zone share of storage capacity (%)", "Gas-space volume (m³)"],
                     ["Zone temperatures", "State of charge (hot inventory)", "Gas space (ullage / TK-302)"]):
    a.set_xlabel("Hours from 06:00"); a.set_ylabel(yl); a.set_title(ti, loc="left", fontsize=10, color=INK)
    a.grid(color=GRID, lw=0.6); a.set_xticks([0, 2, 9, 10, 16, 24])
    for x0, x1 in [(0, 2), (10, 16)]: a.axvspan(x0, x1, color="#f1f0ec", lw=0)
ax[0].legend(fontsize=7, ncol=1, frameon=False); ax[1].legend(fontsize=8, frameon=False); ax[2].legend(fontsize=8, frameon=False)
ax[2].set_yscale("log")
fig.text(0.01, 0.01, "Shaded: discharge periods D1 (06–08) and D2 (16–22). Charge C 08–15. [ASSUMED-ILLUSTRATIVE] schedule.", fontsize=7, color=INK2)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{R}/figures/P10_cycle_states.png", dpi=140); plt.close(fig)

# Fig 2 — exergy destruction ranking
SRC_LBL = {"hxd": "HX-D (finite ΔT, casing loss)", "tank_internal": "Storage internal (mixing / solid–HTF exchange / N₂ heating)",
           "tank_loss": "Storage heat loss", "line_loss": "Piping heat loss (incl. idle restart)", "vent_throttle": "Vent valve (gas throttling)",
           "friction_pump": "Friction + pump internal", "drive": "Motor + VFD losses"}
order = ["hxd", "tank_internal", "tank_loss", "line_loss", "vent_throttle", "friction_pump", "drive"]
fig, ax = plt.subplots(figsize=(9, 3.8))
y = np.arange(len(order)); hgt = 0.26
for i, cn in enumerate(CASES):
    v = [D[cn]["summary"]["XD"][k] / K for k in order]
    ax.barh(y + (i - 1) * hgt, v, height=hgt - 0.03, color=COL[cn], label=cn)
ax.set_yticks(y); ax.set_yticklabels([SRC_LBL[k] for k in order]); ax.invert_yaxis()
ax.set_xlabel("Exergy destruction per daily cycle (kWh)"); ax.set_xscale("log"); ax.set_xlim(0.005, 3000)
ax.grid(axis="x", color=GRID, lw=0.6); ax.legend(frameon=False, loc="lower right")
ax.set_title("Exergy destruction by source, daily cycle (T₀ = 298.15 K), log scale", loc="left", fontsize=10)
fig.tight_layout(); fig.savefig(f"{R}/figures/P10_exergy_ranking.png", dpi=140); plt.close(fig)

# Fig 3 — Grassmann-type exergy flow diagram per configuration (ribbons from stacked inputs to stacked outputs)
from matplotlib.patches import Polygon, Rectangle
fig, axs = plt.subplots(1, 3, figsize=(17, 5.0))
OUTC = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#6250d6"]   # reference categorical order (identity of output class)
for ax, cn in zip(axs, CASES):
    s = D[cn]["summary"]
    ins = [("Charge exergy, net (S-101 − S-102)", s["X_ch"] / K), ("Electricity (E-501)", s["W_el"] / K), ("N₂ + make-up (U-601, M-704)", (s["X_N2"] + s["X_mu"]) / K)]
    outs = [("Product (S-302 − S-301)", s["X_use"] / K), ("Destroyed: HX-D", s["XD"]["hxd"] / K),
            ("Destroyed: storage internal", s["XD"]["tank_internal"] / K),
            ("Destroyed: heat losses (tank + piping)", (s["XD"]["tank_loss"] + s["XD"]["line_loss"]) / K),
            ("Destroyed: vent valve, friction, drives", (s["XD"]["vent_throttle"] + s["XD"]["friction_pump"] + s["XD"]["drive"]) / K),
            ("Lost with waste (heat at T_amb, vent gas, drain)", sum(s["X_waste"].values()) / K)]
    tin = sum(v for _, v in ins); tout = sum(v for _, v in outs)
    gap = 0.012 * tin
    # input column (x 0–0.08), output column (x 0.62–0.70)
    y = 0.0; ys_in = []
    for n, v in ins:
        ax.add_patch(Rectangle((0, y), 0.08, v, color="#8a8984", lw=0)); ys_in.append((y, v)); y += v + (gap if v > 0 else 0)
    ytop_in = y
    y = 0.0; yin_cursor = 0.0
    lab_y = []
    for i, (n, v) in enumerate(outs):
        ax.add_patch(Rectangle((0.62, y), 0.08, v, color=OUTC[i], lw=0))
        # ribbon from the cumulative input range
        poly = Polygon([[0.08, yin_cursor], [0.62, y], [0.62, y + v], [0.08, yin_cursor + v]], closed=True, color=OUTC[i], alpha=0.35, lw=0)
        ax.add_patch(poly)
        lab_y.append(y + v / 2); yin_cursor += v; y += v + gap
    # labels with minimum spacing
    minsep = 0.055 * tin; ly = []
    for yy in lab_y:
        ly.append(max(yy, ly[-1] + minsep) if ly else yy)
    for (n, v), yy, y0 in zip(outs, ly, lab_y):
        ax.plot([0.705, 0.73], [y0, yy], color=INK2, lw=0.6)
        ax.text(0.74, yy, f"{n}: {f(v, 0)} ({f(100 * v / tin, 1)} %)", va="center", fontsize=7, color=INK)
    ly = []
    for (n, v), (y0, vv) in zip(ins, ys_in):
        yy = y0 + vv / 2; yy = max(yy, ly[-1] + minsep) if ly else yy; ly.append(yy)
        ax.text(-0.01, yy, f"{n}\n{f(v, 1)}", va="center", ha="right", fontsize=7, color=INK)
    ax.set_xlim(-0.8, 2.0); ax.set_ylim(-0.03 * tin, max(ly[-1], y) + 0.08 * tin); ax.axis("off")
    ax.set_title(f"{cn}: exergy in {f(tin, 0)} kWh/cycle, η_ex = {f(100 * s['eta_ex_KPI'], 1)} %", loc="left", fontsize=9, color=INK)
    ax.text(-0.8, -0.03 * tin, f"balance gap {f(tin - tout, 2)} kWh (cycle ΔX ≈ 0)", fontsize=6.5, color=INK2)
fig.suptitle("Exergy flows per daily cycle (Grassmann-type diagram, kWh; T₀ = 298.15 K)", x=0.01, ha="left", fontsize=10)
fig.tight_layout(); fig.savefig(f"{R}/figures/P10_grassmann.png", dpi=140); plt.close(fig)

# Fig 4 — improvement measures
MEAS = [("M1_insulation", "M1 insulation +100 mm vessels / +50 mm lines"), ("M2_throttling", "M2 reference: throttling instead of VFD"),
        ("M3_cold_cushion", "M3 cushion on the cold side (base only)")]
fig, ax = plt.subplots(1, 2, figsize=(11, 3.2))
xs = np.arange(len(MEAS)); hgt = 0.26
for i, cn in enumerate(CASES):
    dXD, dE = [], []
    for k, _ in MEAS:
        key = f"{cn}|{k}"
        if key in J:
            s1, s0 = J[key]["summary"], D[cn]["summary"]
            dXD.append((s1["XD_total"] - s0["XD_total"]) / K); dE.append((s1["E_ch"] - s0["E_ch"]) / K)
        else:
            dXD.append(np.nan); dE.append(np.nan)
    ax[0].barh(xs + (i - 1) * hgt, dXD, height=hgt - 0.03, color=COL[cn], label=cn)
    ax[1].barh(xs + (i - 1) * hgt, dE, height=hgt - 0.03, color=COL[cn], label=cn)
for a, xl in zip(ax, ["Change in exergy destruction vs design (kWh / cycle)", "Change in charge energy needed vs design (kWh / cycle)"]):
    a.set_yticks(xs); a.set_yticklabels([m for _, m in MEAS]); a.invert_yaxis(); a.axvline(0, color=INK2, lw=0.8)
    a.grid(axis="x", color=GRID, lw=0.6); a.set_xlabel(xl)
ax[1].set_yticklabels([]); ax[0].legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(f"{R}/figures/P10_measures.png", dpi=140); plt.close(fig)

# ================================================================ compact results JSON
COMP = {}
for key, o in J.items():
    s = o["summary"]
    COMP[key] = {k: s[k] for k in ["mch", "E_ch", "E_dis", "E_use", "W_el", "Q_tank", "Q_line", "Q_line_restart", "Q_hx", "Q_drive", "m_U601",
                                    "m_V702N", "m_V702v", "m_M704", "m_W703", "eta_st", "eta_rt", "eta_HXD", "X_ch", "X_use", "X_N2", "X_mu",
                                    "X_waste", "XD", "XD_total", "XD_bal", "eta_ex_KPI", "eta_ex_all", "Mh_min", "Mh_max", "M_store", "res_h",
                                    "Th_range", "Tc_range", "Vg_range", "E_P201", "E_P101", "strat"]}
    COMP[key]["closure"] = {k: s["cycle"][k] for k in ["eps_t", "eps_o", "eps_N2", "dE_t", "Sgen_t_bal", "Sgen_t_con", "Sgen_o_bal", "Sgen_o_con"]}
    COMP[key]["closure"]["E_res_o"] = s["cycle"]["E_in_o"] - s["cycle"]["E_out_o"] - s["cycle"]["dE_t"]
json.dump(dict(units="SI (J, kg, K, W); per daily cycle unless stated", T0=T0, P0=P0, results=COMP,
               pinch={f"{k[0]} δ={k[1]} K": v for k, v in PIN.items()}), open(f"{R}/CALC-10_results.json", "w"), indent=1, default=float)

# ================================================================ T0 sensitivity (dead state 300.15 K, P0 site 98.8 kPa not varied)
def X_at(T0n, o):
    """Recompute product and charge exergy and Ex_D at an alternative dead-state temperature (S_gen unchanged)."""
    s = o["summary"]; cn = o["cn"]; water = cn == "Base"
    tot = lambda k: sum(p["acc"].get(k, 0.0) for p in o["periods"].values())
    hw0 = CP.PropsSI("H", "T", T0n, "P", P0, "Water"); sw0 = CP.PropsSI("S", "T", T0n, "P", P0, "Water")
    h0m, s0m = (hw0, sw0) if water else (OIL.H(T0n), OIL.S(T0n))
    Xs = lambda H, S, m, h0, s0: H - T0n * S - m * (h0 - T0n * s0)
    Xch = Xs(tot("H_S101"), tot("S_S101"), tot("m_S101"), h0m, s0m) + tot("W_field") - Xs(tot("H_S102"), tot("S_S102"), tot("m_S102"), h0m, s0m) - tot("W_out_S102")
    Xuse = Xs(tot("H_S302"), tot("S_S302"), tot("m_S302"), hw0, sw0) - tot("W_user") - Xs(tot("H_S301"), tot("S_S301"), tot("m_S301"), hw0, sw0)
    XD = T0n * s["cycle"]["Sgen_o_bal"]
    return dict(Xch=Xch, Xuse=Xuse, XD=XD, eta=Xuse / (Xch + s["W_el"]))
T0S = {cn: X_at(300.15, D[cn]) for cn in CASES}

# ================================================================ screening measures M4 (vent condenser) and M5 (temperature window)
def vent_condenser(cn):
    s = D[cn]["summary"]; cfg = CFG[cn]
    if cn == "Base":
        Tcd = s["Tc_range"][1] + 10.0; p = cfg["p"]
        y_out = CP.PropsSI("P", "T", Tcd, "Q", 1, "Water") / p
        mv_out = s["m_V702N"] / 28.0134 * y_out / (1 - y_out) * 18.01528
        rec = s["m_V702v"] - mv_out
        hg = CP.PropsSI("H", "T", np.mean(s["Th_range"]), "Q", 1, "Water"); hl = CP.PropsSI("H", "T", Tcd, "P", p, "Water")
        Q_rec = rec * (hg - hl)
        return dict(T_cond=Tcd, mv_out=mv_out, recovered=rec, Q_rec=Q_rec)
    Tcd = s["Tc_range"][1] + 10.0; pbl = cfg["p"]
    y_out = E.pv_oil(Tcd) / pbl
    mv_out = s["m_V702N"] / 28.0134 * y_out / (1 - y_out) * 252.0
    rec = s["m_V702v"] - mv_out
    return dict(T_cond=Tcd, mv_out=mv_out, recovered=rec, Q_rec=rec * (OIL.H(np.mean(s["Th_range"])) + E.DHVAP_T66 - OIL.H(Tcd)))
VC = {cn: vent_condenser(cn) for cn in ["Base", "Alt-1"]}

def hx_window(Th_s, Tc_s, fluid):
    """HX-D exergy destruction per MWh delivered (storage side Th_s -> Tc_s, user 140 -> 180 C, no losses)."""
    Wu = E.WU
    mu = 1e6 / (Wu.H(E.A["T302"]) - Wu.H(E.A["T301"]))
    su = mu * (Wu.S(E.A["T302"]) - Wu.S(E.A["T301"]))
    if fluid == "water":
        W = CFG["Base"]["W"]; ms = 1e6 / (W.H(Th_s) - W.H(Tc_s)); ss = ms * (W.S(Tc_s) - W.S(Th_s)); swing = 1e6 * 3600 / (W.H(Th_s) - W.H(Tc_s))
    else:
        ms = 1e6 / (OIL.H(Th_s) - OIL.H(Tc_s)); ss = ms * (OIL.S(Tc_s) - OIL.S(Th_s)); swing = None
    return T0 * (su + ss) * 3600 / K, swing     # kWh exergy destroyed per MWh delivered; kg medium swing per MWh
M5 = {"Base 210→150 (design)": hx_window(483.15, 423.15, "water"), "Base 200→150": hx_window(473.15, 423.15, "water"),
      "Base 190→150": hx_window(463.15, 423.15, "water"), "Oil 296→160 (Alt-1 design)": hx_window(569.15, 433.15, "oil"),
      "Oil 250→160": hx_window(523.15, 433.15, "oil"), "Oil 220→160": hx_window(493.15, 433.15, "oil")}
json.dump(dict(T0S=T0S, VC=VC, M5=M5), open(f"{R}/CALC-10_screening.json", "w"), indent=1, default=float)
print("report data ok")
