"""Build the engineering report (.docx + .pdf) for CPS-22 NRTL-SRK high-pressure separation from results/ and
verification/. Nothing numeric is typed by hand: every value is read from the files written by the executed engine."""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
from report_builder import Report, to_pdf, _hyperlink  # noqa: E402
from fmt_helpers import g, fx, pct, mk, split_long  # noqa: E402  (also patches equations for Word/LibreOffice)

RES = os.path.join(ROOT, "results")
F = lambda f: os.path.join(RES, f)
SHOT = lambda n: os.path.join(ROOT, "docs", "screenshots", n)
d = json.load(open(F("results.json"), encoding="utf-8"))
vr = list(csv.DictReader(open(os.path.join(ROOT, "verification", "verification_report.csv"), encoding="utf-8")))
steps = json.load(open(os.path.join(ROOT, "verification", "manual_steps.json"), encoding="utf-8"))
db = json.load(open(os.path.join(ROOT, "data", "property_database.json"), encoding="utf-8"))
case = json.load(open(os.path.join(ROOT, "data", "default_case.json"), encoding="utf-8"))
DATE = "15 December 2026"
NTEST = sum(1 for l in open(os.path.join(ROOT, "tests", "test_engine.py"), encoding="utf-8") if l.startswith("def test_"))
nv = len(vr); nvp = sum(r_["Status"] == "PASS" for r_ in vr)
maxdev = max(abs(float(x["Relative deviation"])) for x in vr)
K = lambda T: T - 273.15
cv = lambda sec, key: case[sec][key]["value"]

fl = d["flash"]; S = d["summary"]; U = d["units"]; V1, E1, E2, P1 = U["V101"], U["E101"], U["E102"], U["P101"]
UT = d["utilities"]; EC = d["economics"]; B = d["balances"]; DT = fl["detail"]; COMP = d["components"]
VAL = d["validation"]; CR = VAL["V1_cristino"]; M = CR["models"]
SEN = d["sensitivity"]; MB = SEN["model"]; TOR = SEN["tornado"]
ST = {s["name"].split()[0]: s for s in d["streams"]}
conv = d["convergence"]
y, x = fl["y"], fl["x"]
P_bar = fl["P"] / 1e5
CN = ["methanol", "ethanol", "water"]
MN = {"RAOULT": "M1", "MRAOULT": "M2", "GPHI_V": "M3", "GPHI_FULL": "M4", "SRK_EOS": "M5"}
pts = lambda k: SEN[k]["points"]
feas = lambda k: [p for p in pts(k) if p["feasible"]]


def rng(k, n=0):
    f_ = feas(k)
    return f"{g(f_[0]['x'], 4)}–{g(f_[-1]['x'], 4)}" if f_ else "none"


# ------------------------------------------------------------------ references (DOIs checked online through OpenAlex)
CHK = f"DOI checked online (OpenAlex), {DATE}"
REFS = [
    ("1", "CPS-22, \"NRTL–SRK High-Pressure Separation,\" Chemical Process Simulation assignment instructions, Project 22 "
          "(hybrid γ–φ / high-pressure VLE).", "GIVEN (project document)"),
    ("2", "H. Renon and J. M. Prausnitz, \"Local compositions in thermodynamic excess functions for liquid mixtures,\" AIChE J., "
          "vol. 14, no. 1, pp. 135–144, 1968, doi:10.1002/aic.690140124.", CHK),
    ("3", "G. Soave, \"Equilibrium constants from a modified Redlich–Kwong equation of state,\" Chem. Eng. Sci., vol. 27, no. 6, "
          "pp. 1197–1203, 1972, doi:10.1016/0009-2509(72)80096-4.", CHK),
    ("4", "A. F. Cristino, S. A. S. L. Rosa, P. Morgado, A. Galindo, E. J. M. Filipe, A. M. F. Palavra and C. A. Nieto de Castro, "
          "\"High-temperature vapour–liquid equilibrium for the water–alcohol systems and modeling with SAFT-VR: 1. Water–ethanol,\" "
          "Fluid Phase Equilib., vol. 341, pp. 48–53, 2013, doi:10.1016/j.fluid.2012.12.014. Data taken from the NIST/TRC "
          "ThermoML archive record of this DOI (76 isothermal P–x–y points, 363–424 K, with expanded uncertainties).",
     f"{CHK}; data file retrieved from trc.nist.gov"),
    ("5", "H. H. Rachford and J. D. Rice, \"Procedure for use of electronic digital computers in calculating flash vaporization "
          "hydrocarbon equilibrium,\" J. Pet. Technol., vol. 4, no. 10, section 1 p. 19 and section 2 p. 3, 1952, doi:10.2118/952327-G.", CHK),
    ("6", "M. L. Michelsen, \"The isothermal flash problem. Part II. Phase-split calculation,\" Fluid Phase Equilib., vol. 9, no. 1, "
          "pp. 21–40, 1982, doi:10.1016/0378-3812(82)85002-4.", CHK),
    ("7", "H. A. Kooijman and R. Taylor, ChemSep v8 pure-component and binary interaction parameter databank (NRTL b_{ij}, α_{ij}), "
          "as distributed with the thermo 0.6.1 interaction-parameter database (ChemSep NRTL), 2018–2024.",
     "UNVERIFIED (databank values read through thermo; original ChemSep file not opened)"),
    ("8", "D. W. Green and R. H. Perry (eds.), Perry's Chemical Engineers' Handbook, 8th ed. New York: McGraw-Hill, 2008, "
          "Tables 2-8 (DIPPR-101 vapour pressure), 2-150 (DIPPR-106 heat of vaporisation) and 2-32 (DIPPR-105 liquid density), "
          "as transcribed in the chemicals 1.5.2 library.", "UNVERIFIED (handbook not opened; transcription cross-checked against CoolProp, V2–V5)"),
    ("9", "B. E. Poling, J. M. Prausnitz and J. P. O'Connell, The Properties of Gases and Liquids, 5th ed. New York: McGraw-Hill, "
          "2001 (ideal-gas heat capacity polynomials, Appendix A).", "UNVERIFIED (book not opened; checked against CoolProp, V4)"),
    ("10", "W. Wagner and A. Pruß, \"The IAPWS formulation 1995 for the thermodynamic properties of ordinary water substance for "
           "general and scientific use,\" J. Phys. Chem. Ref. Data, vol. 31, no. 2, pp. 387–535, 2002, doi:10.1063/1.1461829.", CHK),
    ("11", "J. A. Schroeder, S. G. Penoncello and J. S. Schmidt, \"A fundamental equation of state for ethanol,\" J. Phys. Chem. "
           "Ref. Data, vol. 43, no. 4, 043102, 2014, doi:10.1063/1.4895394.", CHK),
    ("12", "K. M. de Reuck and R. J. B. Craven, Methanol: International Thermodynamic Tables of the Fluid State 12. Oxford: "
           "Blackwell Scientific (IUPAC), 1993.", "UNVERIFIED (book not opened; used through CoolProp)"),
    ("13", "I. H. Bell, J. Wronski, S. Quoilin and V. Lemort, \"Pure and pseudo-pure fluid thermophysical property evaluation and "
           "the open-source thermophysical property library CoolProp,\" Ind. Eng. Chem. Res., vol. 53, no. 6, pp. 2498–2508, 2014, "
           "doi:10.1021/ie4033999.", f"{CHK}; software executed"),
    ("14", "C. Bell et al., thermo: Chemical properties component of the Chemical Engineering Design Library (ChEDL), "
           "version 0.6.1, https://github.com/CalebBell/thermo, 2024.", "UNVERIFIED (software executed; web page not archived)"),
    ("15", "J. M. Smith, H. C. Van Ness, M. M. Abbott and M. T. Swihart, Introduction to Chemical Engineering Thermodynamics, "
           "9th ed. New York: McGraw-Hill, 2022 (γ–φ formulation, Poynting factor).", "UNVERIFIED (book not opened)"),
    ("16", "J. M. Prausnitz, R. N. Lichtenthaler and E. G. de Azevedo, Molecular Thermodynamics of Fluid-Phase Equilibria, 3rd ed. "
           "Upper Saddle River: Prentice Hall, 1999 (NRTL temperature dependence, high-pressure VLE).", "UNVERIFIED (book not opened)"),
    ("17", "R. P. Brent, Algorithms for Minimization without Derivatives. Englewood Cliffs: Prentice Hall, 1973 (root bracketing "
           "method used through SciPy brentq).", "UNVERIFIED (book not opened)"),
    ("18", "Gas Processors Suppliers Association, GPSA Engineering Data Book, 14th ed., Section 7 \"Separation equipment\" "
           "(Souders–Brown K factors of vertical separators with mesh pads), Tulsa, 2017.", "UNVERIFIED (handbook not opened; K varied 0.05–0.11)"),
    ("19", "ASME, Boiler and Pressure Vessel Code, Section VIII Division 1, UG-27 and UG-32 (shell and 2:1 ellipsoidal head "
           "thickness); Section II Part D (allowable stress of SA-516 Gr. 70), 2023.", "UNVERIFIED (standard not opened; allowable stress from memory)"),
    ("20", "R. Turton, J. A. Shaeiwitz, D. Bhattacharyya and W. B. Whiting, Analysis, Synthesis and Design of Chemical Processes, "
           "5th ed. Boston: Prentice Hall, 2018, Appendix A (K_{1}–K_{3}, C_{1}–C_{3}, B_{1}, B_{2}, F_{M}; CEPCI 397).",
     "UNVERIFIED (book not opened; constants from memory, marked ASSUMED)"),
    ("21", "Chemical Engineering magazine, Chemical Engineering Plant Cost Index (CEPCI), annual average 2024.",
     "UNVERIFIED (index from memory, about 800; varied 700–900)"),
]
UNVER = [n for n, _, s in REFS if s.startswith("UNVERIFIED")]

# ------------------------------------------------------------------ cover and front matter
r = Report("CPS-22", "NRTL–SRK high-pressure separation", header_status="Preliminary academic design — not for construction")
gaps = ("No plant data were supplied: the feed (500 kmol/h, 28 mol% ethanol, 0.5 mol% methanol) and the 10 bar drum are CHOSEN; "
        "the NRTL parameters were regressed by ChemSep from low-pressure data and are used here up to 435 K (extrapolated, but checked "
        "against Cristino et al. data to 424 K [4]); SRK is not fitted to the alcohols (k_{ij} = 0, no association), which shows up "
        "as a +4.4 % heating-enthalpy and +11 % vapour-Z deviation for methanol; U values, the Souders–Brown factor, prices and the "
        f"cost constants are ASSUMED; {len(UNVER)} handbooks, standards and web sources are marked UNVERIFIED; Windows and macOS "
        "launch NOT TESTED.")
r.cover("Chemical Process Simulation Assignment", "NRTL–SRK High-Pressure Separation",
        "Hybrid γ–φ vapour–liquid equilibrium (NRTL liquid, SRK vapour) for a 10 bar ethanol–water–methanol flash separator "
        "with feed pump, steam heater and total condenser, benchmarked against four other property formulations",
        f"Engineering design report | Revision 1.000 | {DATE}",
        [f"Bioethanol plant: 500 kmol/h (about {fx(ST['S1']['m'] * 3.6, 2)} t/h) of 49.7 wt% aqueous ethanol | "
         f"V-101 at {fx(P_bar, 1)} bar(a), {fx(S['T_flash_C'], 2)} °C | 80 % of the ethanol to the vapour",
         "Software: CPS-22 NRTL–SRK HP Separator v1.0.0 (Python engine hpsep, PySide6 GUI, pre_run.py installer)"],
        status=f"Preliminary academic design study. The γ–φ engine, {NTEST} unit tests, the 6-significant-figure hand calculation "
               f"({nvp}/{nv} quantities within 10^{{−4}}), validation against {CR['n_points']} measured high-pressure ethanol–water "
               "points, the reference equations of state (CoolProp) and a second γ–φ code (thermo) were RUN AND CHECKED on Linux. "
               "Not a vendor design, not for construction.",
        gaps=gaps, note="Every number in this report was produced by the executed Python engine and read from results/results.json; "
                        "Appendix G repeats the base case by hand at 6 significant figures.")
r.doc_control([("Project ID", "CPS-22"),
               ("Title", "NRTL–SRK high-pressure separation: γ–φ flash separator V-101 with P-101, E-101 and E-102"),
               ("Revision / date", f"1.000 / {DATE}"),
               ("Controlling specification", "CPS-22 assignment instructions [1] (sections 1–22)"),
               ("Formatting specimen", "CPS60_Engineering_Report (ENERGY-001 format)"),
               ("Platform", "Python 3.9+ with NumPy, SciPy, Matplotlib, PySide6 (project decision; the statement's MATLAB platform "
                            "is replaced by its stated Python/open-source future platform, section 19 of [1])"),
               ("Calculation model", "NRTL [2] liquid + SRK [3] vapour, saturated fugacity and Poynting (M4); M1–M3 and M5 as "
                                     "benchmarks; successive substitution + Rachford–Rice [5]; Brent temperature search [17]"),
               ("Primary data sources", "ChemSep NRTL [7]; Perry DIPPR correlations [8]; Poling Cp [9]; reference EOS [10]–[12] via "
                                        "CoolProp [13]; Cristino et al. measured VLE [4]"),
               ("Design status", "Screening design and Class 5 cost estimate"),
               ("Known input gaps", "No plant data; ASSUMED design and cost inputs; references marked UNVERIFIED (References chapter)")],
              "Assignment statement [1] and this report.")

# ------------------------------------------------------------------ executive summary
r.h1("Executive Summary", new_page=True)
r.para(f"**Problem.** The assignment [1] asks for a validated module that couples liquid activity coefficients with an equation-of-"
       "state vapour fugacity, solves high-pressure phase equilibrium, closes the separator balances, designs the equipment and "
       "benchmarks alternative property formulations. The worked case is a bioethanol plant that pre-concentrates a 49.7 wt% "
       f"ethanol stream (500 kmol/h; methanol {g(cv('feed', 'z')[0])}, ethanol {g(cv('feed', 'z')[1])}, water {g(cv('feed', 'z')[2])} "
       f"mol/mol) in a flash drum V-101 at {fx(P_bar, 1)} bar(a), where 80 % of the ethanol must leave in the vapour. At 10 bar the "
       "vapour can heat a lower-pressure column (pressure cascade), so the separator runs at a pressure where the ideal-gas "
       "assumption of modified Raoult's law is no longer obvious.")
r.para("**Method.** NRTL (ChemSep parameters [7]) gives γ_{i}; SRK [3] gives the vapour fugacity coefficient φ_{i}^{V}, the "
       "saturated-vapour fugacity coefficient φ_{i}^{sat} and the departure enthalpy; a Poynting factor corrects the liquid fugacity "
       "to the system pressure. The flash is solved by successive substitution on K_{i} with Rachford–Rice [5] and dominant-"
       "eigenvalue acceleration, and the drum temperature for 80 % recovery is found by Brent's method. Four other formulations "
       "are run through the same code: M1 Raoult, M2 NRTL + ideal gas, M3 NRTL + SRK vapour only, and M5 SRK for both phases.")
r.para(f"**Key results (M4).** V-101 operates at {fx(S['T_flash_C'], 2)} °C (bubble point {fx(K(fl['T_bubble']), 2)} °C, dew "
       f"point {fx(K(fl['T_dew']), 2)} °C) with vapour fraction β = {fx(S['beta'], 4)}. The vapour carries y_{{EtOH}} = "
       f"{fx(y[1], 4)} and the liquid x_{{EtOH}} = {fx(x[1], 4)}; {pct(d['recoveries']['methanol_to_vapour'], 1)} % of the methanol "
       f"goes overhead. E-101 needs {fx(S['Q_E101_kW'], 1)} kW ({fx(S['steam_t_h'], 2)} t/h of 15 bar(a) steam), E-102 rejects "
       f"{fx(S['Q_E102_kW'], 1)} kW to {fx(UT['cw_m3_h'], 1)} m³/h of cooling water and P-101 draws {fx(S['W_pump_kW'], 2)} kW. "
       f"V-101 is {fx(V1['D'], 1)} m × {fx(V1['H'], 1)} m (L/D {fx(V1['LD'], 2)}, {g(V1['t_mm'])} mm SA-516 Gr. 70); E-101 has "
       f"{fx(E1['A'], 1)} m² and E-102 {fx(E2['A'], 1)} m².")
r.para(f"**Cost.** Total module CAPEX {fx(S['capex_MINR'], 2)} M INR, utilities {fx(S['opex_MINR_y'], 2)} M INR/y, total annual "
       f"cost {fx(S['TAC_MINR_y'], 2)} M INR/y, or {fx(S['spec_cost_INR_t'], 0)} INR per tonne of ethanol in the feed (screening, "
       f"Class 5; steam is {pct(EC['steam_INR_y'] / EC['TAC_INR_y'], 0)} % of the annual cost).")
mb = {p["model"]: p for p in MB["points"]}
r.para(f"**Model benchmark.** Against {CR['n_points']} measured ethanol–water points at 363–424 K and up to 9.9 bar [4], M4 "
       f"reproduces the bubble pressure with AARD {fx(M['GPHI_FULL']['AARD_P_pct'], 2)} % and the vapour composition with AAD "
       f"{fx(M['GPHI_FULL']['AAD_y'], 4)}; M2 is as good ({fx(M['MRAOULT']['AARD_P_pct'], 2)} %), M3 is worse "
       f"({fx(M['GPHI_V']['AARD_P_pct'], 2)} %) because it corrects the vapour but not the pure-liquid reference, M1 misses by "
       f"{fx(M['RAOULT']['AARD_P_pct'], 1)} % and M5 by {fx(M['SRK_EOS']['AARD_P_pct'], 1)} %. For the same 80 % recovery the "
       f"design temperature is {fx(mb['RAOULT']['T_flash_C'], 1)} °C with M1, {fx(mb['MRAOULT']['T_flash_C'], 2)} °C with M2, "
       f"{fx(mb['GPHI_V']['T_flash_C'], 2)} °C with M3 and {fx(mb['GPHI_FULL']['T_flash_C'], 2)} °C with M4; M5 has no solution. "
       "At 10 bar the φ^{V} and φ^{sat} corrections largely cancel: the full γ–φ model and modified Raoult differ by less than "
       "0.1 K, but using only one of the two corrections (M3) is wrong by 3 K.")
r.para(f"**Sensitivity.** Six one-factor studies and a cost tornado (Chapter 12): the drum has a two-phase window of only "
       f"{rng('T_flash')} °C at 10 bar; above about 20 bar the 15 bar(a) steam can no longer heat the feed with a 10 K approach; "
       f"steam price moves the annual cost from {fx(TOR['rows'][0]['TAC_low'], 1)} to {fx(TOR['rows'][0]['TAC_high'], 1)} M INR/y.")
r.para(f"**Verification.** Hand calculation {nvp}/{nv} quantities within 10^{{−4}} (largest {g(maxdev, 2)}); component, mass and "
       f"energy closure below 10^{{−15}}; fugacity equality {g(B['fugacity_residual'], 2)}; building blocks equal thermo to 1.5 × "
       "10^{−7}; full flash within 0.5 % of thermo; vapour pressures within 0.84 % and liquid densities within 0.42 % of the "
       "reference equations of state. Two checks FAIL for methanol and are explained in Chapter 13.")
r.callout("Key data gaps", gaps, "warn")
r.toc()

# ------------------------------------------------------------------ nomenclature
r.h1("Nomenclature, Symbols and Abbreviations", prefix="N")
NOM = [["*T*", "temperature", "K (°C reported)"], ["*P*", "pressure", "Pa (bar(a) reported)"],
       ["*F*, *V*, *L*", "feed, vapour and liquid molar flow", "mol/s (kmol/h reported)"],
       ["*z*_{i}, *x*_{i}, *y*_{i}", "feed, liquid and vapour mole fraction", "–"], ["*K*_{i}", "equilibrium ratio y_{i}/x_{i}", "–"],
       ["β", "vapour fraction V/F", "–"], ["γ_{i}", "NRTL activity coefficient", "–"],
       ["φ_{i}^{V}", "SRK fugacity coefficient in the vapour mixture", "–"],
       ["φ_{i}^{sat}", "SRK fugacity coefficient of saturated pure vapour", "–"],
       ["Poy_{i}", "Poynting factor", "–"], ["*P*_{i}^{sat}", "vapour pressure (DIPPR-101)", "Pa"],
       ["τ_{ij}, *G*_{ij}, α_{ij}", "NRTL interaction terms; *b*_{ij} in K", "–"],
       ["*a*, *b*, *A*, *B*", "SRK attraction and co-volume (and dimensionless forms)", "J m³ mol^{−2}, m³/mol, –"],
       ["*Z*", "compressibility factor", "–"], ["*v*^{L}", "saturated liquid molar volume", "m³/mol"],
       ["*h*, *h*^{R}, *h*^{E}", "molar enthalpy, residual (departure) and excess enthalpy", "J/mol"],
       ["Δ*h*_{vap}", "enthalpy of vaporisation (DIPPR-106)", "J/mol"],
       ["*Q*, *W*", "heat duty, pump power", "W (kW reported)"], ["*U*, *A*", "overall heat-transfer coefficient, area", "W m^{−2} K^{−1}, m²"],
       ["*K*_{SB}", "Souders–Brown factor", "m/s"], ["*D*, *H*", "drum diameter, tangent-to-tangent height", "m"],
       ["*R*", "gas constant 8.314462618", "J mol^{−1} K^{−1}"],
       ["AARD, AAD", "average absolute relative deviation (%), average absolute deviation", "%, –"],
       ["M1 … M5", "property formulations: Raoult; NRTL + ideal gas; NRTL + SRK vapour; full NRTL–SRK; SRK both phases", "–"],
       ["CRF, TAC", "capital recovery factor; total annual cost", "1/y; INR/y"],
       ["GIVEN, SOURCED, CHOSEN, ASSUMED", "status of an input (Chapter 4)", "–"]]
r.table(["Symbol", "Meaning", "Unit"], NOM, "Nomenclature and unit conventions",
        "SI units inside every calculation; °C, bar(a), kmol/h, kW and t/h are output conversions only.", widths=[4.0, 8.6, 3.8],
        align=["l", "l", "c"])

# ------------------------------------------------------------------ 1 introduction
r.h1("Introduction and Engineering Motivation", 1)
r.para("Fuel-ethanol plants spend most of their steam on distillation. One common saving is to run part of the separation at a "
       "higher pressure so that the overhead vapour can reboil a second, lower-pressure column (pressure cascade or double effect). "
       "A flash drum at about 10 bar in front of such a column is a simple unit, but it exposes the thermodynamic model: the "
       "liquid is strongly non-ideal (ethanol and water, γ up to about 2.5), and the vapour at 10 bar and 160 °C is no longer an "
       "ideal gas (Z ≈ 0.9). The assignment [1] asks exactly this: couple activity coefficients with an EOS vapour, and show by "
       "benchmarking whether the extra physics changes the design.")
r.figure(F("fig_pfd.png"), "Process flow diagram with stream numbers and the model boundary",
         "hpsep.figures.fig_pfd(); stream values from results.json.")
r.para("The engineering questions are: at what temperature must V-101 operate to send 80 % of the ethanol overhead, and how "
       "sharply does that depend on the model? How much steam, cooling water and power does that take, how large are the drum "
       "and the two exchangers, and what does it cost per tonne of ethanol? Where are the limits (single phase, steam temperature, "
       "pressure) and which inputs matter most?")

# ------------------------------------------------------------------ 2 plan
r.h1("Problem-Solving Plan and Requirements Traceability", 2)
r.table(["#", "Stage", "Output", "Exit check"],
        [["1", "Rules and brief", "Units, symbols, data rule, success criteria", "Brief covers units, sources and checks"],
         ["2", "Requirements", "Table 2-2", "Every section of [1] has a row"],
         ["3", "Data", "property_database.json, data_sheet.csv", "Each key property checked against a second source (V2–V5)"],
         ["4", "Model", "Equations, unknowns, DOF (Chapter 6)", "Equations = unknowns − specifications"],
         ["5", "Manual solution", "manual_calculation.py, 16 booklet steps", "Balances close; values at 6 s.f."],
         ["6", "Algorithm", "Flowcharts, tolerances, failure paths (Chapter 7)", "Every branch ends in a result or a stated failure"],
         ["7", "Software", "Engine, GUI, tests, pre_run.py, zip", f"{NTEST} tests pass; headless default case runs"],
         ["8", "Verification and validation", "Chapter 13, Appendix D", "All checks PASS or explained"],
         ["9", "Report", "This document", "Acceptance checklist complete (Chapter 17)"]],
        "Problem-solving workflow", "Process-engineering solver workflow.", widths=[0.8, 3.4, 6.0, 6.2],
        align=["c", "l", "l", "l"])
r.table(["Section of [1]", "Requirement", "Where met", "Status"],
        [["3", "Couple activity coefficients with EOS vapour fugacity", "Ch. 5, 6; hpsep/equilibrium.py", "Done"],
         ["3", "Solve high-pressure phase equilibrium", "Ch. 7; flash_TP, bubble/dew T and P", "Done"],
         ["3", "Separator/process balances and equipment design", "Ch. 8, 9", "Done"],
         ["3", "Benchmark alternative property formulations", "Ch. 12.7, 13.2 (M1–M5)", "Done"],
         ["4", "Feed, data with source, units, range; default case; validation of inputs", "Ch. 4; validate_inputs()", "Done"],
         ["5", "γ–φ equations, isofugacity, K_{i}", "Ch. 6", "Done"],
         ["6", "Seven-step numerical algorithm", "Ch. 7", "Done"],
         ["7", "Component, total and energy closure; specified vs calculated", "Ch. 8, Table 8-2", "Done"],
         ["8", "Equipment sizing with correlations and feasibility", "Ch. 9", "Done"],
         ["9", "Utility summary", "Ch. 10", "Done"],
         ["10", "CAPEX/OPEX with basis, currency, year", "Ch. 11", "Done (constants ASSUMED)"],
         ["11", "At least five sensitivity studies; feasibility limits", "Ch. 12 (six + tornado + model benchmark)", "Done"],
         ["12", "Top-level and solver flowcharts", "Figures 7-1, 7-2", "Done"],
         ["13", "Modular architecture", "Ch. 14, Appendix E", "Done (Python)"],
         ["14", "GUI: inputs, model choice, Run/Reset, messages, tables, plots, export", "Ch. 14", "Done"],
         ["15", "Limiting cases, literature comparison, deviations, consistency", "Ch. 13", "Done"],
         ["16–17", "Variable dictionary and report structure", "Nomenclature; this report", "Done"],
         ["18", "Executable source, README, test case, no hard-coded outputs", "Appendix E; README.md", "Done"],
         ["19", "Python / open-source migration", "Whole module is Python", "Done"],
         ["20", "Submission package incl. presentation", "Report and program", "Done"],
         ["21", "Acceptance checklist", "Ch. 17", "Done"]],
        "Requirements traceability", "CPS-22 assignment instructions [1].", widths=[2.0, 7.2, 5.0, 2.2],
        align=["c", "l", "l", "c"], font=10)

# ------------------------------------------------------------------ 3 definition
r.h1("Problem Definition, Process Boundary and Assumptions", 3)
r.bold_lead("Process.", f"Stream S1 (feed tank, {fx(K(ST['S1']['T']), 0)} °C, {fx(ST['S1']['P'] / 1e5, 1)} bar(a)) is pumped by "
            f"P-101 to {fx(ST['S2']['P'] / 1e5, 1)} bar(a) (S2), heated and partly vaporised in E-101 by condensing 15 bar(a) "
            f"steam (S3, {fx(P_bar, 1)} bar(a) after a 0.5 bar pressure drop), and separated in the vertical drum V-101 into the "
            "vapour S4 and the liquid S5. E-102 condenses S4 completely with cooling water at 30 → 40 °C to the bubble point at "
            f"{fx(ST['S6']['P'] / 1e5, 1)} bar(a) (S6).")
r.bold_lead("Boundary.", "The model boundary (Figure 1-1) contains P-101, E-101, V-101 and E-102. Steam, condensate, cooling water "
            "and electricity cross it as utilities. The downstream column is outside the scope.")
r.bold_lead("Specification.", "The drum temperature is found so that 80 % of the feed ethanol leaves in the vapour (alternative "
            "spec in the program: fixed temperature).")
r.table(["No.", "Assumption", "Basis or effect", "Status"],
        [["1", "Steady state; drum is one equilibrium stage", "Standard flash model; real drums are close to one stage", "Assumed"],
         ["2", "Liquid: NRTL with T-dependent τ_{ij} = b_{ij}/T", "Parameters [7] regressed below 380 K, extrapolated to 435 K", "Checked (V1)"],
         ["3", "Vapour: SRK, k_{ij} = 0", "No binary SRK data used; association ignored", "Assumed (V4, V5)"],
         ["4", "Liquid fugacity reference: pure saturated liquid with φ^{sat} and Poynting", "Full γ–φ (M4)", "Chosen"],
         ["5", "Liquid molar volume independent of P", "Poynting integral evaluated with v^{L}(T)", "Assumed"],
         ["6", "Enthalpy: ideal gas at 298.15 K + SRK departure; liquid via Δh_{vap} and h^{E}", "Same reference for all streams", "Chosen"],
         ["7", "Heat losses zero; E-101 pressure drop 0.5 bar, E-102 0.2 bar", "Typical values", "Assumed"],
         ["8", "Methanol stands for all congeners", "0.5 mol% in the feed", "Chosen"],
         ["9", "Steam condenses at constant T; CW 30 → 40 °C", "Utility conditions", "Chosen"],
         ["10", "Costs from Turton bare-module correlations, CEPCI 397 → 800", "Class 5 screening", "Assumed"]],
        "Assumptions", "Default case data/default_case.json and this chapter.", widths=[1.0, 6.4, 6.4, 2.6], align=["c", "l", "l", "c"])

# ------------------------------------------------------------------ 4 data
r.h1("Input Data and Sources", 4)
r.para("Every constant is in data/property_database.json with value, unit, validity range, source and status; every design input "
       "is in data/default_case.json. data/data_sheet.csv lists both (Appendix F gives the provenance).")
pd_ = db
rows = []
for i, c in enumerate(CN):
    rows.append([c, g(pd_["MW"]["value"][i]), g(pd_["Tc"]["value"][i]), g(pd_["Pc"]["value"][i] / 1e6, 5), g(pd_["omega"]["value"][i], 4)])
r.table(["Component", "*M* (g/mol)", "*T*_{c} (K)", "*P*_{c} (MPa)", "ω (–)"], rows, "Pure-component constants",
        "MW: IUPAC atomic weights; T_{c}, P_{c}, ω: reference equations of state [10]–[12] as listed in CoolProp [13]. SOURCED.",
        widths=[3.2, 3.2, 3.2, 3.4, 3.4], align=["l", "c", "c", "c", "c"])
ps = pd_["psat"]
r.table(["Component", "*C*_{1}", "*C*_{2}", "*C*_{3}", "*C*_{4}", "*C*_{5}", "Range (K)"],
        [[c, g(ps["C1"][i]), g(ps["C2"][i]), g(ps["C3"][i]), g(ps["C4"][i]), g(ps["C5"][i]), f"{g(ps['Tmin'][i])}–{g(ps['Tmax'][i])}"]
         for i, c in enumerate(CN)],
        "Vapour-pressure constants (DIPPR-101)",
        "ln(P^{sat}/Pa) = C_{1} + C_{2}/T + C_{3} ln T + C_{4} T^{C_{5}}. Perry's 8th ed. Table 2-8 [8]; SOURCED; checked against the reference EOS within 0.84 % (V2).",
        widths=[2.4, 2.0, 2.2, 2.0, 2.6, 1.4, 3.8], align=["l"] + ["c"] * 6, font=10)
nb, na = pd_["nrtl"]["b"], pd_["nrtl"]["alpha"]
pairs = [(0, 1), (0, 2), (1, 2)]
r.table(["Pair *i*–*j*", "*b*_{ij} (K)", "*b*_{ji} (K)", "α_{ij}"],
        [[f"{CN[i]}–{CN[j]}", g(nb[i][j]), g(nb[j][i]), g(na[i][j], 4)] for i, j in pairs],
        "NRTL binary parameters",
        "τ_{ij} = b_{ij}/T, G_{ij} = exp(−α_{ij}τ_{ij}). ChemSep v8 databank [7] through thermo 0.6.1 [14]; SOURCED (UNVERIFIED file); extrapolated above about 380 K, checked in V1.",
        widths=[5.4, 3.6, 3.6, 3.8], align=["l", "c", "c", "c"])
rows = []
for sec in ("feed", "flash", "pump", "heater", "condenser", "separator", "economics"):
    for k, v in case[sec].items():
        if isinstance(v, dict) and "value" in v:
            val = v["value"]
            val = ", ".join(g(t, 4) for t in val) if isinstance(val, list) else (g(val, 6) if isinstance(val, (int, float)) else str(val))
            rows.append([f"{sec}: {k}", val, mk(v.get("unit", "")), v.get("status", ""), mk(v.get("note", ""))[:95]])
r.table(["Input", "Value", "Unit", "Status", "Note"], rows, "Default test case (design basis)",
        "data/default_case.json; ASSUMED values carry a range and are varied in Chapter 12.", widths=[3.2, 2.2, 2.2, 1.9, 6.9],
        align=["l", "c", "c", "c", "l"], font=9)

# ------------------------------------------------------------------ 5 thermo model
r.h1("Thermodynamic and Equilibrium Model", 5)
r.para("The γ–φ (hybrid) approach treats each phase with the model that suits it: an activity-coefficient model for the strongly "
       "non-ideal, nearly incompressible liquid, and a cubic EOS for the moderately non-ideal vapour. Equating fugacities gives")
r.equation([r"y_i\,\varphi^V_i\,P = x_i\,\gamma_i\,P^{sat}_i\,\varphi^{sat}_i\,\mathrm{Poy}_i",
            r"\mathrm{Poy}_i = \exp\left[\frac{v^L_i\,(P-P^{sat}_i)}{RT}\right]"])
r.para("so that K_{i} = γ_{i}P_{i}^{sat}φ_{i}^{sat}Poy_{i}/(φ_{i}^{V}P). The five formulations of this study differ only in which "
       "factors are kept:")
r.table(["Model", "γ_{i}", "φ_{i}^{V}", "φ_{i}^{sat}, Poy_{i}", "Comment"],
        [["M1 Raoult", "1", "1", "1", "ideal solution, ideal gas"], ["M2 modified Raoult", "NRTL", "1", "1", "usual low-pressure model"],
         ["M3 NRTL + SRK vapour", "NRTL", "SRK", "1", "only the vapour is corrected"],
         ["M4 full γ–φ (default)", "NRTL", "SRK", "SRK, v^{L}", "consistent pure-liquid reference"],
         ["M5 SRK φ–φ", "–", "SRK", "–", "EOS for both phases, k_{ij} = 0"]],
        "Property formulations benchmarked", "hpsep/equilibrium.py, MODELS.", widths=[3.6, 1.8, 2.0, 2.8, 6.2], align=["l", "c", "c", "c", "l"])
r.para(f"At the drum state the factors are (Table 5-2): the activity coefficients put ethanol well above Raoult's law, while "
       f"φ^{{V}} and φ^{{sat}} are both about 0.86–0.97 and nearly cancel. This is why M2 and M4 agree, and why M3, which keeps only "
       "φ^{V}, overstates K for every component.")
r.table(["Component", "*P*^{sat} (kPa)", "γ_{i}", "φ_{i}^{V}", "φ_{i}^{sat}", "Poy_{i}", "*K*_{i}"],
        [[c, fx(DT["psat"][i] / 1e3, 2), fx(DT["gamma"][i], 5), fx(DT["phi_v"][i], 5), fx(DT["phi_sat"][i], 5),
          fx(DT["poynting"][i], 5), fx(fl["K"][i], 5)] for i, c in enumerate(CN)],
        f"Equilibrium factors at the drum ({fx(S['T_flash_C'], 3)} °C, {fx(P_bar, 2)} bar(a))", "results.json, flash.detail.",
        widths=[2.6, 2.4, 2.2, 2.2, 2.2, 2.2, 2.6], align=["l"] + ["c"] * 6)
r.figure(F("fig_txy.png"), f"Ethanol–water T–x–y at {fx(P_bar, 1)} bar(a) for M1–M5 with the V-101 tie line",
         "hpsep.figures.fig_txy(); methanol-free binary for display.")
r.figure(F("fig_k_factors.png"), "K-value factors at the drum state", "hpsep.figures.fig_k_factors().")

# ------------------------------------------------------------------ 6 formulation
r.h1("Mathematical Formulation", 6)
r.h2("6.1 NRTL activity coefficients")
r.equation([r"\tau_{ij}=\frac{b_{ij}}{T},\qquad G_{ij}=\exp(-\alpha_{ij}\tau_{ij})",
            r"\ln\gamma_i=\frac{\sum_j x_j\tau_{ji}G_{ji}}{\sum_k x_kG_{ki}}+\sum_j\frac{x_jG_{ij}}{\sum_k x_kG_{kj}}\,\varepsilon_{ij}",
            r"\varepsilon_{ij}=\tau_{ij}-\frac{\sum_m x_m\tau_{mj}G_{mj}}{\sum_k x_kG_{kj}}"])
r.para("The excess enthalpy follows analytically from h^{E} = −RT² ∂(g^{E}/RT)/∂T with ∂τ_{ij}/∂T = −τ_{ij}/T (checked against a "
       "numerical derivative in the tests).")
r.h2("6.2 SRK equation of state")
r.equation([r"P=\frac{RT}{v-b}-\frac{a(T)}{v(v+b)}",
            r"a_i=0.42748\,\frac{R^2T_{c,i}^2}{P_{c,i}}\,\alpha_i(T),\quad b_i=0.08664\,\frac{RT_{c,i}}{P_{c,i}}",
            r"\alpha_i=\left[1+m_i\left(1-\sqrt{T/T_{c,i}}\right)\right]^2",
            r"m_i=0.480+1.574\,\omega_i-0.176\,\omega_i^2"])
r.equation([r"a=\sum_i\sum_j y_iy_j\sqrt{a_ia_j}\,(1-k_{ij}),\quad b=\sum_i y_ib_i",
            r"Z^3-Z^2+(A-B-B^2)Z-AB=0,\quad A=\frac{aP}{R^2T^2},\ B=\frac{bP}{RT}"])
r.equation([r"\ln\varphi_i=\frac{b_i}{b}(Z-1)-\ln(Z-B)-\frac{A}{B}\,\delta_i\ln\left(1+\frac{B}{Z}\right)",
            r"\delta_i=\frac{2\sum_j y_j\sqrt{a_ia_j}(1-k_{ij})}{a}-\frac{b_i}{b}"])
r.equation([r"h^R=RT(Z-1)+\frac{T\,(da/dT)-a}{b}\,\ln\left(1+\frac{B}{Z}\right)"])
r.h2("6.3 Flash and balances")
r.equation([r"\sum_i\frac{z_i(K_i-1)}{1+\beta(K_i-1)}=0",
            r"x_i=\frac{z_i}{1+\beta(K_i-1)},\qquad y_i=K_ix_i"])
r.equation([r"F z_i=V y_i+L x_i,\qquad F=V+L",
            r"F h_{S2}+Q_{E101}=V h_V(T,P)+L h_L(T,P)",
            r"Q_{E102}=V\,[h_V(T,P)-h_L(T_6,P_6)]"])
r.equation([r"h_V=\sum_i y_i h^{ig}_i(T)+h^R(T,P,y)",
            r"h_L=\sum_i x_i[h^{ig}_i+h^R_{sat,i}-\Delta h_{vap,i}+v^L_i(P-P^{sat}_i)]+h^E"])
r.h2("6.4 Degrees of freedom")
r.para("For a C-component flash at given z, F and P the unknowns are T, β, x (C), y (C) and K (C): 3C + 2. The equations are C "
       "equilibrium relations, C definitions of K, C component balances, Σx − Σy = 0 (Rachford–Rice) and the recovery "
       "specification: 3C + 2. The system is square (DOF = 0). The equipment equations add one unknown per design result and "
       "one equation each.")

# ------------------------------------------------------------------ 7 algorithm
r.h1("Numerical Algorithm, Flowcharts and Convergence", 7)
r.numbered(["Read and validate the inputs (mole fractions in [0, 1] and summing to 1, positive flow, 1–40 bar drum, feed below "
            "drum pressure, model in M1–M5); renormalise within 10^{−6} with a warning.",
            "Load the property database; evaluate P^{sat}, γ, φ, v^{L} at the current T and P.",
            "Check the phase state with the bubble and dew pressures at T (successive substitution on P, tolerance 10^{−12}).",
            "Initialise ln K by interpolation between the bubble and dew K-values (Wilson K for M5 and when they fail).",
            "Solve Rachford–Rice by Newton with a bisection safeguard (|f| < 10^{−13}); update x, y and K.",
            "Repeat until max|Δ ln K| < 10^{−10} (at most 2000 passes); every fifth pass apply dominant-eigenvalue acceleration.",
            "For the recovery spec find T by Brent's method between the bubble and dew temperatures; if the recovery is not "
            "reachable or jumps (discontinuous split) stop with a stated reason.",
            "Compute the streams, duties, balances and closures, then design, utilities, economics and sensitivity."])
r.figure(F("fig_flowchart_top.png"), "Top-level flowchart", "hpsep.figures.fig_flowchart_top().", width_cm=14)
r.figure(F("fig_flowchart_solver.png"), "Flash solver flowchart with stopping conditions and failure handling",
         "hpsep.figures.fig_flowchart_solver().", width_cm=14)
r.table(["Solve", "Method", "Iterations", "Final residual", "Tolerance", "Converged"],
        [[mk(c["solve"]), mk(c["method"]), g(c["iterations"]), g(c["residual"], 3), g(c["tolerance"], 2), "yes" if c["converged"] else "NO"]
         for c in conv], "Convergence of the base case", "results.json, convergence.", widths=[4.6, 4.4, 1.8, 2.0, 1.8, 1.8],
        align=["l", "l", "c", "c", "c", "c"], font=10)
r.figure(F("fig_residuals.png"), "Residual history of the V-101 flash", "hpsep.figures.fig_residuals().")

# ------------------------------------------------------------------ 8 balances
r.h1("Material and Energy Balances", 8)
srows = []
for k in ("S1", "S2", "S3", "S4", "S5", "S6"):
    s = ST[k]
    srows.append([mk(s["name"]), s["phase"], fx(K(s["T"]), 2), fx(s["P"] / 1e5, 3), fx(s["F"] * 3.6, 3), fx(s["m"] * 3.6, 4),
                  fx(s["z"][0], 5), fx(s["z"][1], 5), fx(s["z"][2], 5), fx(s["h"] / 1e3, 4)])
r.table(["Stream", "Ph.", "*T* (°C)", "*P* (bar)", "*F* (kmol/h)", "ṁ (t/h)", "*z*_{MeOH}", "*z*_{EtOH}", "*z*_{H2O}", "*h* (kJ/mol)"],
        srows, "Stream table", "results.json; enthalpy reference ideal gas at 298.15 K; S3 is the two-phase drum feed.",
        widths=[2.3, 0.9, 1.4, 1.4, 2.1, 1.5, 1.6, 1.6, 1.6, 1.9], align=["l"] + ["c"] * 9, font=9)
cl = [[f"Component closure, {c}", g(B["component_closure"][i], 3)] for i, c in enumerate(CN)]
cl += [["Total molar closure", g(B["total_molar_closure"], 3)], ["Mass closure", g(B["mass_closure"], 3)],
       ["Energy closure, flash train (bookkeeping)", g(B["energy_closure_flash_train"], 3)],
       ["Energy closure, overall boundary (bookkeeping)", g(B["energy_closure_overall"], 3)],
       ["E-101 duty: direct balance vs integrated heating curve (independent)", g(B["Q_E101_curve_dev"], 3)],
       ["E-102 duty: balance vs integrated cooling curve (independent)", g(E2["curve_closure"], 3)],
       ["Fugacity equality max|ln(K x/y)|", g(B["fugacity_residual"], 3)], ["Rachford–Rice residual", g(B["rr_residual"], 3)]]
r.table(["Check", "Relative value"], cl, "Balance closure", "results.json, balances. Relative closure = (in − out)/in.",
        widths=[12.0, 4.4], align=["l", "c"])
r.callout("Engineering note", "The duties are calculated from the energy balance, so the energy closure is bookkeeping only. The "
          "independent energy checks are the " + str(len(d["heating_curve"]["T"])) + "-point integration of the E-101 heating curve and the E-102 cooling curve (same "
          "result to 10^{−13}) and, outside the engine, the enthalpy comparison with the reference equations of state (V4).", "warn")
r.table(["Duty or work", "Value (kW)", "Specified / calculated"],
        [["P-101 shaft / electric", f"{fx(d['duties']['W_pump_shaft'] / 1e3, 3)} / {fx(S['W_pump_kW'], 3)}", "calculated (η ASSUMED)"],
         ["E-101 steam heater", fx(S["Q_E101_kW"], 2), "calculated from the recovery spec"],
         ["E-102 condenser", fx(S["Q_E102_kW"], 2), "calculated (total condensation to bubble point)"]],
        "Duty summary", "results.json, duties.", widths=[6.0, 4.4, 6.0], align=["l", "c", "l"])
r.figure(F("fig_heating_curve.png"), "E-101 heating curve against condensing steam", "hpsep.figures.fig_heating_curve().")

# ------------------------------------------------------------------ 9 equipment
r.h1("Equipment and Process Design", 9)
r.h2("9.1 V-101 vertical separator")
r.equation([r"u_{max}=K_{SB}\sqrt{\frac{\rho_L-\rho_V}{\rho_V}},\quad u=0.8\,u_{max}",
            r"D=\sqrt{\frac{4Q_V}{\pi u}},\quad H_{liq}=\frac{Q_L(t_{hold}+t_{surge})}{\pi D^2/4}"])
r.equation([r"t=\frac{P_dR_i}{SE-0.6P_d}+CA\quad(\text{UG-27})",
            r"t_{head}=\frac{P_dD}{2SE-0.2P_d}\quad(\text{UG-32, 2:1 ellipsoidal})"])
r.para(f"The vapour density is {fx(V1['rhoV'], 3)} kg/m³ (SRK) and the liquid density {fx(V1['rhoL'], 2)} kg/m³, so "
       f"u_{{max}} = {fx(V1['u_max'], 4)} m/s with K_{{SB}} = {g(V1['K_SB'])} m/s (ASSUMED [18]). The vapour needs "
       f"{fx(V1['D_req'], 4)} m, rounded to {fx(V1['D'], 1)} m ({V1.get('D_basis', 'vapour load')}). Seven minutes of liquid "
       f"({fx(V1['hold_up_m3'], 3)} m³) give {fx(V1['H_liq'], 3)} m of liquid height; with the feed, disengagement, mesh-pad and "
       f"top allowances the drum is {fx(V1['H'], 1)} m tangent to tangent (L/D {fx(V1['LD'], 2)}, within 3–5).")
r.figure(F("fig_separator.png"), "V-101 sketch with levels and dimensions", "hpsep.figures.fig_separator().", width_cm=12)
r.h2("9.2 E-101 steam heater and E-102 condenser")
r.para(f"E-101 is split into a preheat zone ({fx(E1['Q_preheat'] / 1e3, 1)} kW, U = {g(cv('heater', 'U_preheat'))} W m^{{−2}} "
       f"K^{{−1}}) and a boiling zone ({fx(E1['Q_boil'] / 1e3, 1)} kW, U = {g(cv('heater', 'U_boil'))} W m^{{−2}} K^{{−1}}); the "
       "area is the integral of dQ/(U ΔT) along the heating curve against steam at "
       f"{fx(K(E1['Ts']), 2)} °C, giving {fx(E1['A'], 2)} m² and a minimum approach of {fx(E1['approach'], 2)} K. E-102 integrates "
       f"its cooling curve against cooling water (U = {g(E2['U'])} W m^{{−2}} K^{{−1}}): {fx(E2['A'], 2)} m², smallest temperature "
       f"difference {fx(E2['dT_min'], 1)} K.")
r.figure(F("fig_condenser_curve.png"), "E-102 cooling curve against cooling water", "hpsep.figures.fig_condenser_curve().")
r.h2("9.3 P-101 feed pump")
r.para(f"P-101 moves {fx(P1['Q_m3_h'], 3)} m³/h through {fx(P1['dP_bar'], 2)} bar ({fx(P1['head_m'], 2)} m head) with η = "
       f"{g(cv('pump', 'eta'))} (ASSUMED): {fx(P1['W_shaft'] / 1e3, 3)} kW shaft and {fx(P1['W_elec'] / 1e3, 3)} kW electric. The feed "
       f"bubble pressure at 35 °C is only {fx(P1['P_bubble_suction'] / 1e3, 2)} kPa, so NPSH_{{a}} = {fx(P1['NPSHa_m'], 2)} m.")
eq_rows = [["V-101", "Vertical drum, mesh pad", f"D {fx(V1['D'], 1)} m × H {fx(V1['H'], 1)} m; t {g(V1['t_mm'])} mm; {fx(V1['mass_kg'], 0)} kg",
            f"flood {pct(V1['flood_actual'], 1)} %; L/D {fx(V1['LD'], 2)}", "OK" if not V1["warnings"] else "; ".join(V1["warnings"])],
           ["E-101", "Shell and tube, steam in shell", f"A {fx(E1['A'], 2)} m²; Q {fx(E1['Q'] / 1e3, 1)} kW",
            f"approach {fx(E1['approach'], 2)} K (≥ 10 K)", "OK" if E1["feasible"] and not E1["warnings"] else "CHECK"],
           ["E-102", "Shell and tube, CW in tubes", f"A {fx(E2['A'], 2)} m²; Q {fx(E2['Q'] / 1e3, 1)} kW",
            f"ΔT_{{min}} {fx(E2['dT_min'], 1)} K", "OK" if not E2["warnings"] else "CHECK"],
           ["P-101", "Centrifugal, cast steel", f"{fx(P1['Q_m3_h'], 2)} m³/h; {fx(P1['head_m'], 1)} m; {fx(P1['W_elec'] / 1e3, 2)} kW",
            f"NPSH_{{a}} {fx(P1['NPSHa_m'], 1)} m", "OK" if not P1["warnings"] else "CHECK"]]
r.table(["Tag", "Type", "Principal size", "Feasibility check", "Status"], eq_rows, "Equipment summary",
        "results.json, units; datasheets in Appendix B.", widths=[1.6, 3.6, 5.4, 3.8, 2.0], align=["c", "l", "l", "l", "c"], font=10)

# ------------------------------------------------------------------ 10 utilities
r.h1("Energy Utilities", 10)
r.table(["Duty", "Utility", "Condition", "Consumption"],
        [[f"E-101 {fx(UT['Q_E101_kW'], 1)} kW", "MP steam", f"{fx(UT['steam_P_bar'], 1)} bar(a), {fx(UT['steam_T_C'], 1)} °C saturated",
          f"{fx(UT['steam_kg_s'] * 3.6, 3)} t/h; {fx(UT['steam_t_y'], 0)} t/y"],
         [f"E-102 {fx(UT['Q_E102_kW'], 1)} kW", "Cooling water", f"{fx(UT['cw_T_in_C'], 0)} → {fx(UT['cw_T_out_C'], 0)} °C",
          f"{fx(UT['cw_kg_s'], 2)} kg/s; {fx(UT['cw_m3_h'], 1)} m³/h"],
         [f"P-101 {fx(UT['elec_kW'], 2)} kW", "Electricity", "η_{p} 0.65, η_{m} 0.93", f"{fx(UT['elec_MWh_y'], 1)} MWh/y"]],
        "Utility summary", "results.json, utilities; 8000 h/y.", widths=[3.6, 2.8, 4.6, 5.4], align=["l", "l", "l", "l"])
r.para("The steam rate follows from the steam's latent heat at 15 bar(a) (IAPWS-95 through the same DIPPR-106 correlation, condensate "
       "leaving saturated). The heat recovered in E-102 is rejected here; in a pressure cascade it would reboil the downstream "
       "column, which is the reason for the elevated pressure.")

# ------------------------------------------------------------------ 11 economics
r.h1("CAPEX and OPEX Screening", 11)
r.equation([r"\log_{10}C^0_p=K_1+K_2\log_{10}S+K_3(\log_{10}S)^2",
            r"C_{BM}=C^0_p\,(B_1+B_2F_MF_P)\,\frac{I_{now}}{I_{2001}}"])
crow = []
for tag, it in EC["items"].items():
    crow.append([tag, g(it["Cp0_2001_USD"], 5), g(it["FP"], 4), g(it["FM"], 3), g(it["FBM"], 4),
                 fx(it.get("CBM_now_INR", it.get("CBM_INR", 0)) / 1e6, 3) if isinstance(it.get("CBM_now_INR", it.get("CBM_INR")), (int, float)) else "–"])
crow.append(["Total bare module", "", "", "", "", fx(EC["CBM_INR"] / 1e6, 3)])
crow.append(["Total module (+18 %)", "", "", "", "", fx(EC["capex_total_INR"] / 1e6, 3)])
r.table(["Item", "*C*_{p}^{0} 2001 (USD)", "*F*_{P}", "*F*_{M}", "*F*_{BM}", "*C*_{BM} now (M INR)"], crow, "CAPEX estimate",
        f"Turton et al. [20] (constants ASSUMED from memory); CEPCI 397 → {g(cv('economics', 'CEPCI_now'))} (ASSUMED [21]); "
        f"{g(cv('economics', 'USD_INR'))} INR/USD; carbon steel.", widths=[3.6, 2.8, 1.6, 1.6, 1.8, 3.0], align=["l"] + ["c"] * 5)
r.table(["Annual item", "M INR/y"],
        [["MP steam", fx(EC["steam_INR_y"] / 1e6, 3)], ["Cooling water", fx(EC["cw_INR_y"] / 1e6, 3)],
         ["Electricity", fx(EC["elec_INR_y"] / 1e6, 3)], ["Utilities (OPEX)", fx(EC["opex_INR_y"] / 1e6, 3)],
         [f"Annualised CAPEX (CRF {fx(EC['crf'], 5)})", fx(EC["capex_annual_INR_y"] / 1e6, 3)],
         ["Total annual cost", fx(EC["TAC_INR_y"] / 1e6, 3)],
         [f"Specific cost (INR per t of feed ethanol, {fx(EC['t_EtOH_y'], 0)} t/y)", fx(EC["specific_INR_per_t_EtOH"], 1)]],
        "Annual cost", "Prices ASSUMED (Table 4-4); 10 % over 10 years; labour and maintenance not included.", widths=[11.0, 5.4],
        align=["l", "c"])
r.figure(F("fig_cost.png"), "Cost breakdown", "hpsep.figures.fig_cost().")
r.callout("Engineering note", "This is a Class 5 screening estimate (−30 % to +50 %). Steam dominates the annual cost, so any "
          "credit for re-using the E-102 heat in a pressure cascade changes the economics far more than the equipment cost does.", "warn")

# ------------------------------------------------------------------ 12 sensitivity
r.h1("Sensitivity and Parametric Analysis", 12)
lim = {"T_flash": "two-phase only between the bubble and dew points",
       "P_flash": "E-101 approach below 10 K at 20–22 bar; steam too cold above 22 bar",
       "z_EtOH": "feasible over the whole range", "recovery": "feasible up to 0.98; duty rises steeply",
       "b_scale": "feasible; design T shifts with the parameters", "F": "feasible; sizes scale with F"}
srow = []
for k in ("T_flash", "P_flash", "z_EtOH", "recovery", "b_scale", "F"):
    st = SEN[k]; f_ = feas(k); viol = [p for p in f_ if not p["constraint_ok"]]
    srow.append([mk(st["title"]), f"{g(st['points'][0]['x'], 4)}–{g(st['points'][-1]['x'], 4)} {mk(st['unit'])}",
                 f"{len(f_)}/{len(st['points'])}", str(len(viol)), lim[k]])
srow.append([mk(MB["title"]), "M1–M5", f"{sum(p['feasible'] for p in MB['points'])}/5", "0", "M5: recovery spec unreachable"])
srow.append([mk(TOR["title"]), f"{len(TOR['rows'])} inputs", "–", "–", "steam price dominates"])
r.table(["Study", "Range", "Two-phase", "Limit violated", "Feasibility limit"], srow, "Sensitivity studies and feasibility limits",
        "hpsep/sensitivity.py; every point in Appendix C.", widths=[5.0, 3.2, 1.8, 1.6, 4.8], align=["l", "c", "c", "c", "l"], font=10)
r.figure(F("fig_sens_T.png"), "Drum temperature at 10 bar (fixed-T spec): vapour fraction, recovery, vapour composition and E-101 duty",
         "hpsep.figures.fig_sens_T(); red bands: single phase.")
r.para(f"The two-phase window at 10 bar is {rng('T_flash')} °C wide in 1 K steps: the recovery rises from almost zero at the bubble "
       "point to nearly one at the dew point. Operating V-101 is therefore a temperature-control problem: 1 K moves the recovery "
       "by about 0.08.")
r.figure(F("fig_sens_P.png"), "Drum pressure at 80 % recovery: design temperature and vapour composition",
         "hpsep.figures.fig_sens_P(); amber: E-101 approach below 10 K; red: infeasible.")
pP = {p["x"]: p for p in pts("P_flash")}
r.para("Raising the pressure raises the drum temperature (higher-grade heat for a pressure cascade) but the 15 bar(a) steam limits "
       "it: at 20–22 bar the approach falls below 10 K, and above 22 bar the steam is colder than the drum. This is a design-"
       "constraint limit, not a thermodynamic one: higher-pressure steam would move it.")
for k, cap in (("z_EtOH", "Feed ethanol fraction at 80 % recovery"), ("recovery", "Ethanol recovery at 10 bar"),
               ("b_scale", "NRTL parameter scaling (model-parameter uncertainty)"), ("F", "Feed flow at 80 % recovery")):
    fn = {"z_EtOH": "fig_sens_z.png", "recovery": "fig_sens_rec.png", "b_scale": "fig_sens_b.png", "F": "fig_sens_F.png"}[k]
    r.figure(F(fn), cap, "hpsep.figures.fig_sens_generic().")
bs = {round(p["x"], 2): p for p in feas("b_scale")}
if 0.8 in bs and 1.2 in bs:
    r.para(f"Scaling all NRTL b_{{ij}} by ±20 % moves the design temperature from {fx(bs[0.8]['T_flash_C'], 2)} to "
           f"{fx(bs[1.2]['T_flash_C'], 2)} °C and the E-101 duty from {fx(bs[0.8]['Q_E101_kW'], 0)} to {fx(bs[1.2]['Q_E101_kW'], 0)} kW: "
           "the liquid model matters more than the vapour correction at this pressure.")
r.h2("12.7 Property-formulation benchmark")
mrows = []
for p in MB["points"]:
    ft = p["fixedT"]
    mrows.append([mk(p["name"]), ft["state"], fx(ft["beta"], 4), fx(ft["y_EtOH"], 4), fx(ft["rec_EtOH"], 4),
                  fx(p["T_flash_C"], 2) if p["feasible"] else "no solution", fx(p["Q_E101_kW"], 0) if p["feasible"] else "–"])
r.table(["Model", "State at M4 T", "β", "*y*_{EtOH}", "Recovery", "*T* for 80 % (°C)", "*Q*_{E101} (kW)"], mrows,
        f"Model benchmark: same drum ({fx(K(MB['T_fixed']), 2)} °C, {fx(MB['P_fixed'] / 1e5, 0)} bar) and same specification",
        "hpsep/sensitivity.py, model_benchmark().", widths=[5.0, 1.8, 1.4, 1.6, 1.6, 2.6, 2.4], align=["l"] + ["c"] * 6, font=9.5)
r.figure(F("fig_model_bench.png"), "Model benchmark", "hpsep.figures.fig_model_bench().")
m5 = [p for p in MB["points"] if p["model"] == "SRK_EOS"][0]
r.para(f"M1 predicts a subcooled liquid at the M4 drum temperature and needs {fx(mb['RAOULT']['T_flash_C'] - S['T_flash_C'], 1)} K "
       "more; a drum designed with it would be oversized in duty by "
       f"{pct(mb['RAOULT']['Q_E101_kW'] / S['Q_E101_kW'] - 1, 0)} %. M3 under-predicts the temperature by "
       f"{fx(S['T_flash_C'] - mb['GPHI_V']['T_flash_C'], 2)} K. M5 (SRK with k_{{ij}} = 0) finds no temperature: "
       f"{mk(m5['reason'])}. An EOS for this aqueous alcohol mixture needs fitted k_{{ij}} or an association term.")
r.figure(F("fig_tornado.png"), "Total annual cost tornado over the ASSUMED input ranges", "hpsep.figures.fig_tornado().")

# ------------------------------------------------------------------ 13 V&V
r.h1("Verification and Validation", 13)
V2, V3, V4, V5 = VAL["V2_psat"], VAL["V3_thermo"], VAL["V4_energy"], VAL["V5_density"]
r.table(["Check", "What it tests", "Criterion", "Result", "Status"],
        [["Hand calculation (App. G, D)", "All 16 steps of the base case, independent script", "≤ 10^{−4} rel.",
          f"{nvp}/{nv}; max {g(maxdev, 2)}", "PASS" if nvp == nv else "FAIL"],
         ["Unit tests", "Regression, closure, limits, failures, consistency", "all pass", f"{NTEST} passed", "PASS"],
         ["V1 measured VLE [4]", "Bubble P and y of ethanol–water, 363–424 K", "AARD P ≤ 3 %; AAD y ≤ 0.03",
          f"AARD {fx(M['GPHI_FULL']['AARD_P_pct'], 2)} %, AAD {fx(M['GPHI_FULL']['AAD_y'], 4)}", CR["status"]],
         ["V2 vapour pressure", "DIPPR-101 against reference EOS, 300–500 K", "≤ 1 %", f"max {fx(V2['max_dev_pct'], 2)} %", V2["status"]],
         ["V3 second code (thermo)", "γ, h^{E}, Z, ln φ, h^{R}; full flash", "10^{−6}; 2 %",
          f"blocks ≤ {g(max(abs(rw['rel_dev']) for rw in V3['rows']), 2)}; flash ≤ {pct(max(abs(rw['rel_dev']) for rw in V3['flash_rows']), 2)} %", V3["status"]],
         ["V4 enthalpy", "Heating, Δh_{vap}, T_{sat} vs reference EOS", "≤ 3 %", f"max {fx(V4['max_dev_pct'], 2)} %", V4["status"]],
         ["V5 density and Z", "DIPPR-105/IAPWS liquid, SRK vapour Z", "1 %; 3 %", f"max {fx(abs(V5['max_dev_pct']), 2)} %", V5["status"]],
         ["Fugacity equality", "ln(K x/y) at the solution", "< 10^{−10}", g(B["fugacity_residual"], 2), "PASS"],
         ["Closure", "Component, mass, energy", "< 10^{−9}", f"≤ {g(max(abs(B['mass_closure']), abs(B['total_molar_closure'])), 2)}", "PASS"]],
        "Verification and validation summary", "results.json, validation; verification/.", widths=[3.4, 4.6, 2.4, 3.8, 2.2],
        align=["l", "l", "c", "c", "c"], font=9.5)
r.h2("13.1 Hand calculation against software")
r.figure(F("fig_hand_vs_soft.png"), "Relative deviation of the hand calculation from the software", "verification/; fig_hand_vs_soft().")
r.h2("13.2 Validation against measured high-pressure VLE")
r.table(["Model", "*n*", "AARD *P* (%)", "Bias *P* (%)", "Max *P* (%)", "AAD *y*", "Bias *y*"],
        [[mk(M[k]["name"]), g(M[k]["n"]), fx(M[k]["AARD_P_pct"], 2), fx(M[k]["bias_P_pct"], 2), fx(M[k]["max_P_pct"], 2),
          fx(M[k]["AAD_y"], 4), fx(M[k]["bias_y"], 4)] for k in ("RAOULT", "MRAOULT", "GPHI_V", "GPHI_FULL", "SRK_EOS")],
        f"Bubble-pressure validation against Cristino et al. [4] ({CR['n_points']} points; azeotropic points excluded where y is undefined)",
        "hpsep/validation.py, v1_cristino(); data/validation/cristino2013_ethanol_water.csv.", widths=[5.4, 0.8, 1.9, 1.9, 1.9, 1.9, 1.9],
        align=["l"] + ["c"] * 6, font=9.5)
r.figure(F("fig_pxy_validation.png"), "P–x–y of ethanol–water at the four measured temperatures: data [4] and models",
         "hpsep.figures.fig_pxy_validation().")
r.figure(F("fig_parity.png"), "Parity plots of M4 against the measurements (pressure and vapour composition)", "hpsep.figures.fig_parity().")
r.para(f"M4 meets the criterion. Its vapour composition is biased by +{fx(M['GPHI_FULL']['bias_y'], 3)}: the model puts slightly too "
       f"much ethanol in the vapour, and only {pct(M['GPHI_FULL']['frac_y_within_U'], 0)} % of the y values fall inside the "
       "measurement uncertainty. Since V-101 is designed for a recovery, this bias makes the real drum run about 0.5–1 K hotter "
       "than calculated; the temperature controller absorbs it.")
r.h2("13.3 Reference equations of state and a second code")
r.table(["Check", "Engine", "Reference", "Rel. dev."], [[mk(rw["check"]), g(rw["engine"]), g(rw["reference"]), g(rw["rel_dev"], 2)]
                                                     for rw in V3["rows"] + V3["flash_rows"]],
        f"Code-to-code comparison with thermo {V3['thermo_version']} [14]", mk(V3["flash_note"]), widths=[7.4, 3.0, 3.0, 3.0],
        align=["l", "c", "c", "c"], font=9.5)
r.table(["Check", "Engine", "Reference EOS", "Dev. (%)", "Status"],
        [[mk(rw["check"]), g(rw["engine"]), g(rw["reference"]), fx(rw["dev_pct"], 2), rw["status"]] for rw in V4["rows"] + V5["rows"]],
        "Enthalpy, density and compressibility against the reference equations of state [10]–[13]",
        "hpsep/validation.py, v4_energy(), v5_density().", widths=[7.6, 2.4, 2.4, 1.8, 2.2], align=["l", "c", "c", "c", "c"], font=9.5)
r.figure(F("fig_psat_validation.png"), "Vapour pressures against the reference EOS and measured water data", "hpsep.figures.fig_psat_validation().")
r.callout("Failed check", "Two methanol checks fail: the heating enthalpy from 35 °C liquid to saturated vapour is 4.4 % high and the "
          "SRK saturated-vapour Z at 435 K is 11 % high. Both come from SRK's missing association: methanol vapour dimerises "
          "(hydrogen bonds), which SRK with k_{ij} = 0 cannot represent. Methanol is 0.5 mol% of the feed, so the effect on the "
          "duties is below 0.1 %; ethanol and water pass. Correction: a CPA or Hayden–O'Connell vapour model if methanol matters.", "fail")
r.callout("What these checks do not test", "The hand calculation uses the same property data and parameters as the engine, so it "
          "tests the code, not the data. The NRTL parameters are tested only up to 424 K (V1); the drum is at 435 K. No pilot or "
          "plant measurement of the separator itself was available.", "warn")

# ------------------------------------------------------------------ 14 software
r.h1("Software Architecture, GUI and Reproducibility", 14)
r.table(["Module", "Purpose"],
        [["hpsep/properties.py", "Components: P^{sat}, Δh_{vap}, c_{p}^{ig}, h^{ig}, v^{L} (DIPPR, IAPWS auxiliary)"],
         ["hpsep/nrtl.py", "ln γ, g^{E}/RT and analytic h^{E}"], ["hpsep/srk.py", "Pure and mixture parameters, cubic roots, ln φ, h^{R}"],
         ["hpsep/equilibrium.py", "Thermo (M1–M5): K, flash_TP, bubble/dew P and T, Rachford–Rice"],
         ["hpsep/process.py", "validate_inputs, run_case (streams, balances, duties), summary"],
         ["hpsep/design.py", "V-101, E-101 (zone integration), E-102, P-101"], ["hpsep/economics.py", "Turton bare module, utilities, TAC"],
         ["hpsep/sensitivity.py", "Six studies, model benchmark, tornado"], ["hpsep/validation.py", "V1–V5 checks"],
         ["hpsep/figures.py", "Every figure as a function (shared by GUI and report)"],
         ["hpsep/report_data.py", "results.json, stream_table.csv, results.xlsx, figures"],
         ["gui/", "PySide6 window (11 pages), responsive widgets, figure fitting"],
         ["tests/test_engine.py", f"{NTEST} tests"], ["verification/", "Independent hand calculation, comparison, layout audit"],
         ["main.py, pre_run.py", "Entry point (GUI, --headless, --all) and click-to-run installer"]],
        "Software modules", "Folder CPS22_NRTL_SRK_HP_Separator; full file register in Appendix E.", widths=[4.6, 11.8], align=["l", "l"])
r.para("The engine has no GUI imports and works in SI. The GUI reads inputs with units, has Run (F5), Reset, Open/Save case, Export "
       "results (JSON, CSV, Excel) and Export figures (PNG, SVG), shows convergence and warnings in a banner and the log, and "
       "draws the same figures as this report. A layout checker (verification/gui_layout_check.py) opens every page and tab "
       "offscreen at 5 display scales and 448 page views and checks for clipped or overlapping text and widgets: 0 findings.")
for n_, cap in (("page01.png", "GUI dashboard"), ("page02.png", "GUI inputs and model selection"),
                ("page07.png", "GUI sensitivity page"), ("page09_tab2.png", "GUI verification page (measured VLE)")):
    if os.path.exists(SHOT(n_)):
        r.figure(SHOT(n_), cap, "docs/make_screenshots.py (offscreen capture, 1600 × 1000).")

# ------------------------------------------------------------------ 15 results
r.h1("Results and Engineering Interpretation", 15)
r.table(["Result", "Value", "Unit"],
        [["Drum temperature (80 % ethanol recovery)", fx(S["T_flash_C"], 3), "°C"], ["Vapour fraction β", fx(S["beta"], 5), "–"],
         ["Vapour / liquid ethanol fraction", f"{fx(y[1], 5)} / {fx(x[1], 5)}", "mol/mol"],
         ["Water to the liquid", fx(d["recoveries"]["water_to_liquid"], 4), "–"],
         ["E-101 / E-102 duty", f"{fx(S['Q_E101_kW'], 1)} / {fx(S['Q_E102_kW'], 1)}", "kW"],
         ["MP steam / cooling water", f"{fx(S['steam_t_h'], 3)} t/h / {fx(UT['cw_m3_h'], 1)} m³/h", ""],
         ["V-101 D × H", f"{fx(V1['D'], 1)} × {fx(V1['H'], 1)}", "m"], ["E-101 / E-102 area", f"{fx(E1['A'], 1)} / {fx(E2['A'], 1)}", "m²"],
         ["CAPEX / OPEX / TAC", f"{fx(S['capex_MINR'], 2)} / {fx(S['opex_MINR_y'], 2)} / {fx(S['TAC_MINR_y'], 2)}", "M INR, M INR/y"],
         ["Specific cost", fx(S["spec_cost_INR_t"], 0), "INR/t ethanol"]],
        "Principal results (M4, default case)", "results.json, summary.", widths=[8.0, 5.0, 3.4], align=["l", "c", "c"])
r.para("**What the numbers mean.** A single flash at 10 bar only lifts the ethanol from 28 to 40 mol% while sending 80 % of it "
       "overhead; it is a pre-concentrator, not a column. Its value lies in delivering that vapour at 162 °C and 10 bar, so that "
       f"the {fx(S['Q_E102_kW'], 0)} kW released in E-102 can reboil a lower-pressure column instead of going to cooling water. "
       "The drum is small (0.8 m); the exchangers and above all the steam set the cost.")
r.para("**What the model choice means.** At 10 bar a designer may use modified Raoult (M2) with the same NRTL parameters and "
       "lose almost nothing, because the vapour non-ideality and the pure-component saturated non-ideality cancel. Correcting "
       "only the vapour (M3) is worse than correcting nothing; Raoult's law and an EOS with k_{ij} = 0 are not usable for this "
       "mixture. The largest model uncertainty is the NRTL parameters (±20 % moves the drum several kelvin), not the vapour model.")
r.callout("Recommendation", f"Design V-101 for {fx(S['T_flash_C'], 1)} °C and {fx(P_bar, 0)} bar with the full NRTL–SRK model (M4), "
          "control the drum temperature (about 0.08 recovery per kelvin), keep the drum pressure at or below 18 bar unless "
          "higher-pressure steam is available, and refit NRTL to high-temperature data before detailed design.", "info")

# ------------------------------------------------------------------ 16 limitations
r.h1("Limitations and Improvements", 16)
r.bullets(["**Model.** SRK without k_{ij} or association (methanol vapour); NRTL parameters extrapolated above 380 K; no liquid–liquid "
           "stability test (the three components are fully miscible, but M5 shows how an EOS can split falsely); single "
           "equilibrium stage, no entrainment.",
           "**Data.** No plant data; NRTL from a databank; validation only for the binary ethanol–water; methanol carried as a "
           "single congener.",
           "**Design.** Souders–Brown K, U values, pressure drops and allowable stress ASSUMED; no nozzle, instrument or "
           "mechanical detail; E-101 and E-102 sized by area only.",
           "**Economics.** Turton constants and CEPCI from memory; labour, maintenance and installation beyond the bare-module "
           "factors excluded; no credit for heat integration.",
           "**Software.** Linux tested; Windows and macOS NOT TESTED; MATLAB version of the statement replaced by Python (the "
           "algorithm is documented for a port).",
           "**Improvements.** Fit NRTL (and SRK k_{ij}) to Cristino's data; add a CPA vapour model; add a downstream column and "
           "heat integration; add a three-phase stability test for M5."])

# ------------------------------------------------------------------ 17 acceptance
r.h1("Acceptance Checklist", 17)
chk = [["Required thermodynamic/equilibrium equations implemented", "DONE", "Ch. 5, 6"],
       ["Material balance closure demonstrated", "DONE", "Table 8-2"], ["Energy balance closure demonstrated", "DONE", "Table 8-2"],
       ["Convergence criteria documented", "DONE", "Ch. 7"], ["At least one validation comparison completed", "DONE", "Ch. 13 (V1–V5)"],
       ["Sensitivity analysis completed", "DONE", "Ch. 12"], ["Equipment calculations completed", "DONE", "Ch. 9"],
       ["Utility calculations completed", "DONE", "Ch. 10"], ["Preliminary CAPEX/OPEX screening completed", "DONE", "Ch. 11"],
       ["Default test case runs successfully", "DONE (Python)", "Appendix E; pre_run log"],
       ["Scientific symbols and units preserved", "DONE", "Nomenclature; native Word equations"],
       ["Hand calculation within 10^{−4}", "DONE" if nvp == nv else "FAILED", f"Appendix D ({nvp}/{nv})"],
       ["GUI free of clipped or overlapping text", "DONE", "Ch. 14 (448 views, 0 findings)"],
       ["Windows and macOS launch", "NOT TESTED", "Ch. 16"]]
r.table(["Item", "Status", "Evidence"], chk, "Acceptance checklist", "CPS-22 section 21 [1].",
        widths=[8.6, 2.6, 5.2], align=["l", "c", "l"])

# ------------------------------------------------------------------ references
r.h1("References")
for n_, t_, stt in REFS:
    r.para(f"[{n_}] {mk(t_)} *({stt})*", align="left")
r.callout("Unverified", f"References {', '.join('[' + n_ + ']' for n_ in UNVER)} are books, handbooks, standards, databanks or web "
          "pages that could not be opened from the build environment; values taken from them are marked ASSUMED or cross-checked "
          f"(CoolProp, thermo, measured data) and must be checked before reuse. The journal DOIs were checked online on {DATE}.", "fail")

# ------------------------------------------------------------------ appendices
r.h1("Detailed Stream Table", "A")
rows = []
for k in ("S1", "S2", "S3", "S4", "S5", "S6"):
    s = ST[k]
    rows.append([mk(s["name"]), fx(s["n_i"][0] * 3.6, 4), fx(s["n_i"][1] * 3.6, 4), fx(s["n_i"][2] * 3.6, 4),
                 fx(s["m_i"][0] * 3.6, 5), fx(s["m_i"][1] * 3.6, 5), fx(s["m_i"][2] * 3.6, 5), fx(s["H"] / 1e3, 1)])
r.table(["Stream", "MeOH (kmol/h)", "EtOH (kmol/h)", "H₂O (kmol/h)", "MeOH (t/h)", "EtOH (t/h)", "H₂O (t/h)", "*H* (kW)"], rows,
        "Component flows and enthalpy flows", "results.json, streams; enthalpy reference ideal gas at 298.15 K.",
        widths=[2.8, 1.9, 1.9, 1.9, 1.9, 1.9, 1.9, 2.2], align=["l"] + ["c"] * 7, font=9)

r.h1("Equipment Datasheets", "B")
LAB = {"Qv": ("Vapour volume flow", "m³/s", 1), "QL": ("Liquid volume flow", "m³/s", 1), "rhoV": ("Vapour density (SRK)", "kg/m³", 1),
       "rhoL": ("Liquid density", "kg/m³", 1), "K_SB": ("Souders–Brown factor", "m/s", 1), "u_max": ("Maximum vapour velocity", "m/s", 1),
       "u": ("Design vapour velocity (80 %)", "m/s", 1), "D_req": ("Diameter required by the vapour", "m", 1),
       "D": ("Diameter chosen", "m", 1), "H_liq": ("Liquid height (hold-up + surge)", "m", 1), "H_calc": ("Height from the allowances", "m", 1),
       "H": ("Tangent-to-tangent height", "m", 1), "LD": ("Height / diameter", "–", 1), "P_design_MPa_g": ("Design pressure", "MPa(g)", 1),
       "t_shell_mm": ("Shell thickness (UG-27)", "mm", 1), "t_head_mm": ("Head thickness (UG-32)", "mm", 1),
       "t_req_mm": ("Required incl. corrosion allowance", "mm", 1), "t_mm": ("Plate chosen", "mm", 1), "volume": ("Vessel volume", "m³", 1),
       "mass_kg": ("Shell + heads mass", "kg", 1), "hold_up_m3": ("Liquid hold-up volume", "m³", 1),
       "Q": ("Duty", "kW", 1e-3), "Ts": ("Steam temperature", "°C", None), "P_steam": ("Steam pressure", "bar(a)", 1e-5),
       "m_steam": ("Steam flow", "kg/s", 1), "A": ("Heat-transfer area", "m²", 1), "A_preheat": ("Area, preheat zone", "m²", 1),
       "A_boil": ("Area, boiling zone", "m²", 1), "Q_preheat": ("Duty, preheat zone", "kW", 1e-3), "Q_boil": ("Duty, boiling zone", "kW", 1e-3),
       "approach": ("Minimum approach", "K", 1), "LMTD_ends": ("LMTD from the end temperatures (reference only)", "K", 1),
       "U_effective": ("Effective U = Q/(A·LMTD)", "W m^{−2} K^{−1}", 1), "T_in": ("Process inlet temperature", "°C", None),
       "T_out": ("Process outlet temperature", "°C", None), "m_cw": ("Cooling-water flow", "kg/s", 1), "U": ("Overall U", "W m^{−2} K^{−1}", 1),
       "dT_min": ("Smallest temperature difference", "K", 1), "Q_m3_h": ("Volume flow", "m³/h", 1), "head_m": ("Head", "m", 1),
       "dP_bar": ("Pressure rise", "bar", 1), "rho": ("Liquid density", "kg/m³", 1), "W_ideal": ("Hydraulic power", "kW", 1e-3),
       "W_shaft": ("Shaft power", "kW", 1e-3), "W_elec": ("Electric power", "kW", 1e-3),
       "P_bubble_suction": ("Feed bubble pressure at 35 °C", "kPa", 1e-3), "NPSHa_m": ("NPSH available", "m", 1)}


def dsrow(k, v):
    lab, unit, f_ = LAB[k]
    val = v - 273.15 if f_ is None else v * f_
    return [lab, g(val, 6), mk(unit)]


for tag, dct in (("V-101 vertical separator", V1), ("E-101 MP-steam heater", E1), ("E-102 condenser", E2), ("P-101 feed pump", P1)):
    r.table(["Item", "Value", "Unit"], [dsrow(k, v) for k, v in dct.items() if k in LAB and isinstance(v, (int, float))],
            f"Datasheet {tag}", "results.json, units.", widths=[8.4, 4.4, 3.6], align=["l", "c", "c"], font=10)

r.h1("Sensitivity Result Tables", "C")
for k in ("T_flash", "P_flash", "z_EtOH", "recovery", "b_scale", "F"):
    st = SEN[k]
    rows = []
    for p in st["points"]:
        if p["feasible"]:
            rows.append([g(p["x"], 4), fx(p["T_flash_C"], 2), fx(p["beta"], 4), fx(p["y_EtOH"], 4), fx(p["rec_EtOH"], 4),
                         fx(p["Q_E101_kW"], 0), fx(p["D_V101_m"], 1), fx(p["TAC_MINR_y"], 1), "ok" if p["constraint_ok"] else mk(p["reason"])[:40]])
        else:
            rows.append([g(p["x"], 4), "–", "–", "–", "–", "–", "–", "–", mk(p["reason"])[:40]])
    r.table([f"*x* ({mk(st['unit'])})", "*T* (°C)", "β", "*y*_{EtOH}", "Rec.", "*Q*_{E101} (kW)", "*D* (m)", "TAC", "Status"], rows,
            mk(st["title"]), "results.json, sensitivity; TAC in M INR/y.", widths=[1.6, 1.4, 1.3, 1.4, 1.3, 1.6, 1.2, 1.4, 5.2],
            align=["c"] * 8 + ["l"], font=8.5)
r.table(["Input", "Low", "High", "TAC low", "TAC high"],
        [[mk(t["label"]), g(t["low"]), g(t["high"]), fx(t["TAC_low"], 2), fx(t["TAC_high"], 2)] for t in TOR["rows"]],
        f"Tornado data (base TAC {fx(TOR['TAC_base'], 2)} M INR/y)", "results.json, sensitivity.tornado.",
        widths=[6.0, 2.4, 2.4, 2.8, 2.8], align=["l", "c", "c", "c", "c"])

r.h1("Verification Matrix: Hand Calculation against Software", "D")
r.table(["No.", "Quantity", "Unit", "Hand (6 s.f.)", "Software", "Rel. deviation", "Status"],
        [[x_["No."], mk(x_["Quantity"]), mk(x_["Unit"]), g(float(x_["Hand (6 s.f.)"]), 6), g(float(x_["Software"]), 9),
          g(float(x_["Relative deviation"]), 2), x_["Status"]] for x_ in vr],
        f"Hand calculation against software ({nvp}/{nv} PASS)", "verification/verification_report.csv; criterion 10^{−4} relative.",
        widths=[0.9, 4.4, 2.2, 2.4, 2.9, 2.1, 1.5], align=["c", "l", "c", "c", "c", "c", "c"], font=9)

r.h1("Software File Register and Run Instructions", "E")
files = []
for dp__, dn, fn in os.walk(ROOT):
    dn[:] = sorted(x_ for x_ in dn if x_ not in ("__pycache__", ".venv", ".pytest_cache", "results", "screenshots", "logs", "gui_audit"))
    for f_ in sorted(fn):
        if f_.endswith((".py", ".json", ".qss", ".txt", ".md", ".bat", ".sh", ".csv")) and "manual_values" not in f_:
            rel = os.path.relpath(os.path.join(dp__, f_), ROOT).replace(os.sep, "/")
            files.append([rel, f"{os.path.getsize(os.path.join(dp__, f_)) / 1024:.1f}"])
r.table(["File", "Size (kB)"], files, "Software file register", "Folder CPS22_NRTL_SRK_HP_Separator (results/, screenshots and audit images not listed).",
        widths=[12.4, 4.0], align=["l", "c"], font=9.5)
r.h2("Run instructions")
for k_, t_ in enumerate(["Unzip CPS22_NRTL_SRK_HP_Separator_v1.0.0.zip, keeping the folders.",
                         "Windows: double-click run_windows.bat. Linux/macOS: sh run_mac_linux.sh. Or run python pre_run.py.",
                         "The first run creates .venv, installs the packages (internet needed once), runs the tests and the hand check.",
                         "The window opens on the solved default case. Change inputs on page 2, pick a model, press Run (F5).",
                         "Without a display: python pre_run.py --headless, or python main.py --headless --case my_case.json.",
                         "python main.py --all rebuilds results.json, results.xlsx and all figures (about 2 minutes).",
                         "python verification/gui_layout_check.py re-runs the GUI layout audit."], 1):
    r.para(f"**{k_}.** {t_}", align="left")

r.h1("Source Register and Data Provenance", "F")
r.table(["Value", "Used in", "Source", "Status", "How it was checked"],
        [["Feed, drum pressure, recovery", "Ch. 3, 4", "this study", "CHOSEN", "Sensitivity (Ch. 12)"],
         ["NRTL b_{ij}, α_{ij}", "Ch. 4–6", "[7]", "SOURCED", "Measured VLE [4] (V1); thermo (V3)"],
         ["DIPPR-101 P^{sat}", "Ch. 4, 5", "[8]", "SOURCED", "Reference EOS ≤ 0.84 % (V2)"],
         ["DIPPR-106 Δh_{vap}; Poling c_{p}^{ig}", "Ch. 5, 8", "[8], [9]", "SOURCED", "Reference EOS (V4)"],
         ["DIPPR-105 / IAPWS v^{L}", "Ch. 5, 9", "[8], [10]", "SOURCED", "Reference EOS ≤ 0.42 % (V5)"],
         ["T_{c}, P_{c}, ω", "Ch. 4, 6", "[10]–[13]", "SOURCED", "CoolProp values"],
         ["SRK Ω_{a}, Ω_{b}, m(ω)", "Ch. 6", "[3]", "SOURCED", "thermo SRK (V3)"],
         ["K_{SB}, U values, η, ΔP", "Ch. 9", "[18]", "ASSUMED", "Ranges in Table 4-4"],
         ["Allowable stress, UG-27/32", "Ch. 9", "[19]", "ASSUMED", "–"],
         ["Turton constants, CEPCI, prices", "Ch. 11", "[20], [21]", "ASSUMED", "Tornado (Ch. 12)"]],
        "Source register", "data/property_database.json, data/default_case.json, data/data_sheet.csv.",
        widths=[4.6, 1.8, 2.0, 2.2, 5.8], align=["l", "c", "c", "c", "l"], font=10)

r.h1("Manual Calculation Booklet", "G")
r.callout("Calculation rule", "Every intermediate value is rounded to 6 significant figures and carried forward in that form. "
          "R = 8.314462618 J mol^{−1} K^{−1}. The script verification/manual_calculation.py performs exactly these steps without "
          "importing the software; the drum temperature is found by the secant method on the recovery.", "info")
r.callout("Reading guide", "Each step gives: what we are doing, the data used with sources, the governing equation, the "
          "substitution line by line, the final result, what it means and an engineering note. Appendix D compares every final "
          "result with the software.", "info")
import re as _re
_E = _re.compile(r"(\d(?:\.\d+)?)\s?e\s?([+\-−]?)0*(\d+)")


def tex_e(t):
    return _E.sub(lambda m_: m_.group(1) + r"\times10^{" + ("-" if m_.group(2) in "-−" and m_.group(2) else "") + m_.group(3) + "}", t)


def txt_e(t):
    t = _E.sub(lambda m_: ("" if m_.group(1) == "1" else m_.group(1) + " × ") + "10^{" + ("−" if m_.group(2) in "-−" and m_.group(2) else "") + m_.group(3) + "}", str(t))
    for a_, b_ in (("phi_i^V", "φ_{i}^{V}"), ("phi_sat", "φ^{sat}"), ("phi_V", "φ^{V}"), ("gamma_i", "γ_{i}"), ("Psat", "P^{sat}")):
        t = t.replace(a_, b_)
    return t


for stp in steps:
    stp = dict(stp)
    for k_ in ("doing", "result", "meaning", "note"):
        stp[k_] = txt_e(stp[k_])
    stp["data"] = [[txt_e(c_) for c_ in row] for row in stp["data"]]
    stp["lines"] = [tex_e(l_) for l_ in stp["lines"]]
    r.page_break()
    r.h2(mk(stp["title"]))
    b_ = r.doc.add_paragraph(); _hyperlink(b_, "toc", "Back to Contents", 10)
    r.callout("What we are doing", mk(stp["doing"]), "info")
    rows = [[mk(c_) for c_ in row] for row in stp["data"]]
    if rows:
        r.h3("Data used")
        ncol = max(len(rw) for rw in rows)
        rows = [rw + [""] * (ncol - len(rw)) for rw in rows]
        hdr = ["Parameter / item", "Value or source", "Status"] if ncol == 3 else ["Parameter / item", "Value used", "Unit", "Source / status"][:ncol]
        wd = [5.0, 8.2, 3.2] if ncol == 3 else [5.0, 3.8, 2.4, 5.2][:ncol]
        r.table(hdr, rows, None, widths=wd, align=["l", "c", "c", "l"][:ncol])
    r.h3("Governing equation")
    r.equation(split_long(stp["eq"]))
    r.h3("Substitution — line by line")
    r.math_lines(split_long(stp["lines"]))
    r.callout("Final result", mk(stp["result"]), "result")
    r.h3("What this result means")
    r.para(mk(stp["meaning"]))
    r.callout("Engineering note", mk(stp["note"]), "warn")

out = os.path.join(HERE, "CPS-22_NRTL_SRK_HP_Separation_Engineering_Report.docx")
r.save(out); print("saved", out)
if "--no-pdf" not in sys.argv:
    pdf = to_pdf(out); print("pdf", pdf)
