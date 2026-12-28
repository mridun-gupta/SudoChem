"""Material balance of the green-methanol flowsheet (statement Section 20 module material_balance).

Order of calculation (process-flow order, one tear stream):
  1  fresh CO2 (S1) -> K-101 four intercooled stages -> S2 ; fresh H2 (S3) -> K-102 -> S4
  2  tear stream = recycle gas S5 (component flows). Wegstein iteration on
        S6 = S2 + S4 + S5 -> E-201 (cold) -> S7 -> R-201 equilibrium at T_R + dT_app -> S8
        -> E-201 (hot) -> S9 -> E-202 -> S10 -> V-201 flash at T_sep, P_sep -> S11 (vapour) + S14 (crude)
        S11 -> purge S12 + recycle S13 -> K-201 -> S5(new)
  3  S14 -> let-down valve -> V-202 isenthalpic flash -> off-gas S15 + liquid S16
  4  S16 -> E-301 (feed/bottoms interchanger) -> S17 -> T-301 McCabe-Thiele -> product S18, vent S19, bottoms S20
     S20 -> E-301 -> E-304 -> wastewater S21
The flowsheet is solved on a basis of 1 mol/s fresh CO2 and then scaled to the product rate (every unit is linear in
flow at fixed T, P and split fractions). Flows in mol/s; T in K; P in Pa.
"""
import math

import numpy as np
from scipy.optimize import brentq, root

from .property_models import H2, CO2, CO, H2O, MEOH, N2, GASES
from . import unit_ops as uo

NAMES = ["H2", "CO2", "CO", "H2O", "CH3OH", "N2"]


class FlowsheetError(RuntimeError):
    pass


def make_stream(pr, tag, desc, n, T, P, mode="flash", K0=None):
    n = np.asarray(n, float).copy()
    N = float(n.sum())
    s = {"tag": tag, "desc": desc, "n": n, "T": float(T), "P": float(P)}
    if N <= 0:
        s.update({"beta": 1.0, "h": 0.0, "s": 0.0, "phase": "none", "x": n, "y": n, "N": 0.0})
        return s
    z = n / N
    if mode == "gas":
        g = pr.gas(T, P, z); s.update({"beta": 1.0, "x": z, "y": z, "h": g["h"], "s": g["s"], "phase": "V", "rho": g["rho_molar"] * pr.molar_mass(z)})
    elif mode == "liq":
        g = pr.liquid(T, P, z); s.update({"beta": 0.0, "x": z, "y": z, "h": g["h"], "s": g["s"], "phase": "L", "rho": g["rho_molar"] * pr.molar_mass(z)})
    else:
        fl = uo.tp_flash(pr, T, P, z, K0)
        if not fl["converged"]:
            raise FlowsheetError("flash of %s did not converge" % tag)
        st = uo.stream_h(pr, fl)
        ph = "V" if fl["beta"] >= 1 - 1e-12 else ("L" if fl["beta"] <= 1e-12 else "V+L")
        s.update({"beta": fl["beta"], "x": fl["x"], "y": fl["y"], "h": st["h"], "s": st["s"], "phase": ph})
    s["N"] = N
    s["m"] = float(n @ pr.MW)                  # kg/s
    s["H"] = N * s["h"]                        # W
    s["S"] = N * s["s"]                        # W/K
    return s


def scale_stream(s, f):
    t = dict(s)
    t["n"] = s["n"] * f
    for k in ("N", "m", "H", "S"):
        if k in t:
            t[k] = s[k] * f
    return t


# ------------------------------------------------------------------------------------------ compressors
def co2_train(pr, c, n1, P_out):
    y = n1 / n1.sum()
    ns = int(round(c["compressors.n_CO2"]))
    P_in = c["co2_feed.P"]
    r = (P_out / P_in) ** (1.0 / ns)
    T, P = c["co2_feed.T"], P_in
    stages = []
    for k in range(ns):
        P2 = P * r
        st = uo.compressor(pr, T, P, P2, y, c["compressors.eta_s"])
        st["stage"] = k + 1; st["ratio"] = r
        if k < ns - 1:
            g_out = pr.gas(c["compressors.T_ic"], P2, y)
            st["q_ic"] = g_out["h"] - st["h2"]          # J/mol, negative (heat removed)
            st["T_ic_out"] = c["compressors.T_ic"]
            T = c["compressors.T_ic"]
        else:
            st["q_ic"] = 0.0; st["T_ic_out"] = st["T2"]
            T = st["T2"]
        P = P2
        stages.append(st)
    return stages


# ------------------------------------------------------------------------------------------ recycle loop
def loop_map(pr, c, n_fresh, rec, P):
    """One pass of the loop for given recycle flows: returns new recycle, reactor outlet and separator split."""
    n6 = n_fresh + rec
    T_eq = c["loop.T_R"] + c["loop.dT_app"]
    re = uo.reactor_eq(pr, n6, T_eq, P["R_out"])
    if not re["converged"]:
        raise FlowsheetError("reactor equilibrium did not converge")
    n8 = re["n"]
    fl = uo.tp_flash(pr, c["loop.T_sep"], P["sep"], n8 / n8.sum())
    if not fl["converged"]:
        raise FlowsheetError("HP separator flash did not converge")
    N8 = n8.sum()
    nV = fl["beta"] * N8 * fl["y"]
    nL = (1.0 - fl["beta"]) * N8 * fl["x"]
    rec_new = (1.0 - c["loop.purge"]) * nV
    return rec_new, {"n6": n6, "re": re, "n8": n8, "fl": fl, "nV": nV, "nL": nL}


def solve_loop(pr, c, n_fresh, P, tol=1e-10, n_weg=25, switch=1e-4):
    """Recycle tear-stream convergence. Stage 1: Wegstein acceleration (q bounded to [-20, 0]) until the relative
    residual is below `switch` or n_weg passes; stage 2: Powell hybrid (quasi-Newton) on F(x) = g(x) - x to `tol`.
    The relative residual max|g(x) - x| / sum(g) of every pass is logged."""
    x = np.zeros(pr.n)
    hist = []
    g, aux = loop_map(pr, c, n_fresh, x, P)
    hist.append(float(np.max(np.abs(g - x)) / max(g.sum(), 1e-12)))
    x_prev, g_prev, x = x, g, g
    n_w = 0
    for it in range(n_weg):
        g, aux = loop_map(pr, c, n_fresh, x, P)
        err = float(np.max(np.abs(g - x)) / max(g.sum(), 1e-12))
        hist.append(err); n_w += 1
        if err < switch:
            break
        dx = x - x_prev
        with np.errstate(divide="ignore", invalid="ignore"):
            sl = np.where(np.abs(dx) > 1e-30, (g - g_prev) / dx, 0.0)
            q = np.where(np.abs(sl - 1.0) > 1e-12, sl / (sl - 1.0), 0.0)
        q = np.clip(q, -20.0, 0.0)
        x_prev, g_prev = x, g
        x = np.maximum(q * x + (1.0 - q) * g, 0.0)

    def F(v):
        gv, _ = loop_map(pr, c, n_fresh, np.maximum(v, 0.0), P)
        hist.append(float(np.max(np.abs(gv - v)) / max(gv.sum(), 1e-12)))
        return gv - v
    sol = root(F, x, method="hybr", tol=1e-14)
    xs = np.maximum(sol.x, 0.0)
    g, aux = loop_map(pr, c, n_fresh, xs, P)
    err = float(np.max(np.abs(g - xs)) / max(g.sum(), 1e-12))
    hist.append(err)
    return {"rec": g, "aux": aux, "converged": err < tol, "iterations": len(hist), "residual": err,
            "history": hist, "method": "Wegstein (%d passes) + Powell hybrid" % n_w, "n_wegstein": n_w}


# ------------------------------------------------------------------------------------------ distillation
def x_from_w(w):
    a = w / 32.04186; b = (1.0 - w) / 18.01528
    return a / (a + b)


def column(pr, c, nF, P_in, T_Fin):
    """Binary water-methanol column (McCabe-Thiele, constant molal overflow) with feed/bottoms interchanger E-301.
    Dissolved gases in the feed leave in the condenser vent. nF: column feed flows (basis), liquid from V-202."""
    P = c["separation.P_col"]
    nb = np.zeros(pr.n); nb[H2O] = nF[H2O]; nb[MEOH] = nF[MEOH]
    ngas = nF.copy(); ngas[H2O] = 0.0; ngas[MEOH] = 0.0
    Fb = nb.sum(); xF = nb[MEOH] / Fb
    xD = x_from_w(c["separation.w_D"]); xB = x_from_w(c["separation.w_B"])
    if not (xB < xF < xD):
        raise FlowsheetError("column feed %.4f is outside the product/bottoms range" % xF)
    D = Fb * (xF - xB) / (xD - xB); B = Fb - D
    T_B, _, _ = uo.bubble_T(pr, xB, P, 373.0)
    T_D, _, _ = uo.bubble_T(pr, xD, P, 338.0)
    T_top, _, _ = uo.dew_T(pr, xD, P, 338.0)
    zB = uo._zb(pr, xB); zD = uo._zb(pr, xD)
    # ---------------- E-301 feed/bottoms interchanger (counter-current, liquid both sides)
    zF = nF / nF.sum()
    T_bub_F, _, _ = uo.bubble_T(pr, xF, P, 350.0)
    dTm = c["separation.dTmin"]
    hB_hot = pr.liquid(T_B, P, zB)["h"]
    hB_min = pr.liquid(T_Fin + dTm, P, zB)["h"]
    Q_hot_max = B * (hB_hot - hB_min)
    T_cold_max = min(T_bub_F - 1.0, T_B - dTm)
    hF_cold_in = pr.liquid(T_Fin, P_in, zF)["h"]
    Q_cold_max = nF.sum() * (pr.liquid(T_cold_max, P, zF)["h"] - hF_cold_in)
    Q301 = max(0.0, min(Q_hot_max, Q_cold_max))
    hF = hF_cold_in + Q301 / nF.sum()
    T_F = brentq(lambda T: pr.liquid(T, P, zF)["h"] - hF, T_Fin - 1, T_bub_F + 1)
    hB_out = hB_hot - Q301 / B
    T_B_out = brentq(lambda T: pr.liquid(T, P, zB)["h"] - hB_out, 300.0, T_B + 1)
    # ---------------- q of the (binary) feed
    xbin = uo._zb(pr, xF)
    T_dew_F, _, _ = uo.dew_T(pr, xF, P, 360.0)
    hL_sat = pr.liquid(T_bub_F, P, xbin)["h"]
    hV_sat = pr.gas(T_dew_F, P, xbin)["h"]
    hF_bin = pr.liquid(T_F, P, xbin)["h"]
    q = (hV_sat - hF_bin) / (hV_sat - hL_sat)
    # ---------------- equilibrium curve and minimum reflux
    def ystar(x):
        return uo.bubble_T(pr, x, P, 350.0)[1]
    if abs(q - 1.0) < 1e-9:
        x_int = xF
    else:
        fq = lambda x: ystar(x) - (q / (q - 1.0) * x - xF / (q - 1.0))
        x_int = brentq(fq, max(xB, 1e-6), xF + (1 - xF) * 0.999 if q > 1 else xF, xtol=1e-12)
    y_int = ystar(x_int)
    xs = np.linspace(x_int, xD - 1e-6, 120)
    slopes = [(xD - ystar(x)) / (xD - x) for x in xs]
    smin = max(slopes)
    x_pinch = float(xs[int(np.argmax(slopes))])
    Rmin = smin / (1.0 - smin)
    R = c["separation.R_factor"] * Rmin
    R_note = ""
    des = c.get("_design")
    if des:                                   # turndown: keep vapour load above the weeping limit
        f_sc = c["plant.capacity"] * c["plant.load"] / (D * (xD * 0.03204186 + (1 - xD) * 0.01801528))
        V_min = c["separation.V_min"] * des["V_col"] / f_sc
        if (R + 1.0) * D < V_min:
            R = V_min / D - 1.0
            R_note = "reflux raised to keep the vapour load at %.0f %% of design (weeping limit)" % (100 * c["separation.V_min"])
    L = R * D; V = (R + 1.0) * D
    Ls = L + q * Fb; Vs = V - (1.0 - q) * Fb
    # ---------------- stage stepping from the top (stage 1 = top tray; total condenser not counted)
    stages = []
    y = xD; feed_stage = None
    for k in range(1, 300):
        T_k, x, _ = uo.dew_T(pr, y, P, stages[-1]["T"] if stages else T_top)
        stages.append({"stage": k, "x": x, "y": y, "T": T_k})
        if x <= xB:
            break
        if feed_stage is None and x <= x_int:
            feed_stage = k
        if feed_stage is None:
            y = L / V * x + D * xD / V
        else:
            y = Ls / Vs * x - B * xB / Vs
    else:
        raise FlowsheetError("McCabe-Thiele did not reach the bottoms specification in 300 stages")
    n_st = len(stages)
    x_prev = stages[-2]["x"] if n_st > 1 else xF
    frac = (x_prev - xB) / (x_prev - stages[-1]["x"]) if n_st > 1 else 1.0
    N_th = n_st - 1 + frac                    # includes the partial reboiler as the last stage
    N_trays = math.ceil((N_th - 1.0) / c["separation.eff_tray"])
    feed_tray = math.ceil((feed_stage - 0.5) / c["separation.eff_tray"]) if feed_stage else 1
    # ---------------- energy balance
    hD = pr.liquid(T_D, P, zD)["h"]
    hV_top = pr.gas(T_top, P, zD)["h"]
    Qc = V * (hV_top - hD)                     # W per basis, positive = heat removed
    hB = hB_hot
    n_vent = ngas
    h_vent = pr.gas(T_D, P, n_vent / n_vent.sum())["h"] if n_vent.sum() > 0 else 0.0
    H_in = nF.sum() * hF
    Qr = D * hD + B * hB + n_vent.sum() * h_vent + Qc - H_in
    return {"xF": xF, "xD": xD, "xB": xB, "D": D, "B": B, "Fb": Fb, "q": q, "x_int": x_int, "y_int": y_int,
            "x_pinch": x_pinch, "Rmin": Rmin, "R": R, "L": L, "V": V, "Ls": Ls, "Vs": Vs, "stages": stages,
            "N_th": N_th, "feed_stage": feed_stage, "N_trays": N_trays, "feed_tray": feed_tray,
            "T_D": T_D, "T_top": T_top, "T_B": T_B, "T_F": T_F, "T_Fin": T_Fin, "T_bub_F": T_bub_F,
            "T_dew_F": T_dew_F, "T_B_out": T_B_out, "R_note": R_note, "Q301": Q301, "Qc": Qc, "Qr": Qr, "hF": hF, "hD": hD, "hB": hB,
            "hB_out": hB_out, "h_vent": h_vent, "n_vent": n_vent, "zD": zD, "zB": zB, "P": P}


# ------------------------------------------------------------------------------------------ whole flowsheet
def pressures(c):
    P = {"loop": c["loop.P"]}
    P["mix"] = P["loop"] + c["loop.dP_fehe"]
    P["R_out"] = P["loop"] - c["loop.dP_reactor"]
    P["9"] = P["R_out"] - c["loop.dP_fehe"]
    P["sep"] = P["9"] - c["loop.dP_cooler"]
    return P


def solve_flowsheet(pr, c):
    P = pressures(c)
    # ---------------- fresh feeds on a 1 mol/s CO2-stream basis
    yN2 = c["co2_feed.y_N2"]
    n1 = np.zeros(pr.n); n1[CO2] = 1.0 - yN2; n1[N2] = yN2
    n3 = np.zeros(pr.n); n3[H2] = c["loop.H2_CO2"] * n1[CO2]
    k101 = co2_train(pr, c, n1, P["mix"])
    T2 = k101[-1]["T2"]
    if c["h2_feed.P"] < P["mix"]:
        k102 = uo.compressor(pr, c["h2_feed.T"], c["h2_feed.P"], P["mix"], n3 / n3.sum(), c["compressors.eta_s"])
        T4 = k102["T2"]
    else:
        k102 = None; T4 = c["h2_feed.T"]
    n_fresh = n1 + n3
    # ---------------- recycle loop
    lp = solve_loop(pr, c, n_fresh, P)
    if not lp["converged"]:
        raise FlowsheetError("recycle loop did not converge (residual %.2e)" % lp["residual"])
    a = lp["aux"]; rec = lp["rec"]
    nV = a["nV"]; purge = c["loop.purge"] * nV; n13 = nV - purge
    k201 = uo.compressor(pr, c["loop.T_sep"], P["sep"], P["mix"], n13 / n13.sum(), c["compressors.eta_s"])
    S = {}
    S["S1"] = make_stream(pr, "S1", "Captured CO2 feed", n1, c["co2_feed.T"], c["co2_feed.P"], "gas")
    S["S2"] = make_stream(pr, "S2", "CO2 to loop (K-101 discharge)", n1, T2, P["mix"], "gas")
    S["S3"] = make_stream(pr, "S3", "Electrolytic H2 feed", n3, c["h2_feed.T"], c["h2_feed.P"], "gas")
    S["S4"] = make_stream(pr, "S4", "H2 to loop (K-102 discharge)", n3, T4, P["mix"], "gas")
    S["S5"] = make_stream(pr, "S5", "Recycle gas (K-201 discharge)", rec, k201["T2"], P["mix"], "gas")
    n6 = a["n6"]
    H6 = S["S2"]["H"] + S["S4"]["H"] + S["S5"]["H"]
    T6 = uo.gas_T_from_h(pr, H6 / n6.sum(), P["mix"], n6 / n6.sum(), 300.0, 700.0)
    S["S6"] = make_stream(pr, "S6", "Mixed loop gas to E-201", n6, T6, P["mix"], "gas")
    S["S7"] = make_stream(pr, "S7", "Reactor feed (E-201 outlet)", n6, c["loop.T_in"], P["loop"], "gas")
    n8 = a["n8"]
    S["S8"] = make_stream(pr, "S8", "Reactor effluent", n8, c["loop.T_R"], P["R_out"], "flash")
    Q201 = S["S7"]["H"] - S["S6"]["H"]
    h9 = (S["S8"]["H"] - Q201) / n8.sum()
    fl9 = uo.ph_flash(pr, h9, P["9"], n8 / n8.sum(), 300.0, c["loop.T_R"])
    S["S9"] = make_stream(pr, "S9", "Effluent after E-201", n8, fl9["T"], P["9"], "flash")
    S["S10"] = make_stream(pr, "S10", "Effluent to V-201 (E-202 outlet)", n8, c["loop.T_sep"], P["sep"], "flash")
    S["S11"] = make_stream(pr, "S11", "V-201 vapour", nV, c["loop.T_sep"], P["sep"], "gas")
    S["S12"] = make_stream(pr, "S12", "Purge gas", purge, c["loop.T_sep"], P["sep"], "gas")
    S["S13"] = make_stream(pr, "S13", "Recycle to K-201", n13, c["loop.T_sep"], P["sep"], "gas")
    nL = a["nL"]
    S["S14"] = make_stream(pr, "S14", "Crude methanol (V-201 liquid)", nL, c["loop.T_sep"], P["sep"], "liq")
    # ---------------- let-down flash V-202 (isenthalpic valve)
    fl15 = uo.ph_flash(pr, S["S14"]["h"], c["separation.P_lp"], nL / nL.sum(), 300.0, c["loop.T_sep"] + 5.0)
    NL = nL.sum()
    n15 = fl15["beta"] * NL * fl15["y"]; n16 = (1 - fl15["beta"]) * NL * fl15["x"]
    S["S15"] = make_stream(pr, "S15", "V-202 off-gas", n15, fl15["T"], c["separation.P_lp"], "gas")
    S["S16"] = make_stream(pr, "S16", "Crude to E-301", n16, fl15["T"], c["separation.P_lp"], "liq")
    # ---------------- column
    col = column(pr, c, n16, c["separation.P_lp"], fl15["T"])
    nD = np.zeros(pr.n); nD[MEOH] = col["D"] * col["xD"]; nD[H2O] = col["D"] * (1 - col["xD"])
    nB = np.zeros(pr.n); nB[MEOH] = col["B"] * col["xB"]; nB[H2O] = col["B"] * (1 - col["xB"])
    S["S17"] = make_stream(pr, "S17", "Column feed (E-301 outlet)", n16, col["T_F"], col["P"], "liq")
    S["S18"] = make_stream(pr, "S18", "Methanol product", nD, col["T_D"], col["P"], "liq")
    S["S19"] = make_stream(pr, "S19", "Column vent gas", col["n_vent"], col["T_D"], col["P"], "gas")
    S["S20"] = make_stream(pr, "S20", "Column bottoms", nB, col["T_B"], col["P"], "liq")
    S["S21"] = make_stream(pr, "S21", "Wastewater (E-304 outlet)", nB, c["loop.T_sep"], col["P"], "liq")
    S["S20b"] = make_stream(pr, "S20b", "Bottoms after E-301", nB, col["T_B_out"], col["P"], "liq")
    # ---------------- scale to the product rate
    target = c["plant.capacity"] * c["plant.load"]           # kg/s
    f = target / S["S18"]["m"]
    Ss = {k: scale_stream(v, f) for k, v in S.items()}
    conv = {"loop": {"method": lp["method"], "iterations": lp["iterations"], "residual": lp["residual"],
                     "converged": lp["converged"], "history": lp["history"]},
            "reactor": {"method": "damped Newton (2 extents)", "iterations": a["re"]["iterations"],
                        "residual": a["re"]["residual"], "converged": a["re"]["converged"], "history": a["re"]["history"]},
            "separator": {"method": "Rachford-Rice + successive substitution", "iterations": a["fl"]["iterations"],
                          "residual": a["fl"]["residual"], "converged": a["fl"]["converged"], "history": a["fl"]["history"]},
            "letdown": {"method": "Brent on T (PH flash)", "iterations": fl15.get("ph_iterations", 0),
                        "residual": fl15["residual"], "converged": bool(fl15.get("ph_converged", True)), "history": fl15["history"]}}
    return {"basis_streams": S, "streams": Ss, "scale": f, "P": P, "k101": k101, "k102": k102, "k201": k201,
            "reactor": a["re"], "sep_flash": a["fl"], "lp_flash": fl15, "fehe_Q_basis": Q201, "column": col,
            "convergence": conv}
