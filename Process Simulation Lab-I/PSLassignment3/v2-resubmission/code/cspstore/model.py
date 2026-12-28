"""Top-level engine call (statement Section 20 module main): run_case(case) -> results dict. No GUI imports.

Order (statement Section 6): validate inputs -> properties -> design flows -> pipe selection and hydraulics ->
tank sizing and loss model -> receiver-circuit inventory -> design-point streams (recycle iteration on the receiver
flow) -> design-day cyclic steady state (Wegstein) -> energy, entropy and exergy balances -> equipment datasheets ->
utilities -> CAPEX/OPEX -> constraints. Any failed solve returns status INFEASIBLE with the reason; never a fallback.
"""
import copy
import math
import time

import numpy as np

from .input_validation import to_si, load_case, load_db, InputError
from .property_models import Salt, Air, C2K
from . import hydraulics as hy
from . import equipment_sizing as es
from . import material_balance as mb
from . import energy_balance as ebm
from . import entropy_exergy as ee
from . import utilities_model as um
from . import economics as ec
from . import thermocline as tcm

_DB = {}


def db():
    if "db" not in _DB:
        _DB["db"] = load_db()
    return _DB["db"]


def build_plant(c):
    """Size everything that does not depend on the time simulation."""
    D = db()
    salt = Salt(c["_salt"], D, T0=D["constants"]["T0"]["value"])
    air = Air(D)
    Th, Tc = c["salt.T_hot"], c["salt.T_cold"]
    dhT = salt.hT(Th) - salt.hT(Tc)
    E_use = c["plant.Q_sgs"] * c["plant.t_storage"]
    M_use = E_use / dhT
    m_c = c["plant.SM"] * c["plant.Q_sgs"] / dhT
    m_d = c["plant.Q_sgs"] * max(c["plant.load"], 1.0) / dhT
    c["_m_dis_design"] = c["plant.Q_sgs"] / dhT
    pipes = {"riser": hy.select_pipe(D, m_c, salt.rho(Tc), c["hydraulics.v_design"]),
             "down": hy.select_pipe(D, m_c, salt.rho(Th), c["hydraulics.v_design"]),
             "hot": hy.select_pipe(D, m_d, salt.rho(Th), c["hydraulics.v_design"]),
             "ret": hy.select_pipe(D, m_d, salt.rho(Tc), c["hydraulics.v_design"])}
    # receiver-circuit inventory (riser, downcomer, receiver tubes + 10 % headers) filled from the cold tank each morning
    H_shell = c["tanks.H_liq"] + c["tanks.freeboard"]
    lens = es.line_lengths(c, H_shell)
    di = c["hydraulics.d_tube"] - 2 * c["hydraulics.w_tube"]
    V_rec = 1.10 * round(c["hydraulics.n_paths"]) * round(c["hydraulics.n_panels"]) * round(c["hydraulics.n_tubes"]) * math.pi * di ** 2 / 4 * c["hydraulics.L_panel"]
    V_circ = math.pi / 4 * (pipes["riser"]["ID"] ** 2 * lens["riser"] + pipes["down"]["ID"] ** 2 * lens["down"]) + V_rec
    M_circ = V_circ * salt.rho(Tc)
    tanks = {w: es.tank_geometry(salt, D, c, M_use, M_circ, Tc, Th, w) for w in ("hot", "cold")}
    # hydraulic tables against flow (design temperatures; the pump head subtracts the actual tank level)
    mc_grid = list(np.linspace(0.05, 1.3, 26) * m_c)
    md_grid = list(np.linspace(0.05, 1.3, 26) * m_d)
    ch = [hy.charge_circuit(salt, D, c, pipes, m, Tc, Th, 0.0, H_shell) for m in mc_grid]
    dc = [hy.discharge_circuit(salt, D, c, pipes, m, Th, Tc, 0.0, H_shell) for m in md_grid]
    hyd_tab = {"m_c": mc_grid, "Hg_c": [x["H_grade"] for x in ch], "Prin": [x["P_rec_in"] for x in ch],
               "dp_pv": [x["dp_pv"] for x in ch], "m_d": md_grid, "Hg_d": [x["H_grade"] for x in dc],
               "Psi": [x["P_sgs_in"] for x in dc], "Pso": [x["P_sgs_out"] for x in dc]}
    T_lo = min(Tc, c["salt.T_heat_set"]) - 40.0
    T_hi = Th + 20.0
    loss_tab = {w: es.loss_table(D, air, c, tanks[w], T_lo, T_hi) for w in ("hot", "cold")}
    eps = D["insulation"]["eps_clad"]["value"]
    pipe_loss = {}
    Tg = list(np.linspace(T_lo, T_hi, 12))
    for k, p in pipes.items():
        qs = [es.pipe_loss_per_m(D, air, T, p["OD"], c["hydraulics.t_ins_pipe"], c["site.T_amb"], c["site.wind"],
                                 c["site.T_amb"] - c["site.dT_sky"], eps)[0] for T in Tg]
        pipe_loss[k] = (lambda T, qs=qs: float(np.interp(T, Tg, qs)))
    heaters, trace = es.heater_and_tracing(D, air, c, tanks["hot"], tanks["cold"], pipes, salt, H_shell)
    heel_h = salt.rho(Th) * tanks["hot"]["A"] * c["tanks.h_heel"]
    heel_c = salt.rho(Tc) * tanks["cold"]["A"] * c["tanks.h_heel"]
    P = {"c": c, "db": D, "salt": salt, "air": air, "E_use": E_use, "M_use": M_use, "m_c_design": m_c, "m_d_design": m_d,
         "dhT": dhT, "pipes": pipes, "lens": lens, "V_circ": V_circ, "M_circ": M_circ, "tanks": tanks, "H_shell": H_shell,
         "hyd_tab": hyd_tab, "loss_tab": loss_tab, "pipe_loss": pipe_loss, "heaters": heaters, "trace": trace,
         "heater_cap": {"cold": heaters["H-101 (cold tank)"]["P_installed"], "hot": heaters["H-201 (hot tank)"]["P_installed"]},
         "heel_h": heel_h, "heel_c": heel_c, "M_tot": M_use + heel_h + heel_c + M_circ}
    return P


def design_point(P, Tc, Th, Lc, Lh):
    """Steady design-point snapshot at peak charge and full discharge (stream table basis). The receiver flow and the
    pump heating are coupled: m_rec = Q_rec / [h(T_hot,P_out) - h(T_rin,P_in)], T_rin depends on the pump work at
    m_rec -> Wegstein iteration on m_rec, logged."""
    c, s, D = P["c"], P["salt"], P["db"]
    Qr = c["plant.SM"] * c["plant.Q_sgs"]; Qs = c["plant.Q_sgs"] * c["plant.load"]
    H = c["hydraulics.H_tower"]; G = 9.80665; Pa = s.P_atm; zn = P["H_shell"] + 1.0
    Pout = c["hydraulics.P_rec_out"]
    q_r = P["pipe_loss"]["riser"](Tc) * P["lens"]["riser"]; q_d = P["pipe_loss"]["down"](c["salt.T_hot"]) * P["lens"]["down"]

    def g_of(m):
        hc = hy.charge_circuit(s, D, c, P["pipes"], m, Tc, c["salt.T_hot"], Lc, P["H_shell"])
        w = G * hc["H_pump"] / c["pumps.eta_p"]
        hrin = s.hT(Tc) + G * Lc + w - G * H - q_r / m
        return Qr / (s.h(c["salt.T_hot"], Pout) - hrin), hc, w, hrin
    m = Qr / P["dhT"]; hist = []; xp = gp = None
    for it in range(1, 60):
        gm, hc, w, hrin = g_of(m)
        r = abs(gm - m) / m; hist.append(r)
        if r < 1e-12:
            break
        if gp is None:
            mn = gm
        else:
            sl = (gm - gp) / (m - xp) if m != xp else 0.0
            q = min(0.0, max(-5.0, sl / (sl - 1.0))) if sl != 1.0 else 0.0
            mn = q * m + (1 - q) * gm
        xp, gp = m, gm; m = mn
    conv_rec = {"method": "Wegstein on receiver flow (pump heating coupling)", "iterations": it, "residual": hist[-1],
                "history": hist, "converged": hist[-1] < 1e-10}
    mr = m
    gm, hc, w_c, hrin = g_of(mr)
    Trin = s.T_from_h(hrin, hc["P_rec_in"], Tc)
    hhin = s.h(c["salt.T_hot"], Pout) + G * H - q_d / mr - G * zn
    Thin = s.T_from_hT(hhin, c["salt.T_hot"])
    # discharge at the design steam-generator duty (fixed point on the flow, converges in a few passes)
    q_h = P["pipe_loss"]["hot"](Th) * P["lens"]["hot"]; q_t = P["pipe_loss"]["ret"](c["salt.T_cold"]) * P["lens"]["ret"]
    ms = Qs / P["dhT"]; hist2 = []
    for it2 in range(1, 60):
        hd = hy.discharge_circuit(s, D, c, P["pipes"], ms, Th, c["salt.T_cold"], Lh, P["H_shell"])
        w_h = G * hd["H_pump"] / c["pumps.eta_p"]
        hsi = s.hT(Th) + G * Lh + w_h - G * c["hydraulics.z_sgs"] - q_h / ms
        mn = Qs / (hsi - s.h(c["salt.T_cold"], hd["P_sgs_out"]))
        r = abs(mn - ms) / ms; hist2.append(r); ms = mn
        if r < 1e-12:
            break
    hd = hy.discharge_circuit(s, D, c, P["pipes"], ms, Th, c["salt.T_cold"], Lh, P["H_shell"])
    w_h = G * hd["H_pump"] / c["pumps.eta_p"]
    hsi = s.hT(Th) + G * Lh + w_h - G * c["hydraulics.z_sgs"] - q_h / ms
    Tsi = s.T_from_h(hsi, hd["P_sgs_in"], Th)
    hcin = s.h(c["salt.T_cold"], hd["P_sgs_out"]) + G * c["hydraulics.z_sgs"] - q_t / ms - G * zn
    Tcin = s.T_from_hT(hcin, c["salt.T_cold"])
    conv_dis = {"method": "successive substitution on discharge flow", "iterations": it2, "residual": hist2[-1],
                "history": hist2, "converged": hist2[-1] < 1e-10}
    eta_m = c["pumps.eta_m"]
    return {"P101_sh": mr * w_c, "P201_sh": ms * w_h, "P101_el": mr * w_c / eta_m, "P201_el": ms * w_h / eta_m,
            "W_pv": mr * hc["dp_pv"] / s.rho(c["salt.T_hot"]),
            "m_rec": mr, "m_sgs": ms, "Q_rec": Qr, "Q_sgs": Qs, "hc": hc, "hd": hd, "w_c": w_c, "w_h": w_h,
            "T_rin": Trin, "T_hin": Thin, "T_si": Tsi, "T_cin": Tcin, "q_r": q_r, "q_d": q_d, "q_h": q_h, "q_t": q_t,
            "Tc": Tc, "Th": Th, "Lc": Lc, "Lh": Lh, "conv_rec": conv_rec, "conv_dis": conv_dis}


def run_case(case, dynamics=True, mc=0, quick=False):
    """Solve one case end to end. Returns a dict with status OK or INFEASIBLE (with reason); never a fallback number."""
    t0 = time.time()
    try:
        c = to_si(case)
    except InputError as e:
        return {"status": "INFEASIBLE", "reason": "input: %s" % e}
    try:
        P = build_plant(c)
        if int(round(c["tanks.concept"])) == 1:
            day = tcm.thermocline_case(P)
            if not day["conv"]["converged"]:
                return {"status": "INFEASIBLE", "reason": "thermocline periodic state not reached in 60 days", "c": c}
        else:
            cy = mb.Cycle(P)
            x0 = (P["heel_h"] + 0.25 * P["M_use"], c["salt.T_hot"] - 1.0, c["salt.T_cold"])
            x, I, conv = mb.cyclic_steady_state(cy, x0)
            if not conv["converged"]:
                return {"status": "INFEASIBLE", "reason": "design-day cycle did not converge (residual %.2e)" % conv["residual"], "c": c}
            _, I2, ser = mb.simulate_day(cy, tuple(x), store=True)
            day = {"concept": "two-tank", "x0": list(x), "I": I2, "ser": ser, "conv": conv}
        dp = design_point_for(P, day)
        eb = ebm.build(P, day, dp)
        xa = ee.analyse(P, day, dp)
        sz = equipment(P, day, dp)
        ut = um.utilities(P, day, dp, sz)
        P["_E_melt"] = ut["E_melt"]
        cap = ec.capex(P, sz, day)
        op = ec.opex(P, sz, cap, ut, day)
        kp = kpis(P, day, dp, eb, xa, sz, ut, cap, op)
    except (ValueError, RuntimeError, ZeroDivisionError) as e:
        return {"status": "INFEASIBLE", "reason": "%s: %s" % (type(e).__name__, e), "c": c}
    warnings = list(c["_warnings"])
    chk = constraints(P, day, dp, sz, kp)
    for k, v in chk.items():
        if not v["ok"]:
            warnings.append("%s: %s" % (k, v["text"]))
    res = {"status": "OK", "c": c, "P": P, "day": day, "dp": dp, "eb": eb, "xa": xa, "sz": sz, "ut": ut, "capex": cap,
           "opex": op, "kpi": kp, "checks": chk, "warnings": warnings}
    if dynamics:
        from . import control_logic as cl
        res["dyn"] = {sc: cl.simulate(P, dp, sc) for sc, _ in cl.SCENARIOS}
    if mc:
        res["mc"] = ec.monte_carlo(res, mc)
    res["runtime_s"] = time.time() - t0
    return res


def design_point_for(P, day):
    c = P["c"]
    if day["concept"] == "thermocline":
        Tc, Th = day["T_bottom_mean"], day["T_top_mean"]
        Lc = Lh = day["level"]
    else:
        ser = day["ser"]
        Tc = float(np.mean(ser["T_c"])); Th = float(np.mean(ser["T_h"]))
        Lc = float(np.mean(ser["L_c"])); Lh = float(np.mean(ser["L_h"]))
    return design_point(P, Tc, Th, Lc, Lh)


def equipment(P, day, dp):
    return es.summary(P, day, dp)


def kpis(P, day, dp, eb, xa, sz, ut, cap, op):
    c = P["c"]; I = day["I"]
    E_use = P["E_use"]
    Q_loss_tanks = I["Q_loss_h"] + I["Q_loss_c"] + I["Q_vent_h"] + I["Q_vent_c"]
    Q_pipes = I["Q_pipe_riser"] + I["Q_pipe_down"] + I["Q_pipe_hot"] + I["Q_pipe_ret"]
    E_in = I["E_rec"] + I["W_sh_c"] + I["W_sh_h"] + I["Q_heat_h"] + I["Q_heat_c"]
    W_el = I["W_el_c"] + I["W_el_h"] + I["Q_heat_h"] + I["Q_heat_c"] + I["E_trace"] + ut["E_aux_day"]
    return {
        "E_use_MWh": E_use / 3.6e9,
        "M_salt_t": (day["M_salt"] if day["concept"] == "thermocline" else P["M_tot"]) / 1e3, "M_use_t": P["M_use"] / 1e3,
        "E_rec_MWh": I["E_rec"] / 3.6e9, "E_sgs_MWh": I["E_sgs"] / 3.6e9, "E_unmet_MWh": I["E_unmet"] / 3.6e9,
        "E_curt_MWh": (I["E_rec_avail"] - I["E_rec"]) / 3.6e9,
        "loss_tanks_MWh": Q_loss_tanks / 3.6e9, "loss_pipes_MWh": Q_pipes / 3.6e9,
        "loss_pct_day": 100.0 * Q_loss_tanks / E_use,
        "eta_th": I["E_sgs"] / E_in, "eta_ex": xa["eta_ex"], "E_D_MWh": xa["E_D_total"] / 3.6e9,
        "W_el_MWh": W_el / 3.6e9, "parasitic_kWh_per_MWh": 1000.0 * W_el / max(I["E_sgs"], 1.0),
        "P101_kW": dp["P101_el"] / 1e3, "P201_kW": dp["P201_el"] / 1e3,
        "H101_m": dp["hc"]["H_pump"], "H201_m": dp["hd"]["H_pump"],
        "dp_pv_bar": dp["hc"]["dp_pv"] / 1e5, "W_pv_kW": dp["W_pv"] / 1e3,
        "capex_MINR": cap["total"] / 1e6, "capex_spec_INR_kWh": cap["total"] / (E_use / 3.6e6),
        "opex_MINR": op["total"] / 1e6, "lcos": op["lcos"], "closure_mass": eb["closure"]["mass"],
        "closure_energy": eb["closure"]["energy"], "closure_exergy": xa["closure"],
    }


def constraints(P, day, dp, sz, kp):
    """Quality, equipment and safety constraints enforced on every case (statement Section 18)."""
    c, s = P["c"], P["salt"]
    out = {}

    def add(k, ok, text):
        out[k] = {"ok": bool(ok), "text": text}
    I = day["I"]
    add("salt stability", c["salt.T_hot"] <= s.T_max - 20.0 + 1e-9,
        "T_hot %.0f degC (<= %.0f degC: 20 K below the stability limit)" % (c["salt.T_hot"] - C2K, s.T_max - 20 - C2K))
    Tmin = sz["T_salt_min"]
    add("freeze margin", Tmin >= s.T_freeze + 30.0 - 1e-6, "lowest salt temperature %.1f degC (>= crystallisation onset + 30 K = %.0f degC)"
        % (Tmin - C2K, s.T_freeze + 30 - C2K))
    # 0.2 % of demand = two 60 s time steps at full load (resolution of the design-day simulation)
    add("demand met", I["E_unmet"] <= 2e-3 * I["E_dem"], "unmet steam-generator energy %.2f MWh/d" % (I["E_unmet"] / 3.6e9))
    for w, tk in sz["tanks"].items():
        add("%s tank bearing" % w, tk["p_bearing"] <= c["tanks.bearing"] + 1e-6,
            "%.0f kPa (<= %.0f kPa allowable)" % (tk["p_bearing"] / 1e3, c["tanks.bearing"] / 1e3))
        add("%s tank shell" % w, tk["t_shell_max"] <= 45.0 + 1e-9, "bottom course %.1f mm (<= 45 mm fabrication limit, PWHT above)" % tk["t_shell_max"])
        add("%s foundation temperature" % w, tk["T_conc"] <= c["tanks.T_conc_max"] + 1e-9,
            "concrete %.1f degC (<= %.0f degC)" % (tk["T_conc"] - C2K, c["tanks.T_conc_max"] - C2K))
    add("pipe velocity", sz["v_max_pipe"] <= 3.0 + 1e-9, "highest line velocity %.2f m/s (<= 3.0 m/s)" % sz["v_max_pipe"])
    add("receiver tube velocity", 1.0 <= sz["v_tube_max"] <= 4.5, "tube velocity %.2f m/s (1.0-4.5 m/s)" % sz["v_tube_max"])
    add("drag valve", dp["hc"]["dp_pv"] > 0.5e5, "PV-102 pressure drop %.1f bar (> 0.5 bar keeps the downcomer full)" % (dp["hc"]["dp_pv"] / 1e5))
    add("NPSH", min(sz["NPSH_margin_c"], sz["NPSH_margin_h"]) >= 1.0,
        "NPSH margin at heel level %.1f m (>= 1.0 m)" % min(sz["NPSH_margin_c"], sz["NPSH_margin_h"]))
    return out


SCENARIO_DEFS = {
    "Base": ("Base case: two-tank direct storage, solar salt 290/565 degC, 8 h", {}),
    "Alt A": ("Alt A: single thermocline tank with quartzite filler (solar salt 290/565 degC)", {("tanks", "concept"): 1}),
    "Alt B": ("Alt B: two-tank storage with Hitec XL ternary salt 250/480 degC",
              {("salt", "type"): 1, ("salt", "T_hot"): 480.0, ("salt", "T_cold"): 250.0, ("salt", "T_heat_set"): 200.0}),
    "Turndown 30 %": ("Base plant with the steam generator at 30 % load (low process-steam demand)", {("plant", "load"): 0.3}),
    "Winter cloudy day": ("Disturbance: winter cloudy design day (5 degC, wind 8 m/s, passing clouds)",
                          {("site", "cloudy"): 1, ("site", "T_amb"): 5.0, ("site", "wind"): 8.0, ("site", "t_sunrise"): 7.2,
                           ("site", "t_sunset"): 17.8}),
}


def scenario_case(case, name):
    c2 = copy.deepcopy(case)
    for (sec, key), v in SCENARIO_DEFS[name][1].items():
        c2[sec][key]["value"] = v
    c2["case_name"] = SCENARIO_DEFS[name][0]
    return c2
