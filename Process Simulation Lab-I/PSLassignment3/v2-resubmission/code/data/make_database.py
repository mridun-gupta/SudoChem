"""Writes data/property_database.json: every constant used by the engine with value, unit, range, source and status.

Status words (statement Section 4 and the solver rules):
  SOURCED  from a named, checkable source (the reference may still be UNVERIFIED online, see the report source register)
  ASSUMED  engineering value with no project source; a typical range is given and the value is varied in the sensitivity study
  CHOSEN   design choice made in this study
Run:  python data/make_database.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def e(value, unit, source, status, rng=None, note=""):
    d = {"value": value, "unit": unit, "source": source, "status": status, "note": note}
    if rng is not None:
        d["range"] = rng
    return d


DB = {
    "_about": "ENERGY-025 CSP thermal storage property and cost database. T in degC inside the salt correlations "
              "(as published); the engine converts to K everywhere else.",
    "constants": {
        "g": e(9.80665, "m/s2", "standard gravity (CGPM 1901)", "SOURCED"),
        "sigma": e(5.670374419e-8, "W/(m2 K4)", "CODATA 2018 Stefan-Boltzmann constant", "SOURCED"),
        "R": e(8.314462618, "J/(mol K)", "CODATA 2018 molar gas constant", "SOURCED"),
        "M_air": e(0.0289647, "kg/mol", "dry air molar mass (ISO 2533)", "SOURCED"),
        "P_atm": e(101325.0, "Pa", "standard atmosphere", "SOURCED"),
        "T0": e(298.15, "K", "dead state for exergy (25 degC, 1 atm)", "CHOSEN"),
    },
    "salts": {
        "solar_salt": {
            "name": "Solar salt 60 wt% NaNO3 / 40 wt% KNO3",
            "rho": e([2090.0, -0.636], "kg/m3, T in degC", "Zavoico 2001, SAND2001-2100, Table 2 (cross-checked with CoolProp INCOMP::NaK)", "SOURCED", [260, 600]),
            "cp": e([1443.0, 0.172], "J/(kg K), T in degC", "Zavoico 2001 (cross-checked with CoolProp INCOMP::NaK)", "SOURCED", [260, 600]),
            "mu": e([22.714, -0.120, 2.281e-4, -1.474e-7], "mPa s, T in degC", "Zavoico 2001 (cross-checked with CoolProp INCOMP::NaK)", "SOURCED", [260, 600]),
            "k": e([0.443, 1.9e-4], "W/(m K), T in degC", "Zavoico 2001 (cross-checked with CoolProp INCOMP::NaK)", "SOURCED", [260, 600]),
            "T_freeze": e(238.0, "degC", "Zavoico 2001 (liquidus; solidus about 221 degC)", "SOURCED", [221, 240]),
            "T_max": e(600.0, "degC", "Zavoico 2001 / Bradshaw: nitrate stability limit in air", "SOURCED", [565, 621]),
            "h_fus": e(110.0e3, "J/kg", "ASSUMED (from memory, verify against Bauer et al. 2013); used only for first-fill melting energy", "ASSUMED", [95e3, 165e3]),
            "cp_solid": e(1350.0, "J/(kg K)", "ASSUMED (from memory); first-fill melting energy only", "ASSUMED", [1100, 1500]),
            "price": e(0.80, "USD/kg", "ASSUMED (delivered, mixed; literature range 0.5-1.3 USD/kg)", "ASSUMED", [0.5, 1.3]),
        },
        "hitec_xl": {
            "name": "Hitec XL 48 wt% Ca(NO3)2 / 7 wt% NaNO3 / 45 wt% KNO3",
            "rho": e([2240.0, -0.8266], "kg/m3, T in degC", "ASSUMED (from memory, verify against Kearney et al. 2003)", "ASSUMED", [150, 500]),
            "cp": e([1536.0, -0.2624, -1.139e-4], "J/(kg K), T in degC", "ASSUMED (from memory, verify against Kearney et al. 2003)", "ASSUMED", [150, 500]),
            "mu_pow": e([1372000.0, -3.364], "mPa s = a T^b, T in degC", "ASSUMED (from memory, verify against Kearney et al. 2003)", "ASSUMED", [150, 500]),
            "k": e([0.519, 0.0], "W/(m K)", "ASSUMED (from memory, verify against Kearney et al. 2003)", "ASSUMED", [150, 500]),
            "T_freeze": e(120.0, "degC", "Kearney et al. 2003 (ASSUMED, from memory)", "ASSUMED", [110, 133]),
            "T_max": e(500.0, "degC", "Kearney et al. 2003 (ASSUMED, from memory)", "ASSUMED", [480, 505]),
            "h_fus": e(80.0e3, "J/kg", "ASSUMED (from memory); first-fill melting energy only", "ASSUMED", [60e3, 110e3]),
            "cp_solid": e(1300.0, "J/(kg K)", "ASSUMED", "ASSUMED", [1100, 1500]),
            "price": e(1.20, "USD/kg", "ASSUMED (Kearney 2003 ratio to solar salt about 1.5-2.4)", "ASSUMED", [0.9, 1.8]),
        },
    },
    "air": {
        "mu_sutherland": e([1.716e-5, 273.15, 110.4], "Pa s, K, K", "White, Viscous Fluid Flow, Sutherland law for air", "SOURCED"),
        "k_sutherland": e([0.0241, 273.15, 194.0], "W/(m K), K, K", "White, Viscous Fluid Flow, Sutherland law for air", "SOURCED"),
        "cp": e(1007.0, "J/(kg K)", "dry air near 300-400 K (Incropera Table A.4: 1007-1014)", "SOURCED", [1005, 1014]),
    },
    "steels": {
        "SS347H": {
            "rho": e(7960.0, "kg/m3", "ASSUMED (typical austenitic stainless)", "ASSUMED", [7900, 8000]),
            "alpha": e(18.6e-6, "1/K", "ASSUMED mean 20-565 degC (typical 347H)", "ASSUMED", [17.5e-6, 19.0e-6]),
            "S_design": e(85.0e6, "Pa", "ASSUMED allowable at 585 degC design (from memory of ASME II-D; verify)", "ASSUMED", [60e6, 110e6]),
            "Y": e(205.0e6, "Pa", "ASSUMED minimum yield at ambient (ASTM A240 347H)", "ASSUMED", [205e6, 205e6]),
            "UTS": e(515.0e6, "Pa", "ASSUMED minimum tensile at ambient (ASTM A240 347H)", "ASSUMED", [515e6, 515e6]),
            "corrosion": e(10.0e-6, "m/y", "ASSUMED corrosion in solar salt at 565 degC (literature 6-20 um/y)", "ASSUMED", [5e-6, 25e-6]),
        },
        "A516_70": {
            "rho": e(7850.0, "kg/m3", "carbon steel", "SOURCED"),
            "alpha": e(13.0e-6, "1/K", "ASSUMED mean 20-290 degC", "ASSUMED", [12e-6, 13.5e-6]),
            "S_design": e(137.0e6, "Pa", "ASSUMED allowable at 310 degC design (from memory of ASME II-D; verify)", "ASSUMED", [120e6, 150e6]),
            "Y": e(260.0e6, "Pa", "ASTM A516 Gr 70 minimum yield", "SOURCED"),
            "UTS": e(485.0e6, "Pa", "ASTM A516 Gr 70 minimum tensile", "SOURCED"),
            "corrosion": e(15.0e-6, "m/y", "ASSUMED corrosion in solar salt at 290 degC", "ASSUMED", [5e-6, 40e-6]),
        },
    },
    "insulation": {
        "mineral_wool_k": e([0.034, 9.0e-5, 3.0e-7], "W/(m K) = a + b Tm + c Tm^2, Tm mean degC", "ASSUMED (typical EN 14303 mineral-wool data, from memory)", "ASSUMED", [0, 650]),
        "ifb_k": e(0.25, "W/(m K)", "ASSUMED insulating firebrick 300-550 degC", "ASSUMED", [0.18, 0.35]),
        "foamglas_k": e(0.065, "W/(m K)", "ASSUMED cellular glass / perlite concrete at 150-300 degC", "ASSUMED", [0.045, 0.09]),
        "concrete_k": e(1.4, "W/(m K)", "ASSUMED structural concrete", "ASSUMED", [1.0, 1.8]),
        "eps_clad": e(0.25, "-", "ASSUMED weathered aluminium cladding emissivity", "ASSUMED", [0.1, 0.4]),
    },
    "filler": {
        "rho": e(2640.0, "kg/m3", "ASSUMED quartzite rock (Pacheco et al. 2002 thermocline test used quartzite + sand)", "ASSUMED", [2600, 2700]),
        "cp": e(1000.0, "J/(kg K)", "ASSUMED mean 290-565 degC", "ASSUMED", [850, 1150]),
        "k": e(2.5, "W/(m K)", "ASSUMED", "ASSUMED", [1.5, 5.0]),
        "porosity": e(0.22, "-", "Pacheco et al. 2002 (quartzite + sand bed), ASSUMED from memory", "ASSUMED", [0.2, 0.4]),
        "d_p": e(0.015, "m", "ASSUMED rock size", "ASSUMED", [0.005, 0.05]),
        "price": e(0.10, "USD/kg", "ASSUMED delivered quartzite and sand", "ASSUMED", [0.05, 0.2]),
    },
    "pipe_schedule": {
        "_note": "ASME B36.10M / B36.19M outside diameters and STD/40S wall thickness (from memory; verify)",
        "NPS_in": [3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 30],
        "OD_mm": [88.9, 114.3, 168.3, 219.1, 273.1, 323.9, 355.6, 406.4, 457.0, 508.0, 610.0, 762.0],
        "wall_mm": [5.49, 6.02, 7.11, 8.18, 9.27, 9.53, 9.53, 9.53, 9.53, 9.53, 9.53, 9.53],
        "status": "SOURCED (ASME B36.10M, values from memory: UNVERIFIED)",
    },
    "fittings_K": {
        "_note": "loss coefficients for turbulent flow (Crane TP-410 order of magnitude; ASSUMED)",
        "elbow90_LR": 0.30, "tee_run": 0.20, "tee_branch": 1.0, "gate_valve": 0.15, "check_valve": 2.0,
        "entrance": 0.50, "exit": 1.0, "strainer": 1.5, "header": 1.5,
        "status": "ASSUMED",
    },
    "costs": {
        "_note": "screening (Class 5) unit rates for India, INR at 2026; all ASSUMED and varied in the sensitivity study",
        "usd_inr": e(88.0, "INR/USD", "ASSUMED 2026 average", "ASSUMED", [80, 95]),
        "tank_ss_rate": e(950.0, "INR/kg", "ASSUMED erected 347H tank steel (plates, fabrication, erection, NDE)", "ASSUMED", [700, 1300]),
        "tank_cs_rate": e(280.0, "INR/kg", "ASSUMED erected A516 tank steel", "ASSUMED", [200, 400]),
        "insul_rate": e(18000.0, "INR/m3", "ASSUMED installed mineral wool + cladding", "ASSUMED", [12000, 28000]),
        "foundation_rate": e(95000.0, "INR/m2", "ASSUMED insulated, air-cooled tank foundation (concrete, foamglas, IFB, cooling ducts)", "ASSUMED", [60000, 140000]),
        "pump_ref": e(110.0e6, "INR", "ASSUMED vertical long-shaft molten-salt pump of 1000 kW incl. motor and VFD", "ASSUMED", [70e6, 160e6]),
        "pump_exp": e(0.6, "-", "six-tenths rule", "ASSUMED", [0.5, 0.7]),
        "pipe_ss_rate": e(30000.0, "INR/(inch m)", "ASSUMED installed 347H pipe incl. supports, insulation, heat tracing", "ASSUMED", [20000, 45000]),
        "pipe_cs_rate": e(14000.0, "INR/(inch m)", "ASSUMED installed A106/A335 pipe incl. supports, insulation, heat tracing", "ASSUMED", [9000, 22000]),
        "heater_rate": e(9000.0, "INR/kW", "ASSUMED immersion heaters incl. thyristor panel", "ASSUMED", [6000, 15000]),
        "hrt_rate": e(60000.0, "INR/kW", "ASSUMED hydraulic recovery turbine incl. generator (improvement option only)", "ASSUMED", [40000, 100000]),
    },
}


# ---------------------------------------------------------------- reference review of 16 Dec 2026
# Abhi checked the source documents; each entry below replaces the earlier from-memory text or value.
REVIEW_2026_12_16 = {'salts/solar_salt': {'rho': {'value': [2090.0, -0.636],
                              'unit': 'kg/m3, T in degC',
                              'source': 'Zavoico 2001, SAND2001-2100, printed p. 23, Sect. 1.6.3 (valid 300-600 degC; checked against the PDF 16 Dec '
                                        '2026; cross-checked with CoolProp INCOMP::NaK)',
                              'status': 'SOURCED',
                              'note': '',
                              'range': [260, 600]},
                      'cp': {'value': [1443.0, 0.172],
                             'unit': 'J/(kg K), T in degC',
                             'source': 'Zavoico 2001, SAND2001-2100, printed p. 23, Sect. 1.6.3 (valid 300-600 degC; checked against the PDF 16 Dec '
                                       '2026; cross-checked with CoolProp INCOMP::NaK)',
                             'status': 'SOURCED',
                             'note': '',
                             'range': [260, 600]},
                      'mu': {'value': [22.714, -0.12, 0.0002281, -1.474e-07],
                             'unit': 'mPa s, T in degC',
                             'source': 'Zavoico 2001, SAND2001-2100, printed p. 23, Sect. 1.6.3 (valid 300-600 degC; checked against the PDF 16 Dec '
                                       '2026; cross-checked with CoolProp INCOMP::NaK)',
                             'status': 'SOURCED',
                             'note': '',
                             'range': [260, 600]},
                      'k': {'value': [0.443, 0.00019],
                            'unit': 'W/(m K), T in degC',
                            'source': 'Zavoico 2001, SAND2001-2100, printed p. 23, Sect. 1.6.3 (valid 300-600 degC; checked against the PDF 16 Dec '
                                      '2026; cross-checked with CoolProp INCOMP::NaK)',
                            'status': 'SOURCED',
                            'note': '',
                            'range': [260, 600]},
                      'T_freeze': {'value': 238.0,
                                   'unit': 'degC',
                                   'source': 'Zavoico 2001, printed p. 21, Sect. 1.6.1.2: crystallisation starts at about 238 degC (used as the '
                                             'freeze-protection limit)',
                                   'status': 'SOURCED',
                                   'note': '',
                                   'range': [221, 240]},
                      'T_solid': {'value': 221.0,
                                  'unit': 'degC',
                                  'source': 'Zavoico 2001, printed p. 21, Sect. 1.6.1.2: solidifies at about 221 degC (Kearney et al. 2003 give 220 '
                                            'degC)',
                                  'status': 'SOURCED'}},
 'salts/hitec_xl': {'rho': {'value': [2240.0, -0.8266],
                            'unit': 'kg/m3, T in degC',
                            'source': 'correlation ASSUMED (form from memory); reproduces Kearney et al. 2003, Table 2, p. 172 at 300 degC (1992 '
                                      'kg/m3, 1447 J/kg K, 6.37 cP) - checked in validation V1.13-V1.15',
                            'status': 'ASSUMED',
                            'note': '',
                            'range': [150, 500]},
                    'cp': {'value': [1536.0, -0.2624, -0.0001139],
                           'unit': 'J/(kg K), T in degC',
                           'source': 'correlation ASSUMED (form from memory); reproduces Kearney et al. 2003, Table 2, p. 172 at 300 degC (1992 '
                                     'kg/m3, 1447 J/kg K, 6.37 cP) - checked in validation V1.13-V1.15',
                           'status': 'ASSUMED',
                           'note': '',
                           'range': [150, 500]},
                    'mu_pow': {'value': [1372000.0, -3.364],
                               'unit': 'Pa s = a T^b, T in degC',
                               'source': 'correlation ASSUMED (form from memory); reproduces Kearney et al. 2003, Table 2, p. 172 at 300 degC (1992 '
                                         'kg/m3, 1447 J/kg K, 6.37 cP) - checked in validation V1.13-V1.15',
                               'status': 'ASSUMED',
                               'note': 'unit corrected 16 Dec 2026: the fit gives Pa s (6.37e-3 Pa s at 300 degC); it was read as mPa s before',
                               'range': [150, 500]},
                    'k': {'value': [0.519, 0.0],
                          'unit': 'W/(m K)',
                          'source': 'ASSUMED (not given in Kearney et al. 2003 Table 2; no traceable source)',
                          'status': 'ASSUMED',
                          'note': '',
                          'range': [150, 500]},
                    'T_freeze': {'value': 120.0,
                                 'unit': 'degC',
                                 'source': 'Kearney et al. 2003, Table 2, p. 172',
                                 'status': 'SOURCED',
                                 'note': '',
                                 'range': [110, 133]},
                    'T_max': {'value': 500.0,
                              'unit': 'degC',
                              'source': 'Kearney et al. 2003, Table 2, p. 172 (upper temperature)',
                              'status': 'SOURCED',
                              'note': '',
                              'range': [480, 505]},
                    'table2_300C': {'rho': 1992.0,
                                    'cp': 1447.0,
                                    'mu_mPas': 6.37,
                                    'source': 'Kearney et al. 2003, J. Sol. Energy Eng. 125, Table 2, p. 172'}},
 'steels/SS347H': {'S_design': {'value': 85000000.0,
                                'unit': 'Pa',
                                'source': 'PROVISIONAL: value from memory; ASME II-D (2023) Table 1A row and notes NOT yet checked (extract reviewed '
                                          '16 Dec 2026 did not contain the row)',
                                'status': 'PROVISIONAL',
                                'note': '',
                                'range': [60000000.0, 110000000.0]}},
 'steels/A516_70': {'S_design': {'value': 137000000.0,
                                 'unit': 'Pa',
                                 'source': 'PROVISIONAL: value from memory; ASME II-D (2023) Table 1A row and notes NOT yet checked (extract '
                                           'reviewed 16 Dec 2026 did not contain the row)',
                                 'status': 'PROVISIONAL',
                                 'note': '',
                                 'range': [120000000.0, 150000000.0]}},
 'pipe_schedule': {'_note': 'ASME B36.10M / B36.19M outside diameters and STD wall; NPS 12 (323.9 x 9.53 mm) and NPS 20 (508.0 x 9.53 mm) confirmed '
                            '16 Dec 2026; other sizes from memory',
                   'status': 'SOURCED (ASME B36.10M; NPS 12 and 20 confirmed, others UNVERIFIED)'}}
FITTINGS_CRANE = {'_note': 'Crane TP-410, Appendix A, pp. A-27 to A-29: K = n f_T with f_T the fully turbulent friction factor of the pipe (Colebrook rough limit, '
          'clean commercial steel); fixed K where Crane gives one',
 'elbow90_LR': {'n_fT': 14.0,
                'source': 'Crane A-29, 90 deg butt-welding elbow / pipe bend r/d = 1.5 (CHOSEN long-radius geometry; please confirm on p. A-29)'},
 'tee_run': {'n_fT': 20.0, 'source': 'Crane A-29, standard tee, flow through run'},
 'tee_branch': {'n_fT': 60.0, 'source': 'Crane A-29, standard tee, flow through branch'},
 'gate_valve': {'n_fT': 8.0, 'source': 'Crane A-27, gate valve, full area (beta = 1)'},
 'check_valve': {'n_fT': 100.0, 'source': 'Crane A-27, swing check valve (conventional)'},
 'entrance': {'K': 0.5, 'source': 'Crane A-29, flush sharp-edged entrance'},
 'exit': {'K': 1.0, 'source': 'Crane A-29, pipe exit'},
 'strainer': {'K': 1.5, 'source': 'ASSUMED: manufacturer data needed (Crane foot-valve strainers do not apply)'},
 'header': {'K': 1.5, 'source': 'ASSUMED'},
 'status': 'SOURCED (Crane TP-410 relationships); strainer and header ASSUMED'}


def apply_review(db):
    for path, entries in REVIEW_2026_12_16.items():
        node = db
        for p in path.split("/"):
            node = node[p]
        node.update(entries)
    db["fittings_K"] = FITTINGS_CRANE
    return db


apply_review(DB)

if __name__ == "__main__":
    with open(os.path.join(HERE, "property_database.json"), "w", encoding="utf-8") as f:
        json.dump(DB, f, indent=1, ensure_ascii=False)
    print("wrote property_database.json")
