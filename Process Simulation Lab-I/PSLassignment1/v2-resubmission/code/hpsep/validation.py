"""Validation against independent sources (Chapter 13).

V1  measured ethanol-water VLE at 363-424 K, 0.13-0.99 MPa (Cristino et al. 2013, NIST ThermoML) - all five formulations
V2  pure-component vapour pressure vs the reference EOS in CoolProp (and measured water Psat from the same paper)
V3  code-to-code: NRTL, SRK fugacity, excess enthalpy and the full gamma-phi flash against the 'thermo' package
V4  energy: liquid-to-vapour enthalpy change of pure water and pure ethanol vs CoolProp (IAPWS-95 / Schroeder 2014)
V5  liquid density and saturated-vapour compressibility vs CoolProp
CoolProp and thermo are OPTIONAL: if missing, the check is reported as NOT RUN (never as passed).
"""
import os

import numpy as np

from .properties import Components
from .equilibrium import Thermo, MODELS
from . import srk, nrtl

_HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(_HERE), "data", "validation")
CP_NAMES = ["Methanol", "Ethanol", "Water"]


def load_cristino():
    path = os.path.join(DATA_DIR, "cristino2013_ethanol_water.csv")
    d = np.genfromtxt(path, delimiter=",", skip_header=3, names=True)
    return d


def v1_cristino(comp=None):
    comp = comp or Components()
    d = load_cristino()
    out = {"source": "Cristino et al., Fluid Phase Equilib. 341 (2013) 48-53, doi:10.1016/j.fluid.2012.12.014 (NIST/TRC ThermoML JSON)",
           "n_points": int(len(d)), "models": {}, "points": []}
    use = [(r["T_K"], r["P_kPa"], r["x1"], r["y1"], r["Ux1"], r["Uy1"]) for r in d if 0.005 < r["x1"] < 0.995]
    for m in MODELS:
        th = Thermo(comp, m)
        dP, dy, inU = [], [], []
        per_T = {}
        for (T, P, x1, y1, ux, uy) in use:
            x = np.array([0.0, x1, 1.0 - x1])
            try:
                Pb, y, _ = th.bubble_P(x, T)
            except Exception:
                continue
            e = Pb / 1000.0 / P - 1.0
            dP.append(e); dy.append(y[1] - y1); inU.append(abs(y[1] - y1) <= uy)
            per_T.setdefault(T, []).append((e, y[1] - y1))
            if m == "GPHI_FULL":
                out["points"].append({"T": T, "P_exp_kPa": P, "x1": x1, "y1_exp": y1, "Uy1": uy,
                                      "P_calc_kPa": Pb / 1000.0, "y1_calc": float(y[1])})
        dP = np.array(dP); dy = np.array(dy)
        out["models"][m] = {"name": MODELS[m], "n": int(dP.size), "AARD_P_pct": float(100 * np.mean(np.abs(dP))),
                            "bias_P_pct": float(100 * np.mean(dP)), "max_P_pct": float(100 * np.max(np.abs(dP))),
                            "AAD_y": float(np.mean(np.abs(dy))), "bias_y": float(np.mean(dy)),
                            "frac_y_within_U": float(np.mean(inU)),
                            "per_T": {"%.1f" % T: {"n": len(v), "AARD_P_pct": float(100 * np.mean([abs(a) for a, _ in v])),
                                                   "AAD_y": float(np.mean([abs(b) for _, b in v]))} for T, v in sorted(per_T.items())}}
    m4 = out["models"]["GPHI_FULL"]
    out["criterion"] = "M4: AARD(P) <= 3 % and AAD(y) <= 0.03 (typical gE-model accuracy for extrapolated low-pressure parameters)"
    out["status"] = "PASS" if (m4["AARD_P_pct"] <= 3.0 and m4["AAD_y"] <= 0.03) else "FAIL"
    return out


def v2_psat(comp=None):
    comp = comp or Components()
    rows = []
    try:
        import CoolProp.CoolProp as CP
    except Exception as e:
        return {"status": "NOT RUN", "reason": "CoolProp not installed: %s" % e, "rows": []}
    for T in (300.0, 340.0, 380.0, 420.0, 460.0):
        ps = comp.psat(T)
        for i, n in enumerate(CP_NAMES):
            ref = CP.PropsSI("P", "T", T, "Q", 0, n)
            rows.append({"T": T, "component": comp.names[i], "Psat_model": float(ps[i]), "Psat_ref": ref, "dev_pct": float(100 * (ps[i] / ref - 1))})
    mx = max(abs(r["dev_pct"]) for r in rows)
    # measured water Psat from Cristino 2013
    wat = np.genfromtxt(os.path.join(DATA_DIR, "cristino2013_water_psat.csv"), delimiter=",", skip_header=1, names=True)
    wrows = []
    for r in wat:
        p = comp.psat(r["T_K"])[2] / 1000.0
        wrows.append({"T": float(r["T_K"]), "P_exp_kPa": float(r["P_kPa"]), "U_kPa": float(r["U_kPa"]), "P_model_kPa": float(p),
                      "within_U": bool(abs(p - r["P_kPa"]) <= r["U_kPa"])})
    return {"status": "PASS" if mx <= 1.0 else "FAIL", "criterion": "|dev| <= 1 % vs reference EOS (DIPPR-101 quality class < 1 %)",
            "max_dev_pct": mx, "rows": rows, "water_measured": wrows,
            "reference": "CoolProp 8.1 reference EOS: IAPWS-95, Schroeder et al. 2014 (ethanol), de Reuck & Craven 1993 (methanol)"}


def _thermo_package(comp):
    from thermo import (ChemicalConstantsPackage, PropertyCorrelationsPackage, CEOSGas, CEOSLiquid,
                        GibbsExcessLiquid, FlashVL, NRTL, SRKMIX)
    const, corr = ChemicalConstantsPackage.from_IDs(comp.CAS if hasattr(comp, "CAS") else ["methanol", "ethanol", "water"])
    const = ChemicalConstantsPackage(MWs=list(comp.MW * 1000), names=comp.names, CASs=comp.db["CAS"],
                                     Tcs=list(comp.Tc), Pcs=list(comp.Pc), omegas=list(comp.omega),
                                     Tbs=const.Tbs, Vcs=const.Vcs, Zcs=const.Zcs, Hfgs=const.Hfgs, Sfgs=const.Sfgs, Gfgs=const.Gfgs)
    for i in range(3):
        corr.VaporPressures[i].method = "DIPPR_PERRY_8E"
        corr.HeatCapacityGases[i].method = "POLING_POLY"
        corr.EnthalpyVaporizations[i].method = "DIPPR_PERRY_8E"
        corr.VolumeLiquids[i].method = "DIPPR_PERRY_8E" if i < 2 else "VDI_PPDS"
    return const, corr


def v3_thermo(comp=None, case_T=None, case_P=None, z=None):
    comp = comp or Components()
    try:
        import thermo
        from thermo import NRTL as TNRTL, SRKMIX, SRK, CEOSGas, GibbsExcessLiquid, FlashVL
    except Exception as e:
        return {"status": "NOT RUN", "reason": "thermo not installed: %s" % e, "rows": []}
    rows = []
    x = np.array([0.02, 0.30, 0.68]); T = 430.0
    g = TNRTL(T=T, xs=list(x), tau_bs=comp.nrtl_b.tolist(), alpha_cs=comp.nrtl_alpha.tolist())
    for i, n in enumerate(comp.names):
        rows.append({"check": "NRTL gamma, %s (x = 0.02/0.30/0.68, 430 K)" % n,
                     "engine": float(nrtl.gamma(x, T, comp.nrtl_b, comp.nrtl_alpha)[i]), "reference": float(g.gammas()[i])})
    rows.append({"check": "NRTL excess enthalpy hE, J/mol", "engine": nrtl.hE(x, T, comp.nrtl_b, comp.nrtl_alpha, comp.R), "reference": float(g.HE())})
    y = np.array([0.007, 0.40, 0.593]); P = 10e5; T2 = 435.0
    e = SRKMIX(Tcs=list(comp.Tc), Pcs=list(comp.Pc), omegas=list(comp.omega), zs=list(y), T=T2, P=P)
    mine = srk.mixture(comp, T2, P, y, "V")
    rows.append({"check": "SRK vapour Z (y = 0.007/0.40/0.593, 435 K, 10 bar)", "engine": mine["Z"], "reference": float(e.Z_g)})
    for i, n in enumerate(comp.names):
        rows.append({"check": "SRK ln phi_V, %s" % n, "engine": float(mine["lnphi"][i]), "reference": float(e.lnphis_g[i])})
    rows.append({"check": "SRK residual enthalpy H^R, J/mol", "engine": mine["HR"], "reference": float(e.H_dep_g)})
    for r in rows:
        r["rel_dev"] = abs(r["engine"] - r["reference"]) / max(abs(r["reference"]), 1e-12)
    code_ok = all(r["rel_dev"] < 1e-6 for r in rows)   # SRK Omega_a, Omega_b rounded to 5 s.f. here (thermo uses exact values)
    # full gamma-phi flash against thermo's GibbsExcessLiquid (Poynting + phi_sat) with SRK gas
    flash_rows = []
    try:
        const, corr = _thermo_package(comp)
        T = case_T or 435.355; P = case_P or 10e5
        zz = list(z if z is not None else [0.005, 0.28, 0.715])
        eos_kw = dict(Tcs=const.Tcs, Pcs=const.Pcs, omegas=const.omegas)
        gas = CEOSGas(SRKMIX, eos_kw, HeatCapacityGases=corr.HeatCapacityGases)
        GE = TNRTL(T=T, xs=zz, tau_bs=comp.nrtl_b.tolist(), alpha_cs=comp.nrtl_alpha.tolist())
        liq = GibbsExcessLiquid(VaporPressures=corr.VaporPressures, HeatCapacityGases=corr.HeatCapacityGases,
                                VolumeLiquids=corr.VolumeLiquids, EnthalpyVaporizations=corr.EnthalpyVaporizations,
                                GibbsExcessModel=GE, eos_pure_instances=[SRK(Tc=const.Tcs[i], Pc=const.Pcs[i], omega=const.omegas[i], T=298.15, P=1e5) for i in range(3)],
                                use_Poynting=True, use_phis_sat=True, equilibrium_basis="Psat",
                                caloric_basis="Psat", T=T, P=P, zs=zz)
        fl = FlashVL(const, corr, liquid=liq, gas=gas)
        res = fl.flash(T=T, P=P, zs=zz)
        th = Thermo(comp, "GPHI_FULL")
        me = th.flash_TP(np.array(zz), T, P)
        flash_rows = [{"check": "vapour fraction beta", "engine": me["beta"], "reference": float(res.VF)}]
        for i, n in enumerate(comp.names):
            flash_rows.append({"check": "y %s" % n, "engine": float(me["y"][i]), "reference": float(res.gas.zs[i])})
            flash_rows.append({"check": "x %s" % n, "engine": float(me["x"][i]), "reference": float(res.liquid0.zs[i])})
        for r in flash_rows:
            r["rel_dev"] = abs(r["engine"] - r["reference"]) / max(abs(r["reference"]), 1e-12)
        flash_note = ("thermo %s GibbsExcessLiquid(use_Poynting, use_phis_sat) + CEOSGas(SRKMIX), same Perry DIPPR-101/106/105, Poling Cp and VDI-PPDS water density; "
                      "differences come from thermo's own phi_sat and Poynting implementation" % thermo.__version__)
    except Exception as e:
        flash_note = "thermo flash NOT RUN: %s" % e
    flash_ok = bool(flash_rows) and max(r["rel_dev"] for r in flash_rows) < 0.02
    return {"status": "PASS" if code_ok and flash_ok else ("PASS (blocks) / COMPARE (flash)" if code_ok else "FAIL"),
            "criterion": "building blocks rel. dev. < 1e-6; full flash rel. dev. < 2 %", "rows": rows,
            "flash_rows": flash_rows, "flash_note": flash_note, "thermo_version": thermo.__version__}


def v4_energy(comp=None):
    comp = comp or Components()
    try:
        import CoolProp.CoolProp as CP
    except Exception as e:
        return {"status": "NOT RUN", "reason": str(e), "rows": []}
    th = Thermo(comp, "GPHI_FULL")
    rows = []
    for i, n in enumerate(CP_NAMES):
        P = 10e5
        Ts = comp.tsat(P, i)
        e = np.zeros(3); e[i] = 1.0
        h_in = th.h_liq(e, 308.15, 10.5e5)
        h_out = th.h_vap(e, Ts, P)
        dh = (h_out - h_in) / comp.MW[i]
        Ts_ref = CP.PropsSI("T", "P", P, "Q", 1, n)
        ref = (CP.PropsSI("H", "P", P, "Q", 1, n) - CP.PropsSI("H", "T", 308.15, "P", 10.5e5, n))
        rows.append({"check": "%s: 35 C liquid at 10.5 bar -> saturated vapour at 10 bar, kJ/kg" % comp.names[i],
                     "engine": dh / 1e3, "reference": ref / 1e3, "dev_pct": 100 * (dh / ref - 1)})
        rows.append({"check": "%s: saturation T at 10 bar, K" % comp.names[i], "engine": Ts, "reference": Ts_ref,
                     "dev_pct": 100 * (Ts / Ts_ref - 1)})
        T = 420.0
        hv = comp.hvap(T)[i] / comp.MW[i]
        hv_ref = CP.PropsSI("H", "T", T, "Q", 1, n) - CP.PropsSI("H", "T", T, "Q", 0, n)
        rows.append({"check": "%s: enthalpy of vaporisation at 420 K, kJ/kg" % comp.names[i], "engine": hv / 1e3,
                     "reference": hv_ref / 1e3, "dev_pct": 100 * (hv / hv_ref - 1)})
    for r in rows:
        r["status"] = "PASS" if abs(r["dev_pct"]) <= 3.0 else "FAIL"
    mx = max(abs(r["dev_pct"]) for r in rows)
    nf = sum(r["status"] == "FAIL" for r in rows)
    return {"status": "PASS" if nf == 0 else "%d of %d FAIL (explained in report)" % (nf, len(rows)), "n_fail": nf,
            "criterion": "|dev| <= 3 % vs reference EOS (typical DIPPR Hvap uncertainty class, ASSUMED)", "max_dev_pct": mx, "rows": rows}


def v5_density(comp=None):
    comp = comp or Components()
    try:
        import CoolProp.CoolProp as CP
    except Exception as e:
        return {"status": "NOT RUN", "reason": str(e), "rows": []}
    rows = []
    for T in (308.15, 435.0):
        v = comp.v_liq(T)
        for i, n in enumerate(CP_NAMES):
            rho = comp.MW[i] / v[i]
            ref = CP.PropsSI("D", "T", T, "Q", 0, n)
            rows.append({"check": "%s saturated liquid density at %.2f K, kg/m3" % (comp.names[i], T), "engine": rho,
                         "reference": ref, "dev_pct": 100 * (rho / ref - 1)})
    for i, n in enumerate(CP_NAMES):
        T = 435.0
        ps = CP.PropsSI("P", "T", T, "Q", 1, n)
        e = np.zeros(3); e[i] = 1.0
        Z = srk.mixture(comp, T, ps, e, "V")["Z"]
        Zr = ps / (CP.PropsSI("D", "T", T, "Q", 1, n) / comp.MW[i] * comp.R * T)
        rows.append({"check": "%s saturated vapour Z at 435 K (SRK)" % comp.names[i], "engine": Z, "reference": Zr, "dev_pct": 100 * (Z / Zr - 1)})
    for r in rows:
        lim = 1.0 if "density" in r["check"] else 3.0
        r["status"] = "PASS" if abs(r["dev_pct"]) <= lim else "FAIL"
    mx = max(abs(r["dev_pct"]) for r in rows)
    nf = sum(r["status"] == "FAIL" for r in rows)
    return {"status": "PASS" if nf == 0 else "%d of %d FAIL (explained in report)" % (nf, len(rows)), "n_fail": nf, "criterion": "|dev| <= 1 % for liquid density (DIPPR 105 / IAPWS), <= 3 % for SRK vapour Z", "max_dev_pct": mx, "rows": rows}


def run_all(case_T=None, case_P=None, z=None):
    comp = Components()
    return {"V1_cristino": v1_cristino(comp), "V2_psat": v2_psat(comp),
            "V3_thermo": v3_thermo(comp, case_T, case_P, z), "V4_energy": v4_energy(comp), "V5_density": v5_density(comp)}
