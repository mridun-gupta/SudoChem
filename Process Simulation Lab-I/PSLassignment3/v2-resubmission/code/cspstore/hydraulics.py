"""Salt-circuit hydraulics: pipe selection, Darcy-Weisbach pressure drop, receiver tube passes, pump head, power and
NPSH (statement Sections 5 and 11: "diameter / head / pressure drop"; part of module equipment_sizing).

Circuits (default case):
  charge     T-101 cold tank -> P-101 (vertical long-shaft pump, column inside the tank) -> riser rack L_riser ->
             riser up the tower H_tower -> receiver (n_paths x n_panels in series x n_tubes) -> downcomer down the tower ->
             PV-102 drag (back-pressure) valve at the tower base -> rack L_down -> T-201 hot tank
  discharge  T-201 -> P-201 -> hot line L_hot -> steam generator (dP_sgs) -> return line L_ret -> T-101
Datum: tank streams at grade (z = 0) and P_atm; pump suction head comes from the tank level.
Equations:  dP_f = (f L/D + sum K) rho v^2 / 2;  K = n f_T (Crane TP-410);  f from Colebrook-White;  H_pump = (P_dis - P_atm)/(rho g) - level
            P_shaft = m g H / eta_p;  P_el = P_shaft / eta_m;  NPSHa = (P_atm + rho g (level - z_eye) - P_v)/(rho g)
"""
import math

from .property_models import f_colebrook

# fittings per segment (CHOSEN layout; K = n f_T or fixed K from property_database fittings_K, Crane TP-410)
SEGMENTS = {
    "riser_col": dict(elbow90_LR=1, check_valve=1),
    "riser_rack": dict(elbow90_LR=8, gate_valve=2, tee_run=2),
    "riser_up": dict(elbow90_LR=2, gate_valve=1),
    "down_vert": dict(elbow90_LR=2, gate_valve=1),
    "down_rack": dict(elbow90_LR=8, gate_valve=2, tee_run=2),
    "hot_in": dict(elbow90_LR=2, exit=1),
    "hot_col": dict(elbow90_LR=1, check_valve=1),
    "hot_line": dict(elbow90_LR=10, gate_valve=2, tee_run=2, strainer=1),
    "ret_line": dict(elbow90_LR=10, gate_valve=2, tee_run=2),
    "cold_in": dict(elbow90_LR=2, exit=1),
}
Z_EYE = 0.3   # pump suction eye above the tank floor, m (CHOSEN)


def pipe_table(db):
    p = db["pipe_schedule"]
    return [(n, od / 1000.0, (od - 2 * w) / 1000.0) for n, od, w in zip(p["NPS_in"], p["OD_mm"], p["wall_mm"])]


def select_pipe(db, mdot, rho, v_max):
    """Smallest standard NPS with velocity <= v_max at the design flow."""
    for nps, od, di in pipe_table(db):
        v = mdot / (rho * math.pi * di * di / 4.0)
        if v <= v_max + 1e-12:
            return {"NPS": nps, "OD": od, "ID": di, "v": v}
    nps, od, di = pipe_table(db)[-1]
    raise ValueError("no standard pipe up to NPS %d keeps the velocity below %.2f m/s (flow %.0f kg/s)" % (nps, v_max, mdot))


def f_turbulent(D, eps):
    """Crane TP-410 fully turbulent friction factor f_T = [-2 log10(eps / 3.7 D)]^-2 (rough-pipe limit of Colebrook)."""
    return (-2.0 * math.log10(eps / (3.7 * D))) ** -2


def k_fitting(db, name, D, eps):
    """Loss coefficient of one fitting: K = n f_T (Crane TP-410, App. A, pp. A-27 to A-29) or a fixed K."""
    e = db["fittings_K"][name]
    return e["n_fT"] * f_turbulent(D, eps) if "n_fT" in e else e["K"]


def k_sum(db, seg, D, eps):
    return sum(k_fitting(db, k, D, eps) * n for k, n in SEGMENTS[seg].items())


def segment_dp(salt, db, mdot, T, D, L, seg, eps, dz=0.0):
    """Friction + fittings + static pressure change for one pipe segment. Returns a dict (SI)."""
    rho = salt.rho(T); mu = salt.mu(T)
    A = math.pi * D * D / 4.0
    v = mdot / (rho * A)
    Re = rho * v * D / mu
    f, it = f_colebrook(Re, eps / D)
    K = k_sum(db, seg, D, eps)
    dp_f = (f * L / D + K) * rho * v * v / 2.0
    dp_s = rho * 9.80665 * dz
    return {"seg": seg, "L": L, "D": D, "v": v, "Re": Re, "f": f, "K": K, "dp_f": dp_f, "dp_static": dp_s, "rho": rho,
            "mu": mu, "T": T, "it": it, "fT": f_turbulent(D, eps)}


def receiver_dp(salt, c, mdot, T_in, T_out):
    """Receiver tube passes: n_paths in parallel, n_panels in series, n_tubes per panel; the salt temperature rises
    linearly panel by panel (properties at each panel mean); header/U-bend loss K = 1.5 per panel."""
    npth, npan, ntub = int(round(c["hydraulics.n_paths"])), int(round(c["hydraulics.n_panels"])), int(round(c["hydraulics.n_tubes"]))
    di = c["hydraulics.d_tube"] - 2 * c["hydraulics.w_tube"]
    L = c["hydraulics.L_panel"]; eps = c["hydraulics.eps"]
    m_tube = mdot / (npth * ntub)
    A = math.pi * di * di / 4.0
    dp, panels = 0.0, []
    for i in range(npan):
        T = T_in + (T_out - T_in) * (i + 0.5) / npan
        rho, mu = salt.rho(T), salt.mu(T)
        v = m_tube / (rho * A); Re = rho * v * di / mu
        f, _ = f_colebrook(Re, eps / di)
        d = (f * L / di + 1.5) * rho * v * v / 2.0
        dp += d
        panels.append({"panel": i + 1, "T": T, "v": v, "Re": Re, "f": f, "dp": d})
    return {"dp": dp, "panels": panels, "v_max": max(p["v"] for p in panels), "v_min": min(p["v"] for p in panels),
            "d_i": di, "m_tube": m_tube}


def charge_circuit(salt, db, c, pipes, mdot, T_c, T_h, level, H_shell):
    """Pressure profile of the charge circuit at mass flow mdot (kg/s, all running pumps)."""
    eps = c["hydraulics.eps"]; H = c["hydraulics.H_tower"]; g = 9.80665; Pa = salt.P_atm
    Dr = pipes["riser"]["ID"]; Dd = pipes["down"]["ID"]
    seg = []
    seg.append(segment_dp(salt, db, mdot, T_c, Dr, H_shell + 1.0, "riser_col", eps))
    seg.append(segment_dp(salt, db, mdot, T_c, Dr, c["hydraulics.L_riser"], "riser_rack", eps))
    seg.append(segment_dp(salt, db, mdot, T_c, Dr, H, "riser_up", eps, dz=H))
    rec = receiver_dp(salt, c, mdot, T_c, T_h)
    down = [segment_dp(salt, db, mdot, T_h, Dd, H, "down_vert", eps, dz=-H),
            segment_dp(salt, db, mdot, T_h, Dd, c["hydraulics.L_down"], "down_rack", eps),
            segment_dp(salt, db, mdot, T_h, Dd, H_shell + 2.0, "hot_in", eps)]
    P_out = c["hydraulics.P_rec_out"]
    P_in = P_out + rec["dp"]
    P_base_riser = P_in + seg[2]["dp_f"] + seg[2]["dp_static"]          # riser at grade, tower base
    P_dis = P_base_riser + seg[0]["dp_f"] + seg[1]["dp_f"] + c["hydraulics.dP_cv"]   # pump discharge at grade
    P_down_base = P_out - down[0]["dp_static"] - down[0]["dp_f"]          # upstream of PV-102
    # downstream of PV-102 the salt is lifted to the T-201 roof nozzle (H_shell + 1 m above grade) and falls freely into the tank
    P_after_pv = Pa + salt.rho(T_h) * 9.80665 * (H_shell + 1.0) + down[1]["dp_f"] + down[2]["dp_f"]
    dp_pv = P_down_base - P_after_pv
    # required flow coefficient of PV-102 at the design point (IEC 60534 incompressible, non-choked form):
    # Kv = Q [m3/h] sqrt(SG / dP [bar]); the vendor's Kv/Cv curve and cavitation/choking check must confirm it
    Q_h = mdot / salt.rho(T_h) * 3600.0
    Kv_pv = Q_h * math.sqrt((salt.rho(T_h) / 999.1) / max(dp_pv / 1e5, 1e-9))
    rho_c = salt.rho(T_c)
    H_grade = (P_dis - Pa) / (rho_c * g)
    H_pump = H_grade - level
    npsha = (Pa + rho_c * g * (level - Z_EYE)) / (rho_c * g)              # vapour pressure of nitrate salt ~ 0
    return {"segments": seg + down, "receiver": rec, "P_rec_in": P_in, "P_rec_out": P_out, "P_dis": P_dis,
            "P_down_base": P_down_base, "dp_pv": dp_pv, "Kv_pv": Kv_pv, "Cv_pv": Kv_pv * 1.156, "Q_pv_m3h": Q_h, "H_grade": H_grade, "H_pump": H_pump, "NPSHa": npsha,
            "dp_fric_total": sum(s["dp_f"] for s in seg + down) + rec["dp"], "mdot": mdot}


def discharge_circuit(salt, db, c, pipes, mdot, T_h, T_c, level, H_shell, dp_sgs=None):
    eps = c["hydraulics.eps"]; g = 9.80665; Pa = salt.P_atm
    Dh = pipes["hot"]["ID"]; Dr = pipes["ret"]["ID"]
    zs = c["hydraulics.z_sgs"]
    s_col = segment_dp(salt, db, mdot, T_h, Dh, H_shell + 1.0, "hot_col", eps)
    s_hot = segment_dp(salt, db, mdot, T_h, Dh, c["hydraulics.L_hot"] + zs, "hot_line", eps, dz=zs)
    s_ret = segment_dp(salt, db, mdot, T_c, Dr, c["hydraulics.L_ret"] + zs, "ret_line", eps, dz=-zs)
    s_in = segment_dp(salt, db, mdot, T_c, Dr, H_shell + 2.0, "cold_in", eps)
    if dp_sgs is None:
        dp_sgs = c["hydraulics.dP_sgs"] * (mdot / c["_m_dis_design"]) ** 2 if c.get("_m_dis_design") else c["hydraulics.dP_sgs"]
    rho_h, rho_c = salt.rho(T_h), salt.rho(T_c)
    # the return line lifts the salt to the cold-tank roof nozzle (H_shell + 1 m above grade) before it falls into the tank
    P_sgs_out = Pa + rho_c * g * (H_shell + 1.0 - zs) + s_ret["dp_f"] + s_in["dp_f"]
    P_sgs_in = P_sgs_out + dp_sgs
    P_dis = P_sgs_in + s_hot["dp_f"] + s_hot["dp_static"] + s_col["dp_f"] + c["hydraulics.dP_cv"]
    H_grade = (P_dis - Pa) / (rho_h * g)
    npsha = (Pa + rho_h * g * (level - Z_EYE)) / (rho_h * g)
    return {"segments": [s_col, s_hot, s_ret, s_in], "P_dis": P_dis, "P_sgs_in": P_sgs_in, "P_sgs_out": P_sgs_out,
            "dp_sgs": dp_sgs, "H_grade": H_grade, "H_pump": H_grade - level, "NPSHa": npsha,
            "dp_fric_total": s_col["dp_f"] + s_hot["dp_f"] + s_ret["dp_f"] + s_in["dp_f"] + dp_sgs, "mdot": mdot}


def pump_power(mdot, H, eta_p, eta_m, g=9.80665):
    """Shaft and electrical power for total head H (m) at mass flow mdot."""
    P_sh = mdot * g * H / eta_p
    return P_sh, P_sh / eta_m
