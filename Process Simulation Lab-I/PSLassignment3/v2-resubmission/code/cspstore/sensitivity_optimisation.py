"""Sensitivity, multivariable and optimisation studies (statement Section 20 module sensitivity_optimisation;
Section 18: at least six parameters one-at-a-time, at least one multivariable method, constraints enforced).

  oat()       one-at-a-time sweeps of 16 inputs over justified ranges (each point a full run_case, never crashes:
              infeasible points are kept with their reason; constraint violations are reported separately)
  tornado()   LCOS swing between the low and high end of each OAT range
  grid()      T_hot x H_liq window (multivariable): feasibility map with every constraint, LCOS contour
  optimise()  economic pipe velocity, economic hot-tank insulation, optimum salt height (bounded, constrained)
  Monte Carlo economics.monte_carlo (triangular sampling of 11 cost inputs)
"""
import copy

import numpy as np

from .model import run_case
from .property_models import C2K

OAT = [
    # label, (sec, key), values, unit
    ("Hot-tank temperature", ("salt", "T_hot"), [520, 535, 550, 565, 575, 585], "degC"),
    ("Cold-tank temperature", ("salt", "T_cold"), [275, 280, 290, 300, 310, 320], "degC"),
    ("Storage hours", ("plant", "t_storage"), [4, 6, 8, 10, 12, 14], "h"),
    ("Maximum salt height", ("tanks", "H_liq"), [8, 10, 11, 12, 13, 14], "m"),
    ("Hot-tank insulation", ("tanks", "t_ins_hot"), [0.25, 0.35, 0.45, 0.55, 0.65, 0.75], "m"),
    ("Pipe design velocity", ("hydraulics", "v_design"), [1.5, 2.0, 2.5, 3.0, 3.5], "m/s"),
    ("Tower height", ("hydraulics", "H_tower"), [80, 110, 140, 170, 200], "m"),
    ("Solar multiple", ("plant", "SM"), [2.2, 2.35, 2.5, 2.7, 2.9], "-"),
    ("Steam-generator load", ("plant", "load"), [0.3, 0.5, 0.7, 0.85, 1.0], "-"),
    ("Ambient temperature", ("site", "T_amb"), [5, 15, 25, 35, 45], "degC"),
    ("Wind speed", ("site", "wind"), [1, 3, 6, 9, 12], "m/s"),
    ("Pump efficiency", ("pumps", "eta_p"), [0.65, 0.72, 0.80, 0.86], "-"),
    ("Electricity price", ("economics", "price_el"), [4, 5.5, 6.5, 8, 10], "INR/kWh"),
    ("Value of heat", ("economics", "price_heat"), [1.0, 1.6, 2.2, 3.0, 4.0], "INR/kWh"),
    ("Discount rate", ("economics", "interest"), [0.06, 0.08, 0.10, 0.12, 0.14], "1/y"),
    ("Cycles per year", ("plant", "cycles"), [250, 290, 330, 350, 365], "1/y"),
]

OUTPUTS = ["lcos", "capex_MINR", "loss_pct_day", "eta_ex", "eta_th", "P101_kW", "parasitic_kWh_per_MWh", "E_unmet_MWh",
           "E_curt_MWh", "M_salt_t", "dp_pv_bar"]


def _point(case, sec, key, val):
    c2 = copy.deepcopy(case)
    c2[sec][key]["value"] = val
    r = run_case(c2, dynamics=False)
    if r["status"] != "OK":
        return {"x": val, "feasible": False, "reason": r["reason"], "violations": []}
    out = {"x": val, "feasible": True, "reason": "", "violations": [k for k, v in r["checks"].items() if not v["ok"]]}
    for o in OUTPUTS:
        out[o] = float(r["kpi"][o])
    out["D"] = r["P"]["tanks"]["hot"]["D"]
    out["t_shell"] = r["sz"]["tanks"]["hot"]["t_shell_max"]
    out["p_bear"] = max(t["p_bearing"] for t in r["sz"]["tanks"].values()) / 1e3
    out["NPS_riser"] = r["P"]["pipes"]["riser"]["NPS"]
    return out


def oat(case, progress=None):
    res = {}
    for lab, (sec, key), vals, unit in OAT:
        if progress:
            progress("OAT: %s" % lab)
        res[lab] = {"sec": sec, "key": key, "unit": unit, "base": case[sec][key]["value"],
                    "points": [_point(case, sec, key, v) for v in vals]}
    return res


def tornado(oat_res, base_lcos):
    rows = []
    for lab, d in oat_res.items():
        pts = [p for p in d["points"] if p["feasible"]]
        if len(pts) < 2:
            continue
        lo, hi = pts[0], pts[-1]
        rows.append({"param": lab, "low_x": lo["x"], "high_x": hi["x"], "unit": d["unit"], "lcos_low": lo["lcos"],
                     "lcos_high": hi["lcos"], "swing": abs(hi["lcos"] - lo["lcos"])})
    rows.sort(key=lambda r: -r["swing"])
    return {"base": base_lcos, "rows": rows}


def grid(case, progress=None):
    Th = [520, 535, 550, 565, 580]
    Hl = [8, 10, 12, 13, 14, 15]
    L = np.full((len(Th), len(Hl)), np.nan); feas = np.zeros((len(Th), len(Hl)), bool)
    why = [["" for _ in Hl] for _ in Th]
    for i, t in enumerate(Th):
        if progress:
            progress("Window grid: T_hot %d degC" % t)
        for j, h in enumerate(Hl):
            c2 = copy.deepcopy(case); c2["salt"]["T_hot"]["value"] = t; c2["tanks"]["H_liq"]["value"] = h
            r = run_case(c2, dynamics=False)
            if r["status"] != "OK":
                why[i][j] = r["reason"][:60]; continue
            L[i, j] = r["kpi"]["lcos"]
            bad = [k for k, v in r["checks"].items() if not v["ok"]]
            feas[i, j] = not bad
            why[i][j] = ", ".join(bad)
    return {"T_hot": Th, "H_liq": Hl, "lcos": L.tolist(), "feasible": feas.tolist(), "why": why}


def _min_scan(case, sec, key, xs, progress=None, label=""):
    pts = []
    for x in xs:
        if progress:
            progress("Optimise %s: %.3g" % (label, x))
        p = _point(case, sec, key, x)
        pts.append(p)
    ok = [p for p in pts if p["feasible"] and not p["violations"]]
    best = min(ok, key=lambda p: p["lcos"]) if ok else None
    return {"points": pts, "best": best}


def optimise(case, progress=None):
    out = {}
    out["velocity"] = _min_scan(case, "hydraulics", "v_design", list(np.round(np.arange(1.2, 3.81, 0.2), 2)), progress, "pipe velocity")
    out["insulation"] = _min_scan(case, "tanks", "t_ins_hot", list(np.round(np.arange(0.20, 0.81, 0.05), 3)), progress, "insulation")
    out["H_liq"] = _min_scan(case, "tanks", "H_liq", list(np.round(np.arange(8.0, 15.01, 0.5), 2)), progress, "salt height")
    return out
