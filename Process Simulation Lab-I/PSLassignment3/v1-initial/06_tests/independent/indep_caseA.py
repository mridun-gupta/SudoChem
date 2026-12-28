#!/usr/bin/env python3
"""
ENERGY-025 P22 — Independent recomputation of critical Case A (Base) results.

Written in a fresh session from the governing equations and the frozen INPUT basis only
(Case_A_inputs.json design_basis / lines / hydraulics blocks, CALC-07 basis table, CALC-14 cost lines).
No MATLAB code and no project Python engine (calc07/09/14_engine.py, p16_audit.py) was opened or copied.
Reference values compared against are the frozen expected_outputs.csv rows (P16), which the P18-P20
Octave runs reportedly reproduced.

Independent choices (deliberately different from the project engines where possible):
  * water properties: CoolProp IAPWS-95 called directly at (T, p_op)
  * friction factor: Colebrook solved with scipy.optimize.brentq (project: Churchill all-regime, P16)
  * capacity: Simpson integration of cp(T) (project: enthalpy difference)
  * vessel length: closed-form from V_each and 2:1 ellipsoidal head volume (project: search)
  * heat loss: own surface-temperature iteration with Churchill-Bernstein (forced) + Churchill-Chu (natural),
    mixed n = 3, radiation eps 0.15; k_ins at layer mean taken from CALC-08 (SHARED INPUT, not independent)
Run:  python3 -I indep_caseA.py  -> writes indep_caseA_results.csv next to this file and prints a log.
"""
import csv, math, os, sys, datetime
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import simpson
import CoolProp
from CoolProp.CoolProp import PropsSI

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "indep_caseA_results.csv")
g = 9.80665
K0 = 273.15
rows = []


def rec(rid, qty, unit, indep, expected, tol_type, tol, note=""):
    if expected is None:
        status, dev = "INFO", ""
    else:
        if tol_type == "rel":
            dev = (indep - expected) / expected if expected != 0 else float("inf")
            ok = abs(dev) <= tol
        else:
            dev = indep - expected
            ok = abs(dev) <= tol
        status = "PASS" if ok else "FAIL"
    rows.append(dict(ID=rid, Quantity=qty, Unit=unit, Independent=indep, Expected=expected,
                     Tol_type=tol_type, Tol=tol, Deviation=dev, Status=status, Note=note))
    print(f"{rid:<22s} {qty:<48s} indep={indep:<14.6g} exp={expected!s:<14s} {status} {note}")


# ---------------------------------------------------------------- 0. design basis (Case_A_inputs.json)
Q_dis = 2.0e6; tau = 8 * 3600; eta_dis = 0.98; f_use = 0.90; f_loss_day = 0.02; t_hold = 16.0
T_hot = 210 + K0; T_cold = 150 + K0; dT_sub = 10.0
N, D = 4, 3.2
phi_max = 0.95; f_margin = 0.05; f_dead = 0.05; V_ext = 3.0
S_allow = 138e6; E_j = 0.85; CA = 1.5e-3; P_d_g = 25.0e5
T0, P0 = 298.15, 101325.0

# ---------------------------------------------------------------- 1. capacity and inventory (EQ-S01, S06, V02-V04)
E_dis = Q_dis * tau
f_hold = f_loss_day * t_hold / 24
E_nom = E_dis / (eta_dis * (f_use - f_hold))
rec("A-E01", "Nominal stored energy E_nom", "MWh", E_nom / 3.6e9, 18.41338039, "rel", 0.002)
p_op = PropsSI("P", "T", T_hot + dT_sub, "Q", 0, "Water")
rec("A-V-p_op_bar", "Ullage pressure p_sat(T_hot+10K)", "bar(a)", p_op / 1e5, 23.1958617, "rel", 0.001)
Tg = np.linspace(T_cold, T_hot, 401)
cp = np.array([PropsSI("C", "T", t, "P", p_op, "Water") for t in Tg])
dh_simpson = simpson(cp, x=Tg)
dh_eos = PropsSI("H", "T", T_hot, "P", p_op, "Water") - PropsSI("H", "T", T_cold, "P", p_op, "Water")
rec("X-dh", "Simpson int cp dT vs EOS h-difference (rel dev)", "-", (dh_simpson - dh_eos) / dh_eos, 0.0, "abs", 1e-4)
M_act = E_nom / dh_simpson
rec("A-V-M_act_t", "Active water mass M_act", "t", M_act / 1e3, 250.6612304, "rel", 0.002)
cp_mid = PropsSI("C", "T", 0.5 * (T_hot + T_cold), "P", p_op, "Water")
rec("X-cpmid", "Const-cp(T_mean) mass error vs integral", "%", 100 * (dh_simpson / (cp_mid * (T_hot - T_cold)) - 1), 0.19, "abs", 0.05,
    "CALC-07 states 0.19 %")
M_ves = M_act * (1 + f_margin) / (1 - f_dead)
rho_h = PropsSI("D", "T", T_hot, "P", p_op, "Water"); rho_c = PropsSI("D", "T", T_cold, "P", p_op, "Water")
M_tot = M_ves + V_ext * rho_c
rec("A-V-M_tot_t", "Total water inventory", "t", M_tot / 1e3, 279.8007806, "rel", 0.002)
dV = M_ves * (1 / rho_h - 1 / rho_c) + V_ext * rho_c * (1 / rho_h - 1 / rho_c)
rec("A-V-dV", "Thermal expansion of inventory", "m3", dV, 23.22188205, "rel", 0.005)
V_gross = (M_ves / rho_h + V_ext * rho_c * (1 / rho_h - 1 / rho_c)) / phi_max
rec("A-V-V_gross", "Gross vessel volume", "m3", V_gross, 342.1035062, "rel", 0.002)
phi_min = (M_ves / rho_c) / V_gross
rec("A-V-phi_min", "Min fill fraction (all cold)", "-", phi_min, 0.8821203038, "rel", 0.002)
V_each = V_gross / N
V_head = math.pi * D ** 3 / 24                     # 2:1 ellipsoidal head
L_shell = (V_each - 2 * V_head) / (math.pi * D ** 2 / 4)
rec("A-V-L_shell", "Shell length (closed form)", "m", L_shell, 9.567603658, "rel", 0.002)
H = L_shell + 2 * D / 4
rec("A-V-H", "Overall height", "m", H, 11.16760366, "rel", 0.002)
P_bot = P_d_g + rho_c * g * H
t_shell = P_bot * (D / 2) / (S_allow * E_j - 0.6 * P_bot) + CA
rec("A-V-t_shell_mm", "Shell thickness UG-27(c)(1) form incl CA", "mm", t_shell * 1e3, 37.45022586, "rel", 0.005,
    "screening form, VERIFY (SR-6)")
p_hydro = rho_c * g * H
rec("X-hydro", "Hydrostatic share of bottom design pressure", "-", p_hydro / P_bot, 0.039, "abs", 0.002,
    "vessel pressure, SR-4; CALC-07 3.9 %")
V_work = (Q_dis / eta_dis) / (dh_eos * rho_h) * tau
rec("X-A56b", "EQ-A5.6b V_working = Q_v*tau (check only)", "m3", V_work, 260.5, "rel", 0.005, "CALC-07 CB.4 check")
E_use = f_use * E_nom
rec("A-E12", "Utilisation f_use(eff) = 16 MWh / E_nom", "-", 16.0e6 * 3600 / E_nom, 0.8689333333, "abs", 0.003)

# ---------------------------------------------------------------- 2. hydraulics, discharge circuit P-201 (EQ-H01-H14)
eps = 4.5e-5
mdot_n = (Q_dis / eta_dis) / dh_eos
K3 = {"elbow90": (800, 0.091, 4.0), "gate": (300, 0.037, 3.9), "check": (1500, 0.46, 4.0), "tee_run": (200, 0.091, 4.0)}
segs = [  # tag, T [K], ID [m], L [m], dz [m], fittings, flow share
    ("L-201", 210 + K0, 0.0779, 30.0, -10.67, {"tee_branch": 1, "elbow90": 6, "gate": 2}, 1.0),
    ("L-202", 150 + K0, 0.1282, 5.0, -0.5, {"elbow90": 2, "gate": 1}, 1.0),
    ("L-203", 150 + K0, 0.0779, 30.0, 1.0, {"check": 1, "gate": 2, "elbow90": 6, "tee_branch": 1}, 1.0),
]


def colebrook(Re, rr):
    if Re < 2300:
        return 64 / Re
    fun = lambda x: x + 2 * math.log10(rr / 3.7 + 2.51 * x / Re)     # x = 1/sqrt(f)
    x = brentq(fun, 1.0, 50.0, xtol=1e-14)
    return 1 / x ** 2


def seg_dp(s, m):
    tag, T, Di, L, dz, fit, share = s
    rho = PropsSI("D", "T", T, "P", p_op, "Water"); mu = PropsSI("V", "T", T, "P", p_op, "Water")
    A = math.pi * Di ** 2 / 4; v = m * share / rho / A; Re = rho * v * Di / mu
    f = colebrook(Re, eps / Di)
    Din = Di / 0.0254; Ksum = 0.0
    for k, n in fit.items():
        if k == "tee_branch":
            Ksum += 2.0 * n
        else:
            K1, Ki, Kd = K3[k]; Ksum += n * (K1 / Re + Ki * (1 + Kd / Din ** 0.3))
    q = rho * v ** 2 / 2
    return dict(tag=tag, rho=rho, v=v, Re=Re, f=f, Ksum=Ksum, major=f * L / Di * q, minor=Ksum * q, dz=dz)


def circuit(scale):
    m = mdot_n * scale
    S = [seg_dp(s, m) for s in segs]
    fric = sum(x["major"] + x["minor"] for x in S)
    A3 = math.pi * 0.0779 ** 2 / 4
    v_top = m / N / rho_h / A3; v_bot = m / N / rho_c / A3
    diff = 2.0 * rho_h * v_top ** 2 / 2 + 2.0 * rho_c * v_bot ** 2 / 2
    hx = 41.412532361042736e3 * scale ** 2            # E-201 storage-side dP (Case A input, from CALC-11)
    strainer = 10.0e3 * scale ** 2
    rho_mean = 0.5 * (rho_h + rho_c)
    static = g * (rho_h * -10.67 + rho_c * (-0.5 + 1.0) + rho_mean * 10.17)   # closed loop through vessel column
    return dict(m=m, S=S, fric=fric, eq=diff + hx + strainer, hx=hx, strainer=strainer, diff=diff, static=static,
                dp=fric + diff + hx + strainer + static)


C = {k: circuit(s) for k, s in (("min", 0.3), ("normal", 1.0), ("max", 1.25))}
rec("X-mdot", "Discharge storage-side mass flow", "kg/s", C["normal"]["m"], 7.717, "rel", 0.002, "CALC-09 7.717")
for sg in C["normal"]["S"]:
    rec(f"X-{sg['tag']}-K", f"{sg['tag']} sum K (3-K) at normal", "-", sg["Ksum"],
        {"L-201": 4.39, "L-202": 0.76, "L-203": 6.17}[sg["tag"]], "abs", 0.01, "CALC-09 §3")
rec("A-H-P201-fric", "P-201 line friction + minor (normal)", "kPa", C["normal"]["fric"] / 1e3, 36.12359253, "rel", 0.005,
    "Colebrook here vs Churchill in engine")
rec("A-H-P201-eq", "P-201 equipment dP (normal)", "kPa", C["normal"]["eq"] / 1e3, 51.78271385, "rel", 0.005,
    "E-201 dP is an input, not recomputed")
rec("A-H-P201-st", "P-201 static (thermosiphon) term", "kPa", C["normal"]["static"] / 1e3, 3.559125214, "abs", 0.05)
rec("A-H-P201-dp-N", "P-201 circuit dp normal", "kPa", C["normal"]["dp"] / 1e3, 91.46543159, "rel", 0.005)
rec("A-H-P201-dp-Tn", "P-201 circuit dp min (0.30)", "kPa", C["min"]["dp"] / 1e3, 11.58864702, "rel", 0.005)
rec("A-H-P201-dp-Mx", "P-201 circuit dp max (1.25)", "kPa", C["max"]["dp"] / 1e3, 140.7143895, "rel", 0.005)
rho_s = rho_c
H_n = C["normal"]["dp"] / (rho_s * g); H_mx = C["max"]["dp"] / (rho_s * g)
rec("A-H-P201-H", "P-201 head normal", "m", H_n, 10.15941461, "rel", 0.005)
H_r = 1.10 * H_mx
rec("A-H-P201-Hr", "P-201 rated head 1.10*H(max)", "m", H_r, 17.19265279, "rel", 0.005)
eta_p, eta_m, SF = 0.60, 0.90, 1.15
P_shaft = C["max"]["m"] * g * H_r / eta_p
rec("A-H-P201-Ps", "P-201 shaft power at rated point", "kW", P_shaft / 1e3, 2.710674636, "rel", 0.005)
IEC = [0.37, 0.55, 0.75, 1.1, 1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 11, 15]
mot = next(x for x in IEC if x >= SF * P_shaft / 1e3)
rec("A-H-P201-mot", "P-201 IEC motor >= SF*P_shaft", "kW", mot, 4.0, "abs", 0.0)
P_in = C["normal"]["m"] * g * H_n / (eta_p * eta_m)
rec("A-H-P201-Pin", "P-201 electrical input at normal", "kW", P_in / 1e3, 1.423805485, "rel", 0.005)
v_s = max(C["max"]["S"][1]["v"], 0); v_d = max(C["max"]["S"][0]["v"], C["max"]["S"][2]["v"])
rec("A-H-P201-vs", "Max suction velocity (L-202 at 1.25x)", "m/s", v_s, 0.8140133262, "rel", 0.005)
rec("A-H-P201-vd", "Max discharge-side velocity (1.25x)", "m/s", v_d, 2.371372857, "rel", 0.005)
# NPSHa (EQ-H15): pump on cold leg after E-201; suction path top diffuser -> L-201 -> E-201 -> strainer -> L-202
pv = PropsSI("P", "T", T_cold, "Q", 0, "Water")
npsh = []
for k in ("min", "normal", "max"):
    c = C[k]; s201, s202 = c["S"][0], c["S"][1]
    A3 = math.pi * 0.0779 ** 2 / 4; vt = c["m"] / N / rho_h / A3
    p_s = (p_op + g * rho_h * 10.67 + g * rho_c * 0.5 - 2.0 * rho_h * vt ** 2 / 2 - (s201["major"] + s201["minor"])
           - c["hx"] - c["strainer"] - (s202["major"] + s202["minor"]))
    npsh.append((p_s - pv) / (rho_c * g) + s202["v"] ** 2 / (2 * g))
rec("A-H-P201-NPSH", "P-201 minimum NPSHa", "m", min(npsh), 203.2701084, "rel", 0.01,
    "strainer assumed on suction; velocity head added")
rec("X-SR4", "Vessel internal p (bar a) is NOT pump duty: ratio dp_pump/p_op", "-", C["normal"]["dp"] / p_op, None, "", "",
    "SR-4 separation: 0.039 -> pressure drop is 4 % of vessel pressure, not additive")

# ---------------------------------------------------------------- 3. heat loss (EQ-L01-L05, L08, L10) — per vessel, mean ambient
k_ins = 0.0443        # SHARED INPUT: k(T) at layer mean from CALC-08 table (SRC-45 curve not available here)
t_ins = 0.325; eps_r = 0.15; sig = 5.670374419e-8; wind = 5.0; f_tb = 0.15


def air(T):
    return (PropsSI("D", "T", T, "P", P0, "Air"), PropsSI("V", "T", T, "P", P0, "Air"),
            PropsSI("L", "T", T, "P", P0, "Air"), PropsSI("Prandtl", "T", T, "P", P0, "Air"))


def shell_loss(Ta, t=t_ins, k=k_ins, Ti=T_hot):
    r1 = D / 2 + t_shell; r2 = r1 + t; Do = 2 * r2; L = L_shell
    R_ins = math.log(r2 / r1) / (2 * math.pi * k * L)
    A = math.pi * Do * L
    def resid(Ts):
        Tf = 0.5 * (Ts + Ta); rho, mu, kk, Pr = air(Tf); nu = mu / rho
        Re = wind * Do / nu
        NuF = 0.3 + 0.62 * Re ** 0.5 * Pr ** (1 / 3) / (1 + (0.4 / Pr) ** (2 / 3)) ** 0.25 * (1 + (Re / 282000) ** 0.625) ** 0.8
        beta = 1 / Tf; alpha = kk / (rho * PropsSI("C", "T", Tf, "P", P0, "Air"))
        Ra = g * beta * max(Ts - Ta, 1e-6) * L ** 3 / (nu * alpha)
        NuN = (0.825 + 0.387 * Ra ** (1 / 6) / (1 + (0.492 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
        hF = NuF * kk / Do; hN = NuN * kk / L
        hc = (hF ** 3 + hN ** 3) ** (1 / 3)
        hr = eps_r * sig * (Ts ** 2 + Ta ** 2) * (Ts + Ta)
        return (Ti - Ts) / R_ins - (hc + hr) * A * (Ts - Ta), hc, hr
    Ts = brentq(lambda x: resid(x)[0], Ta + 1e-6, Ti - 1e-3)
    return (Ti - Ts) / R_ins, Ts


Q_shell_mean, Ts_mean = shell_loss(27 + K0)
rec("X-L-shell", "Shell loss per vessel, 27 C, 5 m/s", "kW", Q_shell_mean / 1e3, 2.66, "rel", 0.03, "CALC-08 §3 table 2.66 kW")
rec("X-L-Ts", "Shell surface T at 27 C", "C", Ts_mean - K0, 29.11, "abs", 0.5)
# heads: plane conduction on mean area of a 2:1 head (A ~ 1.084 D^2), same film as shell (screening)
A_head = lambda Dm: 1.084 * Dm ** 2
Dm = D + 2 * t_shell + t_ins
hfilm = Q_shell_mean / (math.pi * (D + 2 * t_shell + 2 * t_ins) * L_shell * (Ts_mean - (27 + K0)))
R_head = t_ins / (k_ins * A_head(Dm)) + 1 / (hfilm * A_head(D + 2 * t_shell + 2 * t_ins))
Q_head = (T_hot - (27 + K0)) / R_head
Q_unit = (Q_shell_mean + 2 * Q_head) * (1 + f_tb)
rec("A-L01", "Standing loss, 4 vessels, 27 C, 5 m/s", "kW", N * Q_unit / 1e3, 14.87241909, "rel", 0.05,
    "screening head model; tolerance widened to 5 % (independent geometry, shared k)")
loss_frac = N * Q_unit * 86400 / E_nom * 100
rec("A-L02", "Daily loss fraction of E_nom", "%/day", loss_frac, 1.938471104, "rel", 0.05)
# trends
q_t = [shell_loss(27 + K0, t)[0] for t in (0.10, 0.20, 0.325, 0.45, 0.60)]
rec("TR-INS", "Loss decreases monotonically with insulation (0.10..0.60 m)", "bool",
    float(all(np.diff(q_t) < 0)), 1.0, "abs", 0.0, "shell loss W: " + ", ".join(f"{x:.0f}" for x in q_t))
q_inf = shell_loss(27 + K0, 50.0)[0]
rec("LC-INS", "Limiting case: t_ins -> 50 m gives loss -> small", "W", q_inf, 0.0, "abs", 150.0)
UA = N * Q_unit / (T_hot - (27 + K0))
Mc = M_ves * PropsSI("C", "T", 0.5 * (T_hot + T_cold), "P", p_op, "Water") + 138.934e3 * 500
rate = {Ta: UA * (T_hot - (Ta + K0)) / Mc * 3600 for Ta in (2, 27, 46)}
rec("TR-COOL", "Initial cool-down rate higher at low ambient (2 > 27 > 46 C)", "bool",
    float(rate[2] > rate[27] > rate[46]), 1.0, "abs", 0.0, "K/h: " + ", ".join(f"{k}C:{v:.4f}" for k, v in rate.items()))
tau_h = Mc / UA / 3600
rec("X-tau", "Lumped cool-down time constant (UA fixed)", "h", tau_h, None, "", "", "EQ-L11 analytic check; info")

# ---------------------------------------------------------------- 4. dP trends and limiting cases
ms = np.array([0.3, 0.5, 0.75, 1.0, 1.25])
fr = np.array([circuit(s)["fric"] for s in ms])
slope = np.polyfit(np.log(ms), np.log(fr), 1)[0]
rec("TR-DPV2", "Line friction dP ~ Q^n, turbulent (n in 1.75..2.0)", "-", slope, 1.875, "abs", 0.125)
rec("LC-Q0", "Limiting case: Q -> 1e-6 x normal gives friction -> 0", "Pa", circuit(1e-6)["fric"], 0.0, "abs", 1e-3)
rec("LC-DT0", "Limiting case: T_hot -> T_cold gives stored energy -> 0", "J/kg",
    PropsSI("H", "T", T_cold + 1e-6, "P", p_op, "Water") - PropsSI("H", "T", T_cold, "P", p_op, "Water"), 0.0, "abs", 0.1)
rec("LC-SUB", "Phase check: T_hot <= T_sat(p_op) - 10 K", "K", PropsSI("T", "P", p_op, "Q", 0, "Water") - T_hot, 10.0, "abs", 1e-6)

# ---------------------------------------------------------------- 5. energy KPIs, closure arithmetic, exergy screening
E_ch, E_disb, W_el = 16.62438123, 16.027271, 12.14041077      # expected_outputs A-E03/E04/E11 (engine values)
rec("A-E05", "eta_st = E_dis/E_ch (arithmetic consistency)", "-", E_disb / E_ch, 0.9640822586, "abs", 0.002)
rec("A-K-epump", "e_pump = W_el/E_use", "kWh_e/MWh", W_el / 16.0, 0.7587756729, "rel", 0.02)
rec("A-K-vE", "v_E = V_gross/E_use", "m3/MWh", V_gross / 16.0, 21.38146914, "rel", 0.003)
XD, Sg = 676.8944011, 8173.133805
rec("A-E10", "Gouy-Stodola: XD - T0*Sgen (frozen pair)", "rel", abs(XD * 3600 - T0 * Sg) / (XD * 3600), 0.0, "abs", 1e-3)
# screening of exergy destruction by the three dominant sources (own derivation, not the cycle model)
Th_in, Th_out, Tc_in, Tc_out = T_hot, T_cold, 140 + K0, 180 + K0
Tlm = lambda a, b: (a - b) / math.log(a / b)
S_hx = Q_dis * tau * (1 / Tlm(Tc_out, Tc_in) - 1 / Tlm(Th_in, Th_out))
Ta = 27 + K0; T_tank = Tlm(T_hot, T_cold)
S_loss = N * Q_unit * 86400 * (1 / Ta - 1 / T_tank)
S_line = 5.73e3 * 86400 * (1 / Ta - 1 / T_tank) * (16 / 24)            # CALC-08 piping 5.73 kW, ~16 h flowing/hot
S_fric = W_el * 3.6e6 / T_tank
XD_scr = T0 * (S_hx + S_loss + S_line + S_fric) / 3.6e6
rec("A-E08-scr", "Exergy destruction per cycle, screening (HX+losses+friction)", "kWh", XD_scr, XD, "rel", 0.15,
    f"HX {T0*S_hx/3.6e6:.0f}, tank {T0*S_loss/3.6e6:.0f}, lines {T0*S_line/3.6e6:.0f}, friction {T0*S_fric/3.6e6:.1f} kWh; mixing omitted")
rec("X-Sgen-pos", "All screening entropy sources >= 0", "bool", float(min(S_hx, S_loss, S_line, S_fric) >= 0), 1.0, "abs", 0.0)
X_use = Q_dis * tau * (1 - T0 / Tlm(Tc_out, Tc_in)) / 3.6e6
X_ch = E_ch * 1e3 * (1 - T0 / Tlm(T_hot, T_cold))
rec("A-E07-scr", "Exergy efficiency, Carnot-factor screening", "-", X_use / (X_ch + W_el), 0.8764255985, "abs", 0.03,
    "heat-exergy approximation of stream exergy")

# ---------------------------------------------------------------- 6. CAPEX/OPEX/LCOH (CALC-14 lines; EQ-C03, C07-C10)
m_shell = 138.9341498e3 / 4
Ce = 11600 + 34 * m_shell ** 0.85
C1 = 4 * Ce * 812.8 / 532.9 * 1.02 * 94.1997
rec("X-C1", "C1 TK-101A-D purchased (Towler PV vertical CS)", "INR", C1, 151065699, "rel", 1e-4)
Cl = [151065699, 24946392, 52803627, 4989278, 7483918, 4989278, 1271700, 711879, 3300000, 6760000, 2194232, 60000, 58758]
C14 = sum(Cl); C15 = 0.10 * C14; C16 = 0.30 * (C14 - Cl[12] + C15); C17 = 0.10 * (C14 + C15); C18 = 0.03 * C14
FCI = C14 + C15 + C16 + C17 + C18
rec("A-C-FCI-T", "FCI from CALC-14 line items (LF 1.02)", "INR Cr", FCI / 1e7, 40.9178948, "rel", 0.001)
i, n = 0.10, 25
CRF = i * (1 + i) ** n / ((1 + i) ** n - 1)
rec("A-C-CRF", "CRF(10 %, 25 yr)", "-", CRF, 0.1101680722, "rel", 1e-6)
OPEX = 105.5938419e5
LCOH = (FCI * CRF + OPEX) / (16.0 * 300 * 0.95 * 1000)
rec("A-C-LCOH-T", "LCOH EQ-C10", "INR/kWh", LCOH, 12.20128072, "rel", 0.001)
F3 = 0.02 * FCI; F4 = 0.004 * FCI
OPEX_re = 228089 + 150000 + 75000 + F3 + F4 + 250000 + 36000
rec("A-C-OPEX-T", "OPEX from CALC-14 lines (VAR + FIX)", "INR lakh/yr", OPEX_re / 1e5, 105.5938419, "rel", 0.001)
rec("A-C-SPEC", "Specific CAPEX per usable kWh", "INR/kWh", FCI / 16000, 25573.68425, "rel", 0.001)
rec("LC-CRF", "Limiting case CRF(n -> 1000) -> i", "-", i * (1 + i) ** 1000 / ((1 + i) ** 1000 - 1), 0.10, "abs", 1e-9)

# ---------------------------------------------------------------- write
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
n_pass = sum(r["Status"] == "PASS" for r in rows); n_fail = sum(r["Status"] == "FAIL" for r in rows)
print(f"\nRun {datetime.datetime.now().isoformat(timespec='seconds')} | Python {sys.version.split()[0]} | "
      f"CoolProp {CoolProp.__version__} | numpy {np.__version__}")
print(f"SUMMARY: {len(rows)} checks, {n_pass} PASS, {n_fail} FAIL, {len(rows)-n_pass-n_fail} INFO -> {OUT}")
