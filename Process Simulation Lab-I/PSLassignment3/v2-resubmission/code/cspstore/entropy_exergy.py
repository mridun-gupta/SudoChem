"""Entropy and exergy balances (statement Section 20 module entropy_exergy; Sections 9 and 10).

Sign convention: heat INTO a unit positive; S_gen = sum(m s)_out - sum(m s)_in + dS_cv/dt - sum(Q_k / T_k) >= 0.
Heat losses leave every unit at the dead-state temperature T0 (boundary drawn at ambient), so their exergy is counted
as destroyed in the unit that loses them. The receiver absorbs heat at T_abs = T_lm,salt + dT_abs (absorber surface).
Electric work, pump shaft work and immersion heat carry no entropy.
Exergy: Ex_in = receiver heat exergy + pump electricity + immersion heat + heat tracing; Ex_product = salt exergy given
up in the steam generator; E_D = T0 S_gen per unit; closure Ex_in - Ex_product - dEx_tanks - Ex_circuit - sum E_D = 0.
Dead state: T0 = 298.15 K, P0 = 1.01325 bar (CHOSEN). Salt exergy is relative to a liquid extrapolated to T0
(only differences enter the balances).
"""
import math

from . import equipment_sizing as es

UNITS = [
    ("R-1", "Receiver (heat absorbed at T_abs)", "S_rec"),
    ("P-101+L-1", "Cold pumps + riser (pump loss, friction, line loss)", "S_riser"),
    ("L-2+PV-102", "Downcomer + drag valve (throttling, line loss)", "S_down"),
    ("T-201", "Hot tank (mixing, wall/roof/floor loss, vent)", "S_tank_h"),
    ("P-201+L-3", "Hot pumps + hot line", "S_hot"),
    ("L-4", "Return line", "S_ret"),
    ("T-101", "Cold tank (mixing, losses, vent)", "S_tank_c"),
    ("M", "Pump motors and drives", "S_motor"),
]


def analyse(P, day, dp):
    c, s = P["c"], P["salt"]; I = day["I"]; T0 = s.T0
    rows = []
    two = day["concept"] == "two-tank"
    for tag, name, key in UNITS:
        if not two and key == "S_tank_c":
            continue
        if not two and key == "S_tank_h":
            tag, name = "TK-301", "Thermocline tank (bed exchange, mixing, losses)"
        Sg = I[key]
        rows.append({"tag": tag, "name": name, "S_gen": Sg, "E_D": T0 * Sg})
    rows.append({"tag": "HT", "name": "Heat tracing of drained/idle lines", "S_gen": I["E_trace"] / T0, "E_D": I["E_trace"]})
    E_D = sum(r["E_D"] for r in rows)
    for r in rows:
        r["share"] = r["E_D"] / E_D if E_D > 0 else 0.0
    W_el = I["W_el_c"] + I["W_el_h"]
    Ex_in = I["Ex_rec_in"] + W_el + I["Q_heat_h"] + I["Q_heat_c"] + I["E_trace"]
    Ex_prod = I["Ex_prod"]
    clos = (Ex_in - Ex_prod - I["dEx_tanks"] - I["Ex_circ"] - E_D) / Ex_in
    eta_ex = Ex_prod / Ex_in
    # storage-only exergy efficiency: product exergy over (salt exergy gained in the receiver + electricity)
    neg = [r for r in rows if r["S_gen"] < -1e-6 * abs(E_D) / T0]
    return {"rows": rows, "E_D_total": E_D, "Ex_in": Ex_in, "Ex_rec_in": I["Ex_rec_in"], "W_el": W_el,
            "Ex_prod": Ex_prod, "dEx_tanks": I["dEx_tanks"], "closure": clos, "eta_ex": eta_ex,
            "negative_S_gen": [r["tag"] for r in neg], "T0": T0,
            "improvements": improvements(P, day, dp)}


def improvements(P, day, dp):
    """Two exergy improvement measures (statement Section 10), quantified on the design day.
    1. Hydraulic recovery turbine (HRT) in place of most of the PV-102 throttling: recovered power = eta_t x m dp / rho
       (eta_t = 0.75 ASSUMED; PV-102 keeps 2 bar for control).
    2. +100 mm insulation on the hot tank wall and roof: loss reduction from the tank loss model."""
    c, s, db, air = P["c"], P["salt"], P["db"], P["air"]
    I = day["I"]
    eta_t = 0.75
    W_pv = I["W_pv"]                                            # J/day dissipated in PV-102
    dp_pv = dp["hc"]["dp_pv"]
    frac = max(0.0, (dp_pv - 2e5) / dp_pv) if dp_pv > 0 else 0.0
    W_hrt = eta_t * frac * W_pv
    P_hrt = eta_t * frac * dp["m_rec"] * dp_pv / s.rho(c["salt.T_hot"])
    out = {"HRT": {"eta_t": eta_t, "W_day": W_hrt, "P_design": P_hrt, "frac_dp": frac,
                   "saving_INR_y": W_hrt / 3.6e6 * c["economics.price_el"] * c["plant.cycles"],
                   "capex_INR": P_hrt / 1e3 * P["db"]["costs"]["hrt_rate"]["value"]}}
    out["HRT"]["payback_y"] = out["HRT"]["capex_INR"] / max(out["HRT"]["saving_INR_y"], 1.0)
    if day["concept"] == "two-tank":
        tk = dict(P["tanks"]["hot"])
        Tm = sum(day["ser"]["T_h"]) / len(day["ser"]["T_h"]); Lm = sum(day["ser"]["L_h"]) / len(day["ser"]["L_h"])
        base = es.tank_loss_model(db, air, c, tk, Tm, Lm)["Q"]
        tk2 = dict(tk); tk2["t_ins"] = tk["t_ins"] + 0.10; tk2["t_ins_roof"] = tk["t_ins_roof"] + 0.10
        new = es.tank_loss_model(db, air, c, tk2, Tm, Lm)["Q"]
        dV = (math.pi * ((tk["D"] / 2 + tk2["t_ins"]) ** 2 - (tk["D"] / 2 + tk["t_ins"]) ** 2) * tk["H_shell"] + tk["A_roof"] * 0.10)
        dQ = base - new
        saving = dQ * 8760 * 3600 / 3.6e6 * c["economics.price_heat"]
        cost = dV * P["db"]["costs"]["insul_rate"]["value"]
        out["insulation"] = {"dQ_W": dQ, "Q_base": base, "Q_new": new, "dEx_W": dQ * (1 - s.T0 / Tm),
                             "saving_INR_y": saving, "capex_INR": cost, "payback_y": cost / max(saving, 1.0)}
    return out
