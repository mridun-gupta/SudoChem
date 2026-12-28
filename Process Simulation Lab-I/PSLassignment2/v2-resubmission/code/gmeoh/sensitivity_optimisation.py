"""Sensitivity, multivariable study and optimisation (statement Section 20 module sensitivity_optimisation).

OAT       one-at-a-time sweeps of 12 inputs (process ones re-solve the whole flowsheet; price-only ones re-cost the
          converged base case). Every point records feasibility, the reason if infeasible and violated constraints.
GRID      2-D full-factorial loop pressure x reactor temperature (multivariable method 1).
MC        Monte Carlo on the economic inputs (multivariable method 2, economics.monte_carlo).
OPT       bounded scalar minimisation of LCOM over loop pressure (Brent / golden section, scipy).
"""
import copy

import numpy as np
from scipy.optimize import minimize_scalar

from .model import run_case
from . import economics as ec

OAT = [
    # label, section, key, values (engineering units), unit, kind ('process' re-solves; 'price' re-costs)
    ("Loop pressure", "loop", "P", [40, 50, 60, 75, 90, 100], "bar(a)", "process"),
    ("Reactor temperature", "loop", "T_R", [220, 230, 240, 250, 260, 270], "degC", "process"),
    ("Purge fraction", "loop", "purge", [0.0025, 0.005, 0.01, 0.02, 0.04], "mol/mol", "process"),
    ("Fresh H2/CO2 ratio", "loop", "H2_CO2", [2.9, 2.95, 3.0, 3.05, 3.1], "mol/mol", "process"),
    ("Approach to equilibrium", "loop", "dT_app", [0, 5, 10, 20, 30], "K", "process"),
    ("Separator temperature", "loop", "T_sep", [35, 40, 45, 50], "degC", "process"),
    ("Compressor isentropic efficiency", "compressors", "eta_s", [0.65, 0.72, 0.78, 0.85], "-", "process"),
    ("Reflux / minimum reflux", "separation", "R_factor", [1.1, 1.3, 1.6, 2.0], "-", "process"),
    ("Electrolyser specific energy", "electrolyser", "sec", [47, 50, 55, 60, 65], "kWh/kg", "process"),
    ("Throughput (capacity)", "plant", "capacity", [25, 50, 100, 200, 400], "t/d", "process"),
    ("Electricity price", "economics", "price_el", [2.5, 3.5, 4.5, 5.5, 7.0], "INR/kWh", "price"),
    ("Operating hours (downtime)", "plant", "hours", [6000, 7000, 8000, 8600], "h/y", "price"),
    ("Electrolyser CAPEX", "electrolyser", "capex", [500, 800, 1100, 1400, 1600], "USD/kW", "price"),
    ("CO2 price", "economics", "price_co2", [0, 1500, 3000, 4500, 6000], "INR/t", "price"),
]
OUTS = ["LCOM", "eta_ex", "eta_PtM", "el_MWh_t", "proc_kWh_t", "steam_net", "per_pass", "carbon_eff", "capex_MINR",
        "recycle", "E_D_MW"]


def summary(r):
    k = r["kpi"]; o = r["opex"]
    return {"LCOM": o["LCOM_INR_kg"], "eta_ex": k["eta_ex"], "eta_PtM": k["eta_PtM_LHV"], "el_MWh_t": k["el_total_MWh_t"],
            "proc_kWh_t": k["el_process_kWh_t"], "steam_net": k["steam_net_t_t"], "per_pass": k["per_pass_CO2"],
            "carbon_eff": k["carbon_eff"], "capex_MINR": r["capex"]["total"] / 1e6, "recycle": k["recycle_ratio"],
            "E_D_MW": k["E_D_total_MW"]}


def _with(case, sec, key, val):
    c2 = copy.deepcopy(case); c2[sec][key]["value"] = val
    return c2


def recost(base, case, sec, key, val):
    """Price-only change: re-cost the converged base case."""
    from .input_validation import to_si
    c2 = _with(case, sec, key, val)
    c = to_si(c2)
    cap = ec.capex(c, base["sz"], base["eb"])
    op = ec.opex(c, base["eb"], base["sz"], cap, base["kpi"])
    r = dict(base); r["capex"] = cap; r["opex"] = op
    return r


def oat(case, base, progress=None):
    out = []
    for i, (label, sec, key, vals, unit, kind) in enumerate(OAT):
        pts = []
        for v in vals:
            if kind == "price":
                r = recost(base, case, sec, key, v)
            else:
                r = run_case(_with(case, sec, key, v), dynamics=False)
            if r["status"] == "OK":
                viol = [k for k, ch in r["checks"].items() if not ch["ok"] and k != "steam self-sufficiency"]
                pts.append({"x": v, "ok": True, "viol": viol, **summary(r)})
            else:
                pts.append({"x": v, "ok": False, "reason": r["reason"], "viol": []})
        out.append({"label": label, "sec": sec, "key": key, "unit": unit, "kind": kind, "base": case[sec][key]["value"],
                    "points": pts})
        if progress:
            progress(i + 1, len(OAT), label)
    return out


def tornado(oat_res):
    """Swing of LCOM over each input's full studied range (feasible points only)."""
    rows = []
    for s in oat_res:
        ys = [p["LCOM"] for p in s["points"] if p["ok"]]
        if not ys:
            continue
        lo = s["points"][0]; hi = s["points"][-1]
        rows.append({"label": s["label"], "lo_x": lo["x"], "hi_x": hi["x"],
                     "lo": lo.get("LCOM", np.nan), "hi": hi.get("LCOM", np.nan), "swing": max(ys) - min(ys)})
    return sorted(rows, key=lambda r: -r["swing"])


def grid(case, P_vals=(50, 60, 70, 75, 80, 90), T_vals=(230, 240, 250, 260, 270), progress=None):
    res = np.full((len(T_vals), len(P_vals)), np.nan)
    ex = np.full_like(res, np.nan); feas = np.zeros_like(res, dtype=bool); steam = np.full_like(res, np.nan)
    viol = {}
    n = 0
    for i, T in enumerate(T_vals):
        for j, P in enumerate(P_vals):
            c2 = _with(_with(case, "loop", "P", P), "loop", "T_R", T)
            c2["loop"]["T_in"]["value"] = min(case["loop"]["T_in"]["value"], T - 30)
            r = run_case(c2, dynamics=False)
            n += 1
            if progress:
                progress(n, len(P_vals) * len(T_vals), "grid")
            if r["status"] != "OK":
                viol[(i, j)] = [r["reason"]]
                continue
            s = summary(r)
            res[i, j] = s["LCOM"]; ex[i, j] = s["eta_ex"]; steam[i, j] = s["steam_net"]
            v = [k for k, ch in r["checks"].items() if not ch["ok"] and k != "steam self-sufficiency"]
            viol[(i, j)] = v
            feas[i, j] = len(v) == 0
    # recommended window: feasible points with LCOM within 1 % of the feasible minimum
    best = np.nanmin(np.where(feas, res, np.nan))
    window = feas & (res <= best * 1.01)
    return {"P": list(P_vals), "T": list(T_vals), "LCOM": res, "eta_ex": ex, "steam_net": steam, "feasible": feas,
            "violations": {"%d,%d" % k: v for k, v in viol.items()}, "best": best, "window": window}


def optimise_pressure(case, lo=45.0, hi=100.0, penalty=100.0):
    """Minimise LCOM over loop pressure at the base reactor temperature, subject to the design constraints
    (bounded Brent, xatol 0.5 bar). A violated constraint (other than steam self-sufficiency, which is priced as
    imported steam) adds a penalty of 100 INR/kg, so the optimum is the best feasible pressure; the result reports
    the best feasible point evaluated and the constraint that becomes active."""
    hist = []

    def f(P):
        r = run_case(_with(case, "loop", "P", float(P)), dynamics=False)
        if r["status"] != "OK":
            hist.append({"P": float(P), "LCOM": None, "feasible": False, "viol": [r["reason"]]})
            return 1e9
        v = [k for k, ch in r["checks"].items() if not ch["ok"] and k != "steam self-sufficiency"]
        y = r["opex"]["LCOM_INR_kg"]
        hist.append({"P": float(P), "LCOM": y, "feasible": not v, "viol": v})
        return y + penalty * len(v)
    s = minimize_scalar(f, bounds=(lo, hi), method="bounded", options={"xatol": 0.5})
    feas = [h for h in hist if h["feasible"]]
    best = min(feas, key=lambda h: h["LCOM"]) if feas else None
    active = sorted({v for h in hist if not h["feasible"] for v in h["viol"]})
    return {"P_opt": best["P"] if best else None, "LCOM_opt": best["LCOM"] if best else None, "nfev": int(s.nfev),
            "history": hist, "success": bool(s.success and best is not None), "active_constraints": active,
            "unconstrained_note": "without the constraints LCOM keeps falling with pressure up to the 100 bar design class"}
