#!/usr/bin/env python3
"""
ENERGY-025 P23 — (1) property-layer validation against an alternative formulation, (2) Monte-Carlo propagation
of technical input uncertainties (Uncertainty.csv) into Case A (Base) technical KPIs.

(1) IAPWS-95 (CoolProp HEOS, the project property basis) vs IAPWS-IF97 (CoolProp IF97 backend, the industrial
    formulation, an independently fitted dataset) for rho, h, cp over 140-230 C at p_op = 23.196 bar(a) and for
    p_sat(T). This is a comparison of two published reference formulations, not of measured data.
(2) Same physics as indep_caseA.py (written independently of the MATLAB engine), sampled with
    numpy default_rng(20261125). Cost KPIs are NOT re-sampled here: the engine M-1 (N = 1000) percentiles from
    HANDOFF_P20 are quoted in the Validation Report.
Run: python3 -I p23_validation_uq.py   -> p23_property_validation.csv, p23_uq_samples.csv, p23_uq_summary.csv
"""
import csv, math, os, sys
import numpy as np
from scipy.optimize import brentq
from CoolProp.CoolProp import PropsSI

HERE = os.path.dirname(os.path.abspath(__file__))
K0, g, P0 = 273.15, 9.80665, 101325.0
p_op = PropsSI("P", "T", 220 + K0, "Q", 0, "Water")      # p_sat(T_hot + 10 K) = 23.196 bar

# ---------------------------------------------------------------- (1) property validation
prop_rows = []
for Tc in range(140, 211, 10):   # 140-210 C (liquid at p_op; 220 C is saturation)
    T = Tc + K0
    for q, name, unit in (("D", "rho", "kg/m3"), ("H", "h", "J/kg"), ("C", "cp", "J/kg/K")):
        a = PropsSI(q, "T", T, "P", p_op, "HEOS::Water"); b = PropsSI(q, "T", T, "P", p_op, "IF97::Water")
        if name == "h":   # compare enthalpy differences from 150 C (what the model uses), not absolute h
            a -= PropsSI("H", "T", 150 + K0, "P", p_op, "HEOS::Water"); b -= PropsSI("H", "T", 150 + K0, "P", p_op, "IF97::Water")
            if Tc == 150: continue
        prop_rows.append(dict(T_C=Tc, prop=name if name != "h" else "h-h(150C)", unit=unit, IAPWS95=a, IF97=b, rel_dev_pct=100 * (b - a) / a))
    a = PropsSI("P", "T", T, "Q", 0, "HEOS::Water"); b = PropsSI("P", "T", T, "Q", 0, "IF97::Water")
    prop_rows.append(dict(T_C=Tc, prop="p_sat", unit="Pa", IAPWS95=a, IF97=b, rel_dev_pct=100 * (b - a) / a))
with open(os.path.join(HERE, "p23_property_validation.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(prop_rows[0])); w.writeheader(); w.writerows(prop_rows)
mx = {}
for r in prop_rows: mx[r["prop"]] = max(mx.get(r["prop"], 0), abs(r["rel_dev_pct"]))
print("Property IAPWS-95 vs IF97, max |rel dev| %:", {k: round(v, 4) for k, v in mx.items()})

# ---------------------------------------------------------------- (2) Monte Carlo, Case A technical KPIs
T_hot, T_cold = 210 + K0, 150 + K0
rho_h = PropsSI("D", "T", T_hot, "P", p_op, "Water"); rho_c = PropsSI("D", "T", T_cold, "P", p_op, "Water")
dh = PropsSI("H", "T", T_hot, "P", p_op, "Water") - PropsSI("H", "T", T_cold, "P", p_op, "Water")
mu = {T: PropsSI("V", "T", T, "P", p_op, "Water") for T in (T_hot, T_cold)}
pv = PropsSI("P", "T", T_cold, "Q", 0, "Water")
D, N, t_sh, L_sh, t_ins = 3.2, 4, 0.0374502, 9.5676037, 0.325
AIR = {}

def air(T):
    k = round(T, 1)
    if k not in AIR:
        AIR[k] = (PropsSI("D", "T", T, "P", P0, "Air"), PropsSI("V", "T", T, "P", P0, "Air"), PropsSI("L", "T", T, "P", P0, "Air"),
                  PropsSI("Prandtl", "T", T, "P", P0, "Air"), PropsSI("C", "T", T, "P", P0, "Air"))
    return AIR[k]

def loss_total(k_ins, Ta, wind, eps_r=0.15, f_tb=0.15):
    r1 = D / 2 + t_sh; r2 = r1 + t_ins; Do = 2 * r2
    R_ins = math.log(r2 / r1) / (2 * math.pi * k_ins * L_sh); A = math.pi * Do * L_sh
    def res(Ts):
        Tf = 0.5 * (Ts + Ta); rho, mua, kk, Pr, cpa = air(Tf); nu = mua / rho
        Re = max(wind, 1e-3) * Do / nu
        NuF = 0.3 + 0.62 * Re ** 0.5 * Pr ** (1/3) / (1 + (0.4/Pr) ** (2/3)) ** 0.25 * (1 + (Re/282000) ** 0.625) ** 0.8
        Ra = g / Tf * max(Ts - Ta, 1e-6) * L_sh ** 3 / (nu * kk / (rho * cpa))
        NuN = (0.825 + 0.387 * Ra ** (1/6) / (1 + (0.492/Pr) ** (9/16)) ** (8/27)) ** 2
        hc = ((NuF * kk / Do) ** 3 + (NuN * kk / L_sh) ** 3) ** (1/3)
        hr = eps_r * 5.670374419e-8 * (Ts**2 + Ta**2) * (Ts + Ta)
        return (T_hot - Ts) / R_ins - (hc + hr) * A * (Ts - Ta), hc + hr
    Ts = brentq(lambda x: res(x)[0], Ta + 1e-6, T_hot - 1e-3); h = res(Ts)[1]
    Qs = (T_hot - Ts) / R_ins
    Dm = D + 2 * t_sh + t_ins; Dout = D + 2 * t_sh + 2 * t_ins
    Qh = (T_hot - Ta) / (t_ins / (k_ins * 1.084 * Dm**2) + 1 / (h * 1.084 * Dout**2))
    return N * (Qs + 2 * Qh) * (1 + f_tb), Ts

segs = [(T_hot, 0.0779, 30.0, {"tee_branch": 1, "elbow90": 6, "gate": 2}),
        (T_cold, 0.1282, 5.0, {"elbow90": 2, "gate": 1}),
        (T_cold, 0.0779, 30.0, {"check": 1, "gate": 2, "elbow90": 6, "tee_branch": 1})]
K3 = {"elbow90": (800, 0.091, 4.0), "gate": (300, 0.037, 3.9), "check": (1500, 0.46, 4.0)}

def f_col(Re, rr):
    return 1 / brentq(lambda x: x + 2 * math.log10(rr / 3.7 + 2.51 * x / Re), 1.0, 50.0) ** 2

def circuit(scale, eps_rough, Kscale, hx_scale):
    m = 2.0e6 / 0.98 / dh * scale; fr = 0.0
    for T, Di, L, fit in segs:
        rho = rho_h if T == T_hot else rho_c
        v = m / rho / (math.pi * Di**2 / 4); Re = rho * v * Di / mu[T]
        Ks = sum(n * (2.0 if k == "tee_branch" else K3[k][0]/Re + K3[k][1]*(1 + K3[k][2]/(Di/0.0254)**0.3)) for k, n in fit.items())
        fr += (f_col(Re, eps_rough / Di) * L / Di + Kscale * Ks) * rho * v**2 / 2
    A3 = math.pi * 0.0779**2 / 4
    diff = Kscale * (rho_h * (m/N/rho_h/A3)**2 + rho_c * (m/N/rho_c/A3)**2)
    eq = diff + (41.4125e3 * hx_scale + 10e3) * scale**2
    st = g * (rho_h * -10.67 + rho_c * 0.5 + 0.5 * (rho_h + rho_c) * 10.17)
    return m, fr + eq + st

rng = np.random.default_rng(20261125); NS = 1000
def lhs(lo, hi):
    u = (rng.permutation(NS) + rng.random(NS)) / NS; return lo + u * (hi - lo)
S = dict(k_scale=lhs(0.9, 1.2), Ta_C=lhs(2, 46), wind=lhs(1, 10), eps_r=lhs(0.05, 0.30), loss_mult=lhs(1.0, 3.0),
         eta_p=lhs(0.45, 0.75), eta_m=lhs(0.85, 0.93), K_scale=lhs(0.75, 1.5), rough=lhs(2.25e-5, 6.75e-5),
         hx_scale=lhs(0.75, 1.25))
u = rng.random(NS); a, c, b = 0.80, 0.90, 0.95                       # triangular f_use (U-27)
Fc = (c - a) / (b - a)
S["f_use"] = np.where(u < Fc, a + np.sqrt(u * (b - a) * (c - a)), b - np.sqrt((1 - u) * (b - a) * (b - c)))
IEC = [1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 11.0]
out = []
for i in range(NS):
    k_ins = 0.0443 * S["k_scale"][i]; Ta = S["Ta_C"][i] + K0
    Q, Ts = loss_total(k_ins, Ta, S["wind"][i], S["eps_r"][i])
    E_nom = 16.0 / (0.98 * (S["f_use"][i] - 0.02 * 16 / 24))           # MWh, CALC-07 CB.1
    Q_real = Q * S["loss_mult"][i]
    m_n, dp_n = circuit(1.0, S["rough"][i], S["K_scale"][i], S["hx_scale"][i])
    m_x, dp_x = circuit(1.25, S["rough"][i], S["K_scale"][i], S["hx_scale"][i])
    H_r = 1.10 * dp_x / (rho_c * g); Ps = m_x * g * H_r / S["eta_p"][i]
    mot = next(x for x in IEC if x >= 1.15 * Ps / 1e3)
    P_in = m_n * dp_n / rho_c / (S["eta_p"][i] * S["eta_m"][i])
    out.append(dict(Q_loss_model_kW=Q/1e3, loss_pct_day_model=Q*86400/(E_nom*3.6e9)*100,
                    Q_loss_with_U30_kW=Q_real/1e3, loss_pct_day_with_U30=Q_real*86400/(E_nom*3.6e9)*100,
                    E_nom_MWh=E_nom, dp_pump_normal_kPa=dp_n/1e3, P_shaft_rated_kW=Ps/1e3, motor_kW=mot, P_in_normal_kW=P_in/1e3,
                    Ts_C=Ts-K0))
keys = list(S) ; okeys = list(out[0])
with open(os.path.join(HERE, "p23_uq_samples.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(keys + okeys)
    for i in range(NS): w.writerow([S[k][i] for k in keys] + [out[i][k] for k in okeys])
summ = []
for k in okeys:
    y = np.array([o[k] for o in out])
    summ.append(dict(KPI=k, P5=np.percentile(y, 5), P50=np.percentile(y, 50), P95=np.percentile(y, 95), mean=y.mean(), sd=y.std()))
lp = np.array([o["loss_pct_day_with_U30"] for o in out]); lm = np.array([o["loss_pct_day_model"] for o in out])
mot = np.array([o["motor_kW"] for o in out])
summ.append(dict(KPI="P(loss > 2 %/day), model only", P5="", P50=float(np.mean(lm > 2.0)), P95="", mean="", sd=""))
summ.append(dict(KPI="P(loss > 2 %/day), with U-30 multiplier 1-3", P5="", P50=float(np.mean(lp > 2.0)), P95="", mean="", sd=""))
summ.append(dict(KPI="P(4 kW motor insufficient)", P5="", P50=float(np.mean(mot > 4.0)), P95="", mean="", sd=""))
with open(os.path.join(HERE, "p23_uq_summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(summ[0])); w.writeheader(); w.writerows(summ)
for s in summ: print(s)
print(f"N = {NS}, seed 20261125, Python {sys.version.split()[0]}")
