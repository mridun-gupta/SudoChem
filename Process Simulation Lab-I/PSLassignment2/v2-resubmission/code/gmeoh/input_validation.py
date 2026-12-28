"""Input validation and unit conversion (statement Section 20 module input_validation).

load_case(path) -> nested case dict (engineering units, with status and notes)
to_si(case)     -> flat dict of SI values used by the engine; raises InputError with a clear message
"""
import copy
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
CASE_PATH = os.path.join(os.path.dirname(_HERE), "data", "default_case.json")


class InputError(ValueError):
    pass


def load_case(path=CASE_PATH):
    return json.load(open(path, encoding="utf-8"))


def get(case, sec, key):
    return case[sec][key]["value"]


def set_value(case, sec, key, value):
    c = copy.deepcopy(case)
    c[sec][key]["value"] = value
    return c


def _conv(val, unit):
    if unit == "degC":
        return val + 273.15
    if unit.startswith("bar"):
        return val * 1e5
    if unit == "t/d":
        return val * 1000.0 / 86400.0          # kg/s
    return val


def to_si(case):
    """Flatten to {'sec.key': SI value}; check every value against its stated range and physical bounds."""
    out, warn = {}, []
    for sec, block in case.items():
        if not isinstance(block, dict):
            continue
        for key, d in block.items():
            if not isinstance(d, dict) or "value" not in d:
                continue
            val = d["value"]
            if isinstance(val, (int, float)):
                if val != val:
                    raise InputError("%s.%s is not a number" % (sec, key))
                rng = d.get("range")
                if rng is not None and not (rng[0] - 1e-12 <= val <= rng[1] + 1e-12):
                    raise InputError("%s.%s = %g %s is outside the allowed range %g-%g" % (sec, key, val, d["unit"], rng[0], rng[1]))
                out["%s.%s" % (sec, key)] = _conv(float(val), d["unit"])
            else:
                out["%s.%s" % (sec, key)] = val
    # physical consistency checks
    if out["loop.T_in"] >= out["loop.T_R"]:
        raise InputError("reactor inlet temperature must be below the reactor temperature")
    if out["loop.T_sep"] <= out["cooling_water.T_in"] + 2.0:
        raise InputError("separator temperature must be at least 2 K above the cooling-water supply")
    if out["cooling_water.T_out"] <= out["cooling_water.T_in"]:
        raise InputError("cooling-water return must be warmer than supply")
    if out["separation.P_col"] >= out["separation.P_lp"]:
        raise InputError("column pressure must be below the let-down drum pressure")
    if out["h2_feed.P"] >= out["loop.P"]:
        warn.append("H2 supply pressure is above the loop pressure: K-102 is bypassed")
    if out["separation.w_D"] <= out["separation.w_B"]:
        raise InputError("product purity must exceed the bottoms methanol content")
    out["_warnings"] = warn
    return out
