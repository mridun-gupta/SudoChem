"""Utilities and screening (Class 5) economics: Turton et al. bare-module method, CEPCI escalation, CRF.
Turton constants are ASSUMED (transcribed from memory of Turton et al. 2018, Appendix A) and varied in Chapter 12."""
import math

TURTON = {
    # K1, K2, K3, (Amin, Amax), B1, B2, FM, FP-constants C1..C3 (None = vessel formula)
    "vessel_vertical": {"K": (3.4974, 0.4485, 0.1074), "range": (0.3, 520.0), "B": (2.25, 1.82), "FM": 1.0, "C": None},
    "hx_fixed_tube": {"K": (4.3247, -0.3030, 0.1634), "range": (10.0, 1000.0), "B": (1.63, 1.66), "FM": 1.0,
                      "C": (0.03881, -0.11272, 0.08183)},
    "pump_centrifugal": {"K": (3.3892, 0.0536, 0.1538), "range": (1.0, 300.0), "B": (1.89, 1.35), "FM": 1.6,
                         "C": (-0.3935, 0.3957, -0.00226)},
}


def _v(case, s, k):
    return case[s][k]["value"]


def crf(i, n):
    return i * (1 + i) ** n / ((1 + i) ** n - 1) if i > 0 else 1.0 / n


def purchased_2001(kind, A):
    d = TURTON[kind]
    K1, K2, K3 = d["K"]
    lo, hi = d["range"]
    note = ""
    Ause = A
    if A < lo:
        Ause, note = lo, "below correlation range: priced at the minimum size"
    elif A > hi:
        Ause, note = hi, "above correlation range: priced as n parallel units"
    n_par = 1
    if A > hi:
        n_par = math.ceil(A / hi); Ause = A / n_par
    lg = math.log10(Ause)
    return n_par * 10 ** (K1 + K2 * lg + K3 * lg * lg), note


def FP(kind, P_barg, D=None):
    d = TURTON[kind]
    if d["C"] is None:          # vessel
        P = max(P_barg, 0.0)
        f = ((P + 1) * D / (2 * (850 - 0.6 * (P + 1))) + 0.00315) / 0.0063
        return max(f, 1.0)
    if P_barg < 5.0:
        return 1.0
    C1, C2, C3 = d["C"]
    lg = math.log10(P_barg)
    return 10 ** (C1 + C2 * lg + C3 * lg * lg)


def bare_module(kind, A, P_barg, D=None):
    Cp0, note = purchased_2001(kind, A)
    B1, B2 = TURTON[kind]["B"]
    fp = FP(kind, P_barg, D)
    fm = TURTON[kind]["FM"]
    return {"Cp0_2001_USD": Cp0, "FP": fp, "FM": fm, "FBM": B1 + B2 * fm * fp, "CBM_2001_USD": Cp0 * (B1 + B2 * fm * fp),
            "note": note, "size": A}


def utilities(case, heater, cond, pump):
    m_steam = heater["m_steam"]
    m_cw = cond["m_cw"]
    return {"steam_kg_s": m_steam, "steam_t_y": m_steam * 3.6 * _v(case, "economics", "hours"),
            "steam_P_bar": heater["P_steam"] / 1e5, "steam_T_C": heater["Ts"] - 273.15,
            "cw_kg_s": m_cw, "cw_m3_h": m_cw / 994.0 * 3600.0, "cw_T_in_C": _v(case, "condenser", "T_cw_in"),
            "cw_T_out_C": _v(case, "condenser", "T_cw_out"),
            "elec_kW": pump["W_elec"] / 1e3, "elec_MWh_y": pump["W_elec"] / 1e6 * _v(case, "economics", "hours"),
            "Q_E101_kW": heater["Q"] / 1e3, "Q_E102_kW": cond["Q"] / 1e3}


def costs(case, eq, util, m_EtOH_kg_s):
    e = lambda k: _v(case, "economics", k)
    scale = e("CEPCI_now") / e("CEPCI_2001")
    fx = e("USD_INR")
    Pv = eq["V101"]["P_design_MPa_g"] * 10.0                 # barg
    items = {
        "V-101": bare_module("vessel_vertical", eq["V101"]["volume"], Pv, eq["V101"]["D"]),
        "E-101": bare_module("hx_fixed_tube", eq["E101"]["A"], max(eq["E101"]["P_steam"] / 1e5 - 1.013, 0)),
        "E-102": bare_module("hx_fixed_tube", eq["E102"]["A"], max(eq["V101"]["P_design_MPa_g"] * 10.0, 0)),
        "P-101": bare_module("pump_centrifugal", max(eq["P101"]["W_shaft"] / 1e3, 1e-6), eq["P101"]["dP_bar"] + 0.8),
    }
    for k, it in items.items():
        it["CBM_now_USD"] = it["CBM_2001_USD"] * scale
        it["CBM_now_INR"] = it["CBM_now_USD"] * fx
    CBM = sum(it["CBM_now_INR"] for it in items.values())
    capex = CBM * (1 + e("contingency"))
    h = e("hours")
    steam_cost = util["steam_kg_s"] * 3.6 * h * e("steam_price")
    cw_cost = util["cw_m3_h"] * h * e("cw_price")
    el_cost = util["elec_kW"] * h * e("elec_price")
    opex = steam_cost + cw_cost + el_cost
    ann = capex * crf(e("rate"), e("life"))
    TAC = ann + opex
    t_EtOH = m_EtOH_kg_s * 3.6 * h
    return {"items": items, "CEPCI_ratio": scale, "CBM_INR": CBM, "capex_total_INR": capex,
            "steam_INR_y": steam_cost, "cw_INR_y": cw_cost, "elec_INR_y": el_cost, "opex_INR_y": opex,
            "crf": crf(e("rate"), e("life")), "capex_annual_INR_y": ann, "TAC_INR_y": TAC,
            "t_EtOH_y": t_EtOH, "specific_INR_per_t_EtOH": TAC / t_EtOH}
