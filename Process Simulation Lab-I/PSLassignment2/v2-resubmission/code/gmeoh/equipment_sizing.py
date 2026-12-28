"""Equipment sizing and datasheets (statement Section 20 module equipment_sizing).

Every size follows from the converged streams: exchangers from zone-wise LMTD on the computed cooling curves,
vessels from Souders-Brown and liquid hold-up, the reactor from GHSV and its heat-transfer area, the column from
McCabe-Thiele stages and Souders-Brown flooding, wall thickness from the ASME VIII Div. 1 cylinder formula.
"""
import math

import numpy as np

from . import unit_ops as uo
from .material_balance import make_stream

S_ALLOW = 138e6          # Pa, SA-516-70 / SA-240-304L allowable stress near 250 degC (ASSUMED, verify ASME II-D)
E_WELD = 1.0             # full radiography
CA = 3e-3                # m corrosion allowance (CS); 1.5 mm for stainless
V_STP = 0.0224140        # m3/mol at 0 degC, 1 atm


def lmtd(dt1, dt2):
    if dt1 <= 0 or dt2 <= 0:
        return float("nan")
    if abs(dt1 - dt2) < 1e-9:
        return dt1
    return (dt1 - dt2) / math.log(dt1 / dt2)


def shell_t(P, D, S=S_ALLOW, ca=CA):
    """ASME VIII-1 UG-27 circumferential stress: t = P R / (S E - 0.6 P) + CA (P gauge, R inside radius)."""
    Pg = max(P - 101325.0, 0.0)
    return Pg * (D / 2) / (S * E_WELD - 0.6 * Pg) + ca


def cooling_curve(pr, n, h_hot_in, h_hot_out, P_hot, T_hot_bounds, nseg=20):
    """Hot-side temperatures at equal enthalpy steps (PH flashes)."""
    N = n.sum(); z = n / N
    hs = np.linspace(h_hot_in, h_hot_out, nseg + 1)
    Ts = []
    for h in hs:
        fl = uo.ph_flash(pr, h, P_hot, z, T_hot_bounds[0], T_hot_bounds[1])
        Ts.append(fl["T"])
    return hs, np.array(Ts)


def zone_area(Q_steps, Th, Tc, U):
    """Counter-current zone analysis: Q_steps = heat per zone (W), Th and Tc arrays at zone boundaries."""
    A = 0.0; dts = []
    for k in range(len(Q_steps)):
        d1 = Th[k] - Tc[k]; d2 = Th[k + 1] - Tc[k + 1]
        dts += [d1, d2]
        A += Q_steps[k] / (U * lmtd(d1, d2))
    return A, min(dts)


def fehe(pr, c, S):
    """E-201: hot effluent S8 -> S9, cold loop gas S6 -> S7 (single-phase gas, counter-current)."""
    n8 = S["S8"]["n"]; N8 = S["S8"]["N"]
    hs, Th = cooling_curve(pr, n8, S["S8"]["h"], S["S9"]["h"], S["S9"]["P"], (S["S9"]["T"] - 1, S["S8"]["T"] + 1))
    Q = N8 * (hs[0] - hs)                                    # heat released so far from the hot inlet
    y6 = S["S6"]["n"] / S["S6"]["N"]
    hc = S["S7"]["h"] - Q / S["S6"]["N"]                     # cold-side enthalpy at the same position
    Tc = np.array([uo.gas_T_from_h(pr, h, S["S7"]["P"], y6, 300.0, 700.0) for h in hc])
    A, dtmin = zone_area(np.diff(Q), Th, Tc, c["heat_transfer.U_fehe"])
    return {"Q": Q[-1], "A": A, "dTmin": dtmin, "Th": Th, "Tc": Tc, "Qcum": Q}


def cw_cooler(pr, c, s_in, s_out, U, nseg=12):
    """Process stream cooled by cooling water (counter-current, CW 32 -> 40 degC linear in Q)."""
    hs, Th = cooling_curve(pr, s_in["n"], s_in["h"], s_out["h"], s_out["P"], (s_out["T"] - 1, s_in["T"] + 1), nseg)
    Q = s_in["N"] * (hs[0] - hs)
    Tci, Tco = c["cooling_water.T_in"], c["cooling_water.T_out"]
    Tc = Tco - (Tco - Tci) * Q / Q[-1]
    A, dtmin = zone_area(np.diff(Q), Th, Tc, U)
    return {"Q": Q[-1], "A": A, "dTmin": dtmin, "Th": Th, "Tc": Tc, "Qcum": Q}


def vessel_vertical(Qv_gas, rho_V, rho_L, Qv_liq, K_sb, t_hold, P_op, T_op, ld_min=3.0, ss=False):
    u = K_sb * math.sqrt((rho_L - rho_V) / rho_V)
    D = math.sqrt(4 * Qv_gas / (math.pi * u))
    D = max(math.ceil(D / 0.1) * 0.1, 0.6)
    V_liq = Qv_liq * t_hold
    while True:
        h_liq = V_liq / (math.pi * D ** 2 / 4)
        H = max(h_liq + 0.6 + 1.2 + 0.5 * D, ld_min * D)      # liquid + inlet nozzle + disengagement + mesh
        H = math.ceil(H / 0.1) * 0.1
        if H / D <= 5.0:
            break
        D += 0.1                                               # liquid hold-up governs: widen to L/D <= 5
    P_des = max(1.1 * P_op, P_op + 1.0e5)
    t = shell_t(P_des, D, ca=1.5e-3 if ss else CA)
    return {"u_max": u, "D": D, "H": H, "L_D": H / D, "V": math.pi * D ** 2 / 4 * H, "V_liq": V_liq, "h_liq": h_liq,
            "t_hold": t_hold, "P_des": P_des, "T_des": T_op + 25.0, "t_wall": t,
            "mass_shell": 7850 * math.pi * D * H * t * 1.2}


def size_all(pr, c, mb, eb):
    S = eb["streams"]; col = mb["column"]; f = mb["scale"]; st = eb["steam"]
    hx = {}
    # ---------------- exchangers
    hx["E-201"] = fehe(pr, c, S)
    hx["E-202"] = cw_cooler(pr, c, S[eb["hot_in_202"]], S["S10"], c["heat_transfer.U_cooler"])
    # intercoolers (single-phase gas, CW counter-current)
    ics = []
    n1 = S["S1"]["N"]
    for stg in mb["k101"][:-1]:
        Q = -stg["q_ic"] * n1
        d1 = stg["T2"] - c["cooling_water.T_out"]; d2 = c["compressors.T_ic"] - c["cooling_water.T_in"]
        ics.append({"stage": stg["stage"], "Q": Q, "LMTD": lmtd(d1, d2), "A": Q / (c["heat_transfer.U_ic"] * lmtd(d1, d2))})
    hx["E-101"] = {"Q": sum(i["Q"] for i in ics), "A": sum(i["A"] for i in ics), "items": ics,
                   "dTmin": min(c["compressors.T_ic"] - c["cooling_water.T_in"], 1e9)}
    # E-301 feed/bottoms
    Q301 = eb["Q301"]
    d_hot = col["T_B"] - col["T_F"]; d_cold = col["T_B_out"] - col["T_Fin"]
    hx["E-301"] = {"Q": Q301, "LMTD": lmtd(d_hot, d_cold), "A": Q301 / (c["heat_transfer.U_liq"] * lmtd(d_hot, d_cold)) if Q301 > 0 else 0.0,
                   "dTmin": min(d_hot, d_cold)}
    # condenser: condensing from dew (T_top) to bubble (T_D)
    Tci, Tco = c["cooling_water.T_in"], c["cooling_water.T_out"]
    lm = lmtd(col["T_top"] - Tco, col["T_D"] - Tci)
    hx["E-302"] = {"Q": eb["Qc"], "LMTD": lm, "A": eb["Qc"] / (c["heat_transfer.U_cond"] * lm), "dTmin": col["T_D"] - Tci}
    Qreb = eb["Qr"] - eb["Q_side"]
    dT = st["T_lp"] - col["T_B"]
    hx["E-303"] = {"Q": Qreb, "LMTD": dT, "A": Qreb / (c["heat_transfer.U_reb"] * dT) if Qreb > 0 else 0.0, "dTmin": dT}
    if eb["Q_side"] > 0:
        sb = S["S9b"]
        lm = lmtd(S["S9"]["T"] - col["T_B"], sb["T"] - col["T_B"])
        hx["E-303B"] = {"Q": eb["Q_side"], "LMTD": lm, "A": eb["Q_side"] / (c["heat_transfer.U_fehe"] * lm),
                        "dTmin": sb["T"] - col["T_B"]}
    lm = lmtd(col["T_B_out"] - Tco, c["loop.T_sep"] - Tci)
    hx["E-304"] = {"Q": -eb["Q304"], "LMTD": lm, "A": -eb["Q304"] / (c["heat_transfer.U_liq"] * lm), "dTmin": c["loop.T_sep"] - Tci}
    # ---------------- reactor R-201
    N7 = S["S7"]["N"]
    Q_stp = N7 * V_STP * 3600.0                               # Nm3/h
    V_cat = Q_stp / c["loop.GHSV"]
    d_t, L_t = 0.040, 7.0                                      # CHOSEN tube ID and length
    n_tubes = math.ceil(V_cat / (math.pi / 4 * d_t ** 2 * L_t))
    A_ht = n_tubes * math.pi * d_t * L_t
    A_req = -eb["Q_R"] / (c["heat_transfer.U_reactor"] * (c["loop.T_R"] - st["T_mp"]))
    d_o = d_t + 2 * 0.003
    D_bundle = d_o * (n_tubes / 0.319) ** (1 / 2.142)          # Sinnott triangular pitch 1.25 d_o
    D_shell = D_bundle + 0.1
    g7 = pr.gas(S["S7"]["T"], S["S7"]["P"], S["S7"]["n"] / N7)
    rho7 = g7["rho_molar"] * pr.molar_mass(S["S7"]["n"] / N7)
    Qv7 = S["S7"]["m"] / rho7
    eps, dp, mu = 0.40, 0.006, 1.6e-5                          # ASSUMED bed voidage, pellet size, gas viscosity
    u = Qv7 / (n_tubes * math.pi / 4 * d_t ** 2)
    dPdL = 150 * mu * (1 - eps) ** 2 * u / (eps ** 3 * dp ** 2) + 1.75 * rho7 * (1 - eps) * u ** 2 / (eps ** 3 * dp)
    tau = V_cat * eps / Qv7
    reactor = {"Q_stp": Q_stp, "V_cat": V_cat, "m_cat": V_cat * c["loop.rho_cat"], "n_tubes": n_tubes, "d_t": d_t,
               "L_t": L_t, "A_ht": A_ht, "A_req": A_req, "area_margin": A_ht / A_req - 1.0, "D_shell": D_shell,
               "u_sup": u, "dP_ergun": dPdL * L_t, "tau": tau, "Qv_in": Qv7, "rho_in": rho7,
               "t_shell": shell_t(1.1 * st["P_mp"], D_shell), "t_tube_req": shell_t(1.1 * S["S7"]["P"], d_t, ca=1e-3),
               "P_shell_des": 1.1 * st["P_mp"], "P_tube_des": 1.1 * S["S7"]["P"]}
    # ---------------- vessels
    gV = S["S11"]; gL = S["S14"]
    V201 = vessel_vertical(gV["m"] / gV["rho"], gV["rho"], gL["rho"], gL["m"] / gL["rho"], 0.07, 300.0,
                           S["S10"]["P"], S["S10"]["T"], ss=True)
    g15, l16 = S["S15"], S["S16"]
    V202 = vessel_vertical(g15["m"] / g15["rho"], g15["rho"], l16["rho"], l16["m"] / l16["rho"], 0.10, 900.0,
                           g15["P"], g15["T"], ss=True)
    # reflux drum D-301 (horizontal, 5 min on reflux + product, half full)
    rD = S["S18"]["rho"]
    m_ref = col["L"] * f * pr.molar_mass(col["zD"])
    Vliq = (m_ref + S["S18"]["m"]) / rD * 300.0
    Vd = 2 * Vliq; Dd = (4 * Vd / (math.pi * 3.0)) ** (1 / 3)
    D301 = {"V": Vd, "D": Dd, "L": 3 * Dd, "t_hold": 300.0, "P_des": 3.5e5, "t_wall": shell_t(3.5e5, Dd)}
    # steam drum D-401: 10 min on feed water at half full, L/D 3
    rho_w = pr.water_liquid(st["T_mp"], st["P_mp"])["rho"]
    Vw = st["m_bfw"] / rho_w * 600.0
    Vd4 = 2 * Vw; D4 = (4 * Vd4 / (math.pi * 3.0)) ** (1 / 3)
    D401 = {"V": Vd4, "D": D4, "L": 3 * D4, "t_hold": 600.0, "P_des": 1.1 * st["P_mp"], "t_wall": shell_t(1.1 * st["P_mp"], D4)}
    # ---------------- column T-301
    P = col["P"]
    def dens(T, z, phase):
        if phase == "V":
            g = pr.gas(T, P, z); return g["rho_molar"] * pr.molar_mass(z)
        g = pr.liquid(T, P, z); return g["rho_molar"] * pr.molar_mass(z)
    zt = col["zD"]; zb = col["zB"]
    rV_top, rL_top = dens(col["T_top"], zt, "V"), dens(col["T_D"], zt, "L")
    rV_bot, rL_bot = dens(col["T_B"], zb, "V"), dens(col["T_B"], zb, "L")
    mV_top = col["V"] * f * pr.molar_mass(zt); mV_bot = col["Vs"] * f * pr.molar_mass(zb)
    out = {}
    for name, mV, rV, rL in (("top", mV_top, rV_top, rL_top), ("bottom", mV_bot, rV_bot, rL_bot)):
        uf = c["separation.C_sb"] * math.sqrt((rL - rV) / rV)
        An = mV / rV / (c["separation.flood"] * uf)
        D = math.sqrt(4 * An / 0.88 / math.pi)
        out[name] = {"u_flood": uf, "A_net": An, "D": D, "rho_V": rV, "rho_L": rL, "Qv": mV / rV,
                     "F_factor": mV / rV / (An / 1.0) * math.sqrt(rV)}
    D_col = math.ceil(max(out["top"]["D"], out["bottom"]["D"]) / 0.1) * 0.1
    H_col = (col["N_trays"] - 1) * c["separation.tray_spacing"] + 1.5 + 2.5
    T301 = {"D": D_col, "H": H_col, "sections": out, "N_trays": col["N_trays"], "feed_tray": col["feed_tray"],
            "A_tray": math.pi * D_col ** 2 / 4, "t_wall": max(shell_t(3.5e5, D_col), 6e-3), "P_des": 3.5e5,
            "dP_col": col["N_trays"] * 700.0}
    # ---------------- compressors
    comp = {}
    for tag, W, sin, sout in (("K-101", eb["W101"], "S1", "S2"), ("K-102", eb["W102"], "S3", "S4"),
                              ("K-201", eb["W201"], "S13", "S5")):
        s1 = S[sin]
        comp[tag] = {"W_shaft": W, "W_el": W / c["compressors.eta_motor"],
                     "motor": W / c["compressors.eta_motor"] * 1.10, "Qv_in": s1["m"] / s1["rho"],
                     "P_in": s1["P"], "P_out": S[sout]["P"], "T_in": s1["T"], "T_out": S[sout]["T"],
                     "ratio": S[sout]["P"] / s1["P"], "m": s1["m"]}
    comp["K-101"]["stages"] = [{"stage": s["stage"], "P1": s["P1"], "P2": s["P2"], "T1": s["T1"], "T2": s["T2"],
                                "w": s["w"], "W": s["w"] * n1} for s in mb["k101"]]
    ely = eb["electrolyser"]
    EL = {"P_MW": ely["W"] / 1e6, "n_modules": math.ceil(ely["W"] / 1e6 / 5.0), "H2_kg_h": ely["m_h2"] * 3600,
          "water_m3_h": ely["m_water"] / 997.0 * 3600, "O2_kg_h": ely["m_o2"] * 3600, "Q_cool": -ely["Q"]}
    return {"hx": hx, "reactor": reactor, "V-201": V201, "V-202": V202, "D-301": D301, "D-401": D401,
            "T-301": T301, "compressors": comp, "pumps": eb["pumps"], "electrolyser": EL}


def datasheets(c, mb, eb, sz):
    """One datasheet (list of (field, value)) per major item, as the statement Section 11 asks."""
    S = eb["streams"]; col = mb["column"]; st = eb["steam"]
    bar = lambda p: "%.2f bar(a)" % (p / 1e5)
    degc = lambda t: "%.1f degC" % (t - 273.15)
    ds = {}
    r = sz["reactor"]
    ds["R-201"] = [("Service", "Methanol synthesis, isothermal boiling-water reactor (Lurgi-type tubular)"),
                   ("Capacity normal / design / min", "%.0f / %.0f / %.0f Nm3/h feed gas" % (r["Q_stp"], 1.1 * r["Q_stp"], 0.4 * r["Q_stp"])),
                   ("Phase", "gas (tube side, Cu/ZnO/Al2O3 pellets); boiling water (shell side)"),
                   ("Operating P / T (tube)", "%s / %s" % (bar(S["S7"]["P"]), degc(c["loop.T_R"]))),
                   ("Design P / T (tube)", "%s / %s" % (bar(r["P_tube_des"]), degc(c["loop.T_R"] + 30))),
                   ("Operating / design P shell", "%s / %s (steam at %s)" % (bar(st["P_mp"]), bar(r["P_shell_des"]), degc(st["T_mp"]))),
                   ("Duty", "%.1f kW to steam" % (-eb["Q_R"] / 1e3)),
                   ("Catalyst", "%.2f m3, %.1f t (GHSV %.0f 1/h, ASSUMED)" % (r["V_cat"], r["m_cat"] / 1e3, c["loop.GHSV"])),
                   ("Tubes", "%d x %.0f mm ID x %.1f m; area %.1f m2 (need %.1f m2, margin %+.0f %%)" % (
                       r["n_tubes"], r["d_t"] * 1e3, r["L_t"], r["A_ht"], r["A_req"], 100 * r["area_margin"])),
                   ("Shell", "ID %.2f m; wall %.1f mm (ASME VIII-1 UG-27, incl. 3 mm CA)" % (r["D_shell"], r["t_shell"] * 1e3)),
                   ("Pressure drop (Ergun check)", "%.2f bar (allowed %.1f bar)" % (r["dP_ergun"] / 1e5, c["loop.dP_reactor"] / 1e5)),
                   ("Gas residence time", "%.2f s (void volume / actual flow)" % r["tau"]),
                   ("Material", "tubes 1.25Cr-0.5Mo (hydrogen service, check API RP 941 Nelson curves); shell CS SA-516-70"),
                   ("Connections", "S7 in (top), S8 out (bottom), BFW/steam risers to D-401, catalyst dump nozzles"),
                   ("Instrumentation", "TI-201 (multipoint bed thermocouples), TIC-201 via PIC-401, PDI-201, TAHH-201 (SIS)"),
                   ("Utilities", "BFW %.2f t/h; MP steam %.2f t/h at %s" % (st["m_bfw"] * 3.6, st["m_mp"] * 3.6, bar(st["P_mp"]))),
                   ("Relief / safeguards", "PSV-201 (tube side, fire + blocked outlet), PSV-401 on drum, EDV-201 depressurisation"),
                   ("Footprint / access", "about %.1f m x %.1f m plot; top tube-sheet access for catalyst loading" % (r["D_shell"] + 2, r["D_shell"] + 2)),
                   ("Code to verify", "ASME VIII Div.1, TEMA R, API RP 941, IBR 1950 (steam side, India)")]
    for tag, v, svc, sin, sout in (("V-201", sz["V-201"], "HP separator (crude methanol / loop gas)", "S10", "S11, S14"),
                                   ("V-202", sz["V-202"], "Let-down flash drum", "S14", "S15, S16")):
        ds[tag] = [("Service", svc), ("Type", "vertical, wire-mesh demister (K = %.2f m/s, ASSUMED)" % (0.07 if tag == "V-201" else 0.10)),
                   ("Operating P / T", "%s / %s" % (bar(S[sin]["P"] if tag == "V-201" else S["S15"]["P"]), degc(S["S10"]["T"] if tag == "V-201" else S["S15"]["T"]))),
                   ("Design P / T", "%s / %s" % (bar(v["P_des"]), degc(v["T_des"]))),
                   ("Diameter x height", "%.1f m x %.1f m (L/D %.1f)" % (v["D"], v["H"], v["L_D"])),
                   ("Liquid hold-up (surge to LIC)", "%.0f min, %.2f m3, level %.2f m" % (v["t_hold"] / 60, v["V_liq"], v["h_liq"])),
                   ("Wall thickness", "%.1f mm (ASME VIII-1, CA 1.5 mm)" % (v["t_wall"] * 1e3)),
                   ("Material", "SS 304L (wet CO2 / carbonic acid corrosion)"),
                   ("Connections", "in %s; out %s; drain, vent, PSV, level bridle" % (sin, sout)),
                   ("Instrumentation", "LIC (%s), LAHH/LALL (SIS), PI, AI (CO2 in liquid sample point)" % ("LIC-201" if tag == "V-201" else "LIC-202")),
                   ("Relief", "PSV sized for fire and gas blow-by from the upstream vessel (HAZOP item)"),
                   ("Code to verify", "ASME VIII Div.1; PESO / SMPV(U) Rules where applicable")]
    t = sz["T-301"]
    ds["T-301"] = [("Service", "Methanol refining column (methanol / water)"),
                   ("Type", "sieve trays, %d actual trays (%.1f theoretical stages incl. reboiler, efficiency %.2f)" % (t["N_trays"], col["N_th"], c["separation.eff_tray"])),
                   ("Feed tray (from top)", "%d" % t["feed_tray"]),
                   ("Operating P / T top, bottom", "%s; %s / %s" % (bar(col["P"]), degc(col["T_D"]), degc(col["T_B"]))),
                   ("Design P / T", "3.5 bar(a) and full vacuum / 150 degC"),
                   ("Diameter x height", "%.1f m x %.1f m (tray spacing %.2f m)" % (t["D"], t["H"], c["separation.tray_spacing"])),
                   ("Reflux ratio", "%.3f (= %.2f x Rmin %.3f)" % (col["R"], c["separation.R_factor"], col["Rmin"])),
                   ("Condenser / reboiler", "%.1f kW / %.1f kW" % (eb["Qc"] / 1e3, eb["Qr"] / 1e3)),
                   ("Turndown", "trays limited by weeping at %.0f %% vapour load (ASSUMED)" % (100 * c["separation.V_min"])),
                   ("Material", "CS shell, SS 304L trays and top section (dissolved CO2)"),
                   ("Instrumentation", "TIC-301 (tray temperature -> steam), FIC-302 reflux, LIC-301 drum, LIC-302 sump, PIC-301, AI-301 water in product"),
                   ("Relief", "PSV-301 (reboiler steam failure open / CW failure case)"),
                   ("Code to verify", "ASME VIII Div.1; Petroleum Rules 2002 (storage of product)")]
    # heat exchangers E-201 and E-202
    U = {"E-201": c["heat_transfer.U_fehe"], "E-202": c["heat_transfer.U_cooler"]}
    for tag, svc, hot, cold, mat in (("E-201", "Feed-effluent exchanger (reactor effluent heats loop feed)", "S8 -> S9", "S6 -> S7",
                                      "tubes and shell 1.25Cr-0.5Mo / SS 304L at the cold end (wet CO2 below the dew point)"),
                                     ("E-202", "Loop cooler (condenses crude methanol)", "S9 -> S10", "cooling water",
                                      "tubes SS 304L (carbonic acid), shell CS; CW on the tube side for cleaning")):
        h = sz["hx"][tag]
        ds[tag] = [("Service", svc), ("Type", "shell and tube, TEMA BEU / AES (ASSUMED)"),
                   ("Duty normal / design", "%.1f kW / %.1f kW (10 %% margin)" % (h["Q"] / 1e3, 1.1 * h["Q"] / 1e3)),
                   ("Hot side", hot), ("Cold side", cold),
                   ("Area (zone integration of the T-Q curve)", "%.1f m2 with U = %.0f W/(m2 K) (ASSUMED)" % (h["A"], U[tag])),
                   ("Minimum approach", "%.1f K" % h["dTmin"]),
                   ("Design pressure", "%s (loop side, 1.1 x operating)" % bar(1.1 * S["S7"]["P"])),
                   ("Fouling allowance", "included in U (gas 0.0002, CW 0.0003 m2 K/W typical)"),
                   ("Material", mat),
                   ("Instrumentation", "TI on all nozzles, PDI across the gas side; TIC-202 on E-202 outlet (CW valve)"),
                   ("Relief", "PSV on the low-pressure side for tube rupture (two-thirds rule check)"),
                   ("Code to verify", "ASME VIII Div.1, TEMA R")]
    for tag, svc in (("K-101", "CO2 compressor, %d stages with intercoolers" % c["compressors.n_CO2"]),
                     ("K-102", "H2 compressor (electrolyser to loop)"), ("K-201", "Recycle compressor (loop circulator)")):
        k = sz["compressors"][tag]
        ds[tag] = [("Service", svc), ("Type", "reciprocating or integrally geared centrifugal (vendor to select)"),
                   ("Flow", "%.3f kg/s, %.3f m3/s actual at suction" % (k["m"], k["Qv_in"])),
                   ("Suction / discharge", "%s, %s / %s, %s" % (bar(k["P_in"]), degc(k["T_in"]), bar(k["P_out"]), degc(k["T_out"]))),
                   ("Pressure ratio", "%.3f" % k["ratio"]),
                   ("Shaft / electric power", "%.1f kW / %.1f kW (eta_s %.2f, motor %.2f ASSUMED)" % (
                       k["W_shaft"] / 1e3, k["W_el"] / 1e3, c["compressors.eta_s"], c["compressors.eta_motor"])),
                   ("Motor rating", "%.0f kW (10 %% margin)" % (k["motor"] / 1e3)),
                   ("Turndown", "anti-surge / spill-back to %.0f %% of design flow" % (100 * c["compressors.min_flow"])),
                   ("Instrumentation", "FIC with anti-surge controller, vibration (VT), bearing TI, discharge TAH, PAHH trip"),
                   ("Safeguards", "discharge PSV, NRV, suction KO pot with LAHH trip, ESD-1 trip"),
                   ("Code to verify", "API 617 / API 618; IS 325 motors")]
    el = sz["electrolyser"]; d4 = sz["D-401"]
    ds["EL-101"] = [("Service", "PEM water electrolyser (H2 supply)"),
                    ("Capacity", "%.2f MW DC+BoP, %d modules of 5 MW (ASSUMED module size)" % (el["P_MW"], el["n_modules"])),
                    ("H2 / O2", "%.1f kg/h at 30 bar(a) / %.0f kg/h" % (el["H2_kg_h"], el["O2_kg_h"])),
                    ("Specific energy", "%.1f kWh/kg H2 (system, SOURCED range 50-83)" % c["electrolyser.sec"]),
                    ("Water", "%.2f m3/h demineralised (conductivity < 1 uS/cm)" % el["water_m3_h"]),
                    ("Heat rejected", "%.1f MW to cooling water (60-80 degC stack, recovery opportunity)" % (el["Q_cool"] / 1e6)),
                    ("Turndown", "about 10-100 % per module (vendor data to verify)"),
                    ("Instrumentation", "stack voltage/current, H2-in-O2 (AT, LEL), O2-in-H2, conductivity, gas detection"),
                    ("Safeguards", "H2-in-O2 trip, hazardous-area classification, vent stacks"),
                    ("Code to verify", "ISO 22734, IEC 60079 (zones), PESO / Gas Cylinder and SMPV(U) Rules for H2 storage")]
    ds["D-401"] = [("Service", "Steam drum of the boiling-water reactor"),
                   ("Type", "horizontal drum, L/D 3, 10 min on BFW at half full"),
                   ("Operating P / T", "%s / %s" % (bar(st["P_mp"]), degc(st["T_mp"]))),
                   ("Design P", bar(d4["P_des"])),
                   ("Diameter x length", "%.2f m x %.2f m (%.2f m3)" % (d4["D"], d4["L"], d4["V"])),
                   ("Wall thickness", "%.1f mm" % (d4["t_wall"] * 1e3)),
                   ("Steam / BFW / blowdown", "%.2f / %.2f / %.3f t/h" % (st["m_mp"] * 3.6, st["m_bfw"] * 3.6, st["m_bd"] * 3.6)),
                   ("Instrumentation", "LIC-401 three-element, PIC-401, LAL / LALL-401S (SIS), conductivity on blowdown"),
                   ("Relief", "PSV-401 x 2 (IBR requires two safety valves)"),
                   ("Code to verify", "Indian Boiler Regulations 1950 (registration and inspection), ASME I / VIII")]
    return ds
