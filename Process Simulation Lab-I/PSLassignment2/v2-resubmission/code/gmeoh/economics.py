"""Screening (Class 5) CAPEX and OPEX (statement Section 20 module economics).

CAPEX = sum(C_eq,i) (1 + f_install) + C_piping + C_I&C + C_electrical + C_civil + C_engineering + C_contingency
        + installed electrolyser + initial catalyst charge          (statement Section 16)
Purchased equipment C_eq,i = Cp0(size) x F_P x F_M (Turton et al. Appendix A correlations, CEPCI 397 = 2001),
escalated by CEPCI, converted to INR and multiplied by an India location factor. All constants ASSUMED (transcribed
from memory of Turton et al. 2018, verify) and varied in the Monte Carlo study.
OPEX  = C_feed + C_utilities + C_labour + C_consumables + C_maintenance + C_waste - C_by-product  (Section 17)
LCOM  = (CRF x CAPEX + OPEX) / annual product
"""
import math

import numpy as np

CEPCI_2001 = 397.0
TURTON = {
    "vessel_vertical": {"K": (3.4974, 0.4485, 0.1074), "range": (0.3, 520.0), "unit": "m3"},
    "vessel_horizontal": {"K": (3.5565, 0.3776, 0.0905), "range": (0.1, 628.0), "unit": "m3"},
    "hx_fixed_tube": {"K": (4.3247, -0.3030, 0.1634), "range": (10.0, 1000.0), "unit": "m2",
                      "C": (0.03881, -0.11272, 0.08183)},
    "pump_centrifugal": {"K": (3.3892, 0.0536, 0.1538), "range": (1.0, 300.0), "unit": "kW",
                         "C": (-0.3935, 0.3957, -0.00226)},
    "compressor_centrifugal": {"K": (2.2897, 1.3604, -0.1027), "range": (450.0, 3000.0), "unit": "kW"},
    "drive_electric": {"K": (1.9560, 1.7142, -0.2282), "range": (75.0, 2600.0), "unit": "kW"},
    "steam_turbine": {"K": (2.6259, 1.4398, -0.1776), "range": (70.0, 7500.0), "unit": "kW"},
    "sieve_tray": {"K": (2.9949, 0.4465, 0.3961), "range": (0.07, 12.3), "unit": "m2"},
}


def crf(i, n):
    return i * (1 + i) ** n / ((1 + i) ** n - 1) if i > 0 else 1.0 / n


def cp0(kind, A):
    d = TURTON[kind]; K1, K2, K3 = d["K"]; lo, hi = d["range"]
    note = ""; n_par = 1
    if not math.isfinite(A):
        raise ValueError("%s size is not finite (%r): cannot be costed" % (kind, A))
    if A <= 0:
        return 0.0, "zero size"
    if A < lo:
        A_use, note = lo, "below correlation range: priced at the minimum size"
    elif A > hi:
        n_par = math.ceil(A / hi); A_use = A / n_par; note = "above range: %d parallel units" % n_par
    else:
        A_use = A
    lg = math.log10(A_use)
    return n_par * 10 ** (K1 + K2 * lg + K3 * lg * lg), note


def fp_hx(kind, P_barg):
    C = TURTON[kind].get("C")
    if C is None or P_barg < 5.0:
        return 1.0
    lg = math.log10(min(P_barg, 140.0))
    return 10 ** (C[0] + C[1] * lg + C[2] * lg * lg)


def fp_vessel(P_barg, D):
    P = max(P_barg, 0.0)
    f = ((P + 1) * D / (2 * (850 - 0.6 * (P + 1))) + 0.00315) / 0.0063
    return max(f, 1.0)


def fq_trays(N):
    if N >= 20:
        return 1.0
    lg = math.log10(N)
    return 10 ** (0.4771 + 0.08516 * lg - 0.3473 * lg * lg)


def equipment_list(c, sz, eb):
    """Rows: tag, description, kind, size, unit, FP, FM, Cp0 (USD 2001), purchased (USD 2001), note."""
    rows = []
    barg = lambda P: P / 1e5 - 1.01325

    def add(tag, desc, kind, size, FP=1.0, FM=1.0, n=1):
        c0, note = cp0(kind, size)
        rows.append({"tag": tag, "desc": desc, "kind": kind, "size": size, "unit": TURTON[kind]["unit"], "FP": FP,
                     "FM": FM, "Cp0": c0 * n, "C": c0 * n * FP * FM, "note": note, "n": n})
    hx = sz["hx"]; S = eb["streams"]
    add("E-201", "Feed-effluent exchanger", "hx_fixed_tube", hx["E-201"]["A"], fp_hx("hx_fixed_tube", barg(S["S7"]["P"])), 1.81)
    add("E-202", "Loop cooler", "hx_fixed_tube", hx["E-202"]["A"], fp_hx("hx_fixed_tube", barg(S["S10"]["P"])), 2.73)
    for it in hx["E-101"]["items"]:
        add("E-101%s" % "ABC"[it["stage"] - 1], "CO2 intercooler stage %d" % it["stage"], "hx_fixed_tube", it["A"], 1.0, 1.0)
    add("E-301", "Feed/bottoms interchanger", "hx_fixed_tube", hx["E-301"]["A"], 1.0, 2.73)
    add("E-302", "Column condenser", "hx_fixed_tube", hx["E-302"]["A"], 1.0, 1.81)
    add("E-303", "Column reboiler", "hx_fixed_tube", hx["E-303"]["A"], 1.0, 1.0)
    if "E-303B" in hx:
        add("E-303B", "Side reboiler on effluent", "hx_fixed_tube", hx["E-303B"]["A"], fp_hx("hx_fixed_tube", barg(S["S9"]["P"])), 2.73)
    add("E-304", "Wastewater cooler", "hx_fixed_tube", hx["E-304"]["A"], 1.0, 1.0)
    r = sz["reactor"]
    add("R-201", "Boiling-water reactor (tube bundle)", "hx_fixed_tube", r["A_ht"], fp_hx("hx_fixed_tube", barg(S["S7"]["P"])), 1.81)
    v = sz["V-201"]; add("V-201", "HP separator", "vessel_vertical", v["V"], fp_vessel(barg(v["P_des"]), v["D"]), 3.1)
    v = sz["V-202"]; add("V-202", "Let-down flash drum", "vessel_vertical", v["V"], fp_vessel(barg(v["P_des"]), v["D"]), 3.1)
    v = sz["D-301"]; add("D-301", "Reflux drum", "vessel_horizontal", v["V"], 1.0, 1.0)
    v = sz["D-401"]; add("D-401", "Steam drum", "vessel_horizontal", v["V"], fp_vessel(barg(v["P_des"]), v["D"]), 1.0)
    t = sz["T-301"]
    add("T-301", "Column shell", "vessel_vertical", math.pi * t["D"] ** 2 / 4 * t["H"], 1.0, 1.0)
    add("T-301 trays", "%d sieve trays (SS)" % t["N_trays"], "sieve_tray", t["A_tray"], fq_trays(t["N_trays"]), 1.83, t["N_trays"])
    for tag, k in sz["compressors"].items():
        if k["W_shaft"] > 0:
            add(tag, "Compressor", "compressor_centrifugal", k["W_shaft"] / 1e3, 1.0, 1.0)
            add(tag + "M", "Electric drive", "drive_electric", k["motor"] / 1e3, 1.0, 1.0)
    for p in sz["pumps"]:
        add(p["tag"], p["service"].split(",")[0], "pump_centrifugal", max(p["P_shaft"] / 1e3, 0.01), 1.0, 1.55, 2)
    if eb["steam"]["W_turb"] < 0:
        add("ST-401", "Back-pressure steam turbine", "steam_turbine", -eb["steam"]["W_turb"] / 1e3, 1.0, 1.0)
    return rows


def capex(c, sz, eb):
    rows = equipment_list(c, sz, eb)
    k = c["economics.cepci"] / CEPCI_2001 * c["economics.usd_inr"] * c["economics.location"]
    for r in rows:
        r["C_INR"] = r["C"] * k
    C_eq = sum(r["C_INR"] for r in rows)
    lines = [("Purchased equipment (sum C_eq)", C_eq)]
    parts = {}
    for key, label in (("f_install", "Installation / erection"), ("f_piping", "Piping"), ("f_ic", "Instrumentation and control"),
                       ("f_elec", "Electrical"), ("f_civil", "Civil and structural")):
        parts[label] = c["economics." + key] * C_eq
        lines.append((label, parts[label]))
    D = C_eq + sum(parts.values())
    eng = c["economics.f_eng"] * D
    cont = c["economics.f_cont"] * (D + eng)
    lines += [("Engineering, supervision, commissioning", eng), ("Contingency", cont)]
    isbl = D + eng + cont
    ely = eb["electrolyser"]["W"] / 1e3 * c["electrolyser.capex"] * c["economics.usd_inr"] * (1 + c["economics.f_elec_ely"])
    cat = sz["reactor"]["m_cat"] * c["economics.cat_cost"]
    lines += [("Electrolyser (installed system price + %.0f %%)" % (100 * c["economics.f_elec_ely"]), ely),
              ("Initial catalyst charge", cat)]
    total = isbl + ely + cat
    lines.append(("Total CAPEX", total))
    return {"rows": rows, "lines": lines, "C_eq": C_eq, "direct": D, "eng": eng, "cont": cont, "isbl": isbl,
            "electrolyser": ely, "catalyst": cat, "total": total, "factor_INR": k}


def opex(c, eb, sz, cap, kpi):
    S = eb["streams"]; h = c["plant.hours"]; st = eb["steam"]; ely = eb["electrolyser"]
    W_el = kpi["W_el_MW"] * 1e3                                       # kW
    t_prod = S["S18"]["m"] * 3.6 * h                                  # t/y
    co2_t = S["S1"]["n"][1] * 0.0440095 * 3.6 * h
    water_m3 = ely["m_water"] / 997.0 * 3600 * h
    if c["steam.bottoms_to_electrolyser"] >= 0.5:
        water_m3 = max(water_m3 - S["S21"]["m"] / 997.0 * 3600 * h, 0.0)
        ww_m3 = 0.0
    else:
        ww_m3 = S["S21"]["m"] / 997.0 * 3600 * h
    cw_m3 = eb["cw"]["V_total_m3h"] * h
    steam_imp_t = st["m_import"] * 3.6 * h
    steam_exp_t = st["m_export"] * 3.6 * h
    o2_kg = ely["m_o2"] * 3600 * h
    var = [("Electricity", W_el * h * c["economics.price_el"]),
           ("Captured CO2", co2_t * c["economics.price_co2"]),
           ("Demineralised water", water_m3 * c["economics.price_water"]),
           ("Cooling water", cw_m3 * c["economics.price_cw"]),
           ("Imported LP steam", steam_imp_t * c["economics.price_steam"]),
           ("Catalyst replacement", sz["reactor"]["m_cat"] * c["economics.cat_cost"] / c["economics.cat_life"]),
           ("Electrolyser stack replacement", 0.30 * cap["electrolyser"] * h / c["electrolyser.stack_life"]),
           ("Wastewater treatment", ww_m3 * c["economics.price_ww"]),
           ("Purge / off-gas thermal oxidiser", 0.0)]
    labour = c["economics.operators"] * 5 * c["economics.salary"]
    fixed = [("Operating labour (5 shifts)", labour),
             ("Supervision and laboratory / quality testing (30 % of labour)", 0.30 * labour),
             ("Maintenance", c["economics.maint"] * (cap["isbl"] + cap["electrolyser"])),
             ("Insurance and local taxes (1 % of CAPEX)", 0.01 * cap["total"])]
    credits = [("Oxygen sale", o2_kg * c["economics.price_o2"]), ("Exported MP steam", steam_exp_t * c["economics.price_steam"])]
    V = sum(v for _, v in var); F = sum(v for _, v in fixed); Cr = sum(v for _, v in credits)
    total = V + F - Cr
    a = crf(c["economics.interest"], c["economics.life"])
    ann_cap = a * cap["total"]
    lcom = (ann_cap + total) / (t_prod * 1000.0)                      # INR/kg
    # break-even electricity price for LCOM = market price
    rest = ann_cap + total - var[0][1]
    be_el = (c["economics.price_meoh"] * t_prod * 1000.0 - rest) / (W_el * h)
    return {"variable": var, "fixed": fixed, "credits": credits, "V": V, "F": F, "credit": Cr, "total": total,
            "CRF": a, "annual_capital": ann_cap, "t_prod": t_prod, "LCOM_INR_kg": lcom,
            "LCOM_USD_t": lcom * 1000.0 / c["economics.usd_inr"], "premium": lcom / c["economics.price_meoh"],
            "breakeven_el_INR_kWh": be_el, "co2_t_y": co2_t, "water_m3_y": water_m3, "ww_m3_y": ww_m3,
            "cw_m3_y": cw_m3, "steam_import_t_y": steam_imp_t, "steam_export_t_y": steam_exp_t, "o2_t_y": o2_kg / 1e3,
            "el_MWh_y": W_el * h / 1e3, "shares": {k: v / max(ann_cap + total, 1) for k, v in var + fixed}}


MC_VARS = [  # name, key in case, (low, mode, high) as multipliers or absolute ranges from the case data
    ("Electricity price", "economics.price_el"), ("Electrolyser CAPEX", "electrolyser.capex"),
    ("Electrolyser specific energy", "electrolyser.sec"), ("CO2 price", "economics.price_co2"),
    ("Equipment cost (Class 5: -30/+50 %)", "_capex_factor"), ("Discount rate", "economics.interest"),
    ("Operating hours", "plant.hours"),
]


def monte_carlo(c, case, eb, sz, cap, kpi, n=4000, seed=8):
    """Triangular sampling of economic inputs over their stated ranges (physics of the base case held fixed;
    electrolyser power scales with its specific energy)."""
    rng = np.random.default_rng(seed)
    base_sec = c["electrolyser.sec"]
    out = np.empty(n); samples = {name: np.empty(n) for name, _ in MC_VARS}
    rngs = {}
    for name, key in MC_VARS:
        if key == "_capex_factor":
            rngs[key] = (0.7, 1.0, 1.5)
        else:
            sec, k = key.split(".")
            lo, hi = case[sec][k]["range"]; md = case[sec][k]["value"]
            from .input_validation import _conv
            u = case[sec][k]["unit"]
            rngs[key] = (_conv(lo, u), _conv(md, u), _conv(hi, u))
    for j in range(n):
        cc = dict(c)
        for name, key in MC_VARS:
            lo, md, hi = rngs[key]
            val = rng.triangular(lo, md, hi) if hi > lo else md
            samples[name][j] = val
            if key != "_capex_factor":
                cc[key] = val
        fac = samples["Equipment cost (Class 5: -30/+50 %)"][j]
        k2 = dict(kpi)
        dW = eb["electrolyser"]["W"] * (cc["electrolyser.sec"] / base_sec - 1.0)
        k2["W_el_MW"] = kpi["W_el_MW"] + dW / 1e6
        eb2 = dict(eb); e2 = dict(eb["electrolyser"]); e2["W"] = eb["electrolyser"]["W"] + dW; eb2["electrolyser"] = e2
        cap2 = dict(cap)
        cap2["isbl"] = cap["isbl"] * fac
        cap2["electrolyser"] = e2["W"] / 1e3 * cc["electrolyser.capex"] * cc["economics.usd_inr"] * (1 + cc["economics.f_elec_ely"])
        cap2["total"] = cap2["isbl"] + cap2["electrolyser"] + cap["catalyst"]
        out[j] = opex(cc, eb2, sz, cap2, k2)["LCOM_INR_kg"]
    pct = {p: float(np.percentile(out, p)) for p in (5, 10, 50, 90, 95)}
    # rank correlation (Spearman) of each input with LCOM
    from scipy.stats import spearmanr
    corr = {name: float(spearmanr(samples[name], out)[0]) for name, _ in MC_VARS}
    return {"LCOM": out, "pct": pct, "mean": float(out.mean()), "std": float(out.std()), "corr": corr,
            "p_below_market": float(np.mean(out < c["economics.price_meoh"])), "n": n, "ranges": rngs}
