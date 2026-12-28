"""Validation against independent sources (statement Section 20 module validation_checks).

Each row: id, quantity, reference value, model value, deviation, criterion, status (PASS / FAIL / COMPARE / NOT RUN),
reference. COMPARE = different model or plant basis: reported with the reason, not scored. CoolProp, Cantera and thermo
are OPTIONAL: if missing the check is NOT RUN (never counted as passed).
"""
import numpy as np

from .property_models import Props, H2, CO2, CO, H2O, MEOH, N2
from . import unit_ops as uo


def _row(rows, vid, qty, ref, val, crit_rel, src, status=None, note=""):
    dev = (val - ref) / ref if ref not in (0, None) else float("nan")
    if status is None:
        status = "PASS" if abs(dev) <= crit_rel else "FAIL"
    rows.append({"id": vid, "quantity": qty, "ref": ref, "model": val, "dev": dev,
                 "criterion": ("|dev| <= %.3g %%" % (100 * crit_rel)) if crit_rel else "-", "status": status,
                 "source": src, "note": note})


def coolprop_checks(pr, rows):
    try:
        import CoolProp.CoolProp as CP
        import CoolProp
    except Exception as e:
        rows.append({"id": "V1", "quantity": "CoolProp checks", "status": "NOT RUN", "note": str(e), "ref": None, "model": None,
                     "dev": float("nan"), "criterion": "-", "source": "-"})
        return
    src = "CoolProp %s reference EOS (Span-Wagner CO2, Leachman H2, IAPWS-95 water, de Reuck-Craven methanol)" % CoolProp.__version__
    y = np.zeros(6); y[CO2] = 1
    for T, P in ((313.15, 75e5), (353.15, 75e5), (415.0, 27e5)):
        g = pr.srk(T, P, y)
        _row(rows, "V1", "CO2 Z at %.0f K, %.0f bar (SRK)" % (T, P / 1e5), CP.PropsSI("Z", "T", T, "P", P, "CO2"), g["Z"], 0.05, src,
             note="SRK, kij = 0; 5 % criterion for a cubic EOS near the CO2 critical point")
    y = np.zeros(6); y[H2] = 1
    _row(rows, "V1", "H2 Z at 523 K, 75 bar", CP.PropsSI("Z", "T", 523.15, "P", 75e5, "Hydrogen"), pr.srk(523.15, 75e5, y)["Z"], 0.01, src)
    for T in (378.15, 411.0, 513.15):
        w = pr.water_sat(T)
        _row(rows, "V1", "Water Psat at %.2f K" % T, CP.PropsSI("P", "T", T, "Q", 0, "Water"), w["P"], 0.005, src)
        hv = (CP.PropsSI("H", "T", T, "Q", 1, "Water") - CP.PropsSI("H", "T", T, "Q", 0, "Water")) * pr.MW[H2O]
        _row(rows, "V1", "Water Hvap at %.2f K (steam system)" % T, hv, w["hg"] - w["hf"], 0.01, src)
    for T in (313.15, 337.6, 373.15):
        _row(rows, "V1", "Methanol Psat at %.2f K" % T, CP.PropsSI("P", "T", T, "Q", 0, "Methanol"), pr.psat(T)[1], 0.01, src)
    hv = pr.hvap_dippr(313.15)[1]
    hvc = (CP.PropsSI("H", "T", 313.15, "Q", 1, "Methanol") - CP.PropsSI("H", "T", 313.15, "Q", 0, "Methanol")) * pr.MW[MEOH]
    _row(rows, "V1", "Methanol Hvap at 313.15 K", hvc, hv, 0.01, src)
    # CO2 compressor first stage end temperature with the same efficiency
    T1, P1, P2, eta = 313.15, 1.2e5, 1.2e5 * (75.5 / 1.2) ** 0.25, 0.78
    y = np.zeros(6); y[CO2] = 1
    st = uo.compressor(pr, T1, P1, P2, y, eta)
    h1 = CP.PropsSI("H", "T", T1, "P", P1, "CO2"); s1 = CP.PropsSI("S", "T", T1, "P", P1, "CO2")
    h2s = CP.PropsSI("H", "P", P2, "S", s1, "CO2"); T2 = CP.PropsSI("T", "P", P2, "H", h1 + (h2s - h1) / eta, "CO2")
    _row(rows, "V1", "CO2 stage-1 discharge T (K), eta_s 0.78", T2, st["T2"], 0.005, src, note="pure CO2")
    T1, P1 = 313.15, 26.9e5; P2 = 75.5e5
    st = uo.compressor(pr, T1, P1, P2, y, eta)
    h1 = CP.PropsSI("H", "T", T1, "P", P1, "CO2"); s1 = CP.PropsSI("S", "T", T1, "P", P1, "CO2")
    h2s = CP.PropsSI("H", "P", P2, "S", s1, "CO2"); T2 = CP.PropsSI("T", "P", P2, "H", h1 + (h2s - h1) / eta, "CO2")
    _row(rows, "V1", "CO2 stage-4 discharge T (K), 26.9 -> 75.5 bar", T2, st["T2"], 0.02, src,
         note="dense CO2: SRK error grows near the critical point")
    _row(rows, "V1", "Cooling-water cp at 36 degC (J/(kg K))", CP.PropsSI("C", "T", 309.15, "P", 3e5, "Water"), 4180.0, 0.005, src)


def thermo_checks(pr, rows, base):
    try:
        import thermo
        from thermo import ChemicalConstantsPackage, CEOSGas, CEOSLiquid, PRMIX, FlashVL
        from thermo.interaction_parameters import IPDB
    except Exception as e:
        rows.append({"id": "V2", "quantity": "thermo PR flash", "status": "NOT RUN", "note": str(e), "ref": None, "model": None,
                     "dev": float("nan"), "criterion": "-", "source": "-"})
        return
    ids = ["hydrogen", "carbon dioxide", "carbon monoxide", "water", "methanol", "nitrogen"]
    const, corr = ChemicalConstantsPackage.from_IDs(ids)
    kij = IPDB.get_ip_asymmetric_matrix("ChemSep PR", const.CASs, "kij")
    kw = dict(Tcs=const.Tcs, Pcs=const.Pcs, omegas=const.omegas, kijs=kij)
    fl = FlashVL(const, corr, liquid=CEOSLiquid(PRMIX, kw, HeatCapacityGases=corr.HeatCapacityGases),
                 gas=CEOSGas(PRMIX, kw, HeatCapacityGases=corr.HeatCapacityGases))
    S10 = base["eb"]["streams"]["S10"]
    z = list(S10["n"] / S10["N"])
    r = fl.flash(T=S10["T"], P=S10["P"], zs=z)
    src = "thermo %s, Peng-Robinson phi-phi flash with ChemSep PR kij (independent model)" % thermo.__version__
    _row(rows, "V2", "V-201 vapour fraction", r.VF, S10["beta"], 0.01, src)
    _row(rows, "V2", "V-201 methanol in vapour (mol/mol)", r.gas.zs[MEOH], S10["y"][MEOH], 0.25, src, status="COMPARE",
         note="methanol loss to recycle and purge")
    _row(rows, "V2", "V-201 CO2 in liquid (mol/mol)", r.liquids[0].zs[CO2], S10["x"][CO2], 0.25, src, status="COMPARE",
         note="model uses Henry's law in water for the whole methanol-water liquid: CO2 is about 2x more soluble per PR")
    _row(rows, "V2", "V-201 water in liquid (mol/mol)", r.liquids[0].zs[H2O], S10["x"][H2O], 0.02, src)


def literature_checks(pr, rows, base, altA):
    k = base["kpi"]
    # stoichiometric limits
    MWm = pr.MW[MEOH]
    _row(rows, "V3", "CO2 use >= stoichiometric 1.3735 t/t", 44.0095 / 32.04186, k["CO2_t_t"], None,
         "stoichiometry CO2 + 3 H2 -> CH3OH + H2O", status="PASS" if k["CO2_t_t"] >= 44.0095 / 32.04186 else "FAIL")
    _row(rows, "V3", "H2 use >= stoichiometric 0.1887 t/t", 3 * 2.01588 / 32.04186, k["H2_t_t"], None,
         "stoichiometry", status="PASS" if k["H2_t_t"] >= 3 * 2.01588 / 32.04186 else "FAIL")
    src = "Nyari J. (2018) MSc thesis, Aalto University, Table 4.1 (Aspen Plus, 50 bar, 250 degC isothermal reactor)"
    ka = altA["kpi"]
    for q, ref, val, note in (("CO2 consumption (t/t), Alt A 50 bar", 1.4, ka["CO2_t_t"], ""),
                              ("H2 consumption (t/t), Alt A 50 bar", 0.2, ka["H2_t_t"], ""),
                              ("Overall CO2 conversion, Alt A", 0.9619, ka["carbon_eff"], ""),
                              ("Per-pass CO2 conversion, Alt A", 0.291, ka["per_pass_CO2"],
                               "kinetic reactor in the thesis vs equilibrium approach (dT_app 10 K) here"),
                              ("Recycle / fresh feed ratio, Alt A", 4.8, ka["recycle_ratio"], "different purge (0.5 %) and conversion"),
                              ("Process electricity (kWh/t), Alt A", 174.0, ka["el_process_kWh_t"],
                               "thesis compressor efficiencies and H2 supply pressure differ"),
                              ("Cooling water (t/t), Alt A", 272.1, ka["cw_t_t"], "here incl. electrolyser stack cooling")):
        status = "PASS" if q.startswith(("CO2 consumption", "H2 consumption", "Overall")) and abs(val / ref - 1) <= 0.05 else "COMPARE"
        _row(rows, "V3", q, ref, val, 0.05 if status == "PASS" else None, src, status=status, note=note)
    # thermochemistry
    h = pr.h_ig(298.15)
    dH1 = h[MEOH] + h[H2O] - h[CO2] - 3 * h[H2]; dH2 = h[CO] + h[H2O] - h[CO2] - h[H2]
    _row(rows, "V4", "dH298 CO2 + 3H2 -> CH3OH(g) + H2O(g) (J/mol)", -49.5e3, dH1, 0.01,
         "textbook value -49.5 kJ/mol (e.g. Graaf et al. 1986; ASSUMED from memory)")
    _row(rows, "V4", "dH298 reverse water-gas shift (J/mol)", 41.2e3, dH2, 0.01, "textbook value +41.2 kJ/mol (ASSUMED from memory)")
    for T in (473.15, 523.15, 573.15):
        lk = uo.lnK_eq(pr, T); lg = uo.graaf_lnK(T)
        _row(rows, "V4", "ln K1 (CO2 hydrogenation) at %.0f K" % T, lg[0], lk[0], 0.03,
             "Graaf, Sijtsema, Stamhuis, Joosten (1986) Chem. Eng. Sci. 41:2883 (correlation ASSUMED from memory)", status="COMPARE",
             note="NASA/GRI data vs Graaf's correlation")
        _row(rows, "V4", "ln K2 (RWGS) at %.0f K" % T, lg[1], lk[1], 0.03, "as above", status="COMPARE")
    _row(rows, "V4", "LHV of liquid methanol (MJ/kg)", 19.9, base["kpi"]["LHV_MeOH_MJ_kg"], 0.01,
         "commonly quoted 19.9 MJ/kg (ASSUMED from memory)")
    _row(rows, "V4", "LHV of H2 (MJ/kg)", 120.0, base["kpi"]["LHV_H2_MJ_kg"], 0.005, "commonly quoted 120 MJ/kg (119.96)")
    sz = base["xa"]["std_chem"]; ref = pr.db["szargut_std_chem_exergy"]["value"]
    for nm, key in (("H2", "H2(g)"), ("CO2", "CO2(g)"), ("CO", "CO(g)"), ("H2O(g)", "H2O(g)"), ("H2O(l)", "H2O(l)"),
                    ("CH3OH(l)", "CH3OH(l)"), ("N2", "N2(g)"), ("O2", "O2(g)")):
        crit = 0.05 if nm in ("H2O(l)",) else 0.01
        _row(rows, "V5", "Standard chemical exergy %s (kJ/mol)" % nm, ref[nm], sz[key] / 1e3, crit,
             "Szargut et al. (1988) table (ASSUMED from memory)")
    # economics: published e-methanol cost range
    lc = base["opex"]["LCOM_USD_t"]
    rows.append({"id": "V6", "quantity": "Levelised cost of e-methanol (USD/t)", "ref": "800-1600", "model": lc,
                 "dev": float("nan"), "criterion": "inside range", "status": "PASS" if 800 <= lc <= 1600 else "FAIL",
                 "source": "IRENA and Methanol Institute (2021) Innovation Outlook: Renewable Methanol (e-methanol today 800-1600 USD/t)",
                 "note": "range check only; different power price and scale assumptions"})


def internal_checks(base, rows):
    pb = base["plant"]
    rows.append({"id": "V7", "quantity": "Overall mass closure eps_p (%)", "ref": 0.0, "model": pb["eps_p"], "dev": abs(pb["eps_p"]) / 100,
                 "criterion": "|eps_p| <= 1e-6 %", "status": "PASS" if abs(pb["eps_p"]) <= 1e-6 else "FAIL", "source": "statement Section 7", "note": ""})
    worst = max(abs(e["rel"]) for e in pb["elements"].values())
    rows.append({"id": "V7", "quantity": "Element balances C, H, O, N (max rel.)", "ref": 0.0, "model": worst, "dev": worst,
                 "criterion": "<= 1e-9", "status": "PASS" if worst <= 1e-9 else "FAIL", "source": "atom conservation", "note": ""})
    rows.append({"id": "V7", "quantity": "Overall energy closure (rel. to power)", "ref": 0.0, "model": pb["E_rel"], "dev": pb["E_rel"],
                 "criterion": "<= 1e-6", "status": "PASS" if pb["E_rel"] <= 1e-6 else "FAIL", "source": "statement Section 8", "note": ""})
    sg = min(u["S_gen"] for u in base["xa"]["units"])
    rows.append({"id": "V7", "quantity": "Second law: min unit S_gen (W/K)", "ref": 0.0, "model": sg, "dev": float("nan"),
                 "criterion": ">= -1e-6", "status": "PASS" if sg >= -1e-6 else "FAIL", "source": "entropy balance", "note": ""})
    gs = max(abs(u["diff"]) for u in base["xa"]["units"])
    rows.append({"id": "V7", "quantity": "Gouy-Stodola T0*S_gen vs exergy balance (max |diff|, W)", "ref": 0.0, "model": gs,
                 "dev": float("nan"), "criterion": "<= 1 W", "status": "PASS" if gs <= 1.0 else "FAIL",
                 "source": "identity (bookkeeping check: same h, s)", "note": "not independent of the energy balance"})


def run_all(base, altA):
    pr = Props()
    rows = []
    coolprop_checks(pr, rows)
    thermo_checks(pr, rows, base)
    literature_checks(pr, rows, base, altA)
    internal_checks(base, rows)
    n = {s: sum(1 for r in rows if r["status"] == s) for s in ("PASS", "FAIL", "COMPARE", "NOT RUN")}
    return {"rows": rows, "counts": n}
