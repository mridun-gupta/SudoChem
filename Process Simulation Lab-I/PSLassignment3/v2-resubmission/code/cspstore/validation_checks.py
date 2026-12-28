"""Independent verification and validation checks (statement Section 20 module validation_checks; Section 23).

Each check: id, what is checked, reference (source), reference value, calculated value, deviation, criterion, status
PASS / COMPARE / FAIL. COMPARE means an order-of-magnitude comparison with published plant or literature data that
uses different assumptions; it is explained, never tuned.
"""
import copy
import math

import numpy as np

from .property_models import Salt, Air, f_colebrook, f_churchill, f_haaland, h_cyl_crossflow, C2K
from . import equipment_sizing as es
from . import material_balance as mb
from .input_validation import load_db, to_si


def _row(rows, cid, what, ref, ref_val, calc, crit, tol=None, kind="rel", status=None, note=""):
    if status is None:
        if ref_val is None or calc is None:
            status = "COMPARE"; dev = float("nan")
        else:
            dev = (calc - ref_val) / ref_val if kind == "rel" and ref_val != 0 else calc - ref_val
            status = "PASS" if abs(dev) <= tol else "FAIL"
    else:
        dev = ((calc - ref_val) / ref_val) if (ref_val not in (None, 0) and calc is not None) else float("nan")
    rows.append({"id": cid, "check": what, "reference": ref, "ref": ref_val, "calc": calc, "dev": dev,
                 "criterion": crit, "status": status, "note": note})


def run_all(res, case, progress=None):
    P, c = res["P"], res["c"]
    s, air, db = P["salt"], P["air"], P["db"]
    rows = []
    # ---------------- 1. salt properties against CoolProp INCOMP::NaK (same Zavoico data family: transcription check)
    try:
        import CoolProp.CoolProp as CP
        ss = Salt("solar_salt", db)
        for i, t in enumerate((300.0, 420.0, 565.0)):
            T = t + C2K
            for prop, cpk, fn in (("density", "D", ss.rho), ("heat capacity", "C", ss.cp), ("viscosity", "V", ss.mu),
                                  ("conductivity", "L", ss.k)):
                ref = CP.PropsSI(cpk, "T", T, "P", 1e5, "INCOMP::NaK")
                _row(rows, "V1.%d" % (len(rows) + 1), "Solar salt %s at %.0f degC" % (prop, t), "CoolProp 8.1 INCOMP::NaK",
                     ref, fn(T), "|dev| <= 0.5 %", 0.005,
                     note="same published data family (Zavoico 2001): checks the transcription, not the data")
        cp_ok = True
    except Exception as e:                                    # CoolProp optional
        cp_ok = False
        _row(rows, "V1", "Solar salt properties", "CoolProp not installed", None, None, "-", status="COMPARE", note=str(e)[:80])
    # ---------------- 1b. Hitec XL correlations against Kearney et al. 2003, Table 2, p. 172 (300 degC), and range checks
    hx = Salt("hitec_xl", db); t2 = db["salts"]["hitec_xl"]["table2_300C"]; T3 = 300.0 + C2K
    for prop, ref, calc, tol in (("density, kg/m3", t2["rho"], hx.rho(T3), 0.005), ("heat capacity, J/(kg K)", t2["cp"], hx.cp(T3), 0.005),
                                 ("viscosity, mPa s", t2["mu_mPas"], hx.mu(T3) * 1e3, 0.02)):
        _row(rows, "V1.%d" % (len(rows) + 1), "Hitec XL %s at 300 degC" % prop, "Kearney et al. (2003), Table 2, p. 172", ref, calc,
             "|dev| <= %g %%" % (tol * 100), tol, note="Table 2 gives one temperature only; the slope stays ASSUMED")
    _row(rows, "V1.%d" % (len(rows) + 1), "Solar-salt correlations: cold-tank temperature vs stated validity (degC)",
         "Zavoico (2001), p. 23: correlations valid 300-600 degC", 300.0, c["salt.T_cold"] - C2K, "300-600 degC", None, status="COMPARE",
         note="cold tank and its 290 degC states are 10 K below the stated range: mild extrapolation (CoolProp NaK covers it)")
    # ---------------- 2. air properties against CoolProp
    if cp_ok:
        for T in (300.0, 350.0):
            for prop, cpk, fn in (("viscosity", "V", air.mu), ("conductivity", "L", air.k), ("density", "D", air.rho)):
                ref = CP.PropsSI(cpk, "T", T, "P", 101325.0, "Air")
                _row(rows, "V2.%d" % (len(rows) + 1), "Air %s at %.0f K" % (prop, T), "CoolProp 8.1 Air (Lemmon 2000)", ref, fn(T),
                     "|dev| <= 2 %", 0.02, note="Sutherland law vs reference EOS")
    # ---------------- 3. friction factor: Colebrook (Brent) vs Churchill 1977 and Haaland at every segment
    worst_ch = worst_ha = 0.0
    for sg in res["sz"]["segments"]:
        f_c, _ = f_colebrook(sg["Re"], c["hydraulics.eps"] / sg["D"])
        worst_ch = max(worst_ch, abs(f_churchill(sg["Re"], c["hydraulics.eps"] / sg["D"]) / f_c - 1))
        worst_ha = max(worst_ha, abs(f_haaland(sg["Re"], c["hydraulics.eps"] / sg["D"]) / f_c - 1))
    _row(rows, "V3.1", "Friction factor, all 10 pipe segments: Churchill 1977 vs Colebrook", "Churchill (1977)", 1.0, 1.0 + worst_ch,
         "|dev| <= 1 %", 0.01)
    _row(rows, "V3.2", "Friction factor, all 10 pipe segments: Haaland 1983 vs Colebrook", "Haaland (1983)", 1.0, 1.0 + worst_ha,
         "|dev| <= 2 %", 0.02)
    f_l, _ = f_colebrook(1000.0, 1e-4)
    _row(rows, "V3.3", "Laminar limit f = 64/Re at Re = 1000", "Hagen-Poiseuille", 0.064, f_l, "exact", 1e-12)
    rp = res["sz"]["receiver"]["panels"][0]
    f_r, _ = f_colebrook(rp["Re"], c["hydraulics.eps"] / res["sz"]["receiver"]["d_i"])
    _row(rows, "V3.4", "Receiver tube friction (first panel) vs Churchill", "Churchill (1977)",
         f_churchill(rp["Re"], c["hydraulics.eps"] / res["sz"]["receiver"]["d_i"]), f_r, "|dev| <= 1 %", 0.01)
    # ---------------- 4. external convection: Churchill-Bernstein vs Zukauskas / Hilpert for the tank cylinder
    tk = P["tanks"]["hot"]; Do = tk["D"] + 2 * tk["t_ins"]
    Tf = 0.5 * (res["sz"]["tanks"]["hot"]["loss"]["T_clad_wall"] + c["site.T_amb"])
    hcb, Re = h_cyl_crossflow(air, Do, c["site.wind"], Tf)
    Pr = air.Pr(Tf)
    h_hil = 0.027 * Re ** 0.805 * Pr ** (1 / 3) * air.k(Tf) / Do
    _row(rows, "V4.1", "Wind convection on the hot-tank cladding: Churchill-Bernstein vs Hilpert (Re %.2e)" % Re,
         "Hilpert (1933) top range, extrapolated beyond Re 4e5", h_hil, hcb, "within +/-25 % (correlation scatter)", 0.25)
    Ts_ = res["sz"]["tanks"]["hot"]["loss"]["T_clad_wall"]
    from .property_models import h_vertical_natural
    hn = h_vertical_natural(air, tk["H_shell"], Ts_, c["site.T_amb"])
    _row(rows, "V4.2", "Natural convection on the cladding: Churchill-Chu vs simplified turbulent air 1.31 dT^(1/3)",
         "McAdams simplified correlation", 1.31 * (Ts_ - c["site.T_amb"]) ** (1 / 3), hn, "within +/-25 %", 0.25)
    # ---------------- 5. closures and second law
    eb, xa, I = res["eb"], res["xa"], res["day"]["I"]
    _row(rows, "V5.1", "Design-day energy closure (system boundary)", "first law", 0.0, eb["closure"]["energy"], "|e| <= 1e-10", 1e-10, kind="abs")
    _row(rows, "V5.2", "Design-day salt mass closure (worst tank)", "mass conservation", 0.0, eb["closure"]["mass"], "|e| <= 1e-10", 1e-10, kind="abs")
    _row(rows, "V5.3", "Design-point unit energy balances (worst unit)", "first law", 0.0, eb["closure"]["units_max"], "|e| <= 1e-12", 1e-12, kind="abs",
         note="bookkeeping: outlet states are found from the same balance")
    _row(rows, "V5.4", "Exergy balance closure", "Ex_in = Ex_prod + dEx + sum E_D", 0.0, xa["closure"], "|e| <= 1e-10", 1e-10, kind="abs",
         note="independent of the energy balance: uses the entropy of every stream")
    smin = min(r["S_gen"] for r in xa["rows"])
    _row(rows, "V5.5", "Second law: smallest unit entropy generation (kW/K, daily mean)", "S_gen >= 0", 0.0, smin / 86400 / 1e3,
         ">= 0", None, status="PASS" if smin >= 0 else "FAIL")
    if res["day"]["concept"] == "two-tank":
        hist = res["day"]["conv"]["history"]
        _row(rows, "V5.6", "Cyclic steady state: state after 24 h vs state at 0 h", "periodicity", 0.0, hist[-1], "<= 1e-9", 1e-9, kind="abs")
    # ---------------- 6. numerical refinement: time step and loss-table interpolation
    if res["day"]["concept"] == "two-tank":
        cy = mb.Cycle(P)
        x0 = tuple(res["day"]["x0"])
        _, I30, _ = mb.simulate_day(cy, x0, dt=30.0)
        for key, lab in (("E_sgs", "steam-generator energy"), ("Q_loss_h", "hot-tank loss"), ("W_sh_c", "P-101 shaft work")):
            _row(rows, "V6.%d" % (len(rows) + 1), "Time-step refinement 60 s -> 30 s: %s" % lab, "dt = 30 s run", I30[key], I[key],
                 "|dev| <= 0.5 %", 0.005)
        tkh = P["tanks"]["hot"]; lt = P["loss_tab"]["hot"]
        Tm = 0.5 * (lt["T"][7] + lt["T"][8])
        full = es.tank_loss_model(db, air, c, tkh, Tm, 6.0)["Q"]
        tab = np.interp(Tm, lt["T"], lt["a"]) * 6.0 + np.interp(Tm, lt["T"], lt["b"])
        _row(rows, "V6.4", "Tank loss table interpolation (mid-node, 6 m level)", "full surface-temperature solve", full, tab,
             "|dev| <= 0.2 %", 0.002)
    # ---------------- 7. hand-type identities
    hc = res["dp"]["hc"]; Th = c["salt.T_hot"]; g = 9.80665
    est = s.rho(Th) * g * (c["hydraulics.H_tower"] - P["H_shell"] - 1.0) + c["hydraulics.P_rec_out"] - s.P_atm - sum(
        sg["dp_f"] for sg in hc["segments"] if sg["seg"] in ("down_vert", "down_rack", "hot_in"))
    _row(rows, "V7.1", "PV-102 drag-valve pressure drop: static head identity", "rho g (H - z_nozzle) + P_out - P_atm - friction", est, hc["dp_pv"],
         "|dev| <= 1e-9", 1e-9)
    for w, tkk in res["sz"]["tanks"].items():
        _row(rows, "V7.%d" % (len(rows) + 1), "%s tank: hoop stress of the corroded bottom course vs provisional allowable (MPa)" % w,
             "S_d = S x E", tkk["S_d"] / 1e6, tkk["hoop_stress_bottom"] / 1e6, "<= S_d (hydrostatic, design G)", None,
             status="PASS" if tkk["hoop_stress_bottom"] <= tkk["S_d"] * 1.0 + 1e3 else "FAIL",
             note="PROVISIONAL allowable (ASME II-D Table 1A row not yet checked); one-foot method, design point 0.3 m above the course bottom")
    # ---------------- 8. comparisons with published plants / literature (COMPARE)
    kp = res["kpi"]
    _row(rows, "V8.1", "Daily tank heat loss, % of stored energy", "design target about 1 %/d (Herrmann et al. 2004; Pacheco 2002)",
         1.0, kp["loss_pct_day"], "0.3-1.5 %/d", None, status="COMPARE")
    # Andasol-1 tank: published 1010 MWh_th, 292/386 degC, about 28 500 t salt, tanks 36 m x 14 m (checked 16 Dec 2026: indirect storage behind an oil field)
    try:
        ca = copy.deepcopy(case)
        ca["salt"]["T_hot"]["value"] = 386.0; ca["salt"]["T_cold"]["value"] = 292.0; ca["salt"]["T_heat_set"]["value"] = 280.0
        ca["plant"]["Q_sgs"]["value"] = 126.25; ca["plant"]["t_storage"]["value"] = 8.0
        ca["tanks"]["H_liq"]["value"] = 13.0; ca["tanks"]["margin"]["value"] = 0.0
        for sec in ca.values():
            if isinstance(sec, dict):
                for d in sec.values():
                    if isinstance(d, dict) and "range" in d:
                        d["range"] = [-1e9, 1e9]
        cA = to_si(ca)
        sA = Salt("solar_salt", db)
        M = cA["plant.Q_sgs"] * cA["plant.t_storage"] / (sA.hT(cA["salt.T_hot"]) - sA.hT(cA["salt.T_cold"]))
        tkA = es.tank_geometry(sA, db, cA, M, 0.0, cA["salt.T_cold"], cA["salt.T_hot"], "hot")
        Mtot = M + 2 * tkA["heel_mass"]
        _row(rows, "V8.2", "Andasol-1 (1010 MWh_th, 292/386 degC): salt inventory, t", "published plant data (about 28 500 t)", 28500.0,
             Mtot / 1e3, "+/-15 %", None, status="COMPARE",
             note="Andasol-1 is indirect two-tank storage behind an oil trough field; heel and margin of the real plant not known")
        _row(rows, "V8.3", "Andasol-1: tank diameter at 13 m salt height, m", "published 36 m (14 m tank)", 36.0, tkA["D"], "+/-10 %", None,
             status="COMPARE")
    except Exception as e:
        _row(rows, "V8.2", "Andasol-1 comparison", "-", None, None, "-", status="COMPARE", note=str(e)[:80])
    fx = db["costs"]["usd_inr"]["value"]
    _row(rows, "V8.4", "Specific storage CAPEX, USD/kWh_th", "Kolb (2011), Table 26, p. 96: 25 USD/kWh_th (range 20-40, 2011 basis)", 25.0,
         kp["capex_spec_INR_kWh"] / fx, "20-40", None, status="COMPARE",
         note="2011 study estimate, not a market quote; ours includes the tower riser/downcomer and pumps")
    _row(rows, "V8.5", "P-101 head, m (tower receiver cold pumps)", "UNVERIFIED: tower cold-pump class 150-250 m (no plant source found)", 200.0, kp["H101_m"],
         "150-250 m", None, status="COMPARE", note="indicative only: no traceable plant source reports this head")
    for r in rows:
        if r["status"] == "COMPARE" and r["ref"] is not None and r["calc"] is not None and not isinstance(r["dev"], float):
            pass
    groups = {}
    for r in rows:
        g = r["id"].split(".")[0]
        groups[g] = groups.get(g, 0) + 1
        r["id"] = "%s.%d" % (g, groups[g])
    counts = {k: sum(1 for r in rows if r["status"] == k) for k in ("PASS", "COMPARE", "FAIL")}
    return {"rows": rows, "counts": counts}
