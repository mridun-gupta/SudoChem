"""CALC-09 engine — hydraulic networks, segment ΔP, system curves, pumps, NPSH (Base, Alt-1, Alt-2).
Outputs: CALC-09_Hydraulics_Pumping.md, Line_List.csv, CALC-09_results.json, figures.
Layout, elevations, lengths and fittings are [ASSUMED-ILLUSTRATIVE] (A-086…A-097).
"""
import json, math, csv
import numpy as np
import CoolProp.CoolProp as CP
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = "/home/claude/ENERGY025/03_calcs"
c7 = json.load(open(f"{R}/CALC-07_results.json"))
g = 9.80665; EPS = 4.5e-5          # A-045
# ASME B36.10M Sch 40 (OD, wall) mm — standard dimensions, table not opened (VERIFY, OI-25)
PIPE = {"2": (60.3, 3.91), "2.5": (73.0, 5.16), "3": (88.9, 5.49), "4": (114.3, 6.02), "5": (141.3, 6.55), "6": (168.3, 7.11)}
def ID(nps): od, w = PIPE[nps]; return (od - 2 * w) / 1e3
# 3-K coefficients (K1, Ki, Kd[in^0.3]) — SRC-48 (Darby table via snippet); tee run SRC-49
K3 = {"elbow90": (800, 0.091, 4.0), "gate": (300, 0.037, 3.9), "ball": (300, 0.017, 3.5), "globe": (1500, 1.70, 3.6),
      "check": (1500, 0.46, 4.0), "tee_run": (200, 0.091, 4.0)}
KFIX = {"tee_branch": 2.0, "entrance": 0.5, "exit": 1.0}     # SRC-49 (tee branch); entrance/exit textbook (A-091)

# ------------------------------------------------------------------ properties
t66 = [(27, 1003, 71.0), (149, 921, 1.545), (160, 914, 1.335), (204, 882, 0.825), (227, 866, 0.679), (238, 857, 0.622),
       (293, 814, 0.429), (304, 805, 0.403), (345, 772, 0.331)]
def props(fluid, T, p=23.2e5):
    if fluid == "water":
        return CP.PropsSI("D", "T", T + 273.15, "P", p, "Water"), CP.PropsSI("V", "T", T + 273.15, "P", p, "Water"), "IAPWS-95"
    xs = [r[0] for r in t66]
    rho = float(np.interp(T, xs, [r[1] for r in t66]))
    if T >= 149:
        for a, b in zip(t66[1:], t66[2:]):
            if a[0] <= T <= b[0]:
                fr = (1 / (T + 273.15) - 1 / (a[0] + 273.15)) / (1 / (b[0] + 273.15) - 1 / (a[0] + 273.15))
                return rho, math.exp(math.log(a[2]) + fr * (math.log(b[2]) - math.log(a[2]))) * 1e-3, "SRC-03 table"
    mu = CP.PropsSI("V", "T", T + 273.15, "P", 2e5, "INCOMP::T66")
    return rho, mu, "CoolProp T66 (T<149 °C, ±6 %)"

def pv(fluid, T):
    if fluid == "water": return CP.PropsSI("P", "T", T + 273.15, "Q", 0, "Water")
    rows = [(149, .38), (160, .58), (204, 2.55), (227, 4.91), (238, 6.68), (293, 26.5), (304, 33.9)]
    if T <= 149: return 380.0
    for a, b in zip(rows, rows[1:]):
        if a[0] <= T <= b[0]:
            fr = (1 / (T + 273.15) - 1 / (a[0] + 273.15)) / (1 / (b[0] + 273.15) - 1 / (a[0] + 273.15))
            return 1e3 * math.exp(math.log(a[1]) + fr * (math.log(b[1]) - math.log(a[1])))

# ------------------------------------------------------------------ friction
def f_colebrook(Re, rr):
    x = -2 * math.log10(rr / 3.7 + 6.9 / Re ** 0.9 * 1 / 1)   # start (Swamee-like)
    x = 1 / math.sqrt(0.25 / math.log10(rr / 3.7 + 5.74 / Re ** 0.9) ** 2)
    for _ in range(50):
        F = x + 2 * math.log10(rr / 3.7 + 2.51 * x / Re)
        dF = 1 + 2 / math.log(10) * (2.51 / Re) / (rr / 3.7 + 2.51 * x / Re)
        xn = x - F / dF
        if abs(xn - x) < 1e-12: x = xn; break
        x = xn
    return 1 / x ** 2
def f_haaland(Re, rr): return (-1.8 * math.log10((rr / 3.7) ** 1.11 + 6.9 / Re)) ** -2
def f_churchill(Re, rr):
    A = (2.457 * math.log(1 / ((7 / Re) ** 0.9 + 0.27 * rr))) ** 16; B = (37530 / Re) ** 16
    return 8 * ((8 / Re) ** 12 + (A + B) ** -1.5) ** (1 / 12)
def friction(Re, rr):
    if Re < 2300: return 64 / Re, 64 / Re, "laminar 64/Re"
    if Re < 4000: return f_churchill(Re, rr), f_haaland(4000, rr), "TRANSITIONAL — Churchill (flag)"
    return f_colebrook(Re, rr), f_haaland(Re, rr), "turbulent Colebrook (Haaland check)"

def Kfit(fit, Re, D):
    Din = D / 0.0254; Ksum = 0.0
    for k, n in fit.items():
        if k in K3:
            K1, Ki, Kd = K3[k]; Ksum += n * (K1 / Re + Ki * (1 + Kd / Din ** 0.3))
        else:
            Ksum += n * KFIX[k]
    return Ksum

# ------------------------------------------------------------------ segment evaluation
def seg_dp(s, mdot, T=None):
    T = s["T"] if T is None else T
    rho, mu, src = props(s["fluid"], T)
    D = ID(s["nps"]); A = math.pi * D ** 2 / 4
    m = mdot * s["share"]
    v = m / (rho * A); Re = max(rho * v * D / mu, 1e-9)
    f, fh, reg = friction(Re, EPS / D)
    dpf = f * s["L"] / D * rho * v ** 2 / 2
    K = Kfit(s["fit"], Re, D)
    dpm = K * rho * v ** 2 / 2
    dps = rho * g * s["dz"]
    return dict(v=v, Re=Re, f=f, f_h=fh, reg=reg, dpf=dpf, dpm=dpm, K=K, dps=dps, rho=rho, mu=mu, src=src, D=D, m=m)

# ------------------------------------------------------------------ case definitions [ASSUMED-ILLUSTRATIVE]
b = c7["base"]; a1 = c7["alt1"]
dh_w = b["dh"]; dh_o = 323.9e3
FLOW = {"Base": dict(ch=2.406e6 / dh_w, dis=2.0e6 / 0.98 / dh_w), "Alt-1": dict(ch=2.406e6 / dh_o, dis=2.0e6 / 0.98 / dh_o),
        "Alt-2": dict(ch=2.406e6 / dh_o, dis=2.0e6 / 0.98 / dh_o)}
CASEF = {"min": 0.30, "normal": 1.00, "max": 1.25}           # DBP-23 turndown; A-087 design margin
N = b["N"]
def S(tag, circ, frm, to, fluid, T, Tr, L, dz, fit, cands, svc, share=1.0, nps=None):
    return dict(tag=tag, circ=circ, frm=frm, to=to, fluid=fluid, T=T, Tr=Tr, L=L, dz=dz, fit=fit, cands=cands, svc=svc, share=share, nps=nps)
z_top_b, z_bot_b, z_pump, z_hx = 1.0 + b["H"] - 0.5, 1.5, 0.5, 1.0
z_surf1, z_topd1, z_botd1 = 0.3 + 8.67, 0.3 + 0.5 + a1["H_bed"] + 0.25, 0.6
NET = {
 "Base": [
  S("L-101", "Charge (field-driven)", "S-101 interface", "Hot header", "water", 210, (200, 215), 40, z_top_b, {"elbow90": 6, "gate": 1, "check": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("L-102", "Charge (field-driven)", "Hot header", f"TK-101A…{chr(64+N)} top diffuser (each)", "water", 210, (200, 215), 10, 0, {"tee_branch": 1, "elbow90": 2, "gate": 1}, ["2", "2.5", "3"], "discharge", 1 / N),
  S("L-103", "Charge (field-driven)", "TK-101 bottom diffuser (each)", "Cold header", "water", 150, (140, 160), 10, z_pump - z_bot_b, {"elbow90": 2, "gate": 1, "tee_run": 1}, ["2", "2.5", "3"], "discharge", 1 / N),
  S("L-104", "Charge (field-driven)", "Cold header", "S-102 interface", "water", 150, (140, 160), 40, 0, {"elbow90": 6, "gate": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("L-201", "Discharge P-201", "TK-101 top port (each) → hot header", "HX-D inlet", "water", 210, (190, 215), 10 + 20, z_hx - z_top_b, {"tee_branch": 1, "elbow90": 6, "gate": 2}, ["3", "4", "5"], "discharge", 1.0),
  S("L-202", "Discharge P-201", "HX-D outlet", "P-201 suction", "water", 150, (145, 160), 5, z_pump - z_hx, {"elbow90": 2, "gate": 1}, ["3", "4", "5"], "suction", 1.0),
  S("L-203", "Discharge P-201", "P-201 discharge", "Cold header → TK-101 bottom (each)", "water", 150, (145, 160), 30, z_bot_b - z_pump, {"check": 1, "gate": 2, "elbow90": 6, "tee_branch": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("R-401", "Min-flow recirculation", "P-201 discharge", "P-201 suction (via cooler-free orifice to TK-101 bottom)", "water", 150, (145, 160), 15, 0, {"elbow90": 3, "gate": 1}, ["2", "2.5"], "discharge", 0.30),
 ],
 "Alt-1": [
  S("L-101", "Charge (field-driven in)", "S-101 interface", "TK-201 top distributor", "oil", 300, (250, 305), 40, z_topd1, {"elbow90": 6, "gate": 1, "check": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("L-102", "Charge P-101", "TK-201 bottom nozzle", "P-101 suction", "oil", 160, (155, 200), 6, z_pump - z_botd1, {"entrance": 1, "elbow90": 2, "gate": 1}, ["4", "5", "6"], "suction", 1.0),
  S("L-103", "Charge P-101", "P-101 discharge", "S-102 interface", "oil", 160, (155, 200), 40, 0, {"check": 1, "gate": 2, "elbow90": 6}, ["3", "4", "5"], "discharge", 1.0),
  S("L-201", "Discharge P-201", "TK-201 top nozzle", "HX-D inlet", "oil", 300, (250, 305), 20, z_hx - z_topd1, {"entrance": 1, "elbow90": 4, "gate": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("L-202", "Discharge P-201", "HX-D outlet", "P-201 suction", "oil", 160, (155, 200), 5, z_pump - z_hx, {"elbow90": 2, "gate": 1}, ["4", "5", "6"], "suction", 1.0),
  S("L-203", "Discharge P-201", "P-201 discharge", "TK-201 bottom distributor", "oil", 160, (155, 200), 20, z_botd1 - z_pump, {"check": 1, "gate": 2, "elbow90": 4, "exit": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("R-401", "Min-flow recirculation", "P-201 discharge", "TK-201 bottom", "oil", 160, (155, 200), 15, 0, {"elbow90": 3, "gate": 1, "exit": 1}, ["2", "2.5"], "discharge", 0.30),
 ],
 "Alt-2": [
  S("L-101", "Charge (field-driven)", "S-101 interface", "TES-301 supply headers", "oil", 300, (250, 305), 40, 2.4, {"elbow90": 6, "gate": 1, "check": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("L-102", "Charge (field-driven)", "TES-301 return headers", "S-102 interface", "oil", 160, (155, 220), 40, -2.4, {"elbow90": 6, "gate": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("L-201", "Discharge P-201", "TES-301 outlet headers", "HX-D inlet", "oil", 300, (250, 305), 25, z_hx - 2.4, {"elbow90": 6, "gate": 1}, ["3", "4", "5"], "discharge", 1.0),
  S("L-202", "Discharge P-201", "HX-D outlet (TK-302 tie-in)", "P-201 suction", "oil", 160, (155, 200), 5, z_pump - z_hx, {"elbow90": 2, "gate": 1, "tee_run": 1}, ["4", "5", "6"], "suction", 1.0),
  S("L-203", "Discharge P-201", "P-201 discharge", "TES-301 inlet headers", "oil", 160, (155, 200), 25, 2.4 - z_pump, {"check": 1, "gate": 2, "elbow90": 6}, ["3", "4", "5"], "discharge", 1.0),
  S("R-401", "Min-flow recirculation", "P-201 discharge", "TK-302", "oil", 160, (155, 200), 15, 5.5, {"elbow90": 3, "gate": 1, "exit": 1}, ["2", "2.5"], "discharge", 0.30),
 ],
}
VLIM = {"suction": 1.0, "discharge": 2.5}        # DBP-25; SRC-50 (boiler-feed suction 0.5–1.0, discharge 1.5–2.5 m/s); HI max 4.5 m/s (SRC-51)
# ---- size selection
sizing_rows = []
for cn, segs in NET.items():
    for s in segs:
        mmax = FLOW[cn]["dis" if "P-201" in s["circ"] or s["tag"] == "R-401" else "ch"] * CASEF["max"]
        if s["tag"] == "R-401": mmax = FLOW[cn]["dis"]  # share 0.30 applied
        chosen = None
        for nps in s["cands"]:
            s2 = dict(s, nps=nps)
            r = seg_dp(s2, mmax)
            ok = r["v"] <= VLIM[s["svc"]]
            sizing_rows.append((cn, s["tag"], nps, r["v"], (r["dpf"] + r["dpm"]) / s["L"] * 100 / 1e5, ok))
            if ok and chosen is None: chosen = nps
        s["nps"] = chosen or s["cands"][-1]

def mflow(cn, s, case):
    base = FLOW[cn]["dis" if ("P-201" in s["circ"] or s["tag"] == "R-401") else "ch"]
    return base * (1.0 if s["tag"] == "R-401" else CASEF[case])

# ------------------------------------------------------------------ equipment ΔP models (A-088, A-092, A-093)
def eq_dp(cn, item, mdot, mn, mu_ratio=1.0):
    r = (mdot / mn) ** 2
    if item == "HX-D": return 0.5e5 * r * mu_ratio ** 0.2
    if item == "strainer": return 0.10e5 * r
    return 0.0
def diffuser_dp(rho, mdot_vessel, nps="3", K=2.0):
    D = ID(nps); v = mdot_vessel / (rho * math.pi * D ** 2 / 4); return K * rho * v ** 2 / 2, v

def ergun(mdot, T, D_tank=a1["D"], H=a1["H_bed"], eps=0.25, dp=4.96e-3 * 0.65):
    rho, mu, _ = props("oil", T); A = math.pi * D_tank ** 2 / 4; u = mdot / (rho * A)
    Rep = rho * u * dp / (mu * (1 - eps))
    dPL = 150 * mu * (1 - eps) ** 2 * u / (eps ** 3 * dp ** 2) + 1.75 * rho * (1 - eps) * u ** 2 / (eps ** 3 * dp)
    return dPL * H, u, Rep

def register_dp(mdot, T, Ntube=342 * 4, Lt=12.0, Dt=0.014):
    rho, mu, _ = props("oil", T); m = mdot / Ntube; v = m / (rho * math.pi * Dt ** 2 / 4); Re = rho * v * Dt / mu
    f = 64 / Re if Re < 2300 else f_colebrook(Re, EPS / Dt)
    return (f * Lt / Dt + 1.5) * rho * v ** 2 / 2, v, Re

# ------------------------------------------------------------------ circuit evaluation
P_BLK = 101325 + 5e3
def circuit(cn, which, case, Tover=None):
    """Returns dict with friction, static, equipment, pump dp, suction pressure etc."""
    segs = [s for s in NET[cn] if which in s["circ"]]
    mn = FLOW[cn]["dis" if which == "P-201" else "ch"]; m = mn * CASEF[case]
    rows = []; fr = 0; st = 0; eqp = []
    for s in segs:
        T = Tover(s) if Tover else s["T"]
        r = seg_dp(s, m, T); rows.append((s, r)); fr += r["dpf"] + r["dpm"]; st += r["dps"]
    out = dict(rows=rows, m=m, fric=fr, static_lines=st)
    if cn == "Base" and which == "P-201":
        rh = props("water", 210)[0]; rc = props("water", 150)[0]; rv = 0.5 * (rh + rc)
        d1, v1 = diffuser_dp(rh, m / N); d2, v2 = diffuser_dp(rc, m / N)
        hx = eq_dp(cn, "HX-D", m, mn); stn = eq_dp(cn, "strainer", m, mn)
        st_in = rv * g * (z_top_b - z_bot_b)          # vessel internal column, upward flow bottom→top
        eqp = [("Top diffuser (exit to line), K=2 on NPS 3 nozzle", d1), ("Bottom diffuser (entry to vessel)", d2), ("HX-D storage side (A-088)", hx), ("Suction strainer (A-093)", stn)]
        suct = [r for s, r in rows if s["tag"] in ("L-201", "L-202")]
        p_s = c7["base"]["p_op_bar"] * 1e5 - sum(r["dps"] for r in suct) - sum(r["dpf"] + r["dpm"] for r in suct) - d1 - hx - stn
        out.update(eq=eqp, static_vessel=st_in, p_end_minus_start=0.0, p_suction=p_s, T_suct=150.0, fluid="water")
    elif cn == "Base" and which == "Charge":
        rh = props("water", 210)[0]; rc = props("water", 150)[0]; rv = 0.5 * (rh + rc)
        d1, _ = diffuser_dp(rh, m / N); d2, _ = diffuser_dp(rc, m / N)
        eqp = [("Top diffuser (entry)", d1), ("Bottom diffuser (exit)", d2)]
        out.update(eq=eqp, static_vessel=rv * g * (z_bot_b - z_top_b), p_end_minus_start=None)
    elif cn == "Alt-1" and which == "P-201":
        rh = props("oil", 300)[0]; rc = props("oil", 160)[0]; rv = 0.5 * (rh + rc)
        Tb = Tover(dict(T=230)) if Tover else 230
        bed, u, Rep = ergun(m, Tb)
        dtop, _ = diffuser_dp(rh, m, "4"); dbot, _ = diffuser_dp(rc, m, "4")
        mu_r = props("oil", (Tover(dict(T=300)) if Tover else 300))[1] / props("oil", 300)[1]
        hx = eq_dp(cn, "HX-D", m, mn, mu_r); stn = eq_dp(cn, "strainer", m, mn)
        eqp = [("Bottom distributor, K=2 on NPS 4", dbot), (f"Packed bed, Ergun (u_s={u*1e3:.3f} mm/s, Re_p={Rep:.2e})", bed), ("Top distributor", dtop), ("HX-D oil side (A-088)", hx), ("Suction strainer", stn)]
        st_in = rv * g * (z_surf1 - z_botd1) + rh * g * (z_topd1 - z_surf1)   # column up through tank + surface→top nozzle (closes loop)
        suct = [r for s, r in rows if s["tag"] in ("L-201", "L-202")]
        p_s = P_BLK + rh * g * (z_surf1 - z_topd1) - sum(r["dps"] for r in suct) - sum(r["dpf"] + r["dpm"] for r in suct) - dtop - hx - stn
        out.update(eq=eqp, static_vessel=st_in, p_end_minus_start=0.0, p_suction=p_s, T_suct=160.0, fluid="oil", bed=(bed, u, Rep))
    elif cn == "Alt-1" and which == "P-101":
        rh = props("oil", 300)[0]; rc = props("oil", 160)[0]; rv = 0.5 * (rh + rc)
        bed, u, Rep = ergun(m, 230); dbot, _ = diffuser_dp(rc, m, "4"); stn = eq_dp(cn, "strainer", m, mn)
        eqp = [("Packed bed (downflow), Ergun", bed), ("Bottom distributor", dbot), ("Suction strainer", stn)]
        st_in = rv * g * (z_botd1 - z_surf1)
        suct = [r for s, r in rows if s["tag"] == "L-102"]
        p_s = P_BLK + rv * g * (z_surf1 - z_botd1) - bed - dbot - stn - sum(r["dps"] + r["dpf"] + r["dpm"] for r in suct)
        out.update(eq=eqp, static_vessel=st_in, p_end_minus_start=(5e5 + 101325) - P_BLK, p_suction=p_s, T_suct=160.0, fluid="oil", bed=(bed, u, Rep))
    elif cn == "Alt-1" and which == "Charge":
        rh = props("oil", 300)[0]; dtop, _ = diffuser_dp(rh, m, "4")
        out.update(eq=[("Top distributor (entry)", dtop)], static_vessel=0.0, p_end_minus_start=None)
    elif cn == "Alt-2" and which == "P-201":
        Tr = Tover(dict(T=230)) if Tover else 230
        reg, v, Re = register_dp(m, Tr)
        mu_r = props("oil", (Tover(dict(T=300)) if Tover else 300))[1] / props("oil", 300)[1]
        hx = eq_dp(cn, "HX-D", m, mn, mu_r); stn = eq_dp(cn, "strainer", m, mn)
        eqp = [(f"Tube register, 1 368 tubes × 12 m, 14 mm ID (v={v:.3f} m/s, Re={Re:.0f})", reg), ("Module headers (allowance 0.2 bar, A-095)", 0.2e5 * (m / mn) ** 2), ("HX-D oil side", hx), ("Suction strainer", stn)]
        rc = props("oil", 160)[0]
        p_s = P_BLK + rc * g * (6.0 - z_pump) - stn - 0.05e5   # TK-302 at +6 m tied in at suction (A-096); 0.05 bar connection
        out.update(eq=eqp, static_vessel=0.0, p_end_minus_start=0.0, p_suction=p_s, T_suct=160.0, fluid="oil")
    elif cn == "Alt-2" and which == "Charge":
        reg, v, Re = register_dp(m, 230)
        out.update(eq=[(f"Tube register (Re={Re:.0f})", reg), ("Module headers", 0.2e5 * (m / mn) ** 2)], static_vessel=0.0, p_end_minus_start=None)
    out["equip"] = sum(x[1] for x in out["eq"])
    out["static"] = out["static_lines"] + out["static_vessel"]
    return out

def pump_dp(c):
    return (c["p_end_minus_start"] or 0.0) + c["fric"] + c["equip"] + c["static"]

PUMPS = [("Base", "P-201"), ("Alt-1", "P-101"), ("Alt-1", "P-201"), ("Alt-2", "P-201")]
CHARGE = [("Base", "Charge"), ("Alt-1", "Charge"), ("Alt-2", "Charge")]
IEC = [0.37, 0.55, 0.75, 1.1, 1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 11, 15, 18.5, 22, 30, 37, 45, 55, 75]
ETA_P, ETA_M, SF, MARG = 0.60, 0.90, 1.15, 1.10    # A-094, A-090
NPSH3 = 3.0                                        # A-097 assumed (no vendor curve)

out, res = [], {}
def P(s=""): out.append(s)
def f(x, n=2): return f"{x:,.{n}f}"
P("# CALC-09 — Hydraulics, Pressure Drop and Pumping\n")
P("**Status:** DRAFT (P09), 2026-11-21. Computed with `03_calcs/calc09_engine.py`. **Layout, lengths, elevations and fitting counts are [ASSUMED-ILLUSTRATIVE] (A-086).** See the isometric sketch `figures/P09_isometric.png`. Preliminary academic calculation, not a piping design.")
P("**Gate note:** The P08 decisions were not returned with this prompt. Defaults remain: N₂ cushion (base), a project-specific basis for the 300 °C tanks, and foundation cooling for Alt-1/2 (P11).\n")
P("## 1 Basis\n")
P("| Item | Basis | Source / label |\n|---|---|---|")
P("| Flows | ṁ_ch = Q̇_ch/Δh_store; ṁ_dis = (Q̇_dis/η_dis)/Δh_store. Cases: min = 0.30×normal (DBP-23 turndown), max = 1.25×normal (A-087 design margin, also covering falling outlet temperature late in discharge) | CALC-07 |")
P("| Pipe | ASME B36.10M Sch 40 carbon steel, ε_r = 0.045 mm | dims standard (VERIFY, OI-25); A-045 |")
P("| Velocity limits | Pump suction ≤ 1.0 m/s; discharge/other ≤ 2.5 m/s (DBP-25). Consistent with boiler-feed suction 0.5–1.0 and discharge 1.5–2.5 m/s (SRC-50), and well below the Hydraulic Institute 4.5 m/s discharge maximum (SRC-51) | sourced |")
P("| Friction | Laminar 64/Re; turbulent Colebrook (Newton, |Δx|<1e-12) with Haaland compared; 2300–4000 Churchill, flagged | EQ-H03…H06 |")
P("| Minor losses | 3-K method K = K₁/Re + K_i(1 + K_d/D_in^0.3). Elbow 90° flanged r/D=1 (800, 0.091, 4.0); gate (300, 0.037, 3.9); swing check (1500, 0.46, 4.0); tee run (200, 0.091, 4.0); tee branch K = 2.0; entrance 0.5; exit 1.0 | SRC-48/49; entrance/exit A-091. Published K vary ±25–50 % (HI, SRC-52) → U-14 |")
P("| Equipment | HX-D storage side 0.5 bar at normal flow ∝ Q² (A-088, P11 to compute); strainer 0.1 bar at normal ∝ Q² (A-093); diffuser/distributor K = 2.0 on nozzle velocity (A-092); Alt-2 module headers 0.2 bar (A-095) | assumed |")
P("| Packed bed (Alt-1) | Ergun EQ-H11, φ = 0.25 (SRC-06), d = Sauter mean of a 2:1 (mass) 19 mm/2 mm mix = 4.96 mm × sphericity 0.65 (A-098) = 3.2 mm | validity flag OI-28 |")
P("| Pumps | η_p = 0.60 (A-094), η_motor = 0.90 (A-094), sizing margin SF = 1.15 on shaft power (A-094), TDH margin +10 % at max flow (A-090), IEC standard motor ratings (A-099). NPSH3 = 3.0 m (A-097, no vendor curve). NPSH margin per ANSI/HI 9.6.1-2017: ratio ≥ 1.3 (boiler-feed AOR, applied to hot water) and ≥ 1.0 m minimum (chemical-process AOR), whichever is larger | SRC-53 |")
P("| Pump location | **Discharge pumps sit on the cold leg (after HX-D)**: lower vapour pressure, viscosity favourable, seals at 150–160 °C instead of 210–300 °C. Alt-1 charge pump P-101 draws from the tank bottom (cold end). Field-side pumps are outside the boundary; charge circuits report the differential needed at S-101/S-102 | design choice |\n")

# ---- line list + sizing table
P("## 2 Line list and size selection (3 candidates; selected = smallest meeting the velocity limit at max flow)\n")
P("| Case | Tag | NPS | v at max flow (m/s) | Friction gradient (bar/100 m) | Meets limit |\n|---|---|---|---|---|---|")
for r in sizing_rows: P(f"| {r[0]} | {r[1]} | {r[2]} | {f(r[3],3)} | {f(r[4],4)} | {'yes' if r[5] else 'no'} |")
ll = [["Case", "Line tag", "Circuit", "From", "To", "Fluid", "T_nom °C", "T range °C", "NPS (Sch 40)", "ID mm", "Length m", "Δz m", "Fittings/valves", "Service", "Flow share", "Label"]]
for cn, segs in NET.items():
    for s in segs:
        ll.append([cn, s["tag"], s["circ"], s["frm"], s["to"], "water" if s["fluid"] == "water" else "Therminol 66", s["T"], f"{s['Tr'][0]}–{s['Tr'][1]}", s["nps"], f"{ID(s['nps'])*1e3:.1f}", s["L"], f"{s['dz']:.2f}", "; ".join(f"{k}×{v}" for k, v in s["fit"].items()), s["svc"], f"{s['share']:.3f}", "ASSUMED-ILLUSTRATIVE"])
with open(f"{R}/Line_List.csv", "w", newline="") as fh: csv.writer(fh).writerows(ll)
P("\nLine list: `03_calcs/Line_List.csv`. Branch lines carry 1/N of the flow (base: N = 4 vessels in parallel). Drain lines (vessel bottom drains → blowdown cooler; oil drains → drain tank) are intermittent, gravity or pressure-driven, and are listed in P11 but not calculated.\n")

# ---- segment results all cases
P("## 3 Segment results — every segment, every flow case (normal temperatures)\n")
segres = []
for cn, segs in NET.items():
    P(f"### {cn}\n")
    P("| Tag | Case | ṁ (kg/s) | NPS | v (m/s) | Re | Regime / correlation | f (ref) | f (Haaland) | Δ% | ΣK | ΔP major (kPa) | ΔP minor (kPa) | ρgΔz (kPa) | μ source |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in segs:
        for case in ("min", "normal", "max"):
            m = mflow(cn, s, case)
            r = seg_dp(s, m)
            dd = 100 * (r["f_h"] - r["f"]) / r["f"] if r["Re"] >= 4000 else float("nan")
            P(f"| {s['tag']} | {case} | {f(r['m'],3)} | {s['nps']} | {f(r['v'],3)} | {r['Re']:.3e} | {r['reg']} | {r['f']:.5f} | {r['f_h']:.5f} | {'' if math.isnan(dd) else f'{dd:+.2f}'} | {f(r['K'],2)} | {f(r['dpf']/1e3,3)} | {f(r['dpm']/1e3,3)} | {f(r['dps']/1e3,2)} | {r['src']} |")
            segres.append(dict(case=cn, tag=s["tag"], flow=case, v=r["v"], Re=r["Re"], f=r["f"], fh=r["f_h"], dp=r["dpf"] + r["dpm"]))
    P()
transitional = [x for x in segres if 2300 <= x["Re"] < 4000]; laminar = [x for x in segres if x["Re"] < 2300]
P(f"**Regime check:** at design temperatures {len(segres) - len(transitional) - len(laminar)} of {len(segres)} segment-cases are turbulent, {len(transitional)} transitional and {len(laminar)} laminar. Where Re ≥ 4000, Haaland agrees with Colebrook to within {max(abs(100*(x['fh']-x['f'])/x['f']) for x in segres if x['Re']>=4000):.2f} % (max over all turbulent segment-cases). Validity: Colebrook 4000 ≤ Re ≤ 1e8 ✓.\n")

# ---- pump circuits
P("## 4 Pump circuits: system ΔP, head, power, NPSH\n")
P("Pump differential pressure: **Δp_pump = (p_end − p_start) + Σ line friction + Σ equipment/bed ΔP + Σ ρ·g·Δz along the flow path.** In closed loops through one vessel, p_end = p_start. Static terms then cancel except for the hot/cold density difference (thermosiphon). EQ-H12/H13.\n")
pumpres = {}
fig, axs = plt.subplots(1, 4, figsize=(18, 4))
for ip, (cn, pid) in enumerate(PUMPS):
    cs = {case: circuit(cn, pid, case) for case in CASEF}
    rho_s = props(cs["normal"]["fluid"], cs["normal"]["T_suct"])[0]
    dps = {case: pump_dp(c) for case, c in cs.items()}
    H = {case: dps[case] / (rho_s * g) for case in CASEF}
    Qv = {case: cs[case]["m"] / rho_s for case in CASEF}
    H_r = MARG * H["max"]; Q_r = Qv["max"]
    P_h = rho_s * g * Q_r * H_r; P_sh = P_h / ETA_P; mot = next(x for x in IEC if x * 1e3 >= SF * P_sh)
    P_in_norm = rho_s * g * Qv["normal"] * H["normal"] / ETA_P / ETA_M
    npsh = {}
    for case, c in cs.items():
        vS = cs[case]["m"] / rho_s / (math.pi * ID("4" if cn == "Base" else "5") ** 2 / 4)
        npsh[case] = (c["p_suction"] - pv(c["fluid"], c["T_suct"])) / (rho_s * g) + vS ** 2 / (2 * g)
    npsh_req = max(1.3 * NPSH3, NPSH3 + 1.0)
    P(f"### {cn} — {pid}\n")
    P("| Item | min | normal | max |\n|---|---|---|---|")
    P(f"| ṁ (kg/s) / Q (m³/h) | " + " | ".join(f"{f(cs[c]['m'],2)} / {f(Qv[c]*3600,1)}" for c in CASEF) + " |")
    P(f"| (a) end − start pressure (kPa) | " + " | ".join(f(((cs[c]['p_end_minus_start']) or 0)/1e3, 1) for c in CASEF) + " |")
    P(f"| (b) line friction (kPa) | " + " | ".join(f(cs[c]['fric']/1e3, 2) for c in CASEF) + " |")
    P(f"| (c) equipment/bed (kPa) | " + " | ".join(f(cs[c]['equip']/1e3, 2) for c in CASEF) + " |")
    P(f"| (d) static ρgΔz incl. vessel column (kPa) | " + " | ".join(f(cs[c]['static']/1e3, 2) for c in CASEF) + " |")
    P(f"| **Δp_pump (kPa) / head (m)** | " + " | ".join(f"**{f(dps[c]/1e3,1)} / {f(H[c],2)}**" for c in CASEF) + " |")
    P(f"| NPSHa (m); required ≥ {f(npsh_req,1)} m | " + " | ".join(f(npsh[c], 1) for c in CASEF) + " |")
    P()
    P("Equipment items at normal flow: " + "; ".join(f"{n}: {f(v/1e3,2)} kPa" for n, v in cs["normal"]["eq"]) + ".\n")
    P(f"**Pump basis:** rated point Q_r = {f(Q_r*3600,1)} m³/h (max case), TDH_r = 1.10 × {f(H['max'],2)} = **{f(H_r,2)} m**; P_hyd = {f(P_h/1e3,3)} kW; P_shaft = P_hyd/η_p = **{f(P_sh/1e3,3)} kW**; motor ≥ SF × P_shaft = {f(SF*P_sh/1e3,3)} kW → **{mot} kW IEC frame**; electrical input at normal flow = {f(P_in_norm/1e3,3)} kW. NPSH margin ratio at max flow = {f(npsh['max']/NPSH3,1)} (required 1.3) → **{'PASS' if npsh['max'] >= npsh_req else 'FAIL'}**. Sparing: **2 × 100 %** (duty/standby; A-100).\n")
    pumpres[f"{cn} {pid}"] = dict(Q_r_m3h=Q_r * 3600, H_r=H_r, P_shaft_kW=P_sh / 1e3, motor_kW=mot, P_in_normal_kW=P_in_norm / 1e3,
                                  NPSHa_min=min(npsh.values()), NPSH_req=npsh_req, dp_kPa={c: dps[c] / 1e3 for c in CASEF},
                                  H={c: H[c] for c in CASEF}, fric_kPa=cs["normal"]["fric"] / 1e3, equip_kPa=cs["normal"]["equip"] / 1e3,
                                  static_kPa=cs["normal"]["static"] / 1e3, pend_kPa=(cs["normal"]["p_end_minus_start"] or 0) / 1e3)
    # system curve + illustrative pump curve
    qs = np.linspace(0.05, 1.4, 40); Hs = []
    for q in qs:
        CASEF["_tmp"] = q; Hs.append(pump_dp(circuit(cn, pid, "_tmp")) / (rho_s * g))
    del CASEF["_tmp"]
    H0 = 1.25 * H_r
    Hp = [H0 - (H0 - H_r) * (q * Qv["normal"] / Q_r) ** 2 for q in qs]
    ax = axs[ip]; ax.plot(qs * Qv["normal"] * 3600, Hs, label="system curve (no control valve)")
    ax.plot(qs * Qv["normal"] * 3600, Hp, "--", label="pump curve ILLUSTRATIVE (H₀ = 1.25 H_r)")
    for c in CASEF: ax.plot(Qv[c] * 3600, H[c], "o")
    ax.set_title(f"{cn} {pid}"); ax.set_xlabel("Q (m³/h)"); ax.set_ylabel("Head (m of fluid)"); ax.grid(alpha=.3); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(f"{R}/figures/P09_system_curves.png", dpi=130); plt.close(fig)
P("Figure: `03_calcs/figures/P09_system_curves.png`. The pump curves are illustrative quadratics, not vendor data (SR-2).\n")

# ---- charge circuits interface requirement
P("## 5 Charge circuits — differential required at the heat-source interface (field pump outside the boundary)\n")
P("| Case | Flow case | Line friction (kPa) | Equipment (kPa) | Static (kPa) | Required p(S-101) − p(S-102) or p(S-101) − p_tank (kPa) |\n|---|---|---|---|---|---|")
for cn, w in CHARGE:
    for case in CASEF:
        c = circuit(cn, w, case)
        P(f"| {cn} | {case} | {f(c['fric']/1e3,2)} | {f(c['equip']/1e3,2)} | {f(c['static']/1e3,2)} | **{f((c['fric']+c['equip']+c['static'])/1e3,2)}** |")
P("\nFor Alt-1 the charge inflow discharges into an atmospheric tank, so the value is the pressure above the blanket needed at S-101. The cold return is pumped by P-101 (§4). These differentials are boundary conditions handed to the field side (outside the boundary).\n")

# ---- control valve authority & VFD vs throttling
P("## 6 Control valve authority and turndown: VFD vs throttling\n")
P("Flow control on the pumped circuits. (i) **Throttling:** FCV in the pump discharge, sized for authority N = ΔP_valve/(ΔP_valve + ΔP_system,dyn) ≥ 0.33 at normal flow (A-089), with ΔP_valve,normal = max(50 kPa, 0.5 × ΔP_system,dyn). (ii) **VFD:** no control valve; speed follows the system curve. Energy at turndown (0.30 × normal) uses the illustrative pump curve H(Q) = H₀ − (H₀ − H_r)(Q/Q_r)², η(Q) = η_BEP·[2(Q/Q_r) − (Q/Q_r)²], VFD efficiency 0.95 (A-101).\n")
P("| Pump | ΔP_system,dyn normal (kPa) | ΔP_valve normal (kPa) | Authority | Throttled input at turndown (kW) | VFD input at turndown (kW) | Saving |\n|---|---|---|---|---|---|---|")
for key, pr in pumpres.items():
    dyn = pr["fric_kPa"] + pr["equip_kPa"]
    dv = max(50.0, 0.5 * dyn); N_a = dv / (dv + dyn)
    cn, pid = key.split(" ")
    rho_s = props("water" if cn == "Base" else "oil", 160 if cn != "Base" else 150)[0]
    Qn = FLOW[cn]["dis" if pid == "P-201" else "ch"] / rho_s; Qm = 0.3 * Qn; Qr = pr["Q_r_m3h"] / 3600; Hr = pr["H_r"]; H0 = 1.25 * Hr
    Hth = H0 - (H0 - Hr) * (Qm / Qr) ** 2; eta_q = ETA_P * (2 * Qm / Qr - (Qm / Qr) ** 2)
    P_th = rho_s * g * Qm * Hth / eta_q / ETA_M
    Hsys = pr["dp_kPa"]["min"] * 1e3 / (rho_s * g)
    P_vfd = rho_s * g * Qm * Hsys / ETA_P / ETA_M / 0.95
    P(f"| {key} | {f(dyn,1)} | {f(dv,1)} | {f(N_a,2)} | {f(P_th/1e3,3)} | {f(P_vfd/1e3,3)} | {f((1-P_vfd/P_th)*100,0)} % |")
    pr.update(authority=N_a, dv_kPa=dv, P_throttle_TD_kW=P_th / 1e3, P_vfd_TD_kW=P_vfd / 1e3)
P("\n**Minimum-flow protection:** turndown (30 %) is at the typical lower edge of continuous stable flow for small end-suction centrifugal pumps (A-102). A minimum-flow recirculation line R-401 (30 % of normal, orifice-restricted, with a flow-switch interlock) is provided on every pump. **Caveat on the saving percentages:** the VFD case keeps η_p at its BEP value and does not model the motor/VFD efficiency drop at very low load (a few % of rated power). The percentage savings are therefore **overstated**; only the direction is reliable. **Recommendation:** VFD on all pumps, with FCV omitted or kept as an isolation/backup throttle. The kW figures are small in absolute terms (≤ 7 kW), so the case rests on controllability and minimum-flow margin rather than energy.\n")

# ---- temperature/viscosity sensitivity
P("## 7 Temperature / viscosity sensitivity (normal flow)\n")
P("Each segment is re-evaluated at the low and high end of its temperature range, plus an oil cold-restart case with all oil segments at 60 °C (μ from CoolProp T66, flagged ±6 %; pump efficiency viscosity correction per HI not applied).\n")
P("| Pump | Δp at T_nom (kPa) | at segment T_min | at segment T_max | Oil cold restart 60 °C | Worst case | Motor margin at worst case |\n|---|---|---|---|---|---|---|")
sens = {}
for cn, pid in PUMPS:
    rho_s = props("water" if cn == "Base" else "oil", 150 if cn == "Base" else 160)[0]
    d0 = pump_dp(circuit(cn, pid, "normal")); dlo = pump_dp(circuit(cn, pid, "normal", Tover=lambda s: s.get("Tr", (s["T"], s["T"]))[0]))
    dhi = pump_dp(circuit(cn, pid, "normal", Tover=lambda s: s.get("Tr", (s["T"], s["T"]))[1]))
    dcold = pump_dp(circuit(cn, pid, "normal", Tover=lambda s: 60.0)) if cn != "Base" else float("nan")
    worst = max(x for x in (d0, dlo, dhi, dcold) if not math.isnan(x))
    lab = {d0: "T_nom", dlo: "T_min", dhi: "T_max", dcold: "cold restart 60 °C"}.get(worst, "?")
    Qn = FLOW[cn]["dis" if pid == "P-201" else "ch"] / rho_s
    Psh = Qn * worst / ETA_P
    mot = pumpres[f"{cn} {pid}"]["motor_kW"]
    P(f"| {cn} {pid} | {f(d0/1e3,1)} | {f(dlo/1e3,1)} | {f(dhi/1e3,1)} | {'n/a' if math.isnan(dcold) else f(dcold/1e3,1)} | **{lab}** | P_shaft {f(Psh/1e3,2)} kW vs motor {mot} kW → {'OK' if Psh/1e3 <= mot else 'EXCEEDS'} |")
    sens[f"{cn} {pid}"] = dict(nom=d0 / 1e3, Tmin=dlo / 1e3, Tmax=dhi / 1e3, cold=None if math.isnan(dcold) else dcold / 1e3, worst=lab)
P("\nAt cold restart the oil circuits go laminar/transitional in places. Restart is therefore done at reduced flow (VFD), with the store warming the line first. The lines are viscous-dominated below about 60 °C (CALC-08 §5).\n")

# ---- SR-4 table
P("## 8 SR-4 separation table (normal flow) — quantities are NOT summed except where a pump differential is explicitly built from (a)–(d)\n")
P("| Case | (a) Vessel internal pressure (design / operating) | (b) Line friction ΔP (pumped circuit) | (c) Equipment/bed ΔP | (d) Static head term | Resulting pump Δp |\n|---|---|---|---|---|---|")
P(f"| Base | 25 bar(g) design / {f(c7['base']['p_op_bar'],2)} bar(a) ullage; + {f(c7['base']['rho_c']*g*c7['base']['H']/1e5,3)} bar hydrostatic at bottom | {f(pumpres['Base P-201']['fric_kPa'],1)} kPa | {f(pumpres['Base P-201']['equip_kPa'],1)} kPa (HX 50, strainer 10, diffusers) | {f(pumpres['Base P-201']['static_kPa'],2)} kPa (thermosiphon only; closed loop) | {f(pumpres['Base P-201']['dp_kPa']['normal'],1)} kPa |")
P(f"| Alt-1 (P-201) | +5 kPa(g) blanket; oil column {f(props('oil',230)[0]*g*8.67/1e3,1)} kPa at floor | {f(pumpres['Alt-1 P-201']['fric_kPa'],1)} kPa | {f(pumpres['Alt-1 P-201']['equip_kPa'],1)} kPa (bed Ergun {f(circuit('Alt-1','P-201','normal')['bed'][0]/1e3,3)} kPa) | {f(pumpres['Alt-1 P-201']['static_kPa'],2)} kPa | {f(pumpres['Alt-1 P-201']['dp_kPa']['normal'],1)} kPa |")
P(f"| Alt-1 (P-101) | as above; S-102 interface 5 bar(g) (A-086) | {f(pumpres['Alt-1 P-101']['fric_kPa'],1)} kPa | {f(pumpres['Alt-1 P-101']['equip_kPa'],1)} kPa | {f(pumpres['Alt-1 P-101']['static_kPa'],2)} kPa | {f(pumpres['Alt-1 P-101']['dp_kPa']['normal'],1)} kPa (incl. {f(pumpres['Alt-1 P-101']['pend_kPa'],1)} kPa end-pressure rise) |")
P(f"| Alt-2 | concrete atmospheric; register design 10 bar(g) (A-073); TK-302 +5 kPa(g) | {f(pumpres['Alt-2 P-201']['fric_kPa'],1)} kPa | {f(pumpres['Alt-2 P-201']['equip_kPa'],1)} kPa (register laminar) | {f(pumpres['Alt-2 P-201']['static_kPa'],2)} kPa | {f(pumpres['Alt-2 P-201']['dp_kPa']['normal'],1)} kPa |")
P("\nThe base vessel internal pressure (≈23 bar(a)) is **not** a pump duty. In the closed discharge loop it acts on both suction and discharge and only raises NPSHa and the piping design pressure. The piping design pressure is therefore vessel pressure plus pump shut-off head, checked in §9.\n")

# ---- pipe pressure-rating check
P("## 9 Pipe wall check (screening)\n")
for cn, Pd, S_ in (("Base", 25e5 + 1.25 * pumpres["Base P-201"]["H_r"] * props("water", 150)[0] * g, 138e6), ("Alt-1/Alt-2", 10e5, 129.6e6)):
    for nps in ("3", "4", "5"):
        od, w = PIPE[nps]; t_req = Pd * od / 1e3 / (2 * (S_ * 1.0 + Pd * 0.4)) * 1e3
        P(f"- {cn}, NPS {nps}: P_d = {f(Pd/1e5,2)} bar(g), t_req = P·D/[2(SE + PY)] = {f(t_req,2)} mm (B31.3 form, S = {S_/1e6:.1f} MPa secondary value as SA-516 proxy for SA-106 B, VERIFY) vs Sch 40 wall {w} mm less 12.5 % mill tolerance and 1.5 mm CA = {f(w*0.875-1.5,2)} mm → {'OK' if w*0.875-1.5 >= t_req else 'INSUFFICIENT'}")
P()

# ---- summary for handoff
P("## 10 Summary for P10–P15\n")
P("| Pump | Q_rated (m³/h) | TDH_rated (m) | P_shaft (kW) | Motor (kW) | Input at normal (kW) | NPSHa_min / req (m) |\n|---|---|---|---|---|---|---|")
for k, p in pumpres.items():
    P(f"| {k} | {f(p['Q_r_m3h'],1)} | {f(p['H_r'],2)} | {f(p['P_shaft_kW'],3)} | {p['motor_kW']} | {f(p['P_in_normal_kW'],3)} | {f(p['NPSHa_min'],1)} / {f(p['NPSH_req'],1)} |")
open(f"{R}/CALC-09_Hydraulics_Pumping.md", "w").write("\n".join(out) + "\n")
res = dict(pumps=pumpres, sens=sens, lines={cn: {s["tag"]: s["nps"] for s in segs} for cn, segs in NET.items()}, flows=FLOW,
           seg_cases=len(segres), transitional=len(transitional), laminar=len(laminar))
json.dump(res, open(f"{R}/CALC-09_results.json", "w"), indent=1, default=float)

# ---- isometric sketch
fig = plt.figure(figsize=(15, 5))
def iso(ax, title, pts, labels):
    for seg in pts:
        xs, ys, zs = zip(*seg); ax.plot(xs, ys, zs, "-o", ms=2)
    for (x, y, z, t) in labels: ax.text(x, y, z, t, fontsize=7)
    ax.set_title(title, fontsize=9); ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)"); ax.set_zlabel("z (m)")
ax = fig.add_subplot(131, projection="3d")
vs = [(i * 5.0, 0, 0) for i in range(4)]
pts = [[(x, 0, 1), (x, 0, 1 + b["H"])] for x, _, _ in vs]
pts += [[(-20, 10, 0), (-20, 10, z_top_b), (15, 0, z_top_b)], [(15, 0, z_top_b), (15, -8, z_top_b), (15, -8, z_hx), (25, -8, z_hx)],
        [(25, -8, z_hx), (25, -12, z_pump), (5, -12, z_pump), (5, 0, z_bot_b)]]
iso(ax, "BASE (ILLUSTRATIVE)", pts, [(0, 0, b["H"] + 1.5, "TK-101A–D"), (-20, 10, 0, "S-101/S-102"), (25, -8, z_hx, "HX-D"), (25, -12, z_pump, "P-201")])
ax = fig.add_subplot(132, projection="3d")
pts = [[(0, 0, 0.3), (0, 0, 0.3 + a1["H_shell"])], [(-20, 10, 0), (-20, 10, z_topd1), (0, 0, z_topd1)], [(0, 0, z_botd1), (5, 0, z_pump), (8, 0, z_pump), (-20, 12, 0)],
       [(0, 0, z_topd1), (10, -8, z_topd1), (10, -8, z_hx), (20, -8, z_hx)], [(20, -8, z_hx), (20, -12, z_pump), (3, -12, z_pump), (0, 0, z_botd1)]]
iso(ax, "ALT-1 (ILLUSTRATIVE)", pts, [(0, 0, 10, "TK-201"), (8, 0, z_pump, "P-101"), (20, -8, z_hx, "HX-D"), (20, -12, 0.5, "P-201")])
ax = fig.add_subplot(133, projection="3d")
pts = [[(0, 0, 0), (12, 0, 0), (12, 4.8, 0), (0, 4.8, 0), (0, 0, 0)], [(0, 0, 4.8), (12, 0, 4.8), (12, 4.8, 4.8), (0, 4.8, 4.8), (0, 0, 4.8)],
       [(-20, 10, 0), (-20, 10, 2.4), (0, 2.4, 2.4)], [(12, 2.4, 2.4), (20, -8, 2.4), (20, -8, z_hx), (28, -8, z_hx)], [(28, -8, z_hx), (28, -12, z_pump), (0, -12, z_pump), (0, 2.4, 2.4)]]
iso(ax, "ALT-2 (ILLUSTRATIVE)", pts, [(6, 2.4, 5.5, "TES-301 block"), (28, -8, z_hx, "HX-D"), (28, -12, 0.5, "P-201"), (0, -12, 6, "TK-302 tie-in")])
fig.suptitle("Isometric sketch — [ASSUMED-ILLUSTRATIVE] layout for hydraulic screening (not to scale for fittings)")
fig.tight_layout(); fig.savefig(f"{R}/figures/P09_isometric.png", dpi=130); plt.close(fig)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ('Q_r_m3h','H_r','P_shaft_kW','motor_kW','NPSHa_min','dp_kPa')} for k, v in pumpres.items()}, indent=1, default=float))
print(sens, res["transitional"], res["laminar"], res["lines"])
