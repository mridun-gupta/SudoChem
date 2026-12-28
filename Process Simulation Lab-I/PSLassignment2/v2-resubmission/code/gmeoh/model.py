"""Top-level engine call (statement Section 20 module main): run_case(case) -> results dict. No GUI imports."""
import copy
import time

import numpy as np

from .property_models import Props
from .input_validation import to_si, load_case, InputError
from .material_balance import solve_flowsheet
from . import energy_balance as ebm
from . import entropy_exergy as ee
from . import equipment_sizing as es
from . import economics as ec
from . import control_logic as cl

_PROPS = {}


def props(henry_scale=1.0):
    if henry_scale not in _PROPS:
        _PROPS[henry_scale] = Props(henry_scale=henry_scale)
    return _PROPS[henry_scale]


def run_case(case, dynamics=True, mc=0):
    """Solve one case end to end. Returns a dict with status OK or INFEASIBLE (with reason); never a fallback number."""
    t0 = time.time()
    c = to_si(case)
    pr = props()
    design = None
    if c["plant.load"] < 1.0 - 1e-9:
        # part load: the plant is sized at load 1 (design case); operate it at the reduced load
        dcase = copy.deepcopy(case); dcase["plant"]["load"]["value"] = 1.0
        design = run_case(dcase, dynamics=False)
        if design["status"] != "OK":
            return {"status": "INFEASIBLE", "reason": "design case: " + design["reason"], "inputs": c}
        dS = design["eb"]["streams"]; dcol = design["mb"]["column"]
        c["_design"] = {"V_col": dcol["V"] * design["mb"]["scale"], "N_K101": dS["S1"]["N"], "N_K102": dS["S3"]["N"],
                        "N_K201": dS["S13"]["N"]}
        c["loop.dT_app"] = c["loop.dT_app"] * c["plant.load"]     # lower space velocity: closer to equilibrium (CHOSEN rule)
    try:
        mb = solve_flowsheet(pr, c)
        eb = ebm.build(pr, c, mb)
        pb = ebm.plant_balance(pr, eb)
        xa = ee.analyse(pr, eb)
        kp = ee.kpis(pr, c, mb, eb, xa)
        if design is None:
            sz = es.size_all(pr, c, mb, eb)
            cap = ec.capex(c, sz, eb)
        else:
            sz = es.size_all(pr, c, mb, eb)                       # operating-point duties and areas
            sz["design"] = design["sz"]
            cap = design["capex"]
        op = ec.opex(c, eb, sz, cap, kp)
    except Exception as e:                                     # report, never substitute
        return {"status": "INFEASIBLE", "reason": "%s: %s" % (type(e).__name__, e), "inputs": c}
    warnings = list(c["_warnings"])
    if mb["column"].get("R_note"):
        warnings.append("T-301: " + mb["column"]["R_note"])
    if design is not None:
        for k, v in eb["spill"].items():
            if v > 0:
                warnings.append("%s on anti-surge spill-back: %.1f kW extra" % (k, v / 1e3))
    chk = constraints(c, mb, eb, sz, kp)
    for k, v in chk.items():
        if not v["ok"]:
            warnings.append("%s: %s" % (k, v["text"]))
    res = {"status": "OK", "c": c, "mb": mb, "eb": eb, "plant": pb, "xa": xa, "kpi": kp, "sz": sz, "capex": cap,
           "opex": op, "checks": chk, "warnings": warnings, "datasheets": es.datasheets(c, mb, eb, sz),
           "loop_register": cl.loop_register(c, eb)}
    if dynamics:
        res["dyn"] = {sc: cl.simulate(c, eb, sz, sc) for sc, _ in cl.SCENARIOS}
        res["sequence_log"] = cl.startup_sequence()
    if mc:
        res["mc"] = ec.monte_carlo(c, case, eb, sz, cap, kp, mc)
    res["runtime_s"] = time.time() - t0
    return res


def constraints(c, mb, eb, sz, kp):
    """Quality, equipment and safety constraints enforced on every case (statement Section 18)."""
    S = eb["streams"]; col = mb["column"]
    out = {}

    def add(k, ok, text):
        out[k] = {"ok": bool(ok), "text": text}
    add("product purity", kp["purity_wt"] >= 0.9985 - 1e-9, "methanol %.4f wt%% (grade AA >= 99.85)" % (100 * kp["purity_wt"]))
    add("catalyst temperature", c["loop.T_R"] <= 543.15 + 1e-9, "T_R %.1f degC (<= 270 degC sintering limit)" % (c["loop.T_R"] - 273.15))
    add("E-201 approach", sz["hx"]["E-201"]["dTmin"] >= c["separation.dTmin"] - 1e-6, "min approach %.1f K" % sz["hx"]["E-201"]["dTmin"])
    add("E-202 approach", sz["hx"]["E-202"]["dTmin"] >= 5.0, "min approach to CW %.1f K (>= 5 K)" % sz["hx"]["E-202"]["dTmin"])
    marg = sz["reactor"]["area_margin"]
    if "design" in sz:
        marg = sz["design"]["reactor"]["A_ht"] / sz["reactor"]["A_req"] - 1.0
    add("reactor heat-transfer area", marg >= 0.0, "tube area margin %+.1f %%" % (100 * marg))
    add("reactor pressure drop", sz["reactor"]["dP_ergun"] <= c["loop.dP_reactor"] * 1.0 + 1e-9,
        "Ergun %.2f bar vs %.2f bar allowed" % (sz["reactor"]["dP_ergun"] / 1e5, c["loop.dP_reactor"] / 1e5))
    v201 = sz["design"]["V-201"] if "design" in sz else sz["V-201"]
    add("separator L/D", 2.5 <= v201["L_D"] <= 5.0, "V-201 L/D %.1f" % v201["L_D"])
    add("loop design pressure", c["loop.P"] <= 100e5, "loop %.0f bar(a) (<= 100 bar design class)" % (c["loop.P"] / 1e5))
    add("compressor discharge T", max(st["T2"] for st in mb["k101"]) <= 473.15, "K-101 max discharge %.0f degC (<= 200 degC)" % (max(st["T2"] for st in mb["k101"]) - 273.15))
    add("steam self-sufficiency", eb["steam"]["n_import"] <= 1e-9, "LP steam import %.2f t/h" % (eb["steam"]["m_import"] * 3.6))
    add("E-201 hot outlet above dew", S["S9"]["beta"] > 0.0, "E-201 hot outlet vapour fraction %.3f" % S["S9"]["beta"])
    return out


SCENARIO_DEFS = {
    "Base": ("Base case: 75 bar, 250 degC, 1 % purge, let-down valve", {}),
    "Alt A": ("Alt A: 50 bar loop (lower compression, larger recycle)", {("loop", "P"): 50.0}),
    "Alt B": ("Alt B: heat-integrated 75 bar (effluent side reboiler, bottoms water to electrolyser, 0.5 % purge)",
              {("steam", "reboiler_from_effluent"): 1, ("steam", "bottoms_to_electrolyser"): 1, ("loop", "purge"): 0.005}),
    "Turndown 40 %": ("Base plant at 40 % load (H2 supply limited)", {("plant", "load"): 0.4}),
}


def scenario_case(case, name):
    c2 = copy.deepcopy(case)
    for (sec, key), v in SCENARIO_DEFS[name][1].items():
        c2[sec][key]["value"] = v
    c2["case_name"] = SCENARIO_DEFS[name][0]
    return c2
