"""Process model: P-101 feed pump -> E-101 MP-steam heater -> V-101 high-pressure flash drum,
vapour -> E-102 total condenser (cooling water). SI units inside; inputs converted at the boundary.

run_case(case) -> dict with inputs, streams, units, balances, design, utilities, economics,
convergence, warnings, status. No GUI imports.
"""
import copy
import json
import os

import numpy as np
from scipy.optimize import brentq

from .properties import Components, PropertyRangeError
from .equilibrium import Thermo, MODELS, EquilibriumError
from . import design, economics, srk

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CASE = os.path.join(os.path.dirname(_HERE), "data", "default_case.json")
BAR = 1e5
G = 9.80665
_COMP = None


def components():
    global _COMP
    if _COMP is None:
        _COMP = Components()
    return _COMP


def load_case(path=DEFAULT_CASE):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def val(case, sec, key):
    return case[sec][key]["value"]


def set_val(case, sec, key, value):
    c = copy.deepcopy(case)
    c[sec][key]["value"] = value
    return c


class InputError(ValueError):
    pass


def validate_inputs(case):
    """Check bounds; returns (normalised z, warnings). Raises InputError with a clear message."""
    warn = []
    c = components()
    z = np.array(val(case, "feed", "z"), float)
    if z.size != c.n:
        raise InputError("feed composition must have %d mole fractions" % c.n)
    if np.any(z < 0) or np.any(z > 1):
        raise InputError("mole fractions must lie in [0, 1]")
    s = z.sum()
    if abs(s - 1.0) > 1e-3:
        raise InputError("mole fractions sum to %.6f, not 1" % s)
    if abs(s - 1.0) > 1e-12:
        warn.append("feed mole fractions renormalised (sum was %.8f)" % s)
        z = z / s
    F = val(case, "feed", "F")
    if not (F > 0):
        raise InputError("feed flow must be positive")
    P = val(case, "flash", "P")
    if not (1.0 <= P <= 40.0):
        raise InputError("flash pressure must be 1-40 bar(a) (gamma-phi model limit chosen for this module)")
    Pf = val(case, "feed", "P")
    if not (0.5 <= Pf < P):
        raise InputError("feed pressure must be 0.5 bar(a) or more and below the flash pressure")
    Tf = val(case, "feed", "T")
    if not (5.0 <= Tf <= 90.0):
        raise InputError("feed temperature must be 5-90 C")
    spec = val(case, "flash", "spec")
    if spec not in ("recovery", "T"):
        raise InputError("flash spec must be 'recovery' or 'T'")
    if spec == "recovery" and not (0.01 <= val(case, "flash", "recovery") <= 0.995):
        raise InputError("ethanol recovery must be 0.01-0.995")
    if val(case, "flash", "model") not in MODELS:
        raise InputError("unknown property model")
    if z[1] < 1e-6 and spec == "recovery":
        raise InputError("recovery spec needs ethanol in the feed")
    for sec, key in (("pump", "eta"), ("pump", "eta_motor"), ("separator", "flood_frac"), ("separator", "E_weld")):
        if not (0 < val(case, sec, key) <= 1):
            raise InputError("%s/%s must be in (0, 1]" % (sec, key))
    if val(case, "condenser", "T_cw_out") <= val(case, "condenser", "T_cw_in"):
        raise InputError("cooling-water return must be warmer than supply")
    return z, warn


def stream(name, phase, T, P, Fmol, comp_frac, thermo, h=None):
    c = thermo.c
    comp_frac = np.asarray(comp_frac, float)
    MWm = float(np.dot(comp_frac, c.MW))
    if h is None:
        h = thermo.h_liq(comp_frac, T, P) if phase == "L" else thermo.h_vap(comp_frac, T, P)
    return {"name": name, "phase": phase, "T": T, "P": P, "F": Fmol, "z": comp_frac.tolist(),
            "m": Fmol * MWm, "MW": MWm, "h": h, "H": Fmol * h,
            "n_i": (Fmol * comp_frac).tolist(), "m_i": (Fmol * comp_frac * c.MW).tolist()}


def flash_at(thermo, z, P, spec, target):
    """Flash at the flash spec. Returns flash dict (+ outer iteration info)."""
    if spec == "T":
        r = thermo.flash_TP(z, target, P)
        r["outer"] = {"method": "none (T specified)", "iterations": 0, "residual": 0.0}
        return r
    # ethanol recovery spec: brentq on T between bubble and dew point
    Tb, _ = thermo.bubble_T(z, P)
    Td, _ = thermo.dew_T(z, P)
    count = {"n": 0}

    def f(T):
        count["n"] += 1
        r = thermo.flash_TP(z, T, P)
        return r["beta"] * r["y"][1] / z[1] - target

    fa, fb = f(Tb + 1e-6), f(Td - 1e-6)
    if fa * fb > 0:
        ra, rb = fa + target, fb + target
        raise EquilibriumError("recovery spec unreachable: between the bubble point (%.2f C) and the dew point (%.2f C) the "
                               "ethanol recovery runs from %.3f to %.3f and never equals %.3f (discontinuous phase split of "
                               "this model)" % (Tb - 273.15, Td - 273.15, ra, rb, target))
    T = brentq(f, Tb + 1e-6, Td - 1e-6, xtol=1e-9, rtol=1e-14, maxiter=200)
    r = thermo.flash_TP(z, T, P)
    res = r["beta"] * r["y"][1] / z[1] - target
    r["outer"] = {"method": "Brent on T between bubble and dew point", "iterations": count["n"], "residual": float(res),
                  "T_bubble": Tb, "T_dew": Td}
    if r["state"] != "two-phase" or abs(res) > 1e-8:
        lo, hi = f(T - 1e-4) + target, f(T + 1e-4) + target
        raise EquilibriumError("recovery spec unreachable: the ethanol recovery jumps from %.3f to %.3f at %.2f C "
                               "(discontinuous phase split of this model), so no temperature gives %.3f" % (lo, hi, T - 273.15, target))
    return r


def heating_curve(thermo, z, P_in, P_out, T_in_h, T_out, n=60):
    """Duty vs process temperature along E-101 (pressure falls linearly with temperature from P_in to P_out).
    The onset of boiling is located by bisection and used as a grid node, so that every segment is either
    all-liquid (preheat zone) or two-phase (boiling zone); the two-phase part gets its own fine grid.
    Returns arrays T, P, Q (W per mol/s of feed) and the vaporised fraction."""
    span = (T_out - T_in_h) if T_out != T_in_h else 1.0

    def P_of(T):
        return P_in + (P_out - P_in) * (T - T_in_h) / span

    def state(T):
        P = P_of(T)
        r = thermo.flash_TP(z, T, P)
        b = r["beta"]
        if r["state"] == "liquid":
            return T, P, thermo.h_liq(z, T, P), 0.0
        if r["state"] == "vapour":
            return T, P, thermo.h_vap(z, T, P), 1.0
        return T, P, (1 - b) * thermo.h_liq(r["x"], T, P) + b * thermo.h_vap(r["y"], T, P), b

    coarse = np.linspace(T_in_h, T_out, n)
    beta = [state(T)[3] for T in coarse]
    k = next((i for i, b in enumerate(beta) if b > 1e-9), None)
    if k is None or k == 0:
        Ts = coarse
    else:
        lo, hi = coarse[k - 1], coarse[k]           # bisection on the onset of boiling
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if state(mid)[3] > 1e-9:
                hi = mid
            else:
                lo = mid
            if hi - lo < 1e-7:
                break
        n_pre = max(int(round(n * 0.6)), 10)
        Ts = np.concatenate([np.linspace(T_in_h, lo, n_pre), np.linspace(hi, T_out, n - n_pre + 20)])
    a = np.array([state(T) for T in Ts])
    return a[:, 0], a[:, 1], a[:, 2] - a[0, 2], a[:, 3]


def run_case(case=None):
    case = copy.deepcopy(case) if case is not None else load_case()
    z, warnings = validate_inputs(case)
    c = components()
    model = val(case, "flash", "model")
    th = Thermo(c, model,
                b_scale=case.get("_options", {}).get("b_scale", 1.0),
                alpha_scale=case.get("_options", {}).get("alpha_scale", 1.0))
    F = val(case, "feed", "F") * 1000.0 / 3600.0            # mol/s
    T0 = val(case, "feed", "T") + 273.15
    P0 = val(case, "feed", "P") * BAR
    P_fl = val(case, "flash", "P") * BAR
    dP_h = val(case, "pump", "dP_heater") * BAR
    P1 = P_fl + dP_h
    spec = val(case, "flash", "spec")
    target = val(case, "flash", "recovery") if spec == "recovery" else val(case, "flash", "T") + 273.15
    conv = []

    # ---- feed state check: must be liquid ----
    Tb0, _ = th.bubble_T(z, P0)
    if T0 >= Tb0:
        raise InputError("feed is not subcooled liquid at pump suction (bubble point %.2f C)" % (Tb0 - 273.15))

    # ---- V-101 flash ----
    fl = flash_at(th, z, P_fl, spec, target)
    Tfl = fl["T"]
    conv.append({"solve": "V-101 TP flash (successive substitution + Rachford-Rice)", "method": "SS on K, Newton-bisection RR",
                 "iterations": fl["iterations"], "residual": fl["residual"], "tolerance": 1e-10, "converged": True,
                 "history": fl["history"]})
    conv.append({"solve": "V-101 temperature for the recovery spec", "method": fl["outer"]["method"],
                 "iterations": fl["outer"]["iterations"], "residual": abs(fl["outer"]["residual"]), "tolerance": 1e-8,
                 "converged": True, "history": []})
    if fl["state"] != "two-phase":
        raise EquilibriumError("flash is single phase (%s) at %.2f C, %.2f bar" % (fl["state"], Tfl - 273.15, P_fl / BAR))
    beta = fl["beta"]; x = fl["x"]; y = fl["y"]
    V = beta * F; L = (1 - beta) * F

    # ---- streams ----
    S1 = stream("S1 Feed", "L", T0, P0, F, z, th)
    # pump: isentropic-liquid work v dP / eta; outlet enthalpy from energy balance
    v0 = float(np.dot(z, c.v_liq(T0)))
    rho0 = float(np.dot(z, c.MW)) / v0
    W_ideal = F * v0 * (P1 - P0)
    eta_p = val(case, "pump", "eta"); eta_m = val(case, "pump", "eta_motor")
    W_shaft = W_ideal / eta_p
    W_elec = W_shaft / eta_m
    h2 = S1["h"] + W_shaft / F
    # outlet temperature from h2 (liquid): solve h_liq(z, T, P1) = h2
    T2 = brentq(lambda T: th.h_liq(z, T, P1) - h2, T0 - 1.0, T0 + 20.0, xtol=1e-12)
    S2 = stream("S2 Pump outlet", "L", T2, P1, F, z, th, h=h2)
    hV = th.h_vap(y, Tfl, P_fl); hL = th.h_liq(x, Tfl, P_fl)
    S3h = (1 - beta) * hL + beta * hV
    S3 = stream("S3 Heater outlet (two-phase)", "VL", Tfl, P_fl, F, z, th, h=S3h)
    S4 = stream("S4 V-101 vapour", "V", Tfl, P_fl, V, y, th, h=hV)
    S5 = stream("S5 V-101 liquid", "L", Tfl, P_fl, L, x, th, h=hL)
    # E-102: total condenser to saturated liquid
    P_c = P_fl - val(case, "condenser", "dP") * BAR
    T6, _ = th.bubble_T(y, P_c)
    S6 = stream("S6 Condensate", "L", T6, P_c, V, y, th)
    streams = [S1, S2, S3, S4, S5, S6]

    Q_E101 = F * (S3h - h2)
    Q_E102 = V * (hV - S6["h"])          # removed

    # ---- balances ----
    comp_close = (F * z - (V * y + L * x)) / (F * z)
    tot_close = (F - V - L) / F
    mass_in = S1["m"]; mass_out = S4["m"] + S5["m"]
    mass_close = (mass_in - mass_out) / mass_in
    # energy, process boundary P-101 + E-101 + V-101:  F h1 + W + Q101 = V hV + L hL  (bookkeeping)
    E_in = S1["H"] + W_shaft + Q_E101
    E_out = S4["H"] + S5["H"]
    e_close = (E_in - E_out) / E_in if E_in else 0.0
    # independent energy check: integrate the heating curve with about 80 flashes (different path, same property model)
    Tcurve, Pcurve, Qcurve, bcurve = heating_curve(th, z, P1, P_fl, T2, Tfl)
    Q_curve = F * Qcurve[-1]
    # overall boundary incl. E-102
    E_in2 = S1["H"] + W_shaft + Q_E101
    E_out2 = S6["H"] + S5["H"] + Q_E102
    balances = {
        "component_closure": comp_close.tolist(), "total_molar_closure": tot_close, "mass_closure": mass_close,
        "energy_closure_flash_train": e_close, "energy_closure_overall": (E_in2 - E_out2) / E_in2,
        "Q_E101_direct": Q_E101, "Q_E101_heating_curve": Q_curve,
        "Q_E101_curve_dev": (Q_curve - Q_E101) / Q_E101,
        "fugacity_residual": fl["fugacity_residual"], "rr_residual": fl["rr_residual"],
    }

    # ---- equipment ----
    rhoV = float(np.dot(y, c.MW)) / srk.mixture(c, Tfl, P_fl, y, "V")["v"]     # SRK vapour density for every model
    rhoL = c.rho_liq_mix(Tfl, x)
    vessel = design.separator(case, V, L, y, x, rhoV, rhoL, c, P_fl)
    heater = design.heater(case, th, z, F, Tcurve, Pcurve, Qcurve, bcurve, Q_E101)
    if not heater["feasible"]:
        raise InputError("E-101 infeasible: steam at %.1f C is not hotter than the flash (%.1f C): VIOLATED"
                         % (heater["Ts"] - 273.15, Tfl - 273.15))
    cond = design.condenser(case, th, y, V, Tfl, P_fl, T6, P_c, Q_E102)
    pump = design.pump(case, F, z, c, th, T0, P0, P1, v0, rho0, W_ideal, W_shaft, W_elec, G)
    eq = {"V101": vessel, "E101": heater, "E102": cond, "P101": pump}
    for k, d in eq.items():
        for wmsg in d.get("warnings", []):
            warnings.append("%s: %s" % (k, wmsg))

    util = economics.utilities(case, heater, cond, pump)
    econ = economics.costs(case, eq, util, F * z[1] * c.MW[1])
    rec = {"ethanol_to_vapour": V * y[1] / (F * z[1]), "water_to_liquid": L * x[2] / (F * z[2]),
           "methanol_to_vapour": V * y[0] / (F * z[0]) if z[0] > 0 else float("nan")}
    det = th.K_detail(x, y, Tfl, P_fl)
    status = "OK" if not [w for w in warnings if "VIOLATED" in w] else "OK with design warnings"
    return {
        "case_name": case.get("case_name", ""), "inputs": case, "model": model, "model_name": MODELS[model],
        "components": c.names,
        "flash": {"T": Tfl, "P": P_fl, "beta": beta, "x": x.tolist(), "y": y.tolist(), "K": fl["K"].tolist(),
                  "T_bubble": fl["outer"].get("T_bubble"), "T_dew": fl["outer"].get("T_dew"),
                  "detail": {k: (np.asarray(v).tolist() if hasattr(v, "__len__") else v) for k, v in det.items()},
                  "rhoV": rhoV, "rhoL": rhoL, "hE_liquid": None},
        "recoveries": rec,
        "streams": streams, "balances": balances,
        "heating_curve": {"T": Tcurve.tolist(), "P": Pcurve.tolist(), "Q": (F * Qcurve).tolist(), "beta": bcurve.tolist()},
        "units": eq, "utilities": util, "economics": econ, "convergence": conv,
        "warnings": warnings, "status": status,
        "duties": {"W_pump_shaft": W_shaft, "W_pump_elec": W_elec, "Q_E101": Q_E101, "Q_E102": Q_E102},
        "feed_bubble_T": Tb0,
    }


def summary(r):
    """Short dict of headline numbers (GUI dashboard, report, sensitivity tables)."""
    f = r["flash"]; d = r["duties"]; e = r["economics"]; u = r["units"]
    return {"T_flash_C": f["T"] - 273.15, "beta": f["beta"], "y_EtOH": f["y"][1], "x_EtOH": f["x"][1],
            "rec_EtOH": r["recoveries"]["ethanol_to_vapour"], "Q_E101_kW": d["Q_E101"] / 1e3, "Q_E102_kW": d["Q_E102"] / 1e3,
            "W_pump_kW": d["W_pump_elec"] / 1e3, "D_V101_m": u["V101"]["D"], "H_V101_m": u["V101"]["H"],
            "A_E101_m2": u["E101"]["A"], "A_E102_m2": u["E102"]["A"], "steam_t_h": r["utilities"]["steam_kg_s"] * 3.6,
            "capex_MINR": e["capex_total_INR"] / 1e6, "opex_MINR_y": e["opex_INR_y"] / 1e6, "TAC_MINR_y": e["TAC_INR_y"] / 1e6,
            "spec_cost_INR_t": e["specific_INR_per_t_EtOH"]}
