"""Entropy and exergy balances (statement Section 20 module entropy_exergy).

Dead state: T0 = 298.15 K, P0 = 101.325 kPa, reference atmosphere of Szargut et al. (1988) (N2, O2, H2O(g), CO2).
Element reference chemical potentials mu_e0 follow from the reference species, so the total (physical + chemical)
exergy of any stream is  Ex = H - T0 S - sum_e N_e mu_e0  with H, S on the NASA elements basis of property_models.
Per unit (sign convention of energy_balance: Q, W > 0 into the unit):
    S_gen = sum S_out - sum S_in - sum Q_j / T_j  >= 0                   (entropy balance)
    E_D   = T0 S_gen                                                      (Gouy-Stodola)
    E_D,x = sum Ex_in - sum Ex_out + W + sum Q_j (1 - T0 / T_j)          (exergy balance, cross-check)
E_D and E_D,x differ only by T0 x (energy-balance residual) / T0, i.e. they agree when the energy balance closes.
"""
import numpy as np

T0 = 298.15
P0 = 101325.0
ELEM = {"C": np.array([0, 1, 1, 0, 1, 0]), "H": np.array([2, 0, 0, 2, 4, 0]),
        "O": np.array([0, 2, 1, 1, 1, 0]), "N": np.array([0, 0, 0, 0, 0, 2])}


def mu_elements(pr):
    ref = pr.db["exergy_reference"]; y = ref["y_ref"]
    R = pr.R
    g0 = pr.g0_ig(T0)
    o2 = pr.o2_gas(T0, pr.P0)
    lnP = np.log(P0 / pr.P0)
    mu_O2 = o2["g"] + R * T0 * (np.log(y["O2"]) + lnP)
    mu_N2 = g0[5] + R * T0 * (np.log(y["N2"]) + lnP)
    mu_CO2 = g0[1] + R * T0 * (np.log(y["CO2"]) + lnP)
    mu_H2O = g0[3] + R * T0 * (np.log(y["H2O"]) + lnP)
    mu = {"O": 0.5 * mu_O2, "N": 0.5 * mu_N2}
    mu["C"] = mu_CO2 - 2 * mu["O"]
    mu["H"] = 0.5 * (mu_H2O - mu["O"])
    return mu


def std_chem_exergy(pr):
    """Standard chemical exergy of each species as a pure ideal gas at T0, P0 (J/mol), plus liquid water and methanol."""
    mu = mu_elements(pr)
    g = pr.g0_ig(T0) + pr.R * T0 * np.log(P0 / pr.P0)
    out = {}
    for i, nm in enumerate(pr.names):
        out[nm + "(g)"] = g[i] - sum(ELEM[e][i] * mu[e] for e in ELEM)
    o2 = pr.o2_gas(T0, P0)
    out["O2(g)"] = o2["g"] - 2 * mu["O"]
    hl, sl = pr.pure_liquid(T0, P0)
    out["H2O(l)"] = hl[0] - T0 * sl[0] - 2 * mu["H"] - mu["O"]
    out["CH3OH(l)"] = hl[1] - T0 * sl[1] - mu["C"] - 4 * mu["H"] - mu["O"]
    return out


def stream_exergy(pr, s, mu):
    if s["N"] <= 0:
        return 0.0
    ne = sum(float(s["n"] @ ELEM[e]) * mu[e] for e in ELEM)
    return s["H"] - T0 * s["S"] - ne


def extra_exergy(n, h, s, el, mu):
    return n * (h - T0 * s - sum(k * mu[e] for e, k in el.items()))


def physical_exergy(pr, s):
    """Physical exergy: same composition and phase brought to T0, P0 (restricted dead state)."""
    from .material_balance import make_stream
    if s["N"] <= 0:
        return 0.0
    mode = "gas" if s["phase"] == "V" else ("liq" if s["phase"] == "L" else "flash")
    try:
        d = make_stream(pr, "d", "", s["n"], T0, P0, mode)
    except Exception:
        d = make_stream(pr, "d", "", s["n"], T0, P0, "gas")
    return (s["H"] - d["H"]) - T0 * (s["S"] - d["S"])


def analyse(pr, eb):
    mu = mu_elements(pr)
    S = eb["streams"]
    ex = {k: stream_exergy(pr, v, mu) for k, v in S.items()}
    rows = []
    for u in eb["units"]:
        Sin = sum(S[k]["S"] for k in u["in"]) + sum(n * s for _, n, _, s, _ in u["xin"])
        Sout = sum(S[k]["S"] for k in u["out"]) + sum(n * s for _, n, _, s, _ in u["xout"])
        Sq = sum(q / T for _, q, T in u["Q"])
        Sgen = Sout - Sin - Sq
        Exin = sum(ex[k] for k in u["in"]) + sum(extra_exergy(n, h, s, el, mu) for _, n, h, s, el in u["xin"])
        Exout = sum(ex[k] for k in u["out"]) + sum(extra_exergy(n, h, s, el, mu) for _, n, h, s, el in u["xout"])
        ExQ = sum(q * (1 - T0 / T) for _, q, T in u["Q"])
        ED_x = Exin - Exout + u["W"] + ExQ
        rows.append({"tag": u["tag"], "name": u["name"], "S_in": Sin, "S_out": Sout, "S_Q": Sq, "S_gen": Sgen,
                     "E_D": T0 * Sgen, "E_D_x": ED_x, "Ex_in": Exin, "Ex_out": Exout, "Ex_Q": ExQ, "W": u["W"],
                     "diff": T0 * Sgen - ED_x, "energy_closure": u["closure_W"]})
    tot = sum(r["E_D"] for r in rows)
    for r in rows:
        r["share"] = r["E_D"] / tot if tot > 0 else 0.0
    rank = sorted(rows, key=lambda r: -r["E_D"])
    return {"mu": mu, "ex": ex, "units": rows, "rank": [r["tag"] for r in rank], "E_D_total": tot,
            "std_chem": std_chem_exergy(pr)}


def kpis(pr, c, mb, eb, xa):
    """Energy KPIs (statement title): specific consumptions, efficiencies and the steam balance."""
    S = eb["streams"]; ely = eb["electrolyser"]; st = eb["steam"]
    m_P = S["S18"]["m"]                                   # kg/s product
    t_h = m_P * 3.6                                       # t/h
    W_el = sum(p[2] for p in eb["power"])                 # W electrical (net of turbine)
    W_proc = W_el - ely["W"]
    from .unit_ops import NU
    # LHV of liquid methanol from the model: CH3OH(l) + 1.5 O2 -> CO2 + 2 H2O(g) at 298.15 K
    h = pr.h_ig(298.15); hl, _ = pr.pure_liquid(298.15, 101325.0)
    h_o2 = pr.o2_gas(298.15, 1e5)["h"]
    lhv_mol = hl[1] + 1.5 * h_o2 - h[1] - 2 * h[3]
    lhv = lhv_mol / pr.MW[4]                              # J/kg
    lhv_h2 = (h[0] + 0.5 * h_o2 - h[3]) / pr.MW[0]
    nC_in = S["S1"]["n"][1]
    nC_prod = S["S18"]["n"][4]
    nH2_in = S["S3"]["n"][0]
    Q_imp = st["m_import"] * (st["h_lp_in"] - st["lp"]["hf"]) / pr.MW[3]   # W of imported steam heat
    ex_prod = xa["ex"]["S18"]
    ex_in = xa["ex"]["S1"] + extra_exergy(ely["n_water"], ely["h_w"], ely["s_w"], {"H": 2, "O": 1}, xa["mu"])
    ex_steam_imp = st["n_import"] * (st["h_lp_in"] - T0 * _s_import(pr, eb)) - st["n_import"] * (2 * xa["mu"]["H"] + xa["mu"]["O"]) if st["n_import"] > 0 else 0.0
    ex_steam_exp = st["n_export"] * (st["mp"]["hg"] - T0 * st["mp"]["sg"] - 2 * xa["mu"]["H"] - xa["mu"]["O"]) if st["n_export"] > 0 else 0.0
    E_in_energy = W_el + Q_imp
    co2_emit = sum(S[k]["n"] @ ELEM["C"] for k in ("S12", "S15", "S19")) * 0.0440095   # kg/s CO2 after oxidation
    cw = eb["cw"]
    k = {
        "production_t_d": m_P * 86.4, "production_kt_y": m_P * 3.6 * c["plant.hours"] / 1000.0,
        "purity_wt": float(S["S18"]["n"][4] * pr.MW[4] / S["S18"]["m"]),
        "CO2_t_t": S["S1"]["n"][1] * pr.MW[1] / m_P,
        "H2_t_t": S["S3"]["m"] / m_P,
        "carbon_eff": nC_prod / nC_in,
        "H2_eff": 3 * nC_prod / nH2_in,
        "per_pass_CO2": 1 - S["S8"]["n"][1] / S["S7"]["n"][1],
        "recycle_ratio": S["S5"]["N"] / (S["S2"]["N"] + S["S4"]["N"]),
        "el_total_MWh_t": W_el / 1e6 / t_h,
        "el_ely_MWh_t": ely["W"] / 1e6 / t_h,
        "el_process_kWh_t": W_proc / 1e3 / t_h,
        "steam_gen_t_t": st["m_mp"] / m_P, "steam_use_t_t": st["m_lp"] / m_P,
        "steam_import_t_t": st["m_import"] / m_P, "steam_export_t_t": st["m_export"] / m_P,
        "steam_net_t_t": (st["m_mp"] - st["m_lp"]) / m_P,
        "cw_m3_t": cw["V_total_m3h"] / t_h, "cw_t_t": cw["m_total"] / m_P,
        "water_t_t": ely["m_water"] / m_P, "o2_t_t": ely["m_o2"] / m_P,
        "wastewater_t_t": S["S21"]["m"] / m_P, "purge_t_t": S["S12"]["m"] / m_P,
        "co2_emit_t_t": co2_emit / m_P,
        "LHV_MeOH_MJ_kg": lhv / 1e6, "LHV_H2_MJ_kg": lhv_h2 / 1e6,
        "eta_PtM_LHV": m_P * lhv / E_in_energy,
        "eta_ely_LHV": S["S3"]["m"] * lhv_h2 / ely["W"],
        "eta_ex": ex_prod / (W_el + ex_in + ex_steam_imp),
        "eta_ex_incl_export": (ex_prod + ex_steam_exp) / (W_el + ex_in + ex_steam_imp),
        "W_el_MW": W_el / 1e6, "W_ely_MW": ely["W"] / 1e6, "W_proc_kW": W_proc / 1e3,
        "Q_import_kW": Q_imp / 1e3, "E_D_total_MW": xa["E_D_total"] / 1e6,
        "ex_product_MW": ex_prod / 1e6,
    }
    return k


def _s_import(pr, eb):
    from .energy_balance import _s_lp
    return _s_lp(pr, eb["steam"])
