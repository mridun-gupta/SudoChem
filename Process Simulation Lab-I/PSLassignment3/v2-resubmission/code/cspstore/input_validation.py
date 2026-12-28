"""Input validation and unit conversion (statement Section 20 module input_validation).

load_case(path) -> nested case dict (engineering units, with status, notes and ranges)
to_si(case)     -> flat dict {'section.key': SI value}; raises InputError with a clear message
SI inside: K, Pa, kg, m, s, W. Money stays in INR (prices per kWh are converted where used).
"""
import copy
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
CASE_PATH = os.path.join(os.path.dirname(_HERE), "data", "default_case.json")
DB_PATH = os.path.join(os.path.dirname(_HERE), "data", "property_database.json")


class InputError(ValueError):
    pass


def load_case(path=CASE_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_db(path=DB_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def set_value(case, sec, key, value):
    c = copy.deepcopy(case)
    c[sec][key]["value"] = value
    return c


_FACTOR = {"MWth": 1e6, "h": 3600.0, "um": 1e-6, "mm": 1e-3, "kPa": 1e3, "bar": 1e5, "bar(a)": 1e5, "M INR/y": 1e6}


def _conv(val, unit):
    if unit == "degC":
        return val + 273.15
    return val * _FACTOR.get(unit, 1.0)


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
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise InputError("%s.%s must be a number (got %r)" % (sec, key, val))
            if val != val:
                raise InputError("%s.%s is not a number" % (sec, key))
            rng = d.get("range")
            if rng is not None and not (rng[0] - 1e-12 <= val <= rng[1] + 1e-12):
                raise InputError("%s.%s = %g %s is outside the allowed range %g to %g" % (sec, key, val, d["unit"], rng[0], rng[1]))
            out["%s.%s" % (sec, key)] = _conv(float(val), d["unit"])
    db = load_db()
    salt = "hitec_xl" if int(round(out["salt.type"])) == 1 else "solar_salt"
    out["_salt"] = salt
    sdb = db["salts"][salt]
    Tf = sdb["T_freeze"]["value"] + 273.15
    Tmax = sdb["T_max"]["value"] + 273.15
    # physical consistency checks (statement Section 6: validate inputs, units, bounds)
    if out["salt.T_hot"] <= out["salt.T_cold"] + 50.0:
        raise InputError("hot-tank temperature must be at least 50 K above the cold-tank temperature")
    if out["salt.T_hot"] > Tmax + 1e-9:
        raise InputError("hot-tank temperature %.0f degC exceeds the %s stability limit %.0f degC"
                         % (out["salt.T_hot"] - 273.15, sdb["name"], Tmax - 273.15))
    if out["salt.T_cold"] < Tf + 30.0 - 1e-9:
        raise InputError("cold-tank temperature %.0f degC is less than 30 K above the %s crystallisation onset %.0f degC"
                         % (out["salt.T_cold"] - 273.15, sdb["name"], Tf - 273.15))
    if out["salt.T_heat_set"] >= out["salt.T_cold"]:
        raise InputError("immersion-heater set point must be below the cold-tank operating temperature")
    if out["salt.T_heat_set"] < Tf + 15.0:
        warn.append("immersion-heater set point is less than 15 K above the crystallisation onset")
    if out["site.t_sunset"] <= out["site.t_sunrise"] + 4 * 3600:
        raise InputError("receiver day must be at least 4 h long")
    if out["tanks.H_liq"] <= out["tanks.h_heel"] + 2.0:
        raise InputError("maximum salt height must exceed the heel by at least 2 m")
    if out["hydraulics.P_rec_out"] < 1.5e5 - 1e-6:
        raise InputError("receiver outlet pressure must be at least 1.5 bar(a) to keep the downcomer full")
    if int(round(out["tanks.concept"])) == 1 and salt != "solar_salt":
        warn.append("thermocline with Hitec XL: filler compatibility not checked")
    out["_warnings"] = warn
    return out
