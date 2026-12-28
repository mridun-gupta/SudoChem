"""CAPEX and OPEX screening (statement Section 20 module economics; Sections 16 and 17).

Estimate class: screening (AACE Class 5, -30 % / +50 %), INR, 2026, India (Rajasthan), bottom-up unit rates from
data/property_database.json ('costs', all ASSUMED). Receiver, tower, heliostats and the steam generator are outside the
storage boundary and excluded.
  CAPEX = sum C_direct,i (1 + f_install,i) + C_I&C + C_electrical + C_civil + C_engineering + C_contingency
  OPEX  = electricity + value of lost heat + maintenance + insurance + labour + salt make-up + waste disposal
  LCOS  = (CAPEX CRF + OPEX) / (E_use x cycles)          CRF = i (1+i)^n / ((1+i)^n - 1)
"""
import copy
import math

import numpy as np

DRAG_VALVE_INR = 15.0e6     # PV-102 drag (multi-stage letdown) valve with actuator, ASSUMED allowance


def crf(i, n):
    return i * (1 + i) ** n / ((1 + i) ** n - 1)


def capex(P, sz, day):
    c, db = P["c"], P["db"]; k = db["costs"]
    fx = k["usd_inr"]["value"]
    items = []
    two = day["concept"] == "two-tank"
    M_salt = P["M_tot"] if two else day["M_salt"]
    items.append(("Salt inventory (%s)" % {"solar_salt": "solar salt", "hitec_xl": "Hitec XL"}.get(P["salt"].key, P["salt"].key),
                  M_salt * P["salt"].price_usd * fx, 0.0))
    if not two:
        items.append(("Quartzite filler", day["M_filler"] * db["filler"]["price"]["value"] * fx, 0.0))
    for w, tk in sz["tanks"].items():
        rate = k["tank_ss_rate"]["value"] if tk["material"] == "SS347H" else k["tank_cs_rate"]["value"]
        nm = {"hot": "T-201 hot tank", "cold": "T-101 cold tank", "thermocline": "T-301 thermocline tank"}[w]
        items.append(("%s steel (%s, %.0f t)" % (nm, tk["material"], tk["m_steel"] / 1e3), tk["m_steel"] * rate, 0.0))
        items.append(("%s insulation" % nm, tk["V_ins"] * k["insul_rate"]["value"], 0.0))
        items.append(("%s foundation" % nm, tk["A"] * k["foundation_rate"]["value"], 0.0))
    for tag, p in sz["pumps"].items():
        unit = k["pump_ref"]["value"] * (max(p["motor_each"], 50e3) / 1e6) ** k["pump_exp"]["value"]
        items.append(("%s pumps (%d x %.0f kW installed)" % (tag, p["n_installed"], p["motor_each"] / 1e3),
                      unit * p["n_installed"], c["economics.f_install"]))
    L = P["lens"]
    for key, nm, hot in (("riser", "Riser", False), ("down", "Downcomer", True), ("hot", "Hot line", True), ("ret", "Return line", False)):
        rate = k["pipe_ss_rate"]["value"] if hot else k["pipe_cs_rate"]["value"]
        items.append(("%s piping NPS %d, %.0f m (%s)" % (nm, P["pipes"][key]["NPS"], L[key], "347H" if hot else "A335/A106"),
                      P["pipes"][key]["NPS"] * L[key] * rate, 0.0))
    kW_heat = sum(h["P_installed"] for h in sz["heaters"].values()) / 1e3
    items.append(("Immersion heaters (%.0f kW)" % kW_heat, kW_heat * k["heater_rate"]["value"], c["economics.f_install"]))
    items.append(("PV-102 drag valve (allowance)", DRAG_VALVE_INR, 0.0))
    melt = P.get("_E_melt", 0.0)
    rows = [{"item": n, "cost": cst, "f_install": f, "installed": cst * (1 + f)} for n, cst, f in items]
    direct = sum(r["installed"] for r in rows)
    ic, el, cv = c["economics.f_ic"] * direct, c["economics.f_elec"] * direct, c["economics.f_civil"] * direct
    eng = c["economics.f_eng"] * (direct + ic + el + cv)
    first_fill = melt / 1e9 * c["economics.price_fuel"]
    sub = direct + ic + el + cv + eng + first_fill
    cont = c["economics.f_cont"] * sub
    total = sub + cont
    salt_cost = rows[0]["installed"]
    tanks_cost = sum(r["installed"] for r in rows if "tank" in r["item"])
    return {"rows": rows, "direct": direct, "ic": ic, "elec": el, "civil": cv, "eng": eng, "first_fill": first_fill,
            "contingency": cont, "total": total, "salt": salt_cost, "tanks": tanks_cost,
            "piping": sum(r["installed"] for r in rows if "piping" in r["item"]),
            "pumps": sum(r["installed"] for r in rows if "pumps" in r["item"]),
            "basis": "Class 5 screening, INR 2026, India; unit rates ASSUMED (data/property_database.json)"}


def opex(P, sz, cap, ut, day):
    c = P["c"]; I = day["I"]
    cyc = c["plant.cycles"]
    el = ut["E_year"] / 3.6e6 * c["economics.price_el"]
    loss_day = (I["Q_loss_h"] + I["Q_loss_c"] + I["Q_vent_h"] + I["Q_vent_c"] + I["Q_pipe_riser"] + I["Q_pipe_down"]
                + I["Q_pipe_hot"] + I["Q_pipe_ret"])
    heat = loss_day * 365.0 / 3.6e6 * c["economics.price_heat"]
    maint = c["economics.maint"] * cap["total"]
    ins = c["economics.insurance"] * cap["total"]
    lab = c["economics.fte"] * c["economics.salary"]
    salt_unit = cap["salt"] / max(ut["M_fill"], 1.0)
    mk = ut["m_purge_y"] * salt_unit
    waste = ut["m_purge_y"] * c["economics.waste_price"]
    fixed = maint + ins + lab
    variable = el + heat + mk + waste
    total = fixed + variable
    CRF = crf(c["economics.interest"], c["economics.life"])
    ann = cap["total"] * CRF
    E_cyc = P["E_use"] / 3.6e6 * cyc                                  # kWh_th per year through the storage capacity
    lcos = (ann + total) / E_cyc
    return {"rows": [{"item": "Electricity (pumps, heaters, tracing, fans, auxiliaries)", "cost": el, "type": "variable"},
                     {"item": "Value of heat lost from tanks and lines", "cost": heat, "type": "variable"},
                     {"item": "Salt make-up", "cost": mk, "type": "variable"},
                     {"item": "Degraded-salt disposal", "cost": waste, "type": "variable"},
                     {"item": "Maintenance", "cost": maint, "type": "fixed"},
                     {"item": "Insurance and overheads", "cost": ins, "type": "fixed"},
                     {"item": "Labour", "cost": lab, "type": "fixed"}],
            "fixed": fixed, "variable": variable, "total": total, "CRF": CRF, "annualised_capex": ann,
            "E_cycled_kWh": E_cyc, "lcos": lcos, "capex_per_kWh": cap["total"] / (P["E_use"] / 3.6e6)}


# ----------------------------------------------------------------------------- multivariable (Monte Carlo) on costs
MC_PARAMS = [
    # (label, kind, key, low, mode, high)  kind: case = case input (sec,key), db = costs database factor
    ("Salt price", "salt", None, 0.65, 1.0, 1.6),
    ("SS tank rate", "db", "tank_ss_rate", 700, 950, 1300),
    ("CS tank rate", "db", "tank_cs_rate", 200, 280, 400),
    ("Foundation rate", "db", "foundation_rate", 60000, 95000, 140000),
    ("Pump reference cost", "db", "pump_ref", 70e6, 110e6, 160e6),
    ("Electricity price", "case", ("economics", "price_el"), 4.5, 6.5, 9.0),
    ("Value of heat", "case", ("economics", "price_heat"), 1.5, 2.2, 3.5),
    ("Contingency", "case", ("economics", "f_cont"), 0.15, 0.20, 0.35),
    ("Discount rate", "case", ("economics", "interest"), 0.07, 0.10, 0.13),
    ("Cycles per year", "case", ("plant", "cycles"), 280, 330, 350),
    ("Maintenance", "case", ("economics", "maint"), 0.01, 0.015, 0.025),
]


def lcos_reprice(res, case_over=None, db_scale=None, salt_scale=1.0):
    """Re-price a solved case (physics unchanged) with new economic inputs; used by the Monte Carlo study."""
    P = res["P"]
    P2 = dict(P); c2 = dict(P["c"]); P2["c"] = c2
    if case_over:
        for k, v in case_over.items():
            c2[k] = v
    db2 = copy.deepcopy(P["db"])
    if db_scale:
        for k, v in db_scale.items():
            db2["costs"][k]["value"] = v
    P2["db"] = db2

    class _S:
        pass
    salt = P["salt"]
    s2 = copy.copy(salt); s2.price_usd = salt.price_usd * salt_scale
    P2["salt"] = s2
    cap = capex(P2, res["sz"], res["day"])
    op = opex(P2, res["sz"], cap, res["ut"], res["day"])
    return op["lcos"], cap["total"]


def monte_carlo(res, n=4000, seed=7):
    rng = np.random.default_rng(seed)
    out = []
    X = np.zeros((n, len(MC_PARAMS)))
    for i_s in range(n):
        over, dbs, ss = {}, {}, 1.0
        for j, (lab, kind, key, lo, mo, hi) in enumerate(MC_PARAMS):
            x = rng.triangular(lo, mo, hi)
            X[i_s, j] = x
            if kind == "salt":
                ss = x
            elif kind == "db":
                dbs[key] = x
            else:
                over["%s.%s" % key] = x
        l, ctot = lcos_reprice(res, over, dbs, ss)
        out.append((l, ctot))
    L = np.array([o[0] for o in out]); C = np.array([o[1] for o in out])
    from scipy.stats import spearmanr
    corr = {MC_PARAMS[j][0]: float(spearmanr(X[:, j], L)[0]) for j in range(len(MC_PARAMS))}
    return {"n": n, "lcos": L.tolist(), "capex": C.tolist(), "p10": float(np.percentile(L, 10)),
            "p50": float(np.percentile(L, 50)), "p90": float(np.percentile(L, 90)), "mean": float(L.mean()),
            "capex_p10": float(np.percentile(C, 10)), "capex_p90": float(np.percentile(C, 90)),
            "corr": corr, "params": [p[:2] + (p[3], p[4], p[5]) for p in MC_PARAMS], "method": "triangular sampling, %d samples, seed %d" % (n, seed)}
