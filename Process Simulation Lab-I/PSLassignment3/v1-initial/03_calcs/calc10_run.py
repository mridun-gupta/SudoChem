"""CALC-10 driver: runs the cycle model for the three configurations and the improvement/sensitivity
variants, evaluates mass/energy/entropy/exergy balances per period and per cycle, and writes
CALC-10_results.json, stream-table CSVs and figures. Report text: calc10_report.py.
"""
import json, math, csv, os, sys, time
import numpy as np
import CoolProp.CoolProp as CP
from scipy.optimize import brentq
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/ENERGY025/03_calcs")
import calc10_engine as E
from calc10_props import T0, P0, RU, OIL, rho_oil, pv_oil, M_T66, DHVAP_T66, H_W0, S_W0, H_N2_0, S_N2_0, N2

R = E.R
HR = 3600.0; KWH = 3.6e6
M_N2, M_H2O = 0.0280134, 0.01801528
EPS_FLOOR = 1.0     # kg per period, A§7.12 / DR-10 (A-114)

def vent_throttle(cfg, mN, mv, H, S):
    """Isenthalpic throttling of the vented gas to P0 (vent valve inside the boundary). Returns T_v, S_after,
    and component exergy (each component referred to its own dead state: pure N2 at T0,P0; liquid water/oil at T0,P0)."""
    if mN + mv <= 0: return None
    water = cfg["kind"] == "water"
    Mv = M_H2O if water else M_T66
    nN, nv = mN / M_N2, mv / Mv; yN, yv = nN / (nN + nv), nv / (nN + nv)
    def hv(T):
        if mv <= 0: return 0.0
        return CP.PropsSI("H", "T", T, "P", yv * P0, "Water") if water else OIL.H(T) + DHVAP_T66
    def sv(T):
        if mv <= 0: return 0.0
        if water: return CP.PropsSI("S", "T", T, "P", yv * P0, "Water")
        return OIL.S(T) + DHVAP_T66 / T - RU / M_T66 * math.log(yv * P0 / pv_oil(T))
    f = lambda T: mN * CP.PropsSI("H", "T", T, "P", yN * P0, "Nitrogen") + mv * hv(T) - H
    Tlo = 380.0 if water else 420.0
    Tv = brentq(f, Tlo, 620.0, xtol=1e-6)
    Sa = mN * CP.PropsSI("S", "T", Tv, "P", yN * P0, "Nitrogen") + mv * sv(Tv)
    h0v = H_W0 if water else 0.0; s0v = S_W0 if water else 0.0
    X = H - T0 * Sa - mN * (H_N2_0 - T0 * S_N2_0) - mv * (h0v - T0 * s0v)
    return dict(Tv=Tv, S=Sa, X=X, yN=yN, yv=yv)

def post(r):
    cfg, LM, per, acc = r["cfg"], r["LM"], r["per"], r["acc"]
    water = cfg["kind"] == "water"; Ta = LM.Ta; cn = cfg["cn"]
    h0m, s0m = (H_W0, S_W0) if water else (0.0, 0.0)
    hN0 = H_N2_0 - T0 * S_N2_0
    def Xs(H, S, m, h0=h0m, s0=s0m): return H - T0 * S - m * (h0 - T0 * s0)
    out = dict(periods={}, cn=cn)
    oil_liq = 0.0   # cumulative change of oil liquid in the tank (make-up − drain − evaporation)
    cyc = {k: 0.0 for k in ["m_in_t", "m_out_t", "dM_t", "m_in_o", "m_out_o", "E_in_t", "E_out_t", "dE_t", "E_in_o", "E_out_o",
                            "S_in_t", "S_out_t", "dS_t", "Sgen_t_bal", "Sgen_t_con", "Sgen_o_bal", "Sgen_o_con", "X_in_o", "X_out_o",
                            "dX_t", "XD_o_bal", "vent_Sgen", "X_V702", "dMN", "mN_in", "mN_out", "dMw", "mw_in", "mw_out", "dMo", "mo_in", "mo_out"]}
    for name, p in per.items():
        a = p["acc"]; g = lambda k: a.get(k, 0.0)
        (mNa, mva, Vga), (mNb, mvb, Vgb) = p["gas"]
        stA, stB = p["stA"], p["stB"]
        dt = (p["t"][1] - p["t"][0]) * HR
        # ---------------- component masses in the tank CV
        if water:
            Mw_a = stA["Mh"] + stA["Mc"] + mva; Mw_b = stB["Mh"] + stB["Mc"] + mvb
            dMw = Mw_b - Mw_a; dMo = 0.0
            mw_in = g("m_S103") + g("m_S202") + g("m_M704"); mw_out = g("m_S104") + g("m_S201t") + g("m_V702v") + g("m_W703")
            mo_in = mo_out = 0.0
        else:
            d_oil_liq = g("m_M704") - g("m_W703") - g("m_evap")
            dMo = d_oil_liq + (mvb - mva); dMw = 0.0
            mo_in = g("m_S103") + g("m_S202") + g("m_M704"); mo_out = g("m_S104") + g("m_S201t") + g("m_V702v") + g("m_W703")
            mw_in = mw_out = 0.0
        dMN = mNb - mNa
        m_in_t = mw_in + mo_in + g("m_U601"); m_out_t = mw_out + mo_out + g("m_V702N"); dM_t = dMw + dMo + dMN
        eps_t = 100 * (m_in_t - m_out_t - dM_t) / max(m_in_t, EPS_FLOOR)
        m_in_o = g("m_S101") + g("m_S301") + g("m_U601") + g("m_M704")
        m_out_o = g("m_S102") + g("m_S302") + g("m_V702N") + g("m_V702v") + g("m_W703")
        eps_o = 100 * (m_in_o - m_out_o - dM_t) / max(m_in_o, EPS_FLOOR)
        epsN = 100 * (g("m_U601") - g("m_V702N") - dMN) / max(g("m_U601"), EPS_FLOOR)
        if water: eps_c = 100 * (mw_in - mw_out - dMw) / max(mw_in, EPS_FLOOR)
        else: eps_c = 100 * (mo_in - mo_out - dMo) / max(mo_in, EPS_FLOOR)
        # ---------------- energy (A§8.15) — tank CV (rigid, constant p: dU = dH) and overall boundary
        E_in_t = g("H_S103") + g("H_S202") + g("H_M704") + g("H_U601")
        E_out_t = g("H_S104") + g("H_S201t") + g("H_V702") + g("H_W703") + g("Q_tank")
        dE_t = p["H"][1] - p["H"][0]
        Q_all = g("Q_tank") + g("Q_line") + g("Q_hx_shell") + g("Q_drive")
        E_el = g("E_P201") + g("E_P101")
        E_in_o = g("H_S101") + g("W_field") + g("H_S301") + g("H_U601") + g("H_M704") + E_el
        E_out_o = g("H_S102") + g("W_out_S102") + g("H_S302") - g("W_user") + g("H_V702") + g("H_W703") + Q_all
        # ---------------- entropy
        vt = vent_throttle(cfg, g("m_V702N"), g("m_V702v"), g("H_V702"), g("S_V702t"))
        S_V_after = vt["S"] if vt else 0.0
        Sg_vent = (S_V_after - g("S_V702t")) if vt else 0.0
        S_in_t = g("S_S103") + g("S_S202") + g("S_M704") + g("S_U601")
        S_out_t = g("S_S104") + g("S_S201t") + g("S_V702t") + g("S_W703")
        dS_t = p["S"][1] - p["S"][0]
        Sgen_t_bal = dS_t + S_out_t - S_in_t + g("Q_tank") / Ta
        Sgen_t_con = g("sg_tank_loss") + g("sg_tank_mix") + g("sg_tank_exch") + g("sg_n2_adm")
        S_in_o = g("S_S101") + g("S_S301") + g("S_U601") + g("S_M704")
        S_out_o = g("S_S102") + g("S_S302") + S_V_after + g("S_W703")
        Sgen_o_bal = dS_t + S_out_o - S_in_o + Q_all / Ta
        src = {"tank_loss": g("sg_tank_loss"), "tank_internal": g("sg_tank_mix") + g("sg_tank_exch") + g("sg_n2_adm"),
               "line_loss": g("sg_line_loss"), "friction_pump": g("sg_friction"), "drive": g("sg_drive"), "hxd": g("sg_hxd"),
               "vent_throttle": Sg_vent}
        Sgen_o_con = sum(src.values())
        # ---------------- exergy
        X_S101 = Xs(g("H_S101"), g("S_S101"), g("m_S101")) + g("W_field")
        X_S102 = Xs(g("H_S102"), g("S_S102"), g("m_S102")) + g("W_out_S102")
        X_S301 = Xs(g("H_S301"), g("S_S301"), g("m_S301"), H_W0, S_W0)
        X_S302 = Xs(g("H_S302"), g("S_S302"), g("m_S302"), H_W0, S_W0) - g("W_user")
        X_U601 = g("H_U601") - T0 * g("S_U601") - g("m_U601") * hN0
        X_M704 = Xs(g("H_M704"), g("S_M704"), g("m_M704"))
        X_W703 = Xs(g("H_W703"), g("S_W703"), g("m_W703"))
        X_V702 = vt["X"] if vt else 0.0
        X_heat = Q_all * (1 - T0 / Ta)
        if water:
            Xa = p["H"][0] - T0 * p["S"][0] - Mw_a * (h0m - T0 * s0m) - mNa * hN0
            Xb = p["H"][1] - T0 * p["S"][1] - Mw_b * (h0m - T0 * s0m) - mNb * hN0
        else:   # composite and oil referenced to T0 (h0 = s0 = 0); oil vapour referenced to liquid oil at T0
            Xa = p["H"][0] - T0 * p["S"][0] - mNa * hN0
            Xb = p["H"][1] - T0 * p["S"][1] - mNb * hN0
        dX_t = Xb - Xa
        X_in_o = X_S101 + X_S301 + X_U601 + X_M704 + E_el
        X_out_o = X_S102 + X_S302 + X_V702 + X_W703 + X_heat
        XD_o_bal = X_in_o - X_out_o - dX_t
        rec = dict(dt=dt, mode=p["mode"],
                   mass=dict(m_in_t=m_in_t, m_out_t=m_out_t, dM_t=dM_t, eps_t=eps_t, eps_o=eps_o, eps_N2=epsN, eps_medium=eps_c,
                             m_in_o=m_in_o, m_out_o=m_out_o, dMN=dMN, dMw=dMw, dMo=dMo),
                   energy=dict(E_in_t=E_in_t, E_out_t=E_out_t, dE_t=dE_t, res_t=E_in_t - E_out_t - dE_t,
                               E_in_o=E_in_o, E_out_o=E_out_o, res_o=E_in_o - E_out_o - dE_t, Q_all=Q_all, E_el=E_el),
                   entropy=dict(dS_t=dS_t, Sgen_t_bal=Sgen_t_bal, Sgen_t_con=Sgen_t_con, Sgen_o_bal=Sgen_o_bal, Sgen_o_con=Sgen_o_con, src=src),
                   exergy=dict(X_S101=X_S101, X_S102=X_S102, X_S301=X_S301, X_S302=X_S302, X_U601=X_U601, X_M704=X_M704,
                               X_W703=X_W703, X_V702=X_V702, X_heat=X_heat, dX_t=dX_t, XD_o_bal=XD_o_bal, XD_o_gs=T0 * Sgen_o_bal,
                               X_t_start=Xa, X_t_end=Xb),
                   vent=vt, acc=a, stA=stA, stB=stB, gasA=(mNa, mva, Vga), gasB=(mNb, mvb, Vgb))
        out["periods"][name] = rec
        for k, v in [("m_in_t", m_in_t), ("m_out_t", m_out_t), ("dM_t", dM_t), ("m_in_o", m_in_o), ("m_out_o", m_out_o),
                     ("E_in_t", E_in_t), ("E_out_t", E_out_t), ("dE_t", dE_t), ("E_in_o", E_in_o), ("E_out_o", E_out_o),
                     ("S_in_t", S_in_t), ("S_out_t", S_out_t), ("dS_t", dS_t), ("Sgen_t_bal", Sgen_t_bal), ("Sgen_t_con", Sgen_t_con),
                     ("Sgen_o_bal", Sgen_o_bal), ("Sgen_o_con", Sgen_o_con), ("X_in_o", X_in_o), ("X_out_o", X_out_o), ("dX_t", dX_t),
                     ("XD_o_bal", XD_o_bal), ("vent_Sgen", Sg_vent), ("X_V702", X_V702), ("dMN", dMN), ("mN_in", g("m_U601")),
                     ("mN_out", g("m_V702N")), ("dMw", dMw), ("mw_in", mw_in), ("mw_out", mw_out), ("dMo", dMo), ("mo_in", mo_in), ("mo_out", mo_out)]:
            cyc[k] += v
    # ---------------- cycle summary
    tot = lambda k: sum(p["acc"].get(k, 0.0) for p in out["periods"].values())
    srcs = {}
    for p in out["periods"].values():
        for k, v in p["entropy"]["src"].items(): srcs[k] = srcs.get(k, 0.0) + v
    cyc["eps_t"] = 100 * (cyc["m_in_t"] - cyc["m_out_t"] - cyc["dM_t"]) / max(cyc["m_in_t"], EPS_FLOOR)
    cyc["eps_o"] = 100 * (cyc["m_in_o"] - cyc["m_out_o"] - cyc["dM_t"]) / max(cyc["m_in_o"], EPS_FLOOR)
    cyc["eps_N2"] = 100 * (cyc["mN_in"] - cyc["mN_out"] - cyc["dMN"]) / max(cyc["mN_in"], EPS_FLOOR)
    E_ch = tot("H_S101") + tot("W_field") - tot("H_S102") - tot("W_out_S102")
    E_dis = tot("H_S201") - tot("H_S202")
    E_use = tot("H_S302") - tot("H_S301")          # thermal duty delivered to the user (equal-pressure basis)
    W_el = tot("E_P201") + tot("E_P101")
    pers = out["periods"].values()
    X_ch = sum(p["exergy"]["X_S101"] - p["exergy"]["X_S102"] for p in pers)
    X_use = sum(p["exergy"]["X_S302"] - p["exergy"]["X_S301"] for p in pers)
    X_N2 = sum(p["exergy"]["X_U601"] for p in pers); X_mu = sum(p["exergy"]["X_M704"] for p in pers)
    X_waste = {"heat_loss": sum(p["exergy"]["X_heat"] for p in pers), "vent_gas": sum(p["exergy"]["X_V702"] for p in pers),
               "drain": sum(p["exergy"]["X_W703"] for p in pers)}
    XD = {k: T0 * v for k, v in srcs.items()}
    # EQ-E05 stratification / thermocline degradation add-on (parametric; not part of the two-zone ODE)
    Th_m = np.mean([x[1] for x in r["log"]]); Tc_m = np.mean([x[2] for x in r["log"]])
    if cn == "Alt-2":
        strat = dict(applicable=False, note="internal concrete–HTF approach (δ = 10 K) already modelled; no separate mixing zone")
    else:
        if water:
            Mtz = (1 - E.F_USE[cn]) * cfg["M_act"] * E.A["f_mix"]; Hf, Sf, Tinv = cfg["W"].H, cfg["W"].S, cfg["W"].T_of_h
        else:
            Mtz = (1 - E.F_USE[cn]) * cfg["M_store"] * E.A["f_mix"]; Hf, Sf, Tinv = cfg["mat"].H, cfg["mat"].S, cfg["mat"].T_of_h
        Tmix = Tinv(0.5 * (Hf(Th_m) + Hf(Tc_m)))
        Sg = 0.5 * Mtz * (Sf(Tmix) - Sf(Th_m)) + 0.5 * Mtz * (Sf(Tmix) - Sf(Tc_m))
        strat = dict(applicable=True, M_tz=Mtz, Th=Th_m, Tc=Tc_m, Tmix=Tmix, Sgen=Sg, XD=T0 * Sg)
    log = r["log"]
    summary = dict(
        mch=r["mch"], mk=r["mk"], mu=r["mu"], res_h=r["res_h"], st0=r["st0"], st_end=r["st_end"],
        Mh_min=min(x[3] for x in log), Mh_max=max(x[3] for x in log), M_store=cfg["M_store"],
        Th_range=(min(x[1] for x in log), max(x[1] for x in log)), Tc_range=(min(x[2] for x in log), max(x[2] for x in log)),
        Vg_range=(min(x[5] for x in log), max(x[5] for x in log)),
        E_ch=E_ch, E_dis=E_dis, E_use=E_use, W_el=W_el, W_field=tot("W_field"), W_out=tot("W_out_S102"),
        Q_tank=tot("Q_tank"), Q_line=tot("Q_line"), Q_line_restart=tot("Q_line_restart"), W_user=tot("W_user"), Q_hx=tot("Q_hx_shell"), Q_drive=tot("Q_drive"),
        m_U601=tot("m_U601"), m_V702N=tot("m_V702N"), m_V702v=tot("m_V702v"), m_M704=tot("m_M704"), m_W703=tot("m_W703"),
        E_P201=tot("E_P201"), E_P101=tot("E_P101"),
        eta_st=E_dis / E_ch, eta_rt=E_use / E_ch, eta_HXD=E_use / E_dis,
        X_ch=X_ch, X_use=X_use, X_N2=X_N2, X_mu=X_mu, X_waste=X_waste, XD=XD, XD_total=sum(XD.values()),
        XD_bal=sum(p["exergy"]["XD_o_bal"] for p in pers),
        eta_ex_KPI=X_use / (X_ch + W_el), eta_ex_all=X_use / (X_ch + W_el + X_N2 + X_mu),
        strat=strat, cycle=cyc, hist=r["hist"],
        n_unconv=r["acc"].get("n_unconv", 0), it_max=r["acc"].get("it_max", 0))
    out["summary"] = summary
    out["log"] = [list(x) for x in log]
    return out

RUNS = []
for cn in ["Base", "Alt-1", "Alt-2"]:
    RUNS += [(cn, "design", {}), (cn, "M1_insulation", dict(t_ins_add=0.10, t_pipe=0.125)),
             (cn, "M2_throttling", dict(vfd=False)), (cn, "cold_day", dict(Ta=275.15))]
RUNS += [("Base", "M3_cold_cushion", dict(gas="cold"))]

def worker(job):
    cn, var, kw = job
    t = time.time()
    r = E.solve(cn, **kw)
    o = post(r); o["var"] = var; o["kw"] = kw; o["runtime_s"] = time.time() - t
    o["cfg_info"] = dict(T101=r["cfg"]["T101"], Tret_hx=r["cfg"]["Tret_hx"], dint=r["cfg"]["dint"], p=r["cfg"]["p"],
                         p102=r["cfg"]["p102"], t_ins=r["cfg"]["t_ins"], gas=r["cfg"]["gas"], M_store=r["cfg"]["M_store"],
                         M_oil=r["cfg"].get("M_oil"), Ta=r["LM"].Ta)
    return (cn, var), o

if __name__ == "__main__":
    with Pool(min(len(RUNS), os.cpu_count() or 4)) as pool:
        res = dict(pool.map(worker, RUNS))
    J = {f"{cn}|{var}": v for (cn, var), v in res.items()}
    json.dump(J, open(f"{R}/CALC-10_results_full.json", "w"), default=float)
    print("done", {k: round(v["runtime_s"]) for k, v in J.items()})
