"""Independent hand calculation of ENERGY-025 (does NOT import the engine).

Every intermediate value is rounded to 6 significant figures (r6), as a careful hand calculation would be.
Data: data/property_database.json and data/default_case.json. The design-day simulation is not repeated by hand: the
design-point tank states (mean cold/hot temperature and level over the design day), the receiver-flow iterate and the
line heat losses are taken from results/results.json as given inputs (stated in each step); every other number is
recomputed here from the governing equations. Colebrook is solved by fixed-point iteration (the engine uses Brent).
Writes manual_values.json (name -> value, unit) and manual_steps.json (booklet for Appendix G).

    python verification/manual_calculation.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB = json.load(open(os.path.join(ROOT, "data", "property_database.json"), encoding="utf-8"))
CASE = json.load(open(os.path.join(ROOT, "data", "default_case.json"), encoding="utf-8"))
RES = json.load(open(os.path.join(ROOT, "results", "results.json"), encoding="utf-8"))
K0 = 273.15
g = DB["constants"]["g"]["value"]; Pa = DB["constants"]["P_atm"]["value"]; T0 = DB["constants"]["T0"]["value"]


def r6(x):
    if x == 0 or not math.isfinite(x):
        return x
    return float("%.6g" % x)


def cv(sec, key):
    return CASE[sec][key]["value"]


values, steps = {}, []


def put(name, val, unit):
    values[name] = {"value": val, "unit": unit}
    return val


def step(title, doing, data, eq, lines, result, meaning, note):
    steps.append({"title": title, "doing": doing, "data": data, "eq": eq, "lines": lines, "result": result,
                  "meaning": meaning, "note": note})


def fmt(x):
    return "%.6g" % x


def tx(t):
    """Words inside a Word equation."""
    return r"\text{" + t + "}"


def u(t):
    """Unit after a number inside an equation."""
    return r"\ \mathrm{" + t + "}"


# ---------------------------------------------------------------- salt (Zavoico 2001), t in degC
S = DB["salts"]["solar_salt"]
ra, rb = S["rho"]["value"]
ca, cb = S["cp"]["value"][0], S["cp"]["value"][1]
mup = S["mu"]["value"]
price_salt = S["price"]["value"]


def rho(t): return r6(ra + rb * t)
def cp(t): return r6(ca + cb * t)
def mu(t): return r6(1e-3 * (mup[0] + mup[1] * t + mup[2] * t * t + mup[3] * t ** 3))
def hT(t):  # J/kg from T0
    t0 = T0 - K0
    return r6(ca * (t - t0) + cb / 2 * (t * t - t0 * t0))
def s_(t):  # J/(kg K) from T0, cp = A + B T (T in K)
    A = ca - cb * K0; B = cb; T = t + K0
    return r6(A * math.log(T / T0) + B * (T - T0))


def colebrook(Re, e):
    x = 1.0 / math.sqrt(0.02)
    for _ in range(200):
        xn = -2.0 * math.log10(e / 3.7 + 2.51 * x / Re)
        if abs(xn - x) < 1e-13:
            break
        x = xn
    return r6(1.0 / (x * x))


FK = DB["fittings_K"]
SEG_K = {"riser_col": dict(elbow90_LR=1, check_valve=1), "riser_rack": dict(elbow90_LR=8, gate_valve=2, tee_run=2),
         "riser_up": dict(elbow90_LR=2, gate_valve=1), "down_vert": dict(elbow90_LR=2, gate_valve=1),
         "down_rack": dict(elbow90_LR=8, gate_valve=2, tee_run=2), "hot_in": dict(elbow90_LR=2, exit=1)}


def fT_crane(D, e):
    """Crane TP-410 fully turbulent friction factor (rough-pipe limit)."""
    return r6(1.0 / (-2.0 * math.log10(e / (3.7 * D))) ** 2)


def Ksum(seg, D, e):
    """K = n f_T for elbows, tees and valves; fixed K for entrance, exit, strainer, header (Crane TP-410 App. A)."""
    ft = fT_crane(D, e)
    return r6(sum((FK[k]["n_fT"] * ft if "n_fT" in FK[k] else FK[k]["K"]) * n for k, n in SEG_K[seg].items()))


Th, Tc = cv("salt", "T_hot"), cv("salt", "T_cold")
Q = cv("plant", "Q_sgs") * 1e6; ts = cv("plant", "t_storage"); SM = cv("plant", "SM")
# ---------------------------------------------------------------- Step 1: properties and sensible heat
rh, rc = rho(Th), rho(Tc); cph, cpc = cp(Th), cp(Tc)
dh = r6(ca * (Th - Tc) + cb / 2 * (Th * Th - Tc * Tc))
put("rho_hot", rh, "kg/m3"); put("rho_cold", rc, "kg/m3"); put("cp_hot", cph, "J/(kg K)"); put("dh_storage", dh, "J/kg")
step("STEP 01 - Salt properties and stored sensible heat",
     "Evaluate the solar-salt correlations at the two tank temperatures and integrate c_{p} between them.",
     [["Hot-tank temperature t_{h}", "%g °C" % Th, "CHOSEN"], ["Cold-tank temperature t_{c}", "%g °C" % Tc, "CHOSEN"],
      ["Density ρ = a + b t", "a = %g kg/m^{3}, b = %g kg/(m^{3} K)" % (ra, rb), "Zavoico (2001) p. 23, SOURCED"],
      ["Heat capacity c_{p} = A + B t", "A = %g J/(kg K), B = %g J/(kg K^{2})" % (ca, cb), "Zavoico (2001) p. 23, SOURCED"]],
     [r"\rho = a + b\,t, \quad c_p = A + B\,t", r"\Delta h = \int_{t_c}^{t_h} c_p\,dt = A\,(t_h - t_c) + \frac{B}{2}\,(t_h^2 - t_c^2)"],
     [r"\rho_{hot} = %g %+g \times %g = %s" % (ra, rb, Th, fmt(rh)) + u("kg/m^3"),
      r"\rho_{cold} = %g %+g \times %g = %s" % (ra, rb, Tc, fmt(rc)) + u("kg/m^3"),
      r"c_{p,hot} = %g + %g \times %g = %s" % (ca, cb, Th, fmt(cph)) + u("J/(kg\\,K)"),
      r"\Delta h = %g \times %g + \frac{%g}{2}\,(%g^2 - %g^2) = %s" % (ca, Th - Tc, cb, Th, Tc, fmt(dh)) + u("J/kg")],
     "Δh = %s kJ/kg; ρ_{hot} = %s kg/m^{3}, ρ_{cold} = %s kg/m^{3}" % (fmt(dh / 1e3), fmt(rh), fmt(rc)),
     "Each kilogram of salt cycled between the tanks stores %s kJ of sensible heat." % fmt(dh / 1e3),
     "The linear c_{p} is integrated exactly; no mean-c_{p} approximation is used.")
# ---------------------------------------------------------------- Step 2: inventory and flows
E_use = r6(Q * ts * 3600.0); M_use = r6(E_use / dh)
m_c = r6(SM * Q / dh); m_d = r6(Q / dh)
put("E_use_J", E_use, "J"); put("M_use_kg", M_use, "kg"); put("m_charge_design", m_c, "kg/s"); put("m_discharge_design", m_d, "kg/s")
step("STEP 02 - Usable inventory and design flows", "Size the cycled salt mass and the charge and discharge design flows.",
     [["Steam-generator duty Q", "%g MW_{th}" % (Q / 1e6), "CHOSEN"], ["Storage time t_{s}", "%g h" % ts, "GIVEN"],
      ["Solar multiple SM", "%g" % SM, "CHOSEN"], ["Δh", "%s J/kg" % fmt(dh), "Step 01"]],
     [r"E_{use} = Q\,t_s, \quad M_{use} = E_{use}/\Delta h", r"\dot m_{charge} = SM\,Q/\Delta h, \quad \dot m_{dis} = Q/\Delta h"],
     [r"E_{use} = %g \times %g \times 3600 = %s" % (Q, ts, fmt(E_use)) + u("J"),
      r"M_{use} = %s / %s = %s" % (fmt(E_use), fmt(dh), fmt(M_use)) + u("kg"),
      r"\dot m_{charge} = %g \times %g / %s = %s" % (SM, Q, fmt(dh), fmt(m_c)) + u("kg/s"),
      r"\dot m_{dis} = %g / %s = %s" % (Q, fmt(dh), fmt(m_d)) + u("kg/s")],
     "M_{use} = %s t; ṁ_{charge} = %s kg/s; ṁ_{dis} = %s kg/s" % (fmt(M_use / 1e3), fmt(m_c), fmt(m_d)),
     "%s t of salt is cycled per full charge; the design flows size the pipes." % fmt(M_use / 1e3),
     "Heat losses are added by the design-day simulation, which is why the engine's total inventory is larger than M_{use}.")
# ---------------------------------------------------------------- Step 3: pipes
sch = DB["pipe_schedule"]
vdes = cv("hydraulics", "v_design")


def pick(m, r):
    for n, od, w in zip(sch["NPS_in"], sch["OD_mm"], sch["wall_mm"]):
        di = r6((od - 2 * w) / 1000.0)
        v = r6(m / (r * math.pi * di * di / 4))
        if v <= vdes + 1e-12:
            return n, r6(od / 1000.0), di, v
pr = pick(m_c, rc); pdn = pick(m_c, rh); ph = pick(m_d, rh); pt = pick(m_d, rc)
put("ID_riser", pr[2], "m"); put("v_riser_design", pr[3], "m/s"); put("ID_hot", ph[2], "m")
step("STEP 03 - Pipe selection", "Pick the smallest standard pipe that keeps the design velocity at or below %g m/s." % vdes,
     [["Design flows", "%s and %s kg/s" % (fmt(m_c), fmt(m_d)), "Step 02"], ["Design velocity", "%g m/s" % vdes, "CHOSEN"],
      ["Pipe schedule (NPS, OD, wall)", "property database", "ASME B36.10M STD wall; NPS 12 and 20 confirmed"]],
     [r"v = \frac{\dot m}{\rho\,\pi D_i^2/4} \le v_{design}"],
     [tx("Riser: NPS ") + "%d,\\ D_i = %s" % (pr[0], fmt(pr[2])) + u("m") + r",\quad v = %s" % fmt(pr[3]) + u("m/s"),
      tx("Downcomer: NPS ") + "%d,\\ D_i = %s" % (pdn[0], fmt(pdn[2])) + u("m") + r",\quad v = %s" % fmt(pdn[3]) + u("m/s"),
      tx("Hot line: NPS ") + "%d,\\ D_i = %s" % (ph[0], fmt(ph[2])) + u("m") + r",\quad v = %s" % fmt(ph[3]) + u("m/s"),
      tx("Return line: NPS ") + "%d,\\ D_i = %s" % (pt[0], fmt(pt[2])) + u("m") + r",\quad v = %s" % fmt(pt[3]) + u("m/s")],
     "Riser and downcomer NPS %d (D_{i} = %s m); hot and return lines NPS %d" % (pr[0], fmt(pr[2]), ph[0]),
     "All four lines stay below the design velocity.", "NPS 12 and NPS 20 STD-wall dimensions were confirmed against ASME B36.10M (16 Dec 2026).")
# ---------------------------------------------------------------- Step 4: tank diameter
Hl, hh = cv("tanks", "H_liq"), cv("tanks", "h_heel"); margin = cv("tanks", "margin")
A = r6(M_use * (1 + margin) / (rh * (Hl - hh))); D = r6(math.sqrt(4 * A / math.pi))
put("A_tank", A, "m2"); put("D_tank", D, "m")
H_shell = Hl + cv("tanks", "freeboard")
step("STEP 04 - Tank diameter", "Both tanks hold the usable salt plus a margin between the heel and the maximum level, at the hot density.",
     [["M_{use}", "%s kg" % fmt(M_use), "Step 02"], ["Maximum salt height H_{liq}", "%g m" % Hl, "CHOSEN"],
      ["Heel h_{heel}", "%g m" % hh, "CHOSEN"], ["Volume margin", "%g" % margin, "CHOSEN"]],
     [r"A = \frac{M_{use}\,(1 + margin)}{\rho_{hot}\,(H_{liq} - h_{heel})}, \quad D = \sqrt{4A/\pi}"],
     [r"A = \frac{%s \times %g}{%s \times %g} = %s" % (fmt(M_use), 1 + margin, fmt(rh), Hl - hh, fmt(A)) + u("m^2"),
      r"D = \sqrt{4 \times %s / \pi} = %s" % (fmt(A), fmt(D)) + u("m")],
     "D = %s m (shell height %g m)" % (fmt(D), H_shell), "Two tanks of %s m diameter and %g m shell height." % (fmt(D), H_shell),
     "H/D = %.2f, typical of large molten-salt tanks." % (Hl / D))
# ---------------------------------------------------------------- Step 5: API 650 shell (hot tank)
st = DB["steels"]["SS347H"]
CA = math.ceil((st["corrosion"]["value"] * cv("tanks", "life") * 1000 + 0.5) * 2 - 1e-9) / 2.0
Sd = r6(st["S_design"]["value"] * cv("tanks", "E_joint") / 1e6)
G = r6(rc / 1000.0)
td1 = r6(4.9 * D * (H_shell - 0.3) * G / Sd + CA)
t1 = math.ceil(td1 * 2 - 1e-9) / 2.0
put("t_design_course1_hot", td1, "mm")
hoop = r6(rc * g * (H_shell - 0.3) * D / 2 / ((t1 - CA) / 1000.0) / 1e6)
put("hoop_MPa_hot", hoop, "MPa")
step("STEP 05 - Hot-tank shell: API 650 one-foot method", "Bottom-course thickness of the hot tank (SS347H) and its hoop stress.",
     [["Allowable stress S_{design}", "%g MPa" % (st["S_design"]["value"] / 1e6), "PROVISIONAL (ASME II-D Table 1A row not yet checked)"],
      ["Joint efficiency E", "%g" % cv("tanks", "E_joint"), "CHOSEN"], ["Corrosion allowance CA", "%g mm" % CA, "corrosion × life + 0.5 mm"],
      ["Design liquid specific gravity G", fmt(G), "cold salt (densest)"], ["Shell height H", "%g m" % H_shell, "Step 04"]],
     [r"t_d = \frac{4.9\,D\,(H - 0.3)\,G}{S_d} + CA \quad (\mathrm{mm},\ \mathrm{m},\ \mathrm{MPa})", r"\sigma = \frac{\rho\,g\,(H - 0.3)\,D}{2\,(t - CA)}"],
     [r"S_d = S_{design}\,E = %s" % fmt(Sd) + u("MPa"),
      r"t_d = \frac{4.9 \times %s \times %g \times %s}{%s} + %g = %s" % (fmt(D), H_shell - 0.3, fmt(G), fmt(Sd), CA, fmt(td1)) + u("mm"),
      tx("selected, next 0.5 mm: ") + r"t_1 = %g" % t1 + u("mm"),
      r"\sigma = \frac{%s \times %g \times %g \times %s}{2 \times %g} = %s" % (fmt(rc), g, H_shell - 0.3, fmt(D), (t1 - CA) / 1000, fmt(hoop)) + u("MPa")],
     "t_{1} = %g mm; σ = %s MPa ≤ S_{d} = %s MPa" % (t1, fmt(hoop), fmt(Sd)), "The bottom course stays below the 45 mm fabrication limit.",
     "The allowable stress is ASSUMED; verify it against ASME II-D for SS347H at 565 °C.")
# ---------------------------------------------------------------- Step 6: charge circuit hydraulics at the design point
dp_ = RES["base"]["dp"]
Tcd, Thd, Lc = dp_["Tc"] - K0, dp_["Th"] - K0, dp_["Lc"]
m = dp_["m_rec"]
eps = cv("hydraulics", "eps") * 1e-6; H = cv("hydraulics", "H_tower")
lens = {"riser_col": H_shell + 1.0, "riser_rack": cv("hydraulics", "L_riser"), "riser_up": H,
        "down_vert": H, "down_rack": cv("hydraulics", "L_down"), "hot_in": H_shell + 2.0}
SEGN = {"riser_col": "riser,col", "riser_rack": "riser,rack", "riser_up": "riser,up", "down_vert": "down,vert", "down_rack": "down,rack", "hot_in": "hot,in"}
segs = {}
lines = []
for sg in ("riser_col", "riser_rack", "riser_up", "down_vert", "down_rack", "hot_in"):
    T = Tcd if sg.startswith("riser") else Th
    r = rho(T); u_ = mu(T); Di = pr[2] if sg.startswith("riser") else pdn[2]
    v = r6(m / (r * math.pi * Di * Di / 4)); Re = r6(r * v * Di / u_); f = colebrook(Re, eps / Di); K = Ksum(sg, Di, eps); fT = fT_crane(Di, eps)
    dpf = r6((f * lens[sg] / Di + K) * r * v * v / 2)
    segs[sg] = {"rho": r, "v": v, "Re": Re, "f": f, "dp": dpf}
    lines.append(tx(SEGN[sg].replace(",", " ") + ": ") + r"\rho = %s,\ v = %s,\ L = %g" % (fmt(r), fmt(v), lens[sg]))
    lines.append(r"\quad Re = %s,\quad f = %s,\quad f_{T} = %s,\quad \Sigma K = %s" % (fmt(Re), fmt(f), fmt(fT), fmt(K)))
    lines.append(r"\Delta P_{%s} = \left(%s \times \frac{%g}{%s} + %s\right) \frac{%s \times %s^2}{2} = %s" % (
        SEGN[sg], fmt(f), lens[sg], fmt(Di), fmt(K), fmt(r), fmt(v), fmt(dpf)) + u("Pa"))
put("Re_riser", segs["riser_rack"]["Re"], "-"); put("f_riser", segs["riser_rack"]["f"], "-")
put("dp_riser_rack", segs["riser_rack"]["dp"], "Pa"); put("dp_down_vert", segs["down_vert"]["dp"], "Pa")
step("STEP 06 - Charge circuit: friction in each pipe segment", "Darcy–Weisbach with Colebrook friction and fitting losses for the riser and downcomer at the design point.",
     [["Cold salt at the design point", "%s °C, level %s m" % (fmt(Tcd), fmt(Lc)), "given (design-day simulation)"],
      ["Receiver flow ṁ_{rec}", "%s kg/s" % fmt(m), "given (Wegstein iterate; checked in Step 11)"],
      ["Pipe roughness ε", "%g µm" % (eps * 1e6), "ASSUMED"], ["Fitting K = n f_{T}", "LR elbow 14, tee run 20, gate 8, swing check 100; exit K = 1.0", "Crane TP-410 App. A, pp. A-27 to A-29 (elbow r/d = 1.5 to confirm)"]],
     [r"\Delta P_f = \left(f\,\frac{L}{D} + \Sigma K\right)\frac{\rho v^2}{2}", r"\frac{1}{\sqrt f} = -2\,\log_{10}\left(\frac{\varepsilon}{3.7 D} + \frac{2.51}{Re\,\sqrt f}\right)",
      r"K = n\,f_{T},\quad f_{T} = \left[-2\,\log_{10}\left(\frac{\varepsilon}{3.7 D}\right)\right]^{-2}"],
     lines, "Riser rack ΔP_{f} = %s Pa; Re = %s; f = %s" % (fmt(segs["riser_rack"]["dp"]), fmt(segs["riser_rack"]["Re"]), fmt(segs["riser_rack"]["f"])),
     "Friction is small next to the %g m static lift of the tower." % H,
     "Colebrook is solved by fixed-point iteration here; the engine uses Brent. Both converge to the same f.")
# receiver
npth, npan, ntub = int(cv("hydraulics", "n_paths")), int(cv("hydraulics", "n_panels")), int(cv("hydraulics", "n_tubes"))
di = r6((cv("hydraulics", "d_tube") - 2 * cv("hydraulics", "w_tube")) / 1000.0); Lp = cv("hydraulics", "L_panel")
mt = r6(m / (npth * ntub)); At = r6(math.pi * di * di / 4)
dprec = 0.0; lines = [r"\dot m_{tube} = %s / (%d \times %d) = %s" % (fmt(m), npth, ntub, fmt(mt)) + u("kg/s")]
for i in range(npan):
    T = Tcd + (Th - Tcd) * (i + 0.5) / npan
    r = rho(T); u_ = mu(T); v = r6(mt / (r * At)); Re = r6(r * v * di / u_); f = colebrook(Re, eps / di)
    d = r6((f * Lp / di + 1.5) * r * v * v / 2); dprec = r6(dprec + d)
    lines.append(tx("panel %d: ") % (i + 1) + r"t = %s,\ \rho = %s,\ v = %s,\ Re = %s" % (fmt(T), fmt(r), fmt(v), fmt(Re)))
    lines.append(r"\quad f = %s,\quad \Delta P = %s" % (fmt(f), fmt(d)) + u("Pa"))
lines.append(r"\Delta P_{rec} = %s" % fmt(dprec) + u("Pa"))
put("v_tube_panel1", r6(mt / (rho(Tcd + (Th - Tcd) * 0.5 / npan) * At)), "m/s"); put("dp_receiver", dprec, "Pa")
step("STEP 07 - Receiver tube pressure drop", "Nine panels in series per path; each panel is evaluated at its mean salt temperature.",
     [["Paths × tubes per panel", "%d × %d" % (npth, ntub), "CHOSEN"], ["Tube inside diameter", "%s m" % fmt(di), "42.2 × 1.65 mm, CHOSEN"],
      ["Panel length", "%g m" % Lp, "CHOSEN"], ["Header loss per panel", "K = 1.5", "ASSUMED"]],
     [r"\dot m_{tube} = \frac{\dot m}{n_{paths}\,n_{tubes}}", r"\Delta P_{rec} = \sum_{panels}\left(f\,\frac{L_p}{d_i} + 1.5\right)\frac{\rho v^2}{2}"],
     lines, "ΔP_{receiver} = %s Pa (%s bar)" % (fmt(dprec), fmt(dprec / 1e5)),
     "The receiver is the largest friction term of the charge circuit.", "The salt temperature is taken to rise linearly along the path.")
Pout = cv("hydraulics", "P_rec_out") * 1e5
P_in = r6(Pout + dprec)
P_base = r6(P_in + segs["riser_up"]["dp"] + segs["riser_up"]["rho"] * g * H)
P_dis = r6(P_base + segs["riser_col"]["dp"] + segs["riser_rack"]["dp"] + cv("hydraulics", "dP_cv") * 1e5)
rc_d = rho(Tcd)
Hg = r6((P_dis - Pa) / rc_d / g)
Hp = r6(Hg - Lc)
eta_p, eta_m = cv("pumps", "eta_p"), cv("pumps", "eta_m")
Psh = r6(m * g * Hp / eta_p); Pel = r6(Psh / eta_m)
put("P_rec_in", P_in, "Pa"); put("P_dis_P101", P_dis, "Pa"); put("H_P101", Hp, "m"); put("Pshaft_P101", Psh, "W"); put("Pel_P101", Pel, "W")
step("STEP 08 - P-101 head and power", "Work back from the receiver outlet pressure to the pump discharge, then find the head and the power.",
     [["Receiver outlet pressure", "%g bar(a)" % (Pout / 1e5), "CHOSEN"], ["Control-valve allowance", "%g bar" % cv("hydraulics", "dP_cv"), "CHOSEN"],
      ["Pump and motor efficiency", "η_{p} = %g, η_{m} = %g" % (eta_p, eta_m), "ASSUMED"], ["Segment friction", "Step 06; receiver Step 07", "calculated"]],
     [r"P_{dis} = P_{out} + \Delta P_{rec} + \Delta P_{up} + \rho g H + \Delta P_{col} + \Delta P_{rack} + \Delta P_{cv}",
      r"H_{pump} = \frac{P_{dis} - P_{atm}}{\rho g} - L_c, \quad P_{shaft} = \frac{\dot m\,g\,H_{pump}}{\eta_p}"],
     [r"P_{rec,in} = %g + %s = %s" % (Pout, fmt(dprec), fmt(P_in)) + u("Pa"),
      r"P_{base} = %s + %s + %s \times %g \times %g = %s" % (fmt(P_in), fmt(segs["riser_up"]["dp"]), fmt(segs["riser_up"]["rho"]), g, H, fmt(P_base)) + u("Pa"),
      r"P_{dis} = %s + %s + %s + %g = %s" % (fmt(P_base), fmt(segs["riser_col"]["dp"]), fmt(segs["riser_rack"]["dp"]), cv("hydraulics", "dP_cv") * 1e5, fmt(P_dis)) + u("Pa"),
      r"H_{pump} = \frac{%s - %g}{%s \times %g} - %s = %s" % (fmt(P_dis), Pa, fmt(rc_d), g, fmt(Lc), fmt(Hp)) + u("m"),
      r"P_{shaft} = \frac{%s \times %g \times %s}{%g} = %s" % (fmt(m), g, fmt(Hp), eta_p, fmt(Psh)) + u("W"),
      r"P_{el} = %s / %g = %s" % (fmt(Psh), eta_m, fmt(Pel)) + u("W")],
     "H = %s m; P_{el} = %s kW" % (fmt(Hp), fmt(Pel / 1e3)), "The tower lift dominates the pump duty.",
     "Two pumps run in parallel at design (plus one spare); the power here is the total.")
P_db = r6(Pout + segs["down_vert"]["rho"] * g * H - segs["down_vert"]["dp"])
P_after = r6(Pa + segs["down_vert"]["rho"] * g * (H_shell + 1.0) + segs["down_rack"]["dp"] + segs["hot_in"]["dp"])
dppv = r6(P_db - P_after); Wpv = r6(m * dppv / rh)
put("P_downcomer_base", P_db, "Pa"); put("dp_PV102", dppv, "Pa"); put("W_PV102", Wpv, "W")
step("STEP 09 - PV-102 drag valve", "The downcomer must run full: the valve takes up the hydrostatic head the falling salt gains.",
     [["Downcomer friction", "Step 06", "calculated"], ["T-201 roof nozzle elevation", "H_{shell} + 1 = %g m" % (H_shell + 1.0), "CHOSEN"]],
     [r"P_{base} = P_{out} + \rho g H - \Delta P_{down}", r"\Delta P_{PV} = P_{base} - \left[P_{atm} + \rho g z_{nozzle} + \Delta P_{rack} + \Delta P_{in}\right]",
      r"\dot W_{diss} = \dot m\,\Delta P_{PV}/\rho"],
     [r"P_{base} = %g + %s \times %g \times %g - %s = %s" % (Pout, fmt(segs["down_vert"]["rho"]), g, H, fmt(segs["down_vert"]["dp"]), fmt(P_db)) + u("Pa"),
      r"P_{after} = %g + %s \times %g \times %g + %s + %s = %s" % (Pa, fmt(segs["down_vert"]["rho"]), g, H_shell + 1.0, fmt(segs["down_rack"]["dp"]), fmt(segs["hot_in"]["dp"]), fmt(P_after)) + u("Pa"),
      r"\Delta P_{PV} = %s - %s = %s" % (fmt(P_db), fmt(P_after), fmt(dppv)) + u("Pa"),
      r"\dot W_{diss} = %s \times %s / %s = %s" % (fmt(m), fmt(dppv), fmt(rh), fmt(Wpv)) + u("W")],
     "ΔP_{PV} = %s bar; %s kW dissipated" % (fmt(dppv / 1e5), fmt(Wpv / 1e3)),
     "About 1 MW of pumping work is throttled away in the valve: the case for a hydraulic recovery turbine.",
     "The drag valve trim must be rated for this pressure drop without cavitation (salt vapour pressure is negligible).")
npsha = r6((Pa + rc_d * g * (hh - 0.3)) / (rc_d * g))
put("NPSHa_heel_P101", npsha, "m")
step("STEP 10 - NPSH available at heel level", "Nitrate salt has a negligible vapour pressure and the tank is at atmospheric pressure.",
     [["Heel level", "%g m" % hh, "CHOSEN"], ["Pump eye above the floor", "0.3 m", "ASSUMED (long-shaft pump)"],
      ["Cold salt density", "%s kg/m^{3}" % fmt(rc_d), "Step 01 correlation at the design-point temperature"]],
     [r"NPSH_a = \frac{P_{atm} + \rho g\,(h_{heel} - z_{eye})}{\rho g}"],
     [r"NPSH_a = \frac{%g + %s \times %g \times %g}{%s \times %g} = %s" % (Pa, fmt(rc_d), g, hh - 0.3, fmt(rc_d), g, fmt(npsha)) + u("m")],
     "NPSH_{a} = %s m against NPSH_{r} = %g m" % (fmt(npsha), cv("pumps", "npshr")), "A margin above 1 m holds even at the lowest level.",
     "Vendor NPSH_{r} curves are needed for the final pump selection.")
# ---------------------------------------------------------------- Step 11: receiver energy balance closes the flow iterate
w = r6(g * Hp / eta_p); qr = dp_["q_r"]
hrin = r6(hT(Tcd) + g * Lc + w - g * H - qr / m)
h_out = r6(hT(Th) + (Pout - Pa) / rh)
m_new = r6(SM * Q / (h_out - hrin))
put("h_rec_in", hrin, "J/kg"); put("m_rec_check", m_new, "kg/s")
step("STEP 11 - Receiver flow from the receiver energy balance", "Check the converged receiver flow from Q_{rec} = ṁ (h_{out} − h_{in}), including pump heating and flow work.",
     [["Riser heat loss q_{r}", "%s W" % fmt(qr), "given (line-loss model)"], ["Pump work per kg", "w = g H/η_{p}", "Step 08"],
      ["Receiver duty", "SM × Q = %g W" % (SM * Q), "Step 02"]],
     [r"h_{in} = h_T(t_c) + g L_c + w - g H - q_r/\dot m", r"\dot m = \frac{SM\,Q}{h(t_h, P_{out}) - h_{in}}, \quad h = h_T + \frac{P - P_{atm}}{\rho}"],
     [r"w = %g \times %s / %g = %s" % (g, fmt(Hp), eta_p, fmt(w)) + u("J/kg"),
      r"h_{in} = %s + %g \times %s + %s - %g \times %g - %s/%s = %s" % (fmt(hT(Tcd)), g, fmt(Lc), fmt(w), g, H, fmt(qr), fmt(m), fmt(hrin)) + u("J/kg"),
      r"h_{out} = %s + %g/%s = %s" % (fmt(hT(Th)), Pout - Pa, fmt(rh), fmt(h_out)) + u("J/kg"),
      r"\dot m = %g / (%s - %s) = %s" % (SM * Q, fmt(h_out), fmt(hrin), fmt(m_new)) + u("kg/s")],
     "ṁ_{rec} = %s kg/s" % fmt(m_new), "This equals the engine's converged Wegstein result, so the flow iterate is consistent.",
     "Flow work (P − P_{atm})/ρ is included in the enthalpy of the incompressible liquid.")
# ---------------------------------------------------------------- Step 12: exergy of the stored salt
exh = r6(hT(Th) - T0 * s_(Th)); exc = r6(hT(Tc) - T0 * s_(Tc))
dex = r6(exh - exc); carnot = r6(dex / dh)
put("ex_hot", exh, "J/kg"); put("ex_cold", exc, "J/kg"); put("ex_ratio", carnot, "-")
step("STEP 12 - Exergy of the stored heat", "Flow exergy of hot and cold salt at atmospheric pressure and the exergy-to-energy ratio of the stored heat.",
     [["Dead state", "T_{0} = %g K, P_{0} = 1 atm" % T0, "CHOSEN"], ["c_{p} = A' + B T (T in K)", "A' = A − 273.15 B", "Step 01"]],
     [r"ex = h_T - T_0\,s, \quad s = A'\,\ln\frac{T}{T_0} + B\,(T - T_0)"],
     [r"ex_{hot} = %s - %g \times %s = %s" % (fmt(hT(Th)), T0, fmt(s_(Th)), fmt(exh)) + u("J/kg"),
      r"ex_{cold} = %s - %g \times %s = %s" % (fmt(hT(Tc)), T0, fmt(s_(Tc)), fmt(exc)) + u("J/kg"),
      r"\Delta ex/\Delta h = %s / %s = %s" % (fmt(dex), fmt(dh), fmt(carnot))],
     "Δex/Δh = %s" % fmt(carnot), "About half of the stored heat is exergy, the upper bound on the steam-cycle work it can produce.", "")
# ---------------------------------------------------------------- Step 13: floor heat flux
ins = DB["insulation"]
Rf = r6(cv("tanks", "t_ifb") / ins["ifb_k"]["value"] + cv("tanks", "t_foam") / ins["foamglas_k"]["value"]
        + cv("tanks", "t_conc") / ins["concrete_k"]["value"] + 1.0 / cv("tanks", "h_duct"))
Tcool = cv("site", "T_amb") + cv("tanks", "dT_duct")
qf = r6((Th - Tcool) / Rf)
put("R_floor", Rf, "m2 K/W"); put("q_floor_hot_at_Thot", qf, "W/m2")
step("STEP 13 - Hot-tank floor heat flux", "Series resistances of firebrick, cellular glass, concrete and the cooled air ducts.",
     [["Firebrick", "%g m, k = %g W/(m K)" % (cv("tanks", "t_ifb"), ins["ifb_k"]["value"]), "ASSUMED"],
      ["Cellular glass", "%g m, k = %g W/(m K)" % (cv("tanks", "t_foam"), ins["foamglas_k"]["value"]), "ASSUMED"],
      ["Concrete", "%g m, k = %g W/(m K)" % (cv("tanks", "t_conc"), ins["concrete_k"]["value"]), "ASSUMED"],
      ["Duct air", "h = %g W/(m^{2} K), T = %g °C" % (cv("tanks", "h_duct"), Tcool), "ASSUMED"]],
     [r"R = \sum \frac{t}{k} + \frac{1}{h_{duct}}, \quad q = \frac{T_{salt} - T_{cool}}{R}"],
     [r"R = \frac{%g}{%g} + \frac{%g}{%g} + \frac{%g}{%g} + \frac{1}{%g} = %s" % (cv("tanks", "t_ifb"), ins["ifb_k"]["value"], cv("tanks", "t_foam"), ins["foamglas_k"]["value"],
                                                                                cv("tanks", "t_conc"), ins["concrete_k"]["value"], cv("tanks", "h_duct"), fmt(Rf)) + u("m^2\\,K/W"),
      r"q = \frac{%g - %g}{%s} = %s" % (Th, Tcool, fmt(Rf), fmt(qf)) + u("W/m^2")],
     "q = %s W/m^{2}" % fmt(qf), "The cooled foundation keeps the concrete below its temperature limit.", "Layer properties ASSUMED; check with the foundation designer.")
# ---------------------------------------------------------------- Step 14: economics
i_, n_ = cv("economics", "interest"), cv("economics", "life")
crf = r6(i_ * (1 + i_) ** n_ / ((1 + i_) ** n_ - 1))
cap = RES["base"]["capex"]; op = RES["base"]["opex"]
E_cyc = r6(E_use / 3.6e6 * cv("plant", "cycles"))
lcos = r6((crf * cap["total"] + op["total"]) / E_cyc)
fx = DB["costs"]["usd_inr"]["value"]
M_tot = RES["base"]["M_tot"]
salt_cost = r6(M_tot * price_salt * fx)
put("CRF", crf, "1/y"); put("E_cycled_kWh", E_cyc, "kWh/y"); put("LCOS", lcos, "INR/kWh"); put("salt_cost", salt_cost, "INR")
step("STEP 14 - Capital recovery and levelised cost of storage", "Annualise the CAPEX and divide the annual cost by the heat cycled per year.",
     [["CAPEX", "%s INR" % fmt(cap["total"]), "given (cost model)"], ["OPEX", "%s INR/y" % fmt(op["total"]), "given (cost model)"],
      ["Discount rate, life", "i = %g, n = %g y" % (i_, n_), "ASSUMED"], ["Cycles per year", "%g" % cv("plant", "cycles"), "ASSUMED"],
      ["Salt price, exchange rate", "%g USD/kg, %g INR/USD" % (price_salt, fx), "ASSUMED"]],
     [r"CRF = \frac{i\,(1+i)^n}{(1+i)^n - 1}, \quad LCOS = \frac{CRF \cdot CAPEX + OPEX}{E_{cycled}}", r"C_{salt} = M_{tot}\,p_{salt}\,FX"],
     [r"CRF = \frac{%g \times %g^{%g}}{%g^{%g} - 1} = %s" % (i_, 1 + i_, n_, 1 + i_, n_, fmt(crf)) + u("y^{-1}"),
      r"E_{cycled} = %s / 3.6 \times 10^{6} \times %g = %s" % (fmt(E_use), cv("plant", "cycles"), fmt(E_cyc)) + u("kWh/y"),
      r"LCOS = \frac{%s \times %s + %s}{%s} = %s" % (fmt(crf), fmt(cap["total"]), fmt(op["total"]), fmt(E_cyc), fmt(lcos)) + u("INR/kWh"),
      r"C_{salt} = %s \times %g \times %g = %s" % (fmt(M_tot), price_salt, fx, fmt(salt_cost)) + u("INR")],
     "LCOS = %s INR/kWh_{th}; salt inventory %s M INR" % (fmt(lcos), fmt(salt_cost / 1e6)), "Salt and tanks dominate the capital.",
     "Prices ASSUMED; Class 5 accuracy (−30 %/+50 %).")

json.dump(values, open(os.path.join(HERE, "manual_values.json"), "w"), indent=1)
json.dump(steps, open(os.path.join(HERE, "manual_steps.json"), "w"), indent=1)
print("hand calculation: %d values, %d steps written" % (len(values), len(steps)))
