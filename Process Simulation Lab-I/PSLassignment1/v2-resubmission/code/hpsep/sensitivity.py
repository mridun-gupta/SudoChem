"""One-factor sensitivity studies. Each point is wrapped: infeasible points carry 'feasible': False and a reason.
Physical infeasibility (single phase, spec cannot be met) is kept apart from design-constraint violations."""
import copy

import numpy as np

from .process import run_case, summary, load_case, set_val
from .equilibrium import MODELS


def _point(case, xval):
    try:
        r = run_case(case)
        s = summary(r)
        viol = [w for w in r["warnings"] if "VIOLATED" in w]
        s.update({"x": xval, "feasible": True, "constraint_ok": not viol, "reason": "; ".join(viol)})
        return s
    except Exception as e:                       # physical / numerical infeasibility, reason kept
        msg = str(e)
        if "VIOLATED" in msg or "unreachable" in msg:
            kind = msg
        elif "single phase" in msg or "f(a) and f(b)" in msg or "recovery" in msg:
            kind = "single phase: no two-phase state meets the specification"
        else:
            kind = msg
        return {"x": xval, "feasible": False, "constraint_ok": False, "reason": kind}


STUDIES = {
    "T_flash": {"title": "Flash temperature at 10 bar (T specified)", "unit": "degC", "values": list(np.arange(150.0, 172.01, 1.0))},
    "P_flash": {"title": "Flash pressure at 80 % ethanol recovery", "unit": "bar(a)", "values": [2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]},
    "z_EtOH": {"title": "Feed ethanol mole fraction at 80 % recovery", "unit": "mol/mol", "values": [0.05, 0.08, 0.10, 0.15, 0.20, 0.25, 0.28, 0.32, 0.36, 0.40, 0.45, 0.50, 0.55, 0.60]},
    "recovery": {"title": "Ethanol recovery to vapour at 10 bar", "unit": "mol/mol", "values": [0.30, 0.40, 0.50, 0.60, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.98]},
    "b_scale": {"title": "NRTL energy parameters b_ij scaled", "unit": "x", "values": [0.80, 0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20]},
    "F": {"title": "Feed flow at 80 % recovery", "unit": "kmol/h", "values": [100, 200, 300, 400, 500, 600, 800, 1000]},
}


def case_for(study, xv, base):
    c = copy.deepcopy(base)
    if study == "T_flash":
        c = set_val(c, "flash", "spec", "T"); c = set_val(c, "flash", "T", float(xv))
    elif study == "P_flash":
        c = set_val(c, "flash", "P", float(xv))
    elif study == "z_EtOH":
        z0 = c["feed"]["z"]["value"]
        c = set_val(c, "feed", "z", [z0[0], float(xv), 1.0 - z0[0] - float(xv)])
    elif study == "recovery":
        c = set_val(c, "flash", "recovery", float(xv))
    elif study == "b_scale":
        c.setdefault("_options", {})["b_scale"] = float(xv)
    elif study == "F":
        c = set_val(c, "feed", "F", float(xv))
    return c


def run_study(study, base=None, progress=None):
    base = base or load_case()
    pts = []
    vals = STUDIES[study]["values"]
    for k, xv in enumerate(vals):
        pts.append(_point(case_for(study, xv, base), xv))
        if progress:
            progress(k + 1, len(vals))
    return {"study": study, **{k: v for k, v in STUDIES[study].items() if k != "values"}, "points": pts}


def model_benchmark(base=None):
    """S5: every property formulation (a) at the base-case T and P (what each model predicts for the same drum)
    and (b) with the 80 % recovery spec (the temperature and duty each model would design for)."""
    from .process import components
    from .equilibrium import Thermo
    base = base or load_case()
    r0 = run_case(base)
    T0, P0 = r0["flash"]["T"], r0["flash"]["P"]
    z = np.array(base["feed"]["z"]["value"], float)
    rows = []
    for m in MODELS:
        c = set_val(base, "flash", "model", m)
        p = _point(c, m)
        p["model"] = m; p["name"] = MODELS[m]
        try:
            fl = Thermo(components(), m).flash_TP(z, T0, P0)
            p["fixedT"] = {"state": fl["state"], "beta": fl["beta"], "y_EtOH": float(fl["y"][1]), "x_EtOH": float(fl["x"][1]),
                           "rec_EtOH": float(fl["beta"] * fl["y"][1] / z[1]), "K": [float(k) for k in fl["K"]]}
        except Exception as e:
            p["fixedT"] = {"state": "failed: %s" % e}
        rows.append(p)
    return {"study": "model", "title": "Property formulation (M1-M5) at the base case", "T_fixed": T0, "P_fixed": P0, "points": rows}


TORNADO = [  # (label, section, key, low, high)
    ("Steam price (INR/t)", "economics", "steam_price", 1500.0, 3000.0),
    ("U boiling zone (W/m2K)", "heater", "U_boil", 800.0, 1500.0),
    ("U preheat zone (W/m2K)", "heater", "U_preheat", 600.0, 1000.0),
    ("CEPCI now", "economics", "CEPCI_now", 700.0, 900.0),
    ("Operating hours (h/y)", "economics", "hours", 7500.0, 8400.0),
    ("Discount rate (1/y)", "economics", "rate", 0.08, 0.14),
    ("Souders-Brown K (m/s)", "separator", "K_SB", 0.05, 0.11),
    ("Cooling-water price (INR/m3)", "economics", "cw_price", 3.0, 10.0),
    ("Electricity price (INR/kWh)", "economics", "elec_price", 6.0, 10.0),
]


def tornado(base=None):
    base = base or load_case()
    s0 = summary(run_case(base))
    rows = []
    for lab, sec, key, lo, hi in TORNADO:
        out = []
        for v in (lo, hi):
            s = summary(run_case(set_val(base, sec, key, v)))
            out.append(s["TAC_MINR_y"])
        rows.append({"label": lab, "low": lo, "high": hi, "TAC_low": out[0], "TAC_high": out[1],
                     "base_value": base[sec][key]["value"]})
    rows.sort(key=lambda r: -abs(r["TAC_high"] - r["TAC_low"]))
    return {"study": "tornado", "title": "Total annual cost: ASSUMED inputs over their ranges", "TAC_base": s0["TAC_MINR_y"], "rows": rows}


def all_studies(base=None, progress=None):
    out = {k: run_study(k, base, progress) for k in STUDIES}
    out["model"] = model_benchmark(base)
    out["tornado"] = tornado(base)
    return out
