"""CALC-11 engine — preliminary design of the discharge heat exchangers (E-201, three cases), vent condensers
(E-701), and auxiliary items (N2 package, make-up, heat tracing, control-valve Kv, strainers, pump-head update).
Writes CALC-11_results.json; text is produced by calc11_md.py.

Methods (Equation_Register EQ-X01…X07, Project §23):
  ε-NTU for 1-shell/2N-pass and N shells in series (Incropera et al., standard text — not opened in this phase);
  tube side: Gnielinski with Petukhov friction factor; ΔP = Np[f L/di + 4]ρv²/2 (4 velocity heads per pass, A-118);
  shell side: Kern (1950) h_o = 0.36 (k/De) Re^0.55 Pr^(1/3); ΔP = f Gs² Ds (Nb+1)/(2ρDe), f = exp(0.576 − 0.19 ln Re)
  (standard references, not opened; Kern is a simplified method, ±25 % assumed — U-37).
  U range check against the sourced typical-U table (SRC-54).
"""
import json, math
import numpy as np
import CoolProp.CoolProp as CP

R = "/home/claude/ENERGY025/03_calcs"
C7 = json.load(open(f"{R}/CALC-07_results.json")); C9 = json.load(open(f"{R}/CALC-09_results.json"))
C10 = json.load(open(f"{R}/CALC-10_results_full.json"))
K = 3.6e6

# ---------------------------------------------------------------- properties
T66 = {"T": [300.15, 422.15, 433.15, 477.15, 500.15, 511.15, 566.15, 577.15, 618.15, 633.15],
       "k": [0.1173, 0.11, 0.1091, 0.1051, 0.1029, 0.1018, 0.0954, 0.094, 0.0888, 0.0865],
       "mu": [0.071, 0.001545, 0.001335, 0.000825, 0.000679, 0.000622, 0.000429, 0.000403, 0.000331, 0.000308],
       "cp": [1580, 2010, 2050, 2210, 2290, 2330, 2540, 2590, 2740, 2810],
       "rho": [1003, 921, 914, 882, 866, 857, 814, 805, 772, 757]}
def oil(T):
    x = 1 / T; xs = [1 / t for t in T66["T"]][::-1]
    mu = math.exp(float(np.interp(x, xs, [math.log(m) for m in T66["mu"]][::-1])))   # ln μ – 1/T (P05 reference)
    g = lambda kk: float(np.interp(T, T66["T"], T66[kk]))
    return dict(rho=g("rho"), cp=g("cp"), k=g("k"), mu=mu, src="SRC-03 table")
def water(T, p):
    q = lambda s: CP.PropsSI(s, "T", T, "P", p, "Water")
    return dict(rho=q("D"), cp=q("C"), k=q("L"), mu=q("V"), src="IAPWS-95 (CoolProp)")
def props(fl, T, p):
    return water(T, p) if fl == "water" else oil(T)

# ---------------------------------------------------------------- ε-NTU relations
def eps_counter(NTU, Cr):
    if abs(1 - Cr) < 1e-9: return NTU / (1 + NTU)
    e = math.exp(-NTU * (1 - Cr)); return (1 - e) / (1 - Cr * e)
def eps_12(NTU1, Cr):
    s = math.sqrt(1 + Cr ** 2); e = math.exp(-NTU1 * s)
    return 2 / (1 + Cr + s * (1 + e) / (1 - e))
def eps_N(NTU, Cr, N):
    e1 = eps_12(NTU / N, Cr)
    if abs(1 - Cr) < 1e-9: return N * e1 / (1 + (N - 1) * e1)
    a = ((1 - e1 * Cr) / (1 - e1)) ** N
    return (a - 1) / (a - Cr)
def NTU_for(eps, Cr, f):
    lo, hi = 1e-4, 60.0
    if f(hi) < eps: return None
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) < eps: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

# ---------------------------------------------------------------- film coefficients
def tube_side(m, fl, Tm, p, Nt, Np, di, L):
    pr = props(fl, Tm, p); A1 = math.pi / 4 * di ** 2
    v = m / (pr["rho"] * A1 * Nt / Np)
    Re = pr["rho"] * v * di / pr["mu"]; Pr = pr["mu"] * pr["cp"] / pr["k"]
    f = (0.790 * math.log(Re) - 1.64) ** -2
    Nu = (f / 8) * (Re - 1000) * Pr / (1 + 12.7 * math.sqrt(f / 8) * (Pr ** (2 / 3) - 1))
    h = Nu * pr["k"] / di
    dP = Np * (f * L / di + 4.0) * pr["rho"] * v ** 2 / 2
    return dict(v=v, Re=Re, Pr=Pr, f=f, Nu=Nu, h=h, dP=dP, valid=(3000 <= Re <= 5e6 and 0.5 <= Pr <= 2000), **pr)
def shell_side(m, fl, Tm, p, Ds, B, pitch, do, L):
    pr = props(fl, Tm, p)
    As = (pitch - do) * Ds * B / pitch
    De = 1.10 / do * (pitch ** 2 - 0.907 * do ** 2)          # triangular pitch, derived from the unit-cell hydraulic diameter
    Gs = m / As; us = Gs / pr["rho"]
    Re = Gs * De / pr["mu"]; Pr = pr["mu"] * pr["cp"] / pr["k"]
    h = 0.36 * pr["k"] / De * Re ** 0.55 * Pr ** (1 / 3)
    Nb = max(int(L / B) - 1, 1)
    f = math.exp(0.576 - 0.19 * math.log(Re))
    dP = f * Gs ** 2 * Ds * (Nb + 1) / (2 * pr["rho"] * De)
    return dict(As=As, De=De, Gs=Gs, u=us, Re=Re, Pr=Pr, h=h, Nb=Nb, f=f, dP=dP, valid=(2e3 <= Re <= 1e6), **pr)

DO, WALL = 0.01905, 0.00165; DI = DO - 2 * WALL; PITCH = 1.25 * DO; KW = 45.0      # A-117 tube geometry, CS wall k
RF = {"water": 0.0002, "oil": 0.0002}                                             # A-116 fouling resistances (m²K/W)
AREA_MARGIN = 0.15                                                               # A-115

DP_STORAGE, DP_USER = 50.0e3, 50.0e3      # A-119: ΔP budget storage side = CALC-09 allowance A-088; user side ≤ 0.5 bar
def design_hx(tag, case, hot, cold, Q, Nmax=6, L_try=(2.44, 3.66, 4.88, 6.10), vt_target=1.2, Fmin=0.80):
    """hot/cold: dict(fl, Tin, Tout, p, side ('tube'|'shell'), m). Q = duty on the cold side + casing loss handled by caller."""
    Ch = hot["m"] * (props(hot["fl"], 0.5 * (hot["Tin"] + hot["Tout"]), hot["p"])["cp"])
    Ch = Q / (hot["Tin"] - hot["Tout"]); Cc = Q / (cold["Tout"] - cold["Tin"])
    Cmin, Cmax = min(Ch, Cc), max(Ch, Cc); Cr = Cmin / Cmax
    eps = Q / (Cmin * (hot["Tin"] - cold["Tin"]))
    dT1 = hot["Tin"] - cold["Tout"]; dT2 = hot["Tout"] - cold["Tin"]
    LMTD = (dT1 - dT2) / math.log(dT1 / dT2)
    NTU_cf = NTU_for(eps, Cr, lambda n: eps_counter(n, Cr))
    shells = []
    for N in range(1, Nmax + 1):
        ntu = NTU_for(eps, Cr, lambda n: eps_N(n, Cr, N))
        shells.append(dict(N=N, NTU=ntu, F=(NTU_cf / ntu if ntu else None), eps1_max=eps_12(60 / N, Cr)))
    tube, shell = (hot, cold) if hot["side"] == "tube" else (cold, hot)
    Tm_t = 0.5 * (tube["Tin"] + tube["Tout"]); Tm_s = 0.5 * (shell["Tin"] + shell["Tout"])
    lim = {"storage": DP_STORAGE, "user": DP_USER}
    lim_t = lim["storage" if tube is hot else "user"]; lim_s = lim["storage" if shell is hot else "user"]
    best = None; tried = 0
    configs = [("1-2N", s["N"], 2) for s in shells if s["F"] and s["F"] >= Fmin][:3] + \
              [("1-2N", s["N"], 4) for s in shells if s["F"] and s["F"] >= Fmin][:3] + [("1-1", n, 1) for n in range(1, 5)]
    for typ, N, Np in configs:
        NTU = NTU_cf if typ == "1-1" else next(x["NTU"] for x in shells if x["N"] == N)
        F = 1.0 if typ == "1-1" else NTU_cf / NTU
        for L in L_try:
            for bfr in (0.3, 0.45, 0.6, 0.8, 1.0):
                U = 800.0
                for it in range(80):
                    A_inst = NTU * Cmin / U * (1 + AREA_MARGIN)
                    Nt = max(int(math.ceil(A_inst / (N * math.pi * DO * L) / Np)) * Np, Np)
                    Db = math.sqrt(4 * Nt * 0.866 * PITCH ** 2 / 0.90 / math.pi)
                    Ds = Db + 0.015
                    B = bfr * Ds
                    t = tube_side(tube["m"], tube["fl"], Tm_t, tube["p"], Nt, Np, DI, L)
                    sh = shell_side(shell["m"], shell["fl"], Tm_s, shell["p"], Ds, B, PITCH, DO, L)
                    Uo = 1 / (1 / sh["h"] + RF[shell["fl"]] + DO * math.log(DO / DI) / (2 * KW) + DO / DI * RF[tube["fl"]] + DO / (DI * t["h"]))
                    if abs(Uo - U) < 1e-6: break
                    U = 0.5 * (U + Uo)
                Uc = 1 / (1 / sh["h"] + DO * math.log(DO / DI) / (2 * KW) + DO / (DI * t["h"]))
                tried += 1
                A_i = N * Nt * math.pi * DO * L
                ok = (t["dP"] * N <= lim_t and sh["dP"] * N <= lim_s and t["v"] >= 0.5 and t["Re"] >= 1e4 and sh["Re"] >= 2e3
                      and t["valid"] and sh["valid"] and 0.2 <= bfr * Ds / Ds <= 1.0)
                cand = dict(type=typ, N=N, Np=Np, L=L, B_Ds=bfr, Nt=Nt, Db=Db, Ds=Ds, B=B, tube=t, shell=sh, U=Uo, U_clean=Uc,
                            A_req=NTU * Cmin / Uo, A_inst=A_i, NTU=NTU, F=F, it=it, ok=ok)
                score = (0 if ok else 1, N, A_i)
                if best is None or score < best[0]: best = (score, cand)
    d = best[1]
    N = d["N"]
    d.update(tag=tag, case=case, Q=Q, Ch=Ch, Cc=Cc, Cr=Cr, eps=eps, LMTD=LMTD, dT1=dT1, dT2=dT2, NTU_cf=NTU_cf, shells=shells, n_tried=tried,
             dP_tube=d["tube"]["dP"] * N, dP_shell=d["shell"]["dP"] * N,
             margin=d["A_inst"] / d["A_req"] - 1, hot=hot, cold=cold, tube_fluid=tube["fl"], shell_fluid=shell["fl"],
             tube_stream=("storage" if tube is hot else "user"), shell_stream=("storage" if shell is hot else "user"),
             UA_check=Q / (d["F"] if False else 1))
    return d

# ---------------------------------------------------------------- design inputs from CALC-10 (design case, D2 period averages)
def d2(cn, k): return C10[f"{cn}|design"]["periods"]["D2"]["acc"].get(k, 0.0)
OUT = {"hx": {}, "aux": {}}
p_u = 15.0e5; mu_user = 2.0e6 / (CP.PropsSI("H", "T", 453.15, "P", p_u, "Water") - CP.PropsSI("H", "T", 413.15, "P", p_u, "Water"))
for cn, fl, p_s, side in [("Base", "water", C7["base"]["p_op_bar"] * 1e5, "tube"), ("Alt-1", "oil", 3.0e5, "shell"), ("Alt-2", "oil", 3.0e5, "shell")]:
    m_s = d2(cn, "m_S201") / (6 * 3600); Tin = d2(cn, "mT_S201") / d2(cn, "m_S201")
    Tout = {"Base": 423.15, "Alt-1": 433.15, "Alt-2": 423.15}[cn]
    Q = 2.0e6 + {"Base": 2e3, "Alt-1": 3e3, "Alt-2": 3e3}[cn]            # duty on storage side incl. casing loss (A-104)
    hot = dict(fl=fl, Tin=Tin, Tout=Tout, p=p_s, side=side, m=m_s)
    cold = dict(fl="water", Tin=413.15, Tout=453.15, p=p_u, side=("shell" if side == "tube" else "tube"), m=mu_user)
    OUT["hx"][cn] = design_hx("E-201", cn, hot, cold, Q)

# ---------------------------------------------------------------- off-design checks for E-201 (rating at fixed area)
def rate(d, m_hot, Thin, m_cold, Tcin):
    """Counterflow-equivalent rating with the selected N shells; U scaled by film-coefficient flow dependence (h ∝ ṁ^0.8 tube, ṁ^0.55 shell)."""
    t, s = d["tube"], d["shell"]
    ft = (m_hot / d["hot"]["m"] if d["tube_stream"] == "storage" else m_cold / d["cold"]["m"]) ** 0.8
    fs = (m_hot / d["hot"]["m"] if d["shell_stream"] == "storage" else m_cold / d["cold"]["m"]) ** 0.55
    hi, ho = t["h"] * ft, s["h"] * fs
    U = 1 / (1 / ho + RF[d["shell_fluid"]] + DO * math.log(DO / DI) / (2 * KW) + DO / DI * RF[d["tube_fluid"]] + DO / (DI * hi))
    Ch = m_hot * props(d["hot"]["fl"], 0.5 * (Thin + d["hot"]["Tout"]), d["hot"]["p"])["cp"]
    Cc = m_cold * props("water", 433.15, p_u)["cp"]
    Cmin, Cmax = min(Ch, Cc), max(Ch, Cc); Cr = Cmin / Cmax
    e = eps_counter(U * d["A_inst"] / Cmin, Cr) if d["type"] == "1-1" else eps_N(U * d["A_inst"] / Cmin, Cr, d["N"])
    Q = e * Cmin * (Thin - Tcin)
    return dict(U=U, Q=Q, Th_out=Thin - Q / Ch, Tc_out=Tcin + Q / Cc)
for cn, d in OUT["hx"].items():
    d["checks"] = {
        "normal (as designed, clean+fouled area margin)": rate(d, d["hot"]["m"], d["hot"]["Tin"], d["cold"]["m"], 413.15),
        "turndown 30 % (both flows 0.30×)": rate(d, 0.3 * d["hot"]["m"], d["hot"]["Tin"], 0.3 * d["cold"]["m"], 413.15),
        "upset: storage inlet −10 K (late discharge), storage flow 1.25×": rate(d, 1.25 * d["hot"]["m"], d["hot"]["Tin"] - 10, d["cold"]["m"], 413.15),
        "upset: user return +10 K (150 °C)": rate(d, d["hot"]["m"], d["hot"]["Tin"], d["cold"]["m"], 423.15)}

# ---------------------------------------------------------------- pump-head update with computed HX-D storage-side ΔP (closes OI-34 for P11)
upd = {}
for cn, key in [("Base", "Base P-201"), ("Alt-1", "Alt-1 P-201"), ("Alt-2", "Alt-2 P-201")]:
    d = OUT["hx"][cn]; dP_hx = d["dP_tube"] if d["tube_stream"] == "storage" else d["dP_shell"]
    pm = C9["pumps"][key]; dp_old = pm["dp_kPa"]["normal"]
    dp_new = dp_old - 50.0 + dP_hx / 1e3
    fl = "water" if cn == "Base" else "oil"
    rho = props(fl, 423.15 if cn == "Base" else 433.15, 23.2e5)["rho"]   # P16 INC-07: suction temperature of the CALC-09 hydraulic basis (Alt-2 160 °C, Line_List; DR-65)
    Qv = C9["flows"][cn]["dis"] / rho
    H_new = dp_new * 1e3 / (rho * 9.80665)
    # rated point (P16 INC-07): CALC-09 Δp at 1.25 × flow with the A-088 HX term (0.5 bar × 1.25²) replaced by the computed
    # HX-D ΔP × 1.25²; static and line terms stay as evaluated by CALC-09 (the previous version scaled the whole Δp by 1.25²)
    dp_max_new = pm["dp_kPa"]["max"] - (50.0 - dP_hx / 1e3) * 1.25 ** 2
    P_sh_rated = 1.25 * Qv * dp_max_new * 1e3 * 1.10 / 0.60
    upd[cn] = dict(dP_hx_kPa=dP_hx / 1e3, dp_old_kPa=dp_old, dp_new_kPa=dp_new, H_old_m=pm["dp_kPa"]["normal"] * 1e3 / (rho * 9.80665),
                   H_new_m=H_new, P_shaft_rated_old_kW=pm["P_shaft_kW"], P_shaft_rated_new_kW=P_sh_rated / 1e3, dp_max_new_kPa=dp_max_new, motor_kW=pm["motor_kW"],
                   motor_ok=P_sh_rated / 1e3 * 1.15 <= pm["motor_kW"])
OUT["pump_update"] = upd

# ---------------------------------------------------------------- vent condensers E-701 (screening; SRC-54 U ranges)
b = C10["Base|design"]["summary"]; a1 = C10["Alt-1|design"]["summary"]
vc = json.load(open(f"{R}/CALC-10_screening.json"))["VC"]
Th_b = b["Th_range"][1]; Tc_b = b["Tc_range"][1]
Q_avg_b = vc["Base"]["Q_rec"] / (7 * 3600); Q_des_b = 1.5 * Q_avg_b
m_cool = 1.0; cpc = CP.PropsSI("C", "T", Tc_b, "P", 23.2e5, "Water"); Tco = Tc_b + Q_des_b / (m_cool * cpc)
Tvo = vc["Base"]["T_cond"]
L_b = ((Th_b - Tco) - (Tvo - Tc_b)) / math.log((Th_b - Tco) / (Tvo - Tc_b))
U_b = 500.0     # SRC-54 'vapours with some non-condensibles – water' 500–700 (lower bound)
OUT["aux"]["E-701 Base"] = dict(Q_avg=Q_avg_b, Q_des=Q_des_b, U=U_b, LMTD=L_b, A_req=Q_des_b / (U_b * L_b), A_inst=1.25 * Q_des_b / (U_b * L_b),
                               T_vin=Th_b, T_vout=Tvo, T_cin=Tc_b, T_cout=Tco, m_cool=m_cool, cond=vc["Base"]["recovered"], vent_after=vc["Base"]["mv_out"])
Th_1 = a1["Th_range"][1]; Tc_1 = a1["Tc_range"][1]; Tvo1 = vc["Alt-1"]["T_cond"]
mvap = a1["m_V702v"]; mN = a1["m_V702N"]
E1 = mvap * (221e3 + oil(0.5 * (Th_1 + Tvo1))["cp"] * (Th_1 - Tvo1)) + mN * 1040 * (Th_1 - Tvo1)
Q_avg_1 = E1 / (7 * 3600); Q_des_1 = max(1000.0, 3 * Q_avg_1)
Tco1 = Tc_1 + 1.0
L_1 = ((Th_1 - Tco1) - (Tvo1 - Tc_1)) / math.log((Th_1 - Tco1) / (Tvo1 - Tc_1))
U_1 = 20.0      # SRC-54 'gases (p = atm) – water' coolers 5–35 → gas-film controlled (N2 ≈ 73 mol %)
OUT["aux"]["E-701 Alt-1"] = dict(Q_avg=Q_avg_1, Q_des=Q_des_1, U=U_1, LMTD=L_1, A_req=Q_des_1 / (U_1 * L_1), A_inst=1.5 * Q_des_1 / (U_1 * L_1),
                                T_vin=Th_1, T_vout=Tvo1, T_cin=Tc_1, T_cout=Tco1, cond=vc["Alt-1"]["recovered"])

# ---------------------------------------------------------------- N2 package and make-up (base); rates from CALC-10 periods
pers = C10["Base|design"]["periods"]
rates = {n: p["acc"].get("m_U601", 0) / ((p["dt"]) / 3600) for n, p in pers.items()}
peak = max(rates.values()); des_N2 = max(15.0, 1.5 * peak)
n = des_N2 / 3600 / 0.0280134; W_iso = n * 8.314462618 * 298.15 * math.log(26.0 / 7.0)
OUT["aux"]["PK-601"] = dict(rates_kg_h=rates, peak=peak, design_kg_h=des_N2, day_kg=b["m_U601"], W_iso_W=W_iso, W_est_kW=W_iso / 0.5 / 1e3)
mk_with_M4 = vc["Base"]["mv_out"] + 10.0
OUT["aux"]["PK-704"] = dict(without_M4=b["m_M704"], with_M4=mk_with_M4, design_kg_h=10.0, tank_m3=1.0, days=1.0e3 / mk_with_M4)

# ---------------------------------------------------------------- min-flow valve FV-401 (base) Kv; strainers; heat tracing
rho150 = CP.PropsSI("D", "T", 423.15, "P", 23.2e5, "Water")
Q401 = 0.30 * C9["flows"]["Base"]["dis"] / rho150 * 3600
dp401 = 1.25 * C9["pumps"]["Base P-201"]["H_r"] * rho150 * 9.80665 / 1e5
OUT["aux"]["FV-401"] = dict(Q_m3h=Q401, dp_bar=dp401, Kv=Q401 * math.sqrt(rho150 / 1000 / dp401), Kv_sel=1.25 * Q401 * math.sqrt(rho150 / 1000 / dp401))
for cn in ["Alt-1", "Alt-2"]:
    r = oil(433.15)["rho"]; Q = 0.30 * C9["flows"][cn]["dis"] / r * 3600
    H = C9["pumps"][f"{cn} P-201"]["H_r"]; dp = 1.25 * H * r * 9.80665 / 1e5
    OUT["aux"][f"FV-401 {cn}"] = dict(Q_m3h=Q, dp_bar=dp, Kv=Q * math.sqrt(r / 1000 / dp), Kv_sel=1.25 * Q * math.sqrt(r / 1000 / dp))
C8 = json.load(open(f"{R}/CALC-08_results.json"))
import pipe_lengths as PLB   # P16 INC-04: single pipe-length basis (all oil lines incl. R-401 are traced)
_La1, _La2 = PLB.physical("Alt-1"), PLB.physical("Alt-2")
OUT["aux"]["HT oil lines"] = dict(q_W_m=C8["tracing"]["q_W_per_m"], L_alt1=_La1, L_alt2=_La2,
                                   P_alt1_kW=C8["tracing"]["q_W_per_m"] * _La1 / 1e3, P_alt2_kW=C8["tracing"]["q_W_per_m"] * _La2 / 1e3)
json.dump(OUT, open(f"{R}/CALC-11_results.json", "w"), indent=1, default=float)
for cn, d in OUT["hx"].items():
    print(cn, d["type"], "ok", d["ok"], "Q", d["Q"], "LMTD %.2f" % d["LMTD"], "eps %.3f Cr %.3f" % (d["eps"], d["Cr"]), "N", d["N"], "F %.3f" % d["F"],
          "U %.0f Uc %.0f" % (d["U"], d["U_clean"]), "A_req %.1f inst %.1f" % (d["A_req"], d["A_inst"]), "L", d["L"], "Np", d["Np"], "Nt", d["Nt"],
          "Ds %.3f" % d["Ds"], "vt %.2f" % d["tube"]["v"], "Re_t %.0f" % d["tube"]["Re"], "Re_s %.0f" % d["shell"]["Re"],
          "hi %.0f ho %.0f" % (d["tube"]["h"], d["shell"]["h"]), "dPt %.1f dPs %.1f kPa" % (d["dP_tube"] / 1e3, d["dP_shell"] / 1e3))
    print("   shells", [(s["N"], round(s["F"], 3) if s["F"] else None) for s in d["shells"]])
    for k, v in d["checks"].items(): print("   ", k, {kk: round(vv, 2) for kk, vv in v.items()})
print(json.dumps(OUT["pump_update"], indent=0, default=float)[:1500])
print({k: v for k, v in OUT["aux"].items()})
