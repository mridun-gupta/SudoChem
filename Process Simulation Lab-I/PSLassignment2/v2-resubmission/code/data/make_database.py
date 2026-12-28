"""Build data/property_database.json for ENERGY-008 (run once by the developer; the engine only reads the JSON).

Sources:
  NASA 7-coefficient ideal-gas polynomials: GRI-Mech 3.0 thermodynamic data (Smith et al. 1999), read from Cantera's gri30.yaml.
  Critical constants and acentric factors: reference equations of state as implemented in CoolProp.
  Water and methanol vapour pressure, liquid density and the methanol-water NRTL pair: the CPS-22 database
      (Perry 8th ed. DIPPR-101/105, IAPWS-95 auxiliary equation, ChemSep NRTL via thermo 0.6.1).
  Henry's-law solubility of H2, CO2, CO and N2 in water: Sander (2015) compilation, recommended Hcp(298.15 K) and
      d ln Hcp / d(1/T).
"""
import json
import os

import cantera as ct
import CoolProp
from CoolProp.CoolProp import PropsSI

HERE = os.path.dirname(os.path.abspath(__file__))
L7 = "/home/user/L7/CPS22_NRTL_SRK_HP_Separator/data/property_database.json"

COMP = ["H2", "CO2", "CO", "H2O", "CH3OH", "N2"]
NAMES = ["hydrogen", "carbon dioxide", "carbon monoxide", "water", "methanol", "nitrogen"]
CP_NAMES = ["Hydrogen", "CarbonDioxide", "CarbonMonoxide", "Water", "Methanol", "Nitrogen"]
CAS = ["1333-74-0", "124-38-9", "630-08-0", "7732-18-5", "67-56-1", "7727-37-9"]


def main():
    gas = ct.Solution("gri30.yaml")
    nasa = []
    for s in COMP:
        d = gas.species(s).thermo.input_data
        nasa.append({"Tmin": d["temperature-ranges"][0], "Tmid": d["temperature-ranges"][1], "Tmax": d["temperature-ranges"][2],
                     "low": d["data"][0], "high": d["data"][1]})
    MW = [gas.molecular_weights[gas.species_index(s)] for s in COMP]
    Tc = [PropsSI("Tcrit", f) for f in CP_NAMES]
    Pc = [PropsSI("pcrit", f) for f in CP_NAMES]
    om = [PropsSI("acentric", f) for f in CP_NAMES]
    l7 = json.load(open(L7))
    iM, iW = 0, 2            # L7 order: methanol, ethanol, water
    pick = lambda arr: [arr[iW], arr[iM]]          # our order of condensables: H2O, CH3OH

    db = {
        "_about": "ENERGY-008 green methanol property database. Every block has its source and status. SI units in the engine.",
        "R": {"value": 8.314462618, "unit": "J/(mol K)", "source": "CODATA 2018 / SI 2019 (exact)", "status": "SOURCED"},
        "P_ref": {"value": 100000.0, "unit": "Pa", "source": "NASA polynomial standard state (1 bar)", "status": "SOURCED"},
        "components": COMP, "names": NAMES, "CAS": CAS,
        "MW": {"value": MW, "unit": "g/mol", "source": "IUPAC atomic weights as used by Cantera %s (gri30.yaml)" % ct.__version__,
               "status": "SOURCED"},
        "nasa7": {"value": nasa, "eq": "cp/R = a1 + a2 T + a3 T^2 + a4 T^3 + a5 T^4; h/RT = a1 + a2 T/2 + a3 T^2/3 + a4 T^3/4 + a5 T^4/5 + a6/T; "
                  "s0/R = a1 ln T + a2 T + a3 T^2/2 + a4 T^3/3 + a5 T^4/4 + a7 (h includes the enthalpy of formation at 298.15 K)",
                  "range": "200-3500 K", "source": "GRI-Mech 3.0 thermodynamic data (Smith et al. 1999), file gri30.yaml of Cantera %s"
                  % ct.__version__, "status": "SOURCED"},
        "Tc": {"value": Tc, "unit": "K", "source": "Reference EOS critical points, CoolProp %s" % CoolProp.__version__, "status": "SOURCED"},
        "Pc": {"value": Pc, "unit": "Pa", "source": "as Tc", "status": "SOURCED"},
        "omega": {"value": om, "unit": "-", "source": "Acentric factors of the reference EOS, CoolProp %s" % CoolProp.__version__,
                  "status": "SOURCED"},
        "srk": {"Omega_a": 0.42748, "Omega_b": 0.08664, "m": [0.48, 1.574, -0.176],
                "kij": [[0.0] * 6 for _ in range(6)],
                "source": "Soave, Chem. Eng. Sci. 27 (1972) 1197; kij = 0 (CHOSEN: SRK is used for the gas phase only)",
                "status": "SOURCED / CHOSEN"},
        "condensables": ["H2O", "CH3OH"],
        "psat": {k: pick(l7["psat"][k]) for k in ("C1", "C2", "C3", "C4", "C5", "Tmin", "Tmax")} |
                {"eq": l7["psat"]["eq"], "source": l7["psat"]["source"], "status": "SOURCED"},
        "hvap_dippr": {k: pick(l7["hvap"][k]) for k in ("Tc_corr", "C1", "C2", "C3", "C4")} |
                      {"eq": l7["hvap"]["eq"], "source": l7["hvap"]["source"],
                       "status": "SOURCED (used only as a check of the enthalpy of vaporisation implied by Psat)"},
        "rho_liq": {"methanol": {"C1": l7["rho_liq"]["C1"][iM], "C2": l7["rho_liq"]["C2"][iM], "C3": l7["rho_liq"]["C3"][iM],
                                 "C4": l7["rho_liq"]["C4"][iM]},
                    "water_b": l7["rho_liq"]["water_b"], "water_e": l7["rho_liq"]["water_e"],
                    "water_rho_c": l7["rho_liq"]["water_rho_c"], "water_Tc": l7["rho_liq"]["water_Tc"],
                    "eq": l7["rho_liq"]["eq"], "source": l7["rho_liq"]["source"], "status": "SOURCED"},
        "nrtl": {"b_W_M": l7["nrtl"]["b"][iW][iM], "b_M_W": l7["nrtl"]["b"][iM][iW], "alpha": l7["nrtl"]["alpha"][iM][iW],
                 "eq": "tau_ij = b_ij / T; G_ij = exp(-alpha tau_ij); binary water (W) - methanol (M)",
                 "source": l7["nrtl"]["source"], "status": "SOURCED"},
        "henry_water": {
            "eq": "Hcp(T) = Hcp298 exp[C (1/T - 1/298.15)]  (mol m^-3 Pa^-1); Henry volatility H = c_w / Hcp, c_w = 55 345 mol/m3",
            "Hcp298": {"H2": 7.8e-6, "CO2": 3.3e-4, "CO": 9.7e-6, "N2": 6.4e-6},
            "C": {"H2": 530.0, "CO2": 2400.0, "CO": 1300.0, "N2": 1600.0},
            "c_w": 55345.0,
            "range": "273-353 K (extrapolated outside; used at 313 K)",
            "source": "R. Sander, Atmos. Chem. Phys. 15 (2015) 4399, recommended values; water as solvent for the whole "
                      "methanol-water liquid (CHOSEN, see limitations)",
            "status": "SOURCED (values transcribed from memory of the compilation: UNVERIFIED)"},
    }
    o2 = gas.species("O2").thermo.input_data
    db["nasa7_O2"] = {"value": {"Tmin": o2["temperature-ranges"][0], "Tmid": o2["temperature-ranges"][1],
                                "Tmax": o2["temperature-ranges"][2], "low": o2["data"][0], "high": o2["data"][1]},
                      "MW": gas.molecular_weights[gas.species_index("O2")],
                      "source": "GRI-Mech 3.0 (gri30.yaml), O2: used for the electrolyser by-product and the exergy reference",
                      "status": "SOURCED"}
    db["exergy_reference"] = {
        "T0": 298.15, "P0": 101325.0,
        "p_ref_kPa": {"N2": 75.78, "O2": 20.39, "H2O": 2.2, "CO2": 0.0335},
        "y_ref": {"N2": 75.78 / 101.325, "O2": 20.39 / 101.325, "H2O": 2.2 / 101.325, "CO2": 0.0335 / 101.325},
        "elements": {"H2": {"H": 2}, "CO2": {"C": 1, "O": 2}, "CO": {"C": 1, "O": 1}, "H2O": {"H": 2, "O": 1},
                     "CH3OH": {"C": 1, "H": 4, "O": 1}, "N2": {"N": 2}, "O2": {"O": 2}},
        "source": "Reference atmosphere of Szargut, Morris and Steward (1988), Exergy Analysis of Thermal, Chemical and "
                  "Metallurgical Processes, Hemisphere, conventional standard atmosphere partial pressures (T0 = 298.15 K, P0 = 101.325 kPa)",
        "status": "ASSUMED (from memory, verify against Szargut 1988 / Szargut 2005)"}
    db["szargut_std_chem_exergy"] = {
        "value": {"H2": 236.09, "CO2": 19.87, "CO": 275.10, "H2O(g)": 9.50, "H2O(l)": 0.90, "CH3OH(l)": 718.0,
                  "CH3OH(g)": 722.30, "N2": 0.72, "O2": 3.97}, "unit": "kJ/mol",
        "source": "Szargut et al. (1988), standard chemical exergy table (used only as a validation check)",
        "status": "ASSUMED (from memory, verify against Szargut 1988)"}
    json.dump(db, open(os.path.join(HERE, "property_database.json"), "w"), indent=1)
    print("written", [round(x, 3) for x in Tc], [round(p / 1e5, 2) for p in Pc], [round(o, 4) for o in om])


if __name__ == "__main__":
    main()
