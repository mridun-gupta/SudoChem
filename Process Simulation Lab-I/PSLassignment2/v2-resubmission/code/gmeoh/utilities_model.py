"""Utilities (statement Section 20 module utilities_model): electrolyser, steam system, cooling water, pumps and electricity.

Sign convention used everywhere: Q > 0 is heat INTO the process unit, W > 0 is work INTO the process unit.
"""
import numpy as np

from .property_models import H2, H2O, MEOH

G = 9.80665
CP_CW = 4180.0          # J/(kg K), cooling water (CoolProp check in validation: 4.18 kJ/(kg K) at 36 degC)
RHO_CW = 994.0          # kg/m3 at 36 degC


def electrolyser(pr, c, S3):
    """PEM electrolyser block: demineralised water + electricity -> H2 (stream S3) + O2 + heat to cooling water."""
    m_h2 = S3["m"]                                    # kg/s
    n_h2 = S3["N"]
    W = c["electrolyser.sec"] * 3.6e6 * m_h2          # J/kg * kg/s -> W
    m_w = c["electrolyser.water"] * m_h2              # kg/s demin water
    n_w = m_w / pr.MW[H2O]
    n_o2 = 0.5 * n_h2
    n_w_react = n_h2
    T0, P0 = 298.15, 101325.0
    hw = pr.water_liquid(T0, P0)
    o2 = pr.o2_gas(313.15, 1.2e5)
    n_w_drain = n_w - n_w_react                      # treated and drained (reject / losses) at 40 degC
    hw_drain = pr.water_liquid(313.15, 1.2e5)
    # energy balance: W + n_w h_w = H(S3) + n_O2 h_O2 + n_drain h_drain - Q  ->  Q (into unit) negative
    Q = S3["H"] + n_o2 * o2["h"] + n_w_drain * hw_drain["h"] - W - n_w * hw["h"]
    S_out = S3["S"] + n_o2 * o2["s"] + n_w_drain * hw_drain["s"]
    S_in = n_w * hw["s"]
    return {"W": W, "m_h2": m_h2, "m_water": m_w, "n_water": n_w, "n_o2": n_o2, "m_o2": n_o2 * o2["MW"],
            "Q": Q, "h_w": hw["h"], "s_w": hw["s"], "h_o2": o2["h"], "s_o2": o2["s"], "n_drain": n_w_drain,
            "h_drain": hw_drain["h"], "s_drain": hw_drain["s"], "S_in": S_in, "S_out": S_out,
            "MW_kW": W / 1e3, "capacity_MW": W / 1e6}


def steam_system(pr, c, Q_reactor_out, Q_reb, Q_side=0.0):
    """Boiling-water reactor steam drum (MP), let-down valve or back-pressure turbine to LP, reboiler condensate.
    Q_reactor_out: heat released by R-201 (W, > 0). Q_reb: reboiler heat needed (W, > 0). Q_side: part of the reboiler
    heat supplied by the reactor effluent (Alt B)."""
    Mw = pr.MW[H2O]
    T_mp = c["loop.T_R"] - c["steam.dT_drum"]
    mp = pr.water_sat(T_mp)
    P_mp = mp["P"]
    bfw = pr.water_liquid(c["steam.T_bfw"], P_mp + 3e5)
    bd = c["steam.blowdown"]
    # Q = n_s (h_g - h_bfw) + n_bd (h_f - h_bfw), n_bd = bd/(1-bd) n_s
    q_per = (mp["hg"] - bfw["h"]) + bd / (1 - bd) * (mp["hf"] - bfw["h"])
    n_mp = Q_reactor_out / q_per                               # mol/s steam raised
    n_bd = bd / (1 - bd) * n_mp
    T_lp = pr.water_tsat(c["steam.P_lp"])
    lp = pr.water_sat(T_lp)
    W_turb = 0.0
    if c["steam.turbine"] >= 0.5:
        # isentropic end point (wet) then efficiency
        xs = (mp["sg"] - lp["sf"]) / (lp["sg"] - lp["sf"])
        h_s = lp["hf"] + xs * (lp["hg"] - lp["hf"])
        h_lp_in = mp["hg"] - c["steam.eta_turb"] * (mp["hg"] - h_s)
        x_out = (h_lp_in - lp["hf"]) / (lp["hg"] - lp["hf"])
    else:
        h_lp_in = mp["hg"]                                     # isenthalpic let-down (superheated LP)
        x_out = None
    Q_reb_steam = max(Q_reb - Q_side, 0.0)
    dh_lp = h_lp_in - lp["hf"]                                 # J/mol released when condensing to saturated liquid
    n_lp = Q_reb_steam / dh_lp
    n_from_mp = min(n_lp, n_mp)
    n_import = max(n_lp - n_mp, 0.0)                           # LP steam imported from the site (deficit)
    n_export = max(n_mp - n_lp, 0.0)                           # MP steam exported (surplus)
    if c["steam.turbine"] >= 0.5:
        W_turb = -n_from_mp * (mp["hg"] - h_lp_in)             # work OUT (negative into process)
    # entropy of let-down / turbine
    return {"T_mp": T_mp, "P_mp": P_mp, "n_mp": n_mp, "m_mp": n_mp * Mw, "n_bd": n_bd, "m_bd": n_bd * Mw,
            "T_lp": T_lp, "P_lp": c["steam.P_lp"], "h_lp_in": h_lp_in, "x_turb_out": x_out, "n_lp": n_lp,
            "m_lp": n_lp * Mw, "n_import": n_import, "m_import": n_import * Mw, "n_export": n_export,
            "m_export": n_export * Mw, "W_turb": W_turb, "h_bfw": bfw["h"], "s_bfw": bfw["s"], "mp": mp, "lp": lp,
            "m_bfw": (n_mp + n_bd) * Mw, "Q_reb_steam": Q_reb_steam, "Q_side": Q_side, "q_per": q_per,
            "balance_kg_s": (n_mp - n_lp) * Mw}


def pump(rho, m, dP, c, tag, service):
    Qv = m / rho
    H = dP / (rho * G)
    P_hyd = rho * G * Qv * H
    P_shaft = P_hyd / c["pumps.eta_p"]
    P_el = P_shaft / c["pumps.eta_m"]
    return {"tag": tag, "service": service, "m": m, "rho": rho, "Qv": Qv, "H": H, "dP": dP, "P_hyd": P_hyd,
            "P_shaft": P_shaft, "P_el": P_el, "motor": P_shaft * c["pumps.service_factor"]}


def pumps(pr, c, mb, steam):
    col = mb["column"]; f = mb["scale"]
    S = mb["streams"]
    rD = S["S18"]["rho"]; rB = S["S20"]["rho"]
    m_reflux = col["L"] * f * pr.molar_mass(col["zD"])
    out = [
        pump(rD, m_reflux, 2.0e5, c, "P-301A/B", "Reflux (T-301 reflux drum to top tray), 2.0 bar"),
        pump(rD, S["S18"]["m"], 3.0e5, c, "P-302A/B", "Methanol product to storage, 3.0 bar"),
        pump(rB, S["S20"]["m"], 2.5e5, c, "P-303A/B", "Bottoms via E-301/E-304 to treatment, 2.5 bar"),
        pump(pr.water_liquid(c["steam.T_bfw"], 2e5)["rho"], steam["m_bfw"], steam["P_mp"] + 3e5 - 1.2e5, c,
             "P-401A/B", "Boiler feed water to steam drum D-401"),
    ]
    return out


def cooling_water(c, duties):
    """duties: dict tag -> heat removed (W, > 0). Returns flow per item and total (kg/s)."""
    dT = c["cooling_water.T_out"] - c["cooling_water.T_in"]
    items = {k: {"Q": q, "m": q / (CP_CW * dT)} for k, q in duties.items()}
    tot = sum(v["m"] for v in items.values())
    return {"items": items, "m_total": tot, "V_total_m3h": tot / RHO_CW * 3600.0, "dT": dT,
            "Q_total": sum(duties.values())}
