"""Equipment sizing (statement Section 20 module equipment_sizing; Section 11 detailed design).

Storage tanks T-101 (cold) and T-201 (hot): flat-bottom, vertical, self-supported dome roof, atmospheric (vented).
  area        A = M_use (1 + margin) / (rho_hot (H_liq - h_heel))      D = sqrt(4 A / pi)
  shell       one-foot method (API 650 5.6.3, SI):  t_d = 4.9 D (H - 0.3) G / S_d + CA ;  t_t = 4.9 D (H - 0.3) / S_t
              t = max(t_d, t_t, t_min(D)) rounded up to 0.5 mm; G from the salt density at the cold temperature
              (API 650 Annex M covers <= 260 degC: above that this is only a screening thickness; the hot tank needs its own high-T basis)
  roof        dome radius = D; t_roof = r/2.4 mm (r in m) + CA, minimum 5 mm
  foundation  bearing p = (salt + steel + insulation + foundation layers) g / A  <=  allowable
  heat loss   wall (wet part at T_salt, dry part at T_salt - dT_ullage): cylindrical mineral wool, outer convection
              (Churchill-Bernstein wind + Churchill-Chu natural, n = 3) and radiation to the sky; roof: planar insulation,
              flat-plate wind + natural (facing up) + radiation; floor: firebrick + cellular glass + concrete to
              cooling ducts (series resistances). Outer surface temperatures solved by Brent's method.
Pipes: insulated line loss per metre (same outer-surface solve).  Immersion heaters, foundation fans: sized from the
winter heel-level loss with a 1.25 margin (CHOSEN rule).
"""
import math

import numpy as np

from scipy.optimize import brentq

from .property_models import (h_cyl_crossflow, h_vertical_natural, h_horizontal_up, h_flat_plate_forced, h_mixed,
                              h_rad, k_mw_integral_mean, C2K)

SIGMA = 5.670374419e-8
WINTER = {"T_amb": 5.0 + C2K, "wind": 8.0}     # heater and tracing design condition (CHOSEN: Rajasthan winter night)


def t_min_api(D):
    """API 650 Table 5.6.1.1 minimum nominal shell thickness (mm), by tank diameter (m): diameter-dependent, edition to be checked."""
    if D < 15: return 5.0
    if D < 36: return 6.0
    if D <= 60: return 8.0
    return 10.0


def ceil_half(x):
    return math.ceil(x * 2.0 - 1e-9) / 2.0


def shell_courses(D, H_shell, course, G, S_d, S_t, CA_mm):
    n = int(math.ceil(H_shell / course - 1e-9))
    out = []
    for i in range(n):
        Hc = H_shell - i * course                      # liquid height above the bottom of course i
        td = 4.9 * D * (Hc - 0.3) * G / (S_d / 1e6) + CA_mm
        tt = 4.9 * D * (Hc - 0.3) / (S_t / 1e6)
        t = ceil_half(max(td, tt, t_min_api(D)))
        h = min(course, H_shell - i * course)
        out.append({"course": i + 1, "H_above": Hc, "t_design": td, "t_test": tt, "t": t, "height": h})
    return out


def tank_geometry(salt, db, c, M_use, M_circ, T_c, T_h, which):
    """Size one tank of the two-tank system (both tanks get the same diameter and height). which = 'hot' or 'cold'."""
    rho_h, rho_c = salt.rho(T_h), salt.rho(T_c)
    Hl, hh = c["tanks.H_liq"], c["tanks.h_heel"]
    A = M_use * (1.0 + c["tanks.margin"]) / (rho_h * (Hl - hh))
    D = math.sqrt(4.0 * A / math.pi)
    heel_h, heel_c = rho_h * A * hh, rho_c * A * hh
    M_max = M_use + heel_c + M_circ if which == "cold" else M_use + heel_h
    T_op = T_h if which == "hot" else T_c
    tk = tank_mech(salt, db, c, D, "SS347H" if which == "hot" else "A516_70", M_max, T_op, rho_c, which)
    tk["level_max"] = M_max / ((rho_c if which == "cold" else rho_h) * A)
    tk["heel_mass"] = heel_h if which == "hot" else heel_c
    tk["V_work"] = A * (Hl - hh)
    return tk


def tank_mech(salt, db, c, D, mat, M_max, T_op, rho_design, which, extra_load=0.0):
    """Shell, bottom, roof, insulation, foundation bearing and thermal growth of a tank of diameter D."""
    A = math.pi * D * D / 4.0
    Hl, hh = c["tanks.H_liq"], c["tanks.h_heel"]
    H_shell = Hl + c["tanks.freeboard"]
    st = db["steels"][mat]
    CA = ceil_half(st["corrosion"]["value"] * c["tanks.life"] * 1000.0 + 0.5)       # mm (+0.5 mm mill tolerance)
    Y, UTS = st["Y"]["value"], st["UTS"]["value"]
    S_t = min(0.75 * Y, 3.0 / 7.0 * UTS)                                            # hydrotest allowable (API 650 rule form)
    S_d = st["S_design"]["value"] * c["tanks.E_joint"]                              # allowable x weld joint efficiency
    G = rho_design / 1000.0
    courses = shell_courses(D, H_shell, c["tanks.course"], G, S_d, S_t, CA)
    rs = st["rho"]["value"]
    m_shell = sum(rs * math.pi * D * co["height"] * co["t"] / 1000.0 for co in courses)
    t_bot = 8.0 + CA
    m_bot = rs * A * t_bot / 1000.0
    R = 1.0 * D
    hd = R - math.sqrt(R * R - (D / 2) ** 2)
    A_roof = 2 * math.pi * R * hd
    t_roof = max(5.0, R / 2.4) + CA
    m_roof = rs * A_roof * t_roof / 1000.0
    m_struct = 0.06 * (m_shell + m_bot + m_roof)                                     # nozzles, stiffeners, platforms (CHOSEN 6 %)
    m_steel = m_shell + m_bot + m_roof + m_struct
    hot = which in ("hot", "thermocline")
    t_ins = c["tanks.t_ins_hot"] if hot else c["tanks.t_ins_cold"]
    t_rf = c["tanks.t_roof_hot"] if hot else c["tanks.t_roof_cold"]
    V_ins = math.pi * ((D / 2 + t_ins) ** 2 - (D / 2) ** 2) * H_shell + A_roof * t_rf
    # foundation layers (CHOSEN densities: IFB 800, cellular glass 165, concrete 2400 kg/m3; 0.30 m base slab)
    m_found = A * (800 * c["tanks.t_ifb"] + 165 * c["tanks.t_foam"] + 2400 * (c["tanks.t_conc"] + 0.30))
    m_ins = 130.0 * V_ins
    p_bear = (M_max + extra_load + m_steel + m_ins + m_found) * 9.80665 / A
    dD = st["alpha"]["value"] * D * (T_op - (25 + C2K))
    hoop = rho_design * 9.80665 * (H_shell - 0.3) * D / 2 / ((courses[0]["t"] - CA) / 1000.0)
    return {"which": which, "material": mat, "D": D, "A": A, "H_shell": H_shell, "H_liq": Hl, "h_heel": hh,
            "V_shell": A * H_shell, "courses": courses, "t_shell_max": max(co["t"] for co in courses),
            "t_bottom": t_bot, "t_roof": t_roof, "R_roof": R, "h_dome": hd, "A_roof": A_roof, "CA": CA, "S_d": S_d,
            "S_t": S_t, "G": G, "m_shell": m_shell, "m_bottom": m_bot, "m_roof": m_roof, "m_struct": m_struct,
            "m_steel": m_steel, "V_ins": V_ins, "t_ins": t_ins, "t_ins_roof": t_rf, "M_max": M_max,
            "p_bearing": p_bear, "m_found": m_found, "dD_thermal": dD, "T_op": T_op, "hoop_stress_bottom": hoop,
            "H_D": Hl / D}


# ------------------------------------------------------------------------------------------ heat losses
def _solve_surface(q_in, q_out, lo, hi):
    """Outer surface temperature Ts where the conducted heat equals convection + radiation."""
    f = lambda Ts: q_in(Ts) - q_out(Ts)
    return brentq(f, lo, hi, xtol=1e-9, rtol=1e-12, maxiter=200)


def wall_loss_per_m(db, air, T_in, D, t_ins, H_shell, T_amb, wind, T_sky, eps):
    """Loss per metre of tank height through cylindrical insulation (W/m) and the cladding temperature."""
    r1, r2 = D / 2.0, D / 2.0 + t_ins
    Do = 2 * r2

    def q_in(Ts):
        k = k_mw_integral_mean(db, T_in, Ts)
        return 2 * math.pi * k * (T_in - Ts) / math.log(r2 / r1)

    def q_out(Ts):
        Tf = 0.5 * (Ts + T_amb)
        hf, _ = h_cyl_crossflow(air, Do, wind, Tf)
        hn = h_vertical_natural(air, H_shell, Ts, T_amb) if Ts > T_amb + 1e-6 else 0.0
        hc = h_mixed(hf, hn)
        return math.pi * Do * (hc * (Ts - T_amb) + h_rad(eps, Ts, T_sky) * (Ts - T_sky))
    Ts = _solve_surface(q_in, q_out, min(T_amb, T_sky) - 5.0, T_in)
    return q_in(Ts), Ts


def roof_loss(db, air, T_in, D, A_roof, t_ins, T_amb, wind, T_sky, eps):
    def q_in(Ts):
        k = k_mw_integral_mean(db, T_in, Ts)
        return k * (T_in - Ts) / t_ins

    def q_out(Ts):
        Tf = 0.5 * (Ts + T_amb)
        hf = h_flat_plate_forced(air, D, wind, Tf)
        hn = h_horizontal_up(air, D / 4.0, Ts, T_amb) if Ts > T_amb + 1e-6 else 0.0
        return h_mixed(hf, hn) * (Ts - T_amb) + h_rad(eps, Ts, T_sky) * (Ts - T_sky)
    Ts = _solve_surface(q_in, q_out, min(T_amb, T_sky) - 5.0, T_in)
    return q_in(Ts) * A_roof, Ts


def floor_loss(db, c, T_in, A, T_amb):
    """Series resistances: steel (neglected) + firebrick + cellular glass + concrete to the cooling ducts."""
    ins = db["insulation"]
    R = (c["tanks.t_ifb"] / ins["ifb_k"]["value"] + c["tanks.t_foam"] / ins["foamglas_k"]["value"]
         + c["tanks.t_conc"] / ins["concrete_k"]["value"] + 1.0 / c["tanks.h_duct"])
    T_cool = T_amb + c["tanks.dT_duct"]
    q = (T_in - T_cool) / R
    T_conc_top = T_cool + q * (c["tanks.t_conc"] / ins["concrete_k"]["value"] + 1.0 / c["tanks.h_duct"])
    T_ifb_bot = T_in - q * c["tanks.t_ifb"] / ins["ifb_k"]["value"]
    return q * A, {"q": q, "R": R, "T_conc_max": T_conc_top, "T_ifb_foam": T_ifb_bot, "T_cool": T_cool}


def tank_loss_model(db, air, c, tk, T_salt, level, T_amb=None, wind=None):
    """Heat loss of one tank (W) at salt temperature T_salt and salt height level, by component."""
    T_amb = c["site.T_amb"] if T_amb is None else T_amb
    wind = c["site.wind"] if wind is None else wind
    T_sky = T_amb - c["site.dT_sky"]
    eps = db["insulation"]["eps_clad"]["value"]
    Tdry = T_salt - c["tanks.dT_ullage"]
    qw, Tsw = wall_loss_per_m(db, air, T_salt, tk["D"], tk["t_ins"], tk["H_shell"], T_amb, wind, T_sky, eps)
    qd, Tsd = wall_loss_per_m(db, air, Tdry, tk["D"], tk["t_ins"], tk["H_shell"], T_amb, wind, T_sky, eps)
    Qr, Tsr = roof_loss(db, air, Tdry, tk["D"], tk["A_roof"], tk["t_ins_roof"], T_amb, wind, T_sky, eps)
    Qf, fl = floor_loss(db, c, T_salt, tk["A"], T_amb)
    lev = min(max(level, 0.0), tk["H_shell"])
    Qw, Qd = qw * lev, qd * (tk["H_shell"] - lev)
    return {"Q": Qw + Qd + Qr + Qf, "Q_wall_wet": Qw, "Q_wall_dry": Qd, "Q_roof": Qr, "Q_floor": Qf,
            "q_wet": qw, "q_dry": qd, "T_clad_wall": Tsw, "T_clad_roof": Tsr, "floor": fl}


def loss_table(db, air, c, tk, T_lo, T_hi, n=15):
    """Pre-computed loss coefficients for the daily simulation: Q(T, level) = a(T) level + b(T), linear in T between
    n nodes (checked against the full model in validation_checks: interpolation error)."""
    Ts = [T_lo + (T_hi - T_lo) * i / (n - 1) for i in range(n)]
    a, b = [], []
    for T in Ts:
        L0 = tank_loss_model(db, air, c, tk, T, 0.0)
        a.append(L0["q_wet"] - L0["q_dry"])
        b.append(L0["Q"])
    return {"T": Ts, "a": a, "b": b}


def interp(tab, T, key):
    Ts = tab["T"]; ys = tab[key]
    if T <= Ts[0]:
        i = 0
    elif T >= Ts[-1]:
        i = len(Ts) - 2
    else:
        i = min(int((T - Ts[0]) / (Ts[1] - Ts[0])), len(Ts) - 2)
    w = (T - Ts[i]) / (Ts[i + 1] - Ts[i])
    return ys[i] + w * (ys[i + 1] - ys[i])


def pipe_loss_per_m(db, air, T_in, OD, t_ins, T_amb, wind, T_sky, eps):
    r1, r2 = OD / 2.0, OD / 2.0 + t_ins
    Do = 2 * r2

    def q_in(Ts):
        k = k_mw_integral_mean(db, T_in, Ts)
        return 2 * math.pi * k * (T_in - Ts) / math.log(r2 / r1)

    def q_out(Ts):
        Tf = 0.5 * (Ts + T_amb)
        hf, _ = h_cyl_crossflow(air, Do, wind, Tf)
        return math.pi * Do * (hf * (Ts - T_amb) + h_rad(eps, Ts, T_sky) * (Ts - T_sky))
    Ts = _solve_surface(q_in, q_out, min(T_amb, T_sky) - 5.0, T_in)
    return q_in(Ts), Ts


def line_lengths(c, H_shell):
    H = c["hydraulics.H_tower"]
    return {"riser": H_shell + 1.0 + c["hydraulics.L_riser"] + H, "down": H + c["hydraulics.L_down"] + H_shell + 2.0,
            "hot": H_shell + 1.0 + c["hydraulics.L_hot"] + c["hydraulics.z_sgs"],
            "ret": c["hydraulics.L_ret"] + c["hydraulics.z_sgs"] + H_shell + 2.0}


def heater_and_tracing(db, air, c, tk_h, tk_c, pipes, salt, H_shell):
    """Immersion heaters (per tank) and heat tracing: loss at the heater set point, heel level, winter night x 1.25."""
    Ta, wd = WINTER["T_amb"], WINTER["wind"]
    Tset = c["salt.T_heat_set"]
    out = {}
    for name, tk in (("H-101 (cold tank)", tk_c), ("H-201 (hot tank)", tk_h)):
        L = tank_loss_model(db, air, c, tk, Tset, tk["h_heel"], T_amb=Ta, wind=wd)
        out[name] = {"Q_loss_winter": L["Q"], "P_installed": 1.25 * L["Q"]}
    eps = db["insulation"]["eps_clad"]["value"]
    lens = line_lengths(c, H_shell)
    trace = {}
    for k, p in pipes.items():
        q, Ts = pipe_loss_per_m(db, air, Tset, p["OD"], c["hydraulics.t_ins_pipe"], Ta, wd, Ta - c["site.dT_sky"], eps)
        trace[k] = {"q_hold": q, "L": lens[k], "P_installed": 1.25 * q * lens[k], "T_clad": Ts}
    return out, trace


def foundation_fans(c, Q_floor, dp_fan=1500.0, eta_fan=0.6):
    """Cooling air removes the floor loss with an outlet rise 2 x dT_duct (mean rise dT_duct). CHOSEN dp and eta."""
    rise = 2.0 * c["tanks.dT_duct"]
    rho, cp = 1.15, 1007.0
    V = Q_floor / (rho * cp * rise)
    return {"V_air": V, "P_fan": V * dp_fan / eta_fan, "dp_fan": dp_fan, "eta_fan": eta_fan}


# ------------------------------------------------------------------------------------------ equipment summary
def summary(P, day, dp):
    """Equipment list with the numbers needed by the datasheets, the constraints and the cost model."""
    from . import hydraulics as hy
    c, s, db, air = P["c"], P["salt"], P["db"], P["air"]
    G = 9.80665
    out = {"pipes": {}, "segments": []}
    if day["concept"] == "thermocline":
        D = day["D"]; bp = day["bp"]
        M_max = day["M_salt"]
        tk = tank_mech(s, db, c, D, "SS347H", M_max, c["salt.T_hot"], s.rho(c["salt.T_cold"]), "thermocline",
                       extra_load=day["M_filler"])
        lt = day.get("_lt")
        Tm = 0.5 * (c["salt.T_hot"] + c["salt.T_cold"])
        L = tank_loss_model(db, air, c, tk, Tm, tk["H_shell"])
        tk.update({"Q_loss_mean": L["Q"], "T_conc": L["floor"]["T_conc_max"], "loss": L,
                   "M_filler": day["M_filler"], "M_salt": day["M_salt"], "H_bed": bp["H_bed"], "porosity": bp["eps"],
                   "d_p": bp["d_p"], "dp_bed": day["dp_bed_max"]})
        # floor runs at the bottom (cold) temperature most of the time; the hot-floor value is the design check
        Lh = tank_loss_model(db, air, c, tk, c["salt.T_hot"], tk["H_shell"])
        tk["T_conc"] = Lh["floor"]["T_conc_max"]
        out["tanks"] = {"thermocline": tk}
        T_min = min(min(day["ser"]["T_c"]), min(day["ser"]["T_h"]))
    else:
        out["tanks"] = {}
        ser = day["ser"]
        for w in ("hot", "cold"):
            tk = dict(P["tanks"][w])
            Tm = float(np.mean(ser["T_h" if w == "hot" else "T_c"]))
            Lm = float(np.mean(ser["L_h" if w == "hot" else "L_c"]))
            L = tank_loss_model(db, air, c, tk, Tm, Lm)
            tk.update({"Q_loss_mean": L["Q"], "T_conc": L["floor"]["T_conc_max"], "loss": L, "T_mean": Tm, "L_mean": Lm,
                       "L_min": float(np.min(ser["L_h" if w == "hot" else "L_c"])),
                       "L_max": float(np.max(ser["L_h" if w == "hot" else "L_c"]))})
            out["tanks"][w] = tk
        T_min = min(min(ser["T_c"]), min(ser["T_h"]))
    out["T_salt_min"] = T_min
    hc, hd = dp["hc"], dp["hd"]
    for k, p in P["pipes"].items():
        out["pipes"][k] = dict(p)
    for sg in hc["segments"] + hd["segments"]:
        out["segments"].append({k: sg[k] for k in ("seg", "L", "D", "v", "Re", "f", "K", "dp_f", "dp_static", "T")})
    out["v_max_pipe"] = max(sg["v"] for sg in hc["segments"] + hd["segments"])
    out["receiver"] = {k: hc["receiver"][k] for k in ("dp", "v_max", "v_min", "d_i", "m_tube")}
    out["receiver"]["panels"] = hc["receiver"]["panels"]
    out["v_tube_max"] = hc["receiver"]["v_max"]
    n_run = int(round(c["pumps.n_run"]))
    pumps = {}
    for tag, h, m, Lnow, tank_heel in (("P-101", hc, dp["m_rec"], dp["Lc"], c["tanks.h_heel"]),
                                         ("P-201", hd, dp["m_sgs"], dp["Lh"], c["tanks.h_heel"])):
        rho = s.rho(h["segments"][0]["T"])
        H = h["H_pump"]
        H_heel = h["H_grade"] - tank_heel
        Psh, Pel = hy.pump_power(m, H, c["pumps.eta_p"], c["pumps.eta_m"])
        Psh_max, Pel_max = hy.pump_power(m, H_heel, c["pumps.eta_p"], c["pumps.eta_m"])
        npsha_heel = (s.P_atm + rho * G * (tank_heel - hy.Z_EYE)) / (rho * G)
        motor = Psh_max / n_run * c["pumps.sf"]
        pumps[tag] = {"m_total": m, "m_each": m / n_run, "Q_each_m3h": m / n_run / rho * 3600, "rho": rho, "H": H,
                      "H_heel": H_heel, "P_shaft": Psh, "P_el": Pel, "P_shaft_heel": Psh_max, "motor_each": motor,
                      "NPSHa_heel": npsha_heel, "NPSH_margin": npsha_heel - c["pumps.npshr"], "n_run": n_run,
                      "n_installed": n_run + 1, "P_dis": h["P_dis"], "T": h["segments"][0]["T"],
                      "m_min_each": c["pumps.min_flow"] * m / n_run}
    out["pumps"] = pumps
    out["NPSH_margin_c"] = pumps["P-101"]["NPSH_margin"]; out["NPSH_margin_h"] = pumps["P-201"]["NPSH_margin"]
    out["PV-102"] = {"dp": hc["dp_pv"], "P_in": hc["P_down_base"], "W_dissipated": dp["m_rec"] * hc["dp_pv"] / s.rho(c["salt.T_hot"]),
                     "m": dp["m_rec"]}
    out["heaters"] = P["heaters"]; out["trace"] = P["trace"]
    if day["concept"] == "thermocline":
        Qf = out["tanks"]["thermocline"]["loss"]["Q_floor"]
    else:
        Qf = out["tanks"]["hot"]["loss"]["Q_floor"] + out["tanks"]["cold"]["loss"]["Q_floor"]
    out["fans"] = foundation_fans(c, Qf)
    out["sgs"] = {"Q": dp["Q_sgs"], "m": dp["m_sgs"], "T_in": dp["T_si"], "T_out": c["salt.T_cold"], "dp": hd["dp_sgs"],
                  "P_in": hd["P_sgs_in"]}
    return out


def datasheets(P, sz, dp, day):
    """Equipment datasheets (statement Section 13): list of (field, value) per tag, plain strings."""
    c, s = P["c"], P["salt"]
    f = lambda v, n=1: ("%%.%df" % n) % v
    ds = {}
    for w, tk in sz["tanks"].items():
        tag = {"hot": "T-201", "cold": "T-101", "thermocline": "T-301"}[w]
        rows = [("Service", {"hot": "Hot-salt storage tank", "cold": "Cold-salt storage tank",
                             "thermocline": "Single-tank thermocline with quartzite filler"}[w]),
                ("Design code", "screening only: API 650 one-foot method; Annex M stops at 260 degC, so the hot tank needs a "
                                "separate high-temperature design basis; allowables PROVISIONAL (ASME II-D)"),
                ("Fluid", s.name), ("Material", tk["material"]),
                ("Design temperature (degC)", f(tk["T_op"] - C2K + 15, 0)),
                ("Operating temperature (degC)", f(tk["T_op"] - C2K, 0)),
                ("Inside diameter (m)", f(tk["D"], 2)), ("Shell height (m)", f(tk["H_shell"], 2)),
                ("Maximum salt height (m)", f(c["tanks.H_liq"], 2)), ("Heel height (m)", f(c["tanks.h_heel"], 2)),
                ("Design specific gravity", f(tk["G"], 3)), ("Corrosion allowance (mm)", f(tk["CA"], 1)),
                ("Shell courses (bottom to top, mm)", ", ".join("%.1f" % x["t"] for x in tk["courses"])),
                ("Bottom plate (mm)", f(tk["t_bottom"], 1)), ("Dome roof plate (mm)", f(tk["t_roof"], 1)),
                ("Steel mass (t)", f(tk["m_steel"] / 1e3, 1)), ("Maximum salt mass (t)", f(tk["M_max"] / 1e3, 0)),
                ("Foundation bearing (kPa)", f(tk["p_bearing"] / 1e3, 0)),
                ("Thermal growth of diameter (mm)", f(1e3 * tk["dD_thermal"], 0)),
                ("Wall / roof insulation (m)", "%.2f / %.2f mineral wool" % (tk["t_ins"], tk["t_ins_roof"])),
                ("Mean heat loss (kW)", f(tk["Q_loss_mean"] / 1e3, 1)),
                ("Foundation concrete max. temperature (degC)", f(tk["T_conc"] - C2K, 1)),
                ("Nozzles", "roof inlet (sparger ring), bottom-free pump well (vertical long-shaft pumps), vent with "
                            "condensate seal, 3 level transmitters (2oo3), 6 thermocouples, 2 immersion heater banks")]
        if w == "thermocline":
            rows += [("Filler", "quartzite, porosity %.2f, d_p %.0f mm" % (tk["porosity"], 1e3 * tk["d_p"])),
                     ("Filler mass (t)", f(tk["M_filler"] / 1e3, 0)), ("Bed height (m)", f(tk["H_bed"], 2)),
                     ("Bed pressure drop, max (Pa)", f(tk["dp_bed"], 0))]
        ds[tag] = rows
    for tag, p in sz["pumps"].items():
        ds[tag] = [("Service", "Cold-salt receiver feed" if tag == "P-101" else "Hot-salt steam-generator feed"),
                   ("Type", "vertical long-shaft cantilever, tank-top mounted (API 610 VS5-like)"),
                   ("Number", "%d running + 1 installed spare" % p["n_run"]),
                   ("Fluid temperature (degC)", f(p["T"] - C2K, 1)), ("Density (kg/m3)", f(p["rho"], 1)),
                   ("Rated flow each (m3/h)", f(p["Q_each_m3h"], 1)), ("Rated flow each (kg/s)", f(p["m_each"], 2)),
                   ("Differential head at design level (m)", f(p["H"], 1)), ("Head at heel level (m)", f(p["H_heel"], 1)),
                   ("Discharge pressure (bar a)", f(p["P_dis"] / 1e5, 2)),
                   ("Pump / motor efficiency", "%.2f / %.2f" % (c["pumps.eta_p"], c["pumps.eta_m"])),
                   ("Shaft power, all running (kW)", f(p["P_shaft"] / 1e3, 1)),
                   ("Motor rating each (kW)", f(p["motor_each"] / 1e3, 0)),
                   ("NPSHa at heel / NPSHr (m)", "%.2f / %.1f" % (p["NPSHa_heel"], c["pumps.npshr"])),
                   ("Minimum continuous flow each (kg/s)", f(p["m_min_each"], 1)),
                   ("Drive", "VFD (P-101 on FIC-101); fixed speed + FV-203 recycle (P-201)")]
    pv = sz["PV-102"]
    ds["PV-102"] = [("Service", "Downcomer back-pressure (drag) valve, keeps the downcomer full"),
                    ("Type", "multi-stage drag trim, Stellite seats, extended bonnet, fail-open"),
                    ("Flow (kg/s)", f(pv["m"], 1)), ("Inlet pressure (bar a)", f(pv["P_in"] / 1e5, 2)),
                    ("Pressure drop (bar)", f(pv["dp"] / 1e5, 2)), ("Energy dissipated (kW)", f(pv["W_dissipated"] / 1e3, 0)),
                    ("Temperature (degC)", f(c["salt.T_hot"] - C2K, 0)), ("Material", "SS347H body")]
    rc = sz["receiver"]
    ds["R-1"] = [("Service", "External tubular receiver (salt circuit boundary)"),
                 ("Absorbed power, design (MW)", f(dp["Q_rec"] / 1e6, 1)),
                 ("Flow paths x panels x tubes", "%d x %d x %d" % (c["hydraulics.n_paths"], c["hydraulics.n_panels"], c["hydraulics.n_tubes"])),
                 ("Tube OD x wall (mm)", "%.1f x %.2f" % (1e3 * c["hydraulics.d_tube"], 1e3 * c["hydraulics.w_tube"])),
                 ("Tube velocity min / max (m/s)", "%.2f / %.2f" % (rc["v_min"], rc["v_max"])),
                 ("Receiver pressure drop (bar)", f(rc["dp"] / 1e5, 2)),
                 ("Outlet pressure (bar a)", f(c["hydraulics.P_rec_out"] / 1e5, 2)),
                 ("Inlet / outlet temperature (degC)", "%.1f / %.0f" % (dp["T_rin"] - C2K, c["salt.T_hot"] - C2K))]
    sg = sz["sgs"]
    ds["E-401"] = [("Service", "Steam generator, salt side (boundary heat sink)"), ("Duty (MW)", f(sg["Q"] / 1e6, 1)),
                   ("Salt flow (kg/s)", f(sg["m"], 1)), ("Salt in / out (degC)", "%.1f / %.0f" % (sg["T_in"] - C2K, sg["T_out"] - C2K)),
                   ("Salt-side pressure drop (bar)", f(sg["dp"] / 1e5, 2)), ("Salt inlet pressure (bar a)", f(sg["P_in"] / 1e5, 2))]
    for nm, h in sz["heaters"].items():
        ds[nm.split(" ")[0]] = [("Service", "Immersion electric heater bank, " + nm.split("(")[1].rstrip(")")),
                                ("Design case", "winter night 5 degC, wind 8 m/s, heel level, hold %.0f degC" % (c["salt.T_heat_set"] - C2K)),
                                ("Winter heat loss (kW)", f(h["Q_loss_winter"] / 1e3, 1)),
                                ("Installed per bank (kW)", f(h["P_installed"] / 1e3, 1)),
                                ("Arrangement", "2 x 100 % banks (duty + standby, TAL starts standby)")]
    rows = []
    for k, p in sz["pipes"].items():
        rows.append(("Line %s" % k, "NPS %d, ID %.1f mm, v %.2f m/s, %s" % (p["NPS"], 1e3 * p["ID"], p["v"],
                                                                         "A312 TP347H" if k in ("down", "hot") else "A106 Gr B")))
    for k, t in sz["trace"].items():
        rows.append(("Tracing %s" % k, "%.0f W/m hold, %.0f m, %.1f kW installed" % (t["q_hold"], t["L"], t["P_installed"] / 1e3)))
    ds["Piping"] = rows
    return ds
