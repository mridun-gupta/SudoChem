"""Equipment design: V-101 vertical separator, E-101 steam heater (zone integration), E-102 condenser, P-101 pump.
All correlations and factors are stated in the report (Chapter 9). SI inside."""
import math

import numpy as np

STD_PLATE_MM = [6, 8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 30, 32, 36, 40, 45, 50]


def _v(case, s, k):
    return case[s][k]["value"]


def separator(case, V, L, y, x, rhoV, rhoL, c, P):
    warn = []
    MWv = float(np.dot(y, c.MW)); MWl = float(np.dot(x, c.MW))
    Qv = V * MWv / rhoV                        # m3/s
    QL = L * MWl / rhoL
    K = _v(case, "separator", "K_SB")
    u_max = K * math.sqrt((rhoL - rhoV) / rhoV)
    u = _v(case, "separator", "flood_frac") * u_max
    A_req = Qv / u
    D_req = math.sqrt(4 * A_req / math.pi)
    D_vap = math.ceil(D_req / 0.1 - 1e-9) * 0.1      # 100 mm steps
    t_liq = (_v(case, "separator", "t_hold") + _v(case, "separator", "t_surge")) * 60.0
    LD_min = _v(case, "separator", "LD_min")
    LD_MAX = 5.0
    D = D_vap; D_basis = "vapour load (Souders-Brown)"
    for _ in range(400):                              # widen the drum until the liquid hold-up fits with L/D <= 5
        A = math.pi * D ** 2 / 4
        H_liq = QL * t_liq / A
        H_lll = 0.15                                  # bottom tangent to low liquid level
        H_feed = max(0.6, 0.5 * D)                   # high liquid level to feed nozzle
        H_dis = max(0.9, D)                          # feed nozzle to mesh pad (disengagement)
        H_mesh, H_top = 0.15, 0.40
        H_calc = H_lll + H_liq + H_feed + H_dis + H_mesh + H_top
        H = math.ceil(max(H_calc, LD_min * D) / 0.1 - 1e-9) * 0.1
        if H / D <= LD_MAX + 1e-9:
            break
        D = round(D + 0.1, 1); D_basis = "liquid hold-up (L/D <= 5)"
    if H > math.ceil(H_calc / 0.1 - 1e-9) * 0.1 + 1e-9:
        warn.append("height raised from %.2f m to L/D = %.1f" % (H_calc, LD_min))
    if D > D_vap + 1e-9:
        warn.append("diameter raised from %.1f m (vapour) to %.1f m so that the liquid hold-up fits with L/D <= 5" % (D_vap, D))
    LD = H / D
    # wall thickness ASME VIII-1 UG-27 (circumferential stress), 2:1 ellipsoidal heads UG-32
    P_op_g = (P - 101325.0) / 1e6                    # MPa gauge
    P_des = max(1.1 * P_op_g, P_op_g + 0.17)
    S = _v(case, "separator", "S_allow"); E = _v(case, "separator", "E_weld"); CA = _v(case, "separator", "CA")
    R_in = D / 2 * 1000.0                             # mm
    t_shell = P_des * R_in / (S * E - 0.6 * P_des)
    t_head = P_des * D * 1000.0 / (2 * S * E - 0.2 * P_des)
    t_req = max(t_shell, t_head) + CA
    t = next(s for s in STD_PLATE_MM if s >= t_req) if t_req <= STD_PLATE_MM[-1] else math.ceil(t_req)
    vol = math.pi * D ** 2 / 4 * H + 2 * math.pi * D ** 3 / 24
    mass = 7850.0 * (math.pi * D * H + 2 * 1.084 * D ** 2) * t / 1000.0
    return {"tag": "V-101", "Qv": Qv, "QL": QL, "rhoV": rhoV, "rhoL": rhoL, "K_SB": K, "u_max": u_max, "u": u,
            "A_req": A_req, "D_req": D_req, "D_vap": D_vap, "D_basis": D_basis, "D": D, "H_liq": H_liq, "H_calc": H_calc, "H": H, "LD": LD,
            "P_design_MPa_g": P_des, "t_shell_mm": t_shell, "t_head_mm": t_head, "t_req_mm": t_req, "t_mm": t,
            "volume": vol, "mass_kg": mass, "u_actual": Qv / A, "flood_actual": Qv / A / u_max,
            "hold_up_m3": QL * t_liq, "warnings": warn}


def heater(case, th, z, F, Tc, Pc, Qc, bc, Q_direct):
    """Zone integration of the heating curve against condensing steam at constant Ts."""
    c = th.c
    warn = []
    Ps = _v(case, "heater", "P_steam") * 1e5
    Ts = c.tsat(Ps, 2)
    hfg = float(c.hvap(Ts)[2])                       # J/mol water
    m_steam = Q_direct / hfg * c.MW[2]               # kg/s
    Up, Ub = _v(case, "heater", "U_preheat"), _v(case, "heater", "U_boil")
    Q = np.asarray(Qc) * F
    T = np.asarray(Tc)
    A = 0.0; A_pre = 0.0; Q_pre = 0.0
    for k in range(1, len(T)):
        dQ = Q[k] - Q[k - 1]
        Tm = 0.5 * (T[k] + T[k - 1])
        dT = Ts - Tm
        if dT <= 0:
            return {"tag": "E-101", "A": float("nan"), "Ts": Ts, "P_steam": Ps, "warnings": ["temperature cross: steam colder than process: VIOLATED"],
                    "m_steam": m_steam, "Q": Q_direct, "feasible": False}
        U = Up if bc[k] <= 1e-9 else Ub
        dA = dQ / (U * dT)
        A += dA
        if bc[k] <= 1e-9:
            A_pre += dA; Q_pre += dQ
    approach = Ts - T[-1]
    dTmin = _v(case, "heater", "dT_min")
    if approach < dTmin:
        warn.append("approach %.2f K below the %.1f K minimum: VIOLATED" % (approach, dTmin))
    # simple LMTD estimate (single U, end temperatures) for comparison
    d1, d2 = Ts - T[0], Ts - T[-1]
    lmtd = (d1 - d2) / math.log(d1 / d2) if d1 > 0 and d2 > 0 and abs(d1 - d2) > 1e-9 else d1
    U_mean = Q_direct / (A * lmtd) if A > 0 else float("nan")
    A_lmtd_Ub = Q_direct / (Ub * lmtd)
    return {"tag": "E-101", "Q": Q_direct, "Ts": Ts, "P_steam": Ps, "hfg_J_mol": hfg, "m_steam": m_steam, "A": A,
            "A_preheat": A_pre, "A_boil": A - A_pre, "Q_preheat": Q_pre, "Q_boil": Q[-1] - Q_pre,
            "approach": approach, "LMTD_ends": lmtd, "U_effective": U_mean, "A_LMTD_Uboil": A_lmtd_Ub,
            "T_in": float(T[0]), "T_out": float(T[-1]), "feasible": approach > 0, "warnings": warn}


def condenser(case, th, y, V, T_in, P_in, T_out, P_out, Q_direct, n=40):
    """Integrate the condensing curve of the vapour against counter-current cooling water."""
    warn = []
    Ti, To = _v(case, "condenser", "T_cw_in") + 273.15, _v(case, "condenser", "T_cw_out") + 273.15
    cp = _v(case, "condenser", "cp_cw")
    m_cw = Q_direct / (cp * (To - Ti))
    U = _v(case, "condenser", "U")
    Ts = np.linspace(T_in, T_out, n)
    hs = []
    for k, T in enumerate(Ts):
        P = P_in + (P_out - P_in) * k / (n - 1)
        r = th.flash_TP(y, T, P)
        if r["state"] == "vapour":
            h = th.h_vap(y, T, P)
        elif r["state"] == "liquid":
            h = th.h_liq(y, T, P)
        else:
            h = (1 - r["beta"]) * th.h_liq(r["x"], T, P) + r["beta"] * th.h_vap(r["y"], T, P)
        hs.append(h)
    hs = np.array(hs)
    Qcum = V * (hs[0] - hs)                          # W removed from the hot end
    scale = Q_direct / Qcum[-1] if Qcum[-1] else 1.0
    Tcw = To - Qcum * scale / (m_cw * cp)            # counter-current: hot end meets CW outlet
    A = 0.0
    dmin = 1e9
    for k in range(1, n):
        dQ = (Qcum[k] - Qcum[k - 1]) * scale
        dT = 0.5 * ((Ts[k] - Tcw[k]) + (Ts[k - 1] - Tcw[k - 1]))
        dmin = min(dmin, Ts[k] - Tcw[k], Ts[k - 1] - Tcw[k - 1])
        A += dQ / (U * dT)
    if dmin <= 0:
        warn.append("temperature cross in E-102: VIOLATED")
    return {"tag": "E-102", "Q": Q_direct, "m_cw": m_cw, "U": U, "A": A, "dT_min": dmin, "T_in": T_in, "T_out": T_out,
            "curve_T": Ts.tolist(), "curve_Q": (Qcum * scale).tolist(), "curve_Tcw": Tcw.tolist(),
            "curve_closure": (Qcum[-1] - Q_direct) / Q_direct, "warnings": warn}


def pump(case, F, z, c, th, T0, P0, P1, v0, rho0, W_ideal, W_shaft, W_elec, g):
    Qvol = F * v0
    head = (P1 - P0) / (rho0 * g)
    Pb, _, _ = th.bubble_P(z, T0)
    npsha = (P0 - Pb) / (rho0 * g)
    warn = []
    if npsha < 3.0:
        warn.append("NPSH available %.2f m is low" % npsha)
    return {"tag": "P-101", "Q_m3_h": Qvol * 3600, "head_m": head, "dP_bar": (P1 - P0) / 1e5, "rho": rho0,
            "W_ideal": W_ideal, "W_shaft": W_shaft, "W_elec": W_elec, "P_bubble_suction": Pb, "NPSHa_m": npsha,
            "warnings": warn}
