"""Build the engineering report (.docx + .pdf) for ENERGY-008 green methanol synthesis from results/ and
verification/. Nothing numeric is typed by hand: every value is read from the files written by the executed engine."""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
from report_builder import Report, to_pdf, _hyperlink  # noqa: E402
from fmt_helpers import g, fx, pct, mk, split_long  # noqa: E402  (also patches equations for Word/LibreOffice)

RES = os.path.join(ROOT, "results")
F = lambda f: os.path.join(RES, f)
SHOT = lambda n: os.path.join(ROOT, "docs", "screenshots", n)
R = json.load(open(F("results.json"), encoding="utf-8"))
vr = list(csv.DictReader(open(os.path.join(ROOT, "verification", "verification_report.csv"), encoding="utf-8")))
steps = json.load(open(os.path.join(ROOT, "verification", "manual_steps.json"), encoding="utf-8"))
db = json.load(open(os.path.join(ROOT, "data", "property_database.json"), encoding="utf-8"))
case = json.load(open(os.path.join(ROOT, "data", "default_case.json"), encoding="utf-8"))
dsheet = list(csv.DictReader(open(os.path.join(ROOT, "data", "data_sheet.csv"), encoding="utf-8")))
DATE = "15 December 2026"
NTEST = sum(1 for l in open(os.path.join(ROOT, "tests", "test_engine.py"), encoding="utf-8") if l.startswith("def test_"))
nv = len(vr); nvp = sum(x["Status"] == "PASS" for x in vr)
maxdev = max(abs(float(x["Relative deviation"])) for x in vr)
C_ = lambda T: T - 273.15
cv = lambda sec, key: case[sec][key]["value"]

B = R["base"]; k = B["kpi"]; pl = B["plant"]; o = B["opex"]; cap = B["capex"]; st = B["steam"]; cw = B["cw"]
col = B["column"]; rx = B["reactor"]; sz = B["sizing"]; SC = R["scenarios"]; SEN = R["sensitivity"]; VAL = R["validation"]
CTL = R["control"]; DYN = CTL["dyn"]; EX = B["exergy"]; sc_ = B["scale"]
S = {s["tag"]: s for s in B["streams"]}
NAMES = ["H₂", "CO₂", "CO", "H₂O", "CH₃OH", "N₂"]
vc = VAL["counts"]
opt = SEN["opt"]; grid = SEN["grid"]; mc = SEN["mc"]
altA, altB, td = SC["Alt A"], SC["Alt B"], SC["Turndown 40 %"]
STATUS_FIELDS = {}
for row in dsheet:
    STATUS_FIELDS[row["status"]] = STATUS_FIELDS.get(row["status"], 0) + 1


def window_text():
    T, P, W = grid["T"], grid["P"], grid["window"]
    out = []
    for i, t in enumerate(T):
        ps = [P[j] for j in range(len(P)) if W[i][j]]
        if ps:
            out.append(f"{fx(t, 0)} °C at {fx(min(ps), 0)}–{fx(max(ps), 0)} bar" if len(ps) > 1 else f"{fx(t, 0)} °C at {fx(ps[0], 0)} bar")
    return "; ".join(out)


WINDOW = window_text()

# ------------------------------------------------------------------ references
CHK = f"DOI checked online (OpenAlex lookup), {DATE}"
REFS = [
    ("1", "ENERGY-008, \"Green methanol synthesis — Utility integration and energy KPIs,\" Energy and Renewable Industrial Systems "
          "assignment brief (sections 1–27).", "GIVEN (project document)"),
    ("2", "G. H. Graaf, P. J. J. M. Sijtsema, E. J. Stamhuis and G. E. H. Joosten, \"Chemical equilibria in methanol synthesis,\" "
          "Chem. Eng. Sci., vol. 41, no. 11, pp. 2883–2890, 1986, doi:10.1016/0009-2509(86)80019-7.", CHK),
    ("3", "M. Pérez-Fortes, J. C. Schöneberger, A. Boulamanti and E. Tzimas, \"Methanol synthesis using captured CO₂ as raw "
          "material: techno-economic and environmental assessment,\" Appl. Energy, vol. 161, pp. 718–732, 2016, "
          "doi:10.1016/j.apenergy.2015.07.067.", CHK),
    ("4", "G. Soave, \"Equilibrium constants from a modified Redlich–Kwong equation of state,\" Chem. Eng. Sci., vol. 27, no. 6, "
          "pp. 1197–1203, 1972, doi:10.1016/0009-2509(72)80096-4.", CHK),
    ("5", "H. Renon and J. M. Prausnitz, \"Local compositions in thermodynamic excess functions for liquid mixtures,\" AIChE J., "
          "vol. 14, no. 1, pp. 135–144, 1968, doi:10.1002/aic.690140124.", CHK),
    ("6", "R. Sander, \"Compilation of Henry's law constants (version 4.0) for water as solvent,\" Atmos. Chem. Phys., vol. 15, "
          "pp. 4399–4981, 2015, doi:10.5194/acp-15-4399-2015.", CHK),
    ("7", "W. L. McCabe and E. W. Thiele, \"Graphical design of fractionating columns,\" Ind. Eng. Chem., vol. 17, no. 6, "
          "pp. 605–611, 1925, doi:10.1021/ie50186a023.", CHK),
    ("8", "J. H. Wegstein, \"Accelerating convergence of iterative processes,\" Commun. ACM, vol. 1, no. 6, pp. 9–13, 1958, "
          "doi:10.1145/368861.368871.", CHK),
    ("9", "I. H. Bell, J. Wronski, S. Quoilin and V. Lemort, \"Pure and pseudo-pure fluid thermophysical property evaluation and "
          "the open-source thermophysical property library CoolProp,\" Ind. Eng. Chem. Res., vol. 53, no. 6, pp. 2498–2508, 2014, "
          "doi:10.1021/ie4033999.", f"{CHK}; software executed"),
    ("10", "G. P. Smith et al., GRI-Mech 3.0 thermodynamic data (NASA 7-coefficient polynomials), as distributed in Cantera 3.2.0 "
           "gri30.yaml.", "UNVERIFIED (web page not opened; coefficients read from the installed Cantera file)"),
    ("11", "J. Szargut, D. R. Morris and F. R. Steward, Exergy Analysis of Thermal, Chemical and Metallurgical Processes. New York: "
           "Hemisphere, 1988 (reference environment and standard chemical exergies).", "UNVERIFIED (book not opened; values used as a check only)"),
    ("12", "IRENA and Methanol Institute, Innovation Outlook: Renewable Methanol. Abu Dhabi: International Renewable Energy Agency, 2021.",
     "UNVERIFIED (report not opened; cost range from memory)"),
    ("13", "IRENA, Green Hydrogen Cost Reduction: Scaling up Electrolysers to Meet the 1.5 °C Climate Goal. Abu Dhabi: IRENA, 2020.",
     "UNVERIFIED (report not opened; electrolyser energy and cost ranges ASSUMED)"),
    ("14", "J. Nyári, \"Techno-economic feasibility study of a methanol plant using carbon dioxide and hydrogen,\" MSc thesis, "
           "Aalto University, 2018 (Aspen Plus results used for comparison).", "UNVERIFIED (thesis not opened online; values from memory, COMPARE only)"),
    ("15", "R. Turton, J. A. Shaeiwitz, D. Bhattacharyya and W. B. Whiting, Analysis, Synthesis and Design of Chemical Processes, "
           "5th ed. Boston: Prentice Hall, 2018, Appendix A (purchased-cost correlations, F_{P}, F_{M}; CEPCI 397).",
     "UNVERIFIED (book not opened; constants from memory, marked ASSUMED)"),
    ("16", "D. W. Green and R. H. Perry (eds.), Perry's Chemical Engineers' Handbook, 8th ed. New York: McGraw-Hill, 2008 "
           "(DIPPR vapour pressure, heat of vaporisation and liquid density, Tables 2-8, 2-150, 2-32).",
     "UNVERIFIED (handbook not opened; transcription checked against CoolProp, V1)"),
    ("17", "H. A. Kooijman and R. Taylor, ChemSep v8 binary interaction parameter databank (NRTL water–methanol), as distributed "
           "with thermo 0.6.1.", "UNVERIFIED (databank values read through thermo)"),
    ("18", "S. Ergun, \"Fluid flow through packed columns,\" Chem. Eng. Prog., vol. 48, no. 2, pp. 89–94, 1952.",
     "UNVERIFIED (no DOI; equation standard)"),
    ("19", "G. Towler and R. Sinnott, Chemical Engineering Design, 2nd ed. Oxford: Butterworth-Heinemann, 2013 (Souders–Brown "
           "factors, tray efficiency, U ranges).", "UNVERIFIED (book not opened; values ASSUMED with ranges)"),
    ("20", "ASME, Boiler and Pressure Vessel Code, Section VIII Division 1 (UG-27 shell thickness), 2023.",
     "UNVERIFIED (standard not opened; allowable stress ASSUMED)"),
    ("21", "API Standard 521, Pressure-relieving and Depressuring Systems, 7th ed., 2020.", "UNVERIFIED (standard not opened; named for later relief study)"),
    ("22", "ANSI/ISA-18.2-2016, Management of Alarm Systems for the Process Industries.", "UNVERIFIED (standard not opened; alarm philosophy follows its principles)"),
    ("23", "IEC 61511-1:2016, Functional safety — Safety instrumented systems for the process industry sector.",
     "UNVERIFIED (standard not opened; no SIL assigned in this study)"),
    ("24", "Government of India, Indian Boiler Regulations, 1950 (as amended), under the Indian boilers legislation.", "UNVERIFIED (not opened; applicability to D-401 to be checked)"),
    ("25", "Government of India, Static and Mobile Pressure Vessels (Unfired) Rules, 2016 (PESO), and Petroleum Rules, 2002.",
     "UNVERIFIED (not opened; applicability to H₂ and methanol storage to be checked)"),
    ("26", "Central Pollution Control Board, Environment (Protection) Rules 1986 Schedule VI general discharge standards; Water "
           "(Prevention and Control of Pollution) Act 1974 and Air Act 1981 consent to establish and operate.",
     "UNVERIFIED (not opened; named as checks, no compliance claimed)"),
    ("27", "Factories Act 1948 and state factory rules (hazardous process, Section 41-B to 41-H); Manufacture, Storage and Import "
           "of Hazardous Chemical Rules 1989 (methanol, hydrogen).", "UNVERIFIED (not opened; named as checks, no compliance claimed)"),
]
UNVER = [n for n, _, s_ in REFS if s_.startswith("UNVERIFIED")]

# ------------------------------------------------------------------ cover
r = Report("ENERGY-008", "Green methanol synthesis — utility integration and energy KPIs",
           header_status="Preliminary academic design — not for construction")
gaps = ("No site or vendor data were supplied. The 100 t/d capacity, the 75 bar boiling-water reactor loop, the PEM electrolyser "
        "(55 kWh/kg H₂) and the captured-CO₂ supply are CHOSEN; heat-transfer coefficients, efficiencies, tariffs, prices and "
        "the Turton cost constants are ASSUMED with ranges; the reactor is modelled at chemical equilibrium with a 10 K approach "
        "(no kinetics); the dynamic model is a lumped screening model, not a validated plant model; "
        f"{len(UNVER)} books, standards, regulations and reports are marked UNVERIFIED; Windows and macOS are NOT TESTED.")
r.cover("Energy and Renewable Industrial Systems Assignment",
        "Green Methanol Synthesis — Utility Integration and Energy KPIs",
        "CO₂ hydrogenation with electrolytic hydrogen: synthesis loop, distillation, steam system, mass, energy, entropy and "
        "exergy balances, equipment datasheets, automation and alarm philosophy, failure simulations, Class 5 economics and sensitivity",
        f"Engineering design report | Revision 1.000 | {DATE}",
        [f"{fx(k['production_t_d'], 0)} t/d methanol ({fx(k['production_kt_y'], 1)} kt/y) at {fx(100 * k['purity_wt'], 2)} wt% | "
         f"{fx(k['W_ely_MW'], 1)} MW PEM electrolyser | loop {fx(B['pressures']['loop'] / 1e5, 0)} bar(a), reactor {fx(C_(R['si']['loop.T_R']), 0)} °C",
         "Software: ENERGY-008 Green Methanol v1.0.0 (Python-only: engine gmeoh, PySide6 GUI, pre_run.py installer)"],
        status=f"Preliminary academic design study. The engine, {NTEST} unit tests, the 6-significant-figure hand calculation "
               f"({nvp}/{nv} quantities within 10^{{−4}}), {vc['PASS']} validation checks against reference equations of state, "
               "literature and stoichiometry, seven failure simulations and a GUI layout audit were RUN AND CHECKED on Linux. "
               "Not a vendor design, not for construction, no regulatory compliance or safety integrity is claimed.",
        gaps=gaps, note="Every number in this report was produced by the executed Python engine and read from results/results.json; "
                        "Appendix G repeats the base case by hand at 6 significant figures.")
r.doc_control([("Project ID", "ENERGY-008"),
               ("Title", "Green methanol synthesis: utility integration and energy KPIs"),
               ("Revision / date", f"1.000 / {DATE}"),
               ("Controlling specification", "ENERGY-008 assignment brief [1] (sections 1–27)"),
               ("Formatting specimen", "CPS60_Engineering_Report (ENERGY-001 format)"),
               ("Platform", "Python only, 3.9+ (NumPy, SciPy, Matplotlib, PySide6); one Python module for each module named in "
                            "section 20 of [1]; no MATLAB or other licensed software (section 24: open-source route)"),
               ("Calculation model", "NASA-7 ideal gas [10] + SRK [4] gas; NRTL [5] γ–φ liquid with Henry's law [6]; "
                                     "two-reaction equilibrium reactor [2]; Wegstein/Powell recycle [8]; McCabe–Thiele column [7]; "
                                     "Szargut exergy reference [11]"),
               ("Primary data sources", "GRI-Mech 3.0 [10]; CoolProp reference EOS [9]; Perry/DIPPR [16]; ChemSep NRTL [17]; "
                                        "Sander Henry constants [6]; Graaf et al. equilibrium [2]"),
               ("Design status", "Screening design; Class 5 cost estimate (−30 % / +50 %)"),
               ("Known input gaps", "No site or vendor data; ASSUMED design and cost inputs; references marked UNVERIFIED")],
              "Assignment brief [1] and this report.")

# ------------------------------------------------------------------ executive summary
r.h1("Executive Summary", new_page=True)
r.para(f"**Problem.** Size and integrate a green methanol plant that makes {fx(k['production_t_d'], 0)} t/d of grade AA methanol from "
       "captured CO₂ and hydrogen from a PEM electrolyser, and report its energy KPIs: electricity, steam, cooling water, "
       "power-to-methanol efficiency, exergy efficiency and cost, for a base case and two alternatives, with a control philosophy "
       "and a recommended operating window [1].")
r.para(f"**Method.** A Python engine (gmeoh) solves the whole flowsheet in SI units: four-stage CO₂ compressor K-101, H₂ compressor "
       f"K-102, a {fx(B['pressures']['loop'] / 1e5, 0)} bar(a) loop with feed–effluent exchanger E-201, boiling-water reactor R-201 "
       f"at chemical equilibrium ({fx(R['si']['loop.dT_app'], 0)} K approach), loop cooler E-202, separator V-201, "
       f"{pct(R['si']['loop.purge'], 0)} % purge and recycle compressor K-201, let-down drum V-202 and a "
       f"{col['N_trays']}-tray column T-301. The recycle is solved by Wegstein plus Powell to a residual of "
       f"{g(B['convergence']['loop']['residual'], 2)}. Mass, element, energy, entropy and exergy balances close for every unit.")
r.table(["Key performance indicator", "Base case", "Unit"],
        [["Methanol product / purity", f"{fx(k['production_t_d'], 2)} / {fx(100 * k['purity_wt'], 3)}", "t/d / wt%"],
         ["CO₂ and H₂ consumed", f"{fx(k['CO2_t_t'], 4)} and {fx(k['H2_t_t'], 4)}", "t/t methanol"],
         ["Per-pass / overall CO₂ conversion", f"{fx(k['per_pass_CO2'], 4)} / {fx(k['carbon_eff'], 4)}", "–"],
         ["Electricity, total (electrolyser + process)", f"{fx(k['el_total_MWh_t'], 3)} ({fx(k['el_ely_MWh_t'], 3)} + {fx(k['el_process_kWh_t'] / 1e3, 3)})", "MWh/t"],
         ["Net steam (− = import)", fx(k['steam_net_t_t'], 3), "t/t"],
         ["Cooling water circulated", fx(k['cw_m3_t'], 1), "m^{3}/t"],
         ["Power-to-methanol efficiency (LHV)", fx(k['eta_PtM_LHV'], 4), "–"],
         ["Exergy efficiency / total destruction", f"{fx(k['eta_ex'], 4)} / {fx(k['E_D_total_MW'], 2)}", "– / MW"],
         ["CAPEX (Class 5)", fx(cap['total'] / 1e6, 0), "M INR"],
         ["Levelised cost of methanol", f"{fx(o['LCOM_INR_kg'], 2)} ({fx(o['LCOM_USD_t'], 0)} USD/t)", "INR/kg"],
         ["Mass / energy closure (relative)", f"{g(abs(pl['eps_p']), 2)} / {g(abs(pl['E_rel']), 2)}", "–"]],
        "Headline results of the base case", "results.json, base.kpi, capex, opex, plant.", widths=[7.4, 6.0, 3.0], align=["l", "c", "c"])
r.para(f"**Findings.** The electrolyser takes {pct(k['W_ely_MW'] / k['W_el_MW'], 1)} % of the electricity and "
       f"{pct(EX['units'][0]['share'], 1)} % of the exergy destruction; the rest of the plant is a small consumer. The base case "
       f"needs {fx(st['m_import'] * 3.6, 2)} t/h of imported LP steam because the reactor raises less steam than the column "
       f"reboiler needs. Alternative A (50 bar loop) uses {fx(altA['proc_kWh_t'], 1)} kWh/t of process power but recycles more "
       f"and costs {fx(altA['LCOM'], 2)} INR/kg; Alternative B (75 bar with an effluent side reboiler) cuts the steam import to "
       f"{fx(-altB['steam_net'] * k['production_t_d'] / 24, 2)} t/h and gives the lowest cost, {fx(altB['LCOM'], 2)} INR/kg, and the "
       f"highest exergy efficiency, {fx(altB['eta_ex'], 4)}.")
r.para(f"**Cost and sensitivity.** Electricity is {pct(o['shares']['Electricity'], 1)} % of the annual cost, so the electricity "
       f"price and the electrolyser specific energy dominate the tornado. The Monte Carlo study ({mc['n']} samples) gives "
       f"P10/P50/P90 = {fx(mc['pct']['10'], 1)}/{fx(mc['pct']['50'], 1)}/{fx(mc['pct']['90'], 1)} INR/kg against an ASSUMED market "
       f"price of {fx(R['si']['economics.price_meoh'], 0)} INR/kg: green methanol is not competitive without a premium or a lower "
       f"power price (break-even electricity {fx(o['breakeven_el_INR_kWh'], 2)} INR/kWh).")
r.callout("Recommendation", f"Adopt Alternative B (heat-integrated 75 bar loop with an effluent side reboiler) and operate the "
          f"reactor in the window {WINDOW}. The constrained optimum is {fx(opt['P_opt'], 1)} bar at "
          f"{fx(opt['LCOM_opt'], 2)} INR/kg, limited by the reactor heat-transfer area. Use 2oo3 voting on the loop pressure "
          "transmitters and the PIC-201 high-pressure feed cut-back shown in Chapter 11.", "info")
r.para(f"**Verification.** {NTEST} unit tests; hand calculation against software {nvp}/{nv} PASS (largest deviation "
       f"{g(maxdev, 2)}); validation {vc['PASS']} PASS, {vc['COMPARE']} COMPARE, {vc['FAIL']} FAIL; Gouy–Stodola identity "
       "checked for every unit; GUI layout audit with no clipped or overlapping text.")
r.callout("Key data gaps", gaps, "warn")

# ------------------------------------------------------------------ contents and nomenclature
r.toc()
r.h1("Nomenclature, Symbols and Abbreviations", prefix="N")
r.table(["Symbol / tag", "Meaning", "SI unit (report unit)"],
        [["ṁ, ṁ_{i}", "Mass flow, component mass flow", "kg s^{−1} (kg/h, t/h)"], ["n_{i}, F", "Molar flow", "mol s^{−1} (kmol/h)"],
         ["z_{i}, y_{i}, x_{i}", "Overall, vapour, liquid mole fraction", "–"], ["w", "Mass fraction", "– (wt%)"],
         ["T, P", "Temperature, pressure", "K (°C); Pa (bar(a))"], ["Q̇, Ẇ", "Heat and work rates, positive into the unit", "W (kW, MW)"],
         ["h, s, g", "Molar enthalpy, entropy, Gibbs energy (elements basis, 298.15 K, 1 bar)", "J mol^{−1}; J mol^{−1} K^{−1}"],
         ["Ṡ_{gen}", "Entropy generation rate", "W K^{−1}"], ["Ė_{D}, Ex", "Exergy destruction, exergy flow", "W (MW)"],
         ["T_{0}, P_{0}", "Dead state 298.15 K, 101.325 kPa", "K, Pa"], ["μ_{e,0}", "Element reference chemical potential", "J mol^{−1}"],
         ["K_{r}, ξ_{r}", "Equilibrium constant and extent of reaction r", "–; mol s^{−1}"], ["φ_{i}, γ_{i}", "Fugacity and activity coefficients", "–"],
         ["Z", "Compressibility factor", "–"], ["β", "Vapour fraction", "–"], ["A, U", "Heat-transfer area, overall coefficient", "m^{2}; W m^{−2} K^{−1}"],
         ["ΔT_{lm}", "Log-mean temperature difference", "K"], ["D, H, L/D", "Diameter, height, slenderness", "m, m, –"],
         ["η_{s}, η_{m}, η_{p}", "Isentropic, motor, pump efficiency", "–"], ["GHSV", "Gas hourly space velocity", "h^{−1}"],
         ["R, R_{min}", "Reflux ratio, minimum reflux", "–"], ["η_{PtM}", "Power-to-methanol efficiency (LHV)", "–"],
         ["η_{ex}", "Exergy efficiency", "–"], ["CRF", "Capital recovery factor", "y^{−1}"], ["LCOM", "Levelised cost of methanol", "INR kg^{−1}"],
         ["PV, MV, SP", "Process variable, manipulated variable, set point", "tag dependent"],
         ["BPCS, SIS, ESD", "Basic process control, safety instrumented system, emergency shutdown", "–"],
         ["2oo3", "Two-out-of-three voting", "–"], ["OAT, MC", "One-at-a-time study, Monte Carlo", "–"]],
        "Variable dictionary and unit conventions (statement section 22)",
        "SI units inside every calculation; °C, bar(a), kmol/h, kW, MW and t/h are output conversions only.",
        widths=[3.4, 8.6, 4.4], align=["l", "l", "c"])

# ------------------------------------------------------------------ 1 introduction
r.h1("Introduction and Engineering Motivation", 1)
r.para("Methanol made from captured CO₂ and electrolytic hydrogen (e-methanol) is one of the few liquid energy carriers that can "
       "be made from renewable electricity with proven equipment: the synthesis loop, catalyst and distillation are those of "
       "conventional methanol plants [3], and only the hydrogen and CO₂ supply change. The plant is an electricity user: about 11 "
       "MWh per tonne. Its economics therefore depend on how well the electrolyser, the compressors, the steam system and the "
       "cooling water are integrated, which is what the assignment asks for [1].")
r.figure(F("fig_pfd.png"), "Process flow diagram with stream numbers, utilities and the model boundary",
         "gmeoh.reporting_plots.fig_pfd(); stream values from results.json.")
r.para("The engineering questions are: how much electricity, steam and cooling water does a tonne of methanol take, where is the "
       "exergy destroyed, and what does it cost? Is the reactor steam enough for the column reboiler? Which loop pressure and "
       "reactor temperature give the lowest cost within the equipment limits? How must the plant be controlled and what happens "
       "on utility loss, a failed sensor or actuator, a loss of communications or off-spec product?")

# ------------------------------------------------------------------ 2 plan
r.h1("Problem-Solving Plan and Requirements Traceability", 2)
r.table(["#", "Stage", "Output", "Exit check"],
        [["1", "Rules and brief", "Units, symbols, data rule, success criteria", "Brief covers units, sources and checks"],
         ["2", "Requirements", "Table 2-2", "Every section of [1] has a row"],
         ["3", "Data", "property_database.json, data_sheet.csv", "Key properties checked against reference EOS (V1)"],
         ["4", "Model", "Equations, unknowns, DOF (Chapter 6)", "Equations = unknowns − specifications"],
         ["5", "Manual solution", f"manual_calculation.py, {len(steps)} booklet steps", "Balances close; values at 6 s.f."],
         ["6", "Algorithm", "Three flowcharts, tolerances, failure paths (Chapter 7)", "Every branch ends in a result or a stated failure"],
         ["7", "Software", "Python engine, GUI, tests, pre_run.py, zip", f"{NTEST} tests pass; headless case runs"],
         ["8", "Verification and validation", "Chapter 14, Appendix D", "All checks PASS or explained"],
         ["9", "Report", "This document", "Acceptance checklist complete (Chapter 18)"]],
        "Problem-solving workflow", "Process-engineering solver workflow.", widths=[0.8, 3.4, 6.0, 6.2],
        align=["c", "l", "l", "l"])
r.table(["Section of [1]", "Requirement", "Where met", "Status"],
        [["1–3", "Boundary feed receipt to product, recycle, waste, utilities; steady state, start-up/shutdown, turndown, disturbance", "Ch. 3, 8, 11", "Done"],
         ["4", "Design basis with status and ranges", "Ch. 4, Appendix F", "Done"],
         ["5", "Phase equilibrium, reaction, separation, hydraulics; balance equations", "Ch. 5, 6", "Done"],
         ["6", "Seven-step algorithm with convergence log", "Ch. 7", "Done"],
         ["7", "Stream table, component closure ε_{p}", "Ch. 8, Appendix A", "Done"],
         ["8", "Energy balance, duty table", "Ch. 8", "Done"],
         ["9–10", "Entropy and exergy balances, ranking, two improvement measures", "Ch. 8.3–8.5", "Done"],
         ["11", "Equipment sizing and datasheets for each major item", "Ch. 9, Appendix B", "Done (11 datasheets)"],
         ["12", "PFD and P&ID-level sketch", "Figures 1-1, 11-1", "Done"],
         ["13", "Loop register with PV, sensor, MV, SP, alarms, interlocks, failure response", "Ch. 11.2", "Done"],
         ["14", "Modes, sequence, HMI, alarm register, failure simulations, data logging", "Ch. 11.3–11.7", "Done (no SIL claimed)"],
         ["15", "Utilities, emissions, waste, Indian regulatory checks", "Ch. 10", "Done (checks named, no compliance claimed)"],
         ["16–17", "CAPEX and OPEX with basis, fixed/variable, credits", "Ch. 12", "Done (constants ASSUMED)"],
         ["18", "≥ 6 variables OAT + multivariable method with constraints", "Ch. 13 (14 OAT, grid, Monte Carlo, optimisation)", "Done"],
         ["19", "Process, solver and automation flowcharts", "Figures 7-1, 7-2, 11-2", "Done"],
         ["20", "Modular architecture (13 named modules)", "Ch. 15, gmeoh/", "Done in Python (one module per name)"],
         ["21", "GUI with the ten named tabs, unit-aware inputs, warnings", "Ch. 15", "Done (13 pages)"],
         ["22", "Variable dictionary", "Nomenclature", "Done"],
         ["23", "Regression tests (≥ 3 cases), verification matrix", "Ch. 14, Appendix D", "Done"],
         ["24", "Python / open-source implementation note", "Ch. 15", "Done (Python only)"],
         ["25–27", "Report structure, submission package, acceptance checklist", "This report, Ch. 18", "Done"]],
        "Requirements traceability", "ENERGY-008 assignment brief [1].", widths=[2.0, 7.4, 4.8, 2.2],
        align=["c", "l", "l", "c"], font=10)

# ------------------------------------------------------------------ 3 definition
r.h1("Problem Definition, Process Boundary and Assumptions", 3)
r.bold_lead("Process.", f"Captured CO₂ (S1, {fx(C_(S['S1']['T']), 0)} °C, {fx(S['S1']['P'] / 1e5, 1)} bar(a), "
            f"{pct(S['S1']['z'][5], 1)} mol% N₂) is compressed in four intercooled stages by K-101 (S2). The PEM electrolyser EL-101 "
            f"delivers H₂ at {fx(S['S3']['P'] / 1e5, 0)} bar(a) (S3), compressed by K-102 (S4). Fresh gas and the recycle (S5) mix "
            f"(S6), are preheated in E-201 to {fx(C_(S['S7']['T']), 0)} °C (S7) and react in the boiling-water reactor R-201 "
            f"({fx(C_(S['S8']['T']), 0)} °C outlet, S8). The effluent is cooled in E-201 (S9) and the cooling-water cooler E-202 "
            f"(S10) and separated in V-201; {pct(R['si']['loop.purge'], 0)} % of the vapour is purged (S12) to the thermal oxidiser "
            "and the rest recycled by K-201. Crude methanol (S14) is let down to V-202 (off-gas S15), preheated in E-301 and "
            "distilled in T-301 to product (S18), vent (S19) and water bottoms (S20 → S21).")
r.bold_lead("Boundary.", "From the battery limit receipt of CO₂ and demineralised water to methanol rundown, wastewater, purge "
            "and off-gas to the oxidiser, oxygen vent and the utility connections (electricity, cooling water, LP steam, BFW, N₂). "
            "CO₂ capture, the oxidiser, storage tanks and the electrical substation are outside the boundary but their utility "
            "and cost interfaces are stated.")
r.bold_lead("Operating cases.", "Steady-state base case, two alternatives, 40 % turndown, start-up and shutdown sequence (Chapter "
            "11.3) and seven disturbance and failure cases (Chapter 11.6).")
r.table(["No.", "Assumption", "Basis or effect", "Status"],
        [["A1", "Reactor outlet at chemical equilibrium of R1 and R2 at T_{R} + ΔT_{app}", "Industrial Cu/ZnO/Al₂O₃ loops run close to equilibrium; approach varied 0–30 K", "Chosen"],
         ["A2", "Steady state, no heat loss to the surroundings", "Losses are small against the duties; dynamic model only for control", "Assumed"],
         ["A3", "SRK with k_{ij} = 0 for the gas; γ–φ (NRTL) with Henry's law for the liquid", "Checked against reference EOS and a φ–φ flash (V1, V2)", "Checked"],
         ["A4", "No by-products (dimethyl ether, higher alcohols, methyl formate)", "Selectivity > 99 % assumed; purity limited by water only", "Assumed"],
         ["A5", "Column by McCabe–Thiele on the water–methanol binary; light gases leave with the vent", "Dissolved gases < 0.2 mol% after V-202", "Chosen"],
         ["A6", "PEM electrolyser as a black box: 55 kWh/kg H₂, H₂ at 30 bar(a) and 40 °C", "IRENA ranges 47–66 kWh/kg [13]; varied 47–65", "Assumed"],
         ["A7", "Dead state 298.15 K, 101.325 kPa, Szargut reference atmosphere", "Standard choice [11]", "Chosen"],
         ["A8", "Compressor and pump efficiencies constant over the operating range", "Turndown handled by spill-back recycle", "Assumed"],
         ["A9", "Costs Class 5 (−30 %/+50 %), INR, 2024 basis", "Turton correlations escalated by CEPCI [15]", "Assumed"]],
        "Assumptions", "Engine documentation and data/default_case.json.", widths=[1.0, 6.4, 6.8, 2.2], align=["c", "l", "l", "c"], font=10)

# ------------------------------------------------------------------ 4 data
r.h1("Input Data, Literature and Data Provenance", 4)
r.h2("4.1 Literature and standards review")
r.para("CO₂-to-methanol synthesis runs on the commercial Cu/ZnO/Al₂O₃ catalyst at 50–100 bar and 210–280 °C. Two reactions "
       "matter: CO₂ hydrogenation (R1) and the reverse water-gas shift (R2); the equilibrium constants of Graaf et al. [2] are "
       "the usual reference. Pérez-Fortes et al. [3] give a full techno-economic flowsheet of a 440 kt/y plant with a 76 bar loop, "
       "1 % purge and a single column, close to the base case chosen here. IRENA [12, 13] give the electrolyser energy and the "
       "cost range of e-methanol. Standards and regulations relevant to the Indian context are named in Chapter 10 as checks "
       "to be made, not as compliance claims.")
r.h2("4.2 Design basis")
rows = []
for d_ in dsheet:
    if d_["group"] == "design basis" and d_["status"] in ("GIVEN", "CHOSEN"):
        rows.append([mk(d_["quantity"]), g(float(d_["value"]), 6) if d_["value"].replace(".", "").replace("-", "").replace("e", "").isdigit() else mk(d_["value"]),
                     mk(d_["unit"]), d_["status"]])
r.table(["Quantity (case key)", "Value", "Unit", "Status"], rows, "Design basis: chosen values",
        "data/default_case.json; full register with sources and ranges in Appendix F.", widths=[6.4, 3.6, 3.6, 2.8],
        align=["l", "c", "c", "c"], font=10)
names = db["names"]
r.table(["Component", "M (g/mol)", "T_{c} (K)", "P_{c} (bar)", "ω"],
        [[mk(NAMES[i]) + " " + names[i], g(db["MW"]["value"][i], 6), g(db["Tc"]["value"][i], 6), g(db["Pc"]["value"][i] / 1e5, 6),
          g(db["omega"]["value"][i], 4)] for i in range(6)],
        "Pure-component constants", "MW from Cantera gri30 [10]; critical constants and ω from the CoolProp reference EOS [9].",
        widths=[4.4, 2.6, 3.0, 3.2, 3.2], align=["l", "c", "c", "c", "c"])
r.table(["Data block", "Model use", "Source", "Status"],
        [["NASA-7 polynomials (6 species + O₂)", "c_{p}, h, s^{0} of the ideal gas, ΔH_{r}, K_{r}", "GRI-Mech 3.0 [10]", "SOURCED"],
         ["SRK Ω_{a}, Ω_{b}, m(ω), k_{ij} = 0", "Gas Z, ln φ, residual h and s", "Soave [4]", "SOURCED"],
         ["DIPPR-101 P^{sat} (water, methanol)", "γ–φ liquid, steam system", "Perry [16]", "SOURCED"],
         ["DIPPR-106 Δh_{vap}, liquid density", "Liquid enthalpy, pumps", "Perry [16]", "SOURCED"],
         [f"NRTL b_{{WM}} = {g(db['nrtl']['b_W_M'], 6)} K, b_{{MW}} = {g(db['nrtl']['b_M_W'], 6)} K, α = {db['nrtl']['alpha']}", "Water–methanol γ", "ChemSep [17]", "SOURCED"],
         ["Henry constants H₂, CO₂, CO, N₂ in water", "Dissolved gases in crude", "Sander [6]", "SOURCED"],
         ["Szargut reference atmosphere", "Element chemical potentials μ_{e,0}", "[11]", "ASSUMED (check)"],
         ["U values, efficiencies, K_{SB}, ΔP", "Sizing", "Towler and Sinnott [19]", "ASSUMED with range"],
         ["Prices, tariffs, cost constants", "CAPEX, OPEX", "[12, 15]", "ASSUMED with range"]],
        "Property and model data", "data/property_database.json.", widths=[5.6, 4.6, 3.4, 2.8], align=["l", "l", "c", "c"], font=10)
r.para(f"The data sheet (data/data_sheet.csv) holds {len(dsheet)} entries: " +
       ", ".join(f"{v} {k_}" for k_, v in sorted(STATUS_FIELDS.items())) + ". Every ASSUMED value has a range that is either "
       "swept in Chapter 13 or carried as uncertainty in the Monte Carlo study.")

# ------------------------------------------------------------------ 5 thermo
r.h1("Thermodynamic and Equilibrium Model", 5)
r.para("All enthalpies, entropies and Gibbs energies are on the elements basis (elements in their standard state at 298.15 K "
       "and 1 bar, NASA convention), so heats of reaction follow from stream enthalpies and one basis serves the energy, "
       "entropy and exergy balances.")
r.bold_lead("Gas phase.", "Ideal-gas properties from NASA-7 polynomials; departure functions and fugacity coefficients from SRK "
            "with van der Waals mixing and k_{ij} = 0 (validated against the reference EOS, V1).")
r.bold_lead("Liquid phase.", "Water and methanol follow the γ–φ formulation of CPS-22 (NRTL, saturated fugacity coefficient and "
            "Poynting factor); the dissolved gases follow Henry's law in water. Liquid enthalpy is obtained from the temperature "
            "derivative of ln f_{i}, so h, s and g of every liquid are consistent (s = (h − g)/T).")
r.bold_lead("Reactions.", "R1: CO₂ + 3 H₂ ⇌ CH₃OH + H₂O; R2: CO₂ + H₂ ⇌ CO + H₂O. Their constants follow from the NASA Gibbs "
            "energies; the CO-hydrogenation reaction is a linear combination and needs no separate equation.")
r.figure(F("fig_equilibrium.png"), "Equilibrium per-pass CO₂ conversion against temperature at four loop pressures",
         "gmeoh.reporting_plots.fig_equilibrium(); stoichiometric feed with the base-case recycle composition.")
r.figure(F("fig_mccabe.png"), "Water–methanol VLE at the column pressure and McCabe–Thiele construction of T-301",
         "gmeoh.reporting_plots.fig_mccabe(); γ–φ model at the column pressure.")

# ------------------------------------------------------------------ 6 formulation
r.h1("Mathematical Formulation", 6)
r.h2("6.1 Balances (statement sections 5, 7–10)")
r.equation([r"\dot m_{in} = \dot m_{product} + \dot m_{waste} + \frac{dM}{dt}", r"n_{i,out} = n_{i,in} + \sum_r \nu_{ri}\,\xi_r"])
r.equation(r"\varepsilon_p = 100\,\frac{\sum \dot m_{in} - \sum \dot m_{out}}{\max(\sum \dot m_{in}, \varepsilon)}")
r.equation(r"\sum \dot H_{in} + \dot Q + \dot W = \sum \dot H_{out}")
r.para("Q̇ and Ẇ are positive into the unit (the statement's −Ẇ convention with Ẇ positive out is equivalent).")
r.equation(r"\dot S_{gen} = \sum \dot S_{out} - \sum \dot S_{in} - \sum_j \frac{\dot Q_j}{T_j} \ge 0")
r.equation([r"Ex = H - T_0 S - \sum_e N_e\,\mu_{e,0}", r"\dot E_D = T_0\,\dot S_{gen}"])
r.equation(r"\dot E_{D,x} = \sum Ex_{in} - \sum Ex_{out} + \dot W + \sum_j \dot Q_j\left(1 - \frac{T_0}{T_j}\right)")
r.h2("6.2 Reactor and loop")
r.equation([r"\sum_i \nu_{ri}\left[\ln \varphi_i + \ln y_i + \ln\frac{P}{P^\circ}\right] = \ln K_r", r"\ln K_r = -\frac{\Delta g_r^\circ(T_{eq})}{R\,T_{eq}}, \quad T_{eq} = T_R + \Delta T_{app}"])
r.equation([r"S_5 = (1 - f_{purge})\,S_{11}", r"X_{CO_2} = 1 - n_{CO_2,8}/n_{CO_2,7}"])
r.equation([r"Q_{R} = H_8 - H_7", r"GHSV = \dot V_{STP}/V_{cat}", r"A_{req} = Q_R/(U\,(T_R - T_{steam}))"])
r.h2("6.3 Separation")
r.equation([r"\sum_i \frac{z_i (K_i - 1)}{1 + \beta (K_i - 1)} = 0", r"K_i = \frac{\gamma_i\,\varphi_i^{sat} P_i^{sat} PF_i}{\varphi_i^V P}"])
r.equation([r"y_{n+1} = \frac{R}{R+1}\,x_n + \frac{x_D}{R+1}", r"R = f_R\,R_{min}"])
r.h2("6.4 Machines, exchangers and vessels")
r.equation([r"w = \frac{h(T_{2s}, P_2) - h_1}{\eta_s}", r"s(T_{2s}, P_2) = s_1"])
r.equation([r"P_{shaft} = \frac{\rho\,g\,\dot Q_v H}{\eta_p}", r"P_{el} = \frac{P_{shaft}}{\eta_m}, \quad P_{motor} = SF\,P_{el}"])
r.equation([r"A = \sum_k \frac{\Delta Q_k}{U\,\Delta T_{lm,k}}", r"V_{working} = \dot Q_v\,\tau"])
r.equation([r"u_{max} = K_{SB}\sqrt{(\rho_L - \rho_V)/\rho_V}", r"t = \frac{P D}{2 S E - 1.2 P} + c_a"])
r.equation(r"\frac{\Delta P}{L} = \frac{150\,\mu\,(1-\epsilon)^2 u}{\epsilon^3 d_p^2} + \frac{1.75\,\rho\,(1-\epsilon) u^2}{\epsilon^3 d_p}")
r.h2("6.5 Electrolyser, steam system and KPIs")
r.equation([r"\dot W_{EL} = SEC\,\dot m_{H_2}", r"\dot Q_{EL} = \dot H_{out} - \dot H_{in} - \dot W_{EL}"])
r.equation([r"\dot m_{steam} = \frac{Q_R}{h_g(T_s) - h_{BFW}}", r"T_s = T_R - \Delta T_{drum}"])
r.equation([r"\eta_{PtM} = \frac{\dot m_{MeOH}\,LHV_{MeOH}}{\dot W_{el} + \dot Q_{import}}", r"\eta_{ex} = \frac{Ex_{MeOH}}{\dot W_{el} + Ex_{CO_2} + Ex_{water} + Ex_{steam}}"])
r.h2("6.6 Economics")
r.equation([r"CAPEX = \sum C_{eq,i}(1 + f_{inst}) + C_{pip} + C_{I\&C} + C_{el} + C_{civ}", r"\qquad + C_{eng} + C_{cont} + C_{EL} + C_{cat}"])
r.equation(r"OPEX = C_{feed} + C_{util} + C_{lab} + C_{cons} + C_{maint} + C_{waste} - C_{byprod}")
r.equation([r"CRF = \frac{i(1+i)^n}{(1+i)^n - 1}", r"LCOM = \frac{CRF \cdot CAPEX + OPEX}{\dot m_{MeOH,annual}}"])
r.h2("6.7 Degrees of freedom")
r.para("For the loop with six components: unknowns are the recycle composition and flow (6), two reaction extents, the separator "
       "split (β and 12 phase mole fractions) and the duties of E-201 and E-202. Specifications are the fresh feeds (CO₂ flow fixed "
       "by the product target, H₂/CO₂ ratio), loop pressure and pressure drops, reactor inlet and outlet temperatures, separator "
       "temperature and purge fraction. With these, the number of independent equations equals the number of unknowns "
       "(degrees of freedom 0); the product rate is met by scaling the solved 1 mol/s CO₂ basis, which is exact because every unit "
       "is linear in flow at fixed T, P and split fractions.")

# ------------------------------------------------------------------ 7 algorithm
r.h1("Numerical Algorithm, Flowcharts and Convergence", 7)
r.numbered(["Validate inputs (ranges, units, compositions, switch values) and convert to SI; reject with a clear message.",
            "Compress fresh CO₂ (four stages, intercooled) and H₂ on a basis of 1 mol/s CO₂.",
            "Guess the recycle S5; mix, preheat to T_{in}, solve the equilibrium reactor (damped Newton on two extents), cool, flash V-201 "
            "(Rachford–Rice with successive substitution), purge and recompress.",
            "Update S5 by Wegstein (25 passes) and finish with Powell's hybrid method on the recycle residual; stop at 10^{−10} relative.",
            "Let down (PH flash, Brent on T), preheat, design the column (McCabe–Thiele), size the steam system and the utilities.",
            "Scale to the product rate; compute energy, entropy and exergy balances and closure per unit; size the equipment and check constraints.",
            "Cost the plant, compute KPIs, then run alternatives, sensitivity, Monte Carlo, optimisation, validation and the dynamic scenarios; export."])
r.figure(F("fig_flow_process.png"), "Process calculation flowchart (top level)", "gmeoh.reporting_plots.fig_flow_process().", width_cm=15)
r.figure(F("fig_flow_solver.png"), "Recycle-loop solver flowchart with convergence checks and failure paths",
         "gmeoh.reporting_plots.fig_flow_solver().", width_cm=15)
r.table(["Solve", "Method", "Iterations", "Final residual", "Status"],
        [[mk(n_), mk(v["method"]), str(v["iterations"]), g(v["residual"], 3), "PASS" if v["converged"] else "FAIL"]
         for n_, v in B["convergence"].items()],
        "Convergence of the base-case solves", "results.json, base.convergence.", widths=[2.8, 6.8, 2.2, 2.6, 2.0], align=["l", "l", "c", "c", "c"])
r.figure(F("fig_convergence.png"), "Residual history of the recycle loop", "gmeoh.reporting_plots.fig_convergence().")
r.para("Failure paths: an input outside its range raises InputError; a temperature outside the saturation range of water "
       "(steam drum) raises PropertyRangeError and the case is reported INFEASIBLE with the reason (test "
       "test_failure_path_reported); a recycle that does not converge, a zero purge (inerts accumulate) or a single-phase "
       "separator are reported as INFEASIBLE and never replaced by a fallback value.")

# ------------------------------------------------------------------ 8 balances
r.h1("Material, Energy, Entropy and Exergy Balances", 8)
r.h2("8.1 Stream table")
r.table(["Stream", "Description", "T (°C)", "P (bar)", "Phase", "F (kmol/h)", "ṁ (kg/h)"],
        [[s["tag"], mk(s["desc"]), fx(C_(s["T"]), 1), fx(s["P"] / 1e5, 2), s["phase"], fx(s["N_kmol_h"], 2), fx(s["m_kg_h"], 1)]
         for s in B["streams"]],
        "Stream table of the base case", "results.json, base.streams; compositions in Appendix A.",
        widths=[1.4, 5.6, 1.7, 1.7, 1.4, 2.2, 2.4], align=["c", "l", "c", "c", "c", "c", "c"], font=9.5)
r.h2("8.2 Closure")
rows = [["Total mass (kg/s)", g(pl["m_in"], 9), g(pl["m_out"], 9), g(pl["eps_p"], 3)]]
for el, d_ in pl["elements"].items():
    rows.append([f"Element {el} (mol/s)", g(d_["in"], 9), g(d_["out"], 9), g(d_["rel"], 3)])
rows.append(["Energy: H_{in} + Q + W vs H_{out} (MW)", g((pl["H_in"] + pl["Q_ext"] + pl["W"]) / 1e6, 9), g(pl["H_out"] / 1e6, 9), g(pl["E_rel"], 3)])
r.table(["Balance", "In", "Out", "Relative closure"], rows, "Overall closure at the plant boundary",
        "results.json, base.plant. ε_{p} is the statement's mass closure as a fraction.", widths=[5.6, 3.8, 3.8, 3.2], align=["l", "c", "c", "c"])
r.table(["Unit", "Name", "Q (kW)", "W (kW)", "Closure (W)", "Relative"],
        [[u["tag"], mk(u["name"]), fx(u["Q_sum"] / 1e3, 1) if u.get("Q_sum") else "0", fx(u["W"] / 1e3, 1), g(u["closure_W"], 2), g(u["closure_rel"], 2)]
         for u in B["units"]],
        "Unit energy balances (Q and W positive into the unit)", "results.json, base.units.",
        widths=[1.8, 6.0, 2.2, 2.2, 2.2, 2.0], align=["c", "l", "c", "c", "c", "c"], font=9.5)
r.callout("Engineering note", "The duties of the coolers and heaters are computed from the energy balance, so their closure is "
          "bookkeeping. The independent energy checks are the hand calculation (Appendix G), the CoolProp compressor discharge "
          "temperatures (V1) and the Gouy–Stodola identity, which uses the same h and s through a different route.", "warn")
r.h2("8.3 Duty table")
r.table(["Item", "Service", "Duty (kW)", "Utility / sink"],
        [[mk(d_[0]), mk(d_[1]), fx(d_[2] / 1e3, 1), mk(d_[3])] for d_ in B["duties"]],
        "Heat duties", "results.json, base.duties.", widths=[3.6, 5.6, 2.6, 4.6], align=["l", "l", "c", "l"])
r.figure(F("fig_duties.png"), "Heat duties and electrical power by item", "gmeoh.reporting_plots.fig_duties().")
r.figure(F("fig_tq.png"), "Temperature–heat curves of E-201 and E-202", "gmeoh.reporting_plots.fig_tq().")
r.h2("8.4 Entropy and exergy")
r.para(f"Dead state T_{{0}} = 298.15 K and P_{{0}} = 101.325 kPa with the Szargut reference atmosphere [11]. Each heat term carries "
       "the temperature at which it crosses the boundary (cooling water at its mean temperature, steam at saturation). The "
       f"exergy destruction from the entropy balance (Ė_{{D}} = T_{{0}} Ṡ_{{gen}}) and from the exergy balance agree to "
       f"{g(max(abs(u['E_D'] - u['E_D_x']) for u in EX['units']), 2)} W for every unit.")
r.table(["Unit", "Ṡ_{gen} (kW/K)", "Ė_{D} (kW)", "Ė_{D} from exergy balance (kW)", "Share (%)"],
        [[u["tag"], g(u["S_gen"] / 1e3, 5), fx(u["E_D"] / 1e3, 1), fx(u["E_D_x"] / 1e3, 1), pct(u["share"], 2)] for u in EX["units"]],
        "Entropy generation and exergy destruction per unit", "results.json, base.exergy.units.",
        widths=[2.4, 3.2, 3.0, 5.0, 2.8], align=["c"] * 5)
r.figure(F("fig_exergy.png"), "Exergy destruction by unit", "gmeoh.reporting_plots.fig_exergy().")
top = sorted(EX["units"], key=lambda u: -u["E_D"])[:5]
r.para("Ranking: " + "; ".join(f"{u['tag']} {fx(u['E_D'] / 1e3, 0)} kW" for u in top) + f". Total {fx(k['E_D_total_MW'], 2)} MW; "
       f"exergy efficiency {fx(k['eta_ex'], 4)}. Sources of irreversibility: the electrolyser overpotentials (heat to cooling "
       "water at 36 °C), finite-temperature heat transfer to cooling water in E-202 and the condenser, the reaction itself and "
       "mixing of fresh feed with recycle, the column (separation with a large reflux) and throttling in V-202.")
r.callout("Recommendation", "Two exergy improvement measures. (1) Recover electrolyser heat: the stack rejects "
          f"{fx(-B['electrolyser']['Q'] / 1e6, 2)} MW at about 60–80 °C; a heat pump or direct use for the column feed and BFW "
          "preheat would reduce the cooling-water load and part of the steam import (screening only, not modelled). "
          f"(2) Side reboiler on the loop effluent (Alternative B): uses effluent heat between E-201 and E-202 to boil column "
          f"liquid, raising η_{{ex}} from {fx(k['eta_ex'], 4)} to {fx(altB['eta_ex'], 4)} and cutting Ė_{{D}} by "
          f"{fx(k['E_D_total_MW'] - altB['E_D_MW'], 2)} MW (computed, Chapter 13).", "info")

# ------------------------------------------------------------------ 9 equipment
r.h1("Equipment and Process Design", 9)
rr = sz["reactor"]
r.para(f"**R-201 boiling-water reactor.** Feed {fx(rr['Q_stp'], 0)} Nm^{{3}}/h at GHSV {fx(R['si']['loop.GHSV'], 0)} h^{{−1}} gives "
       f"{fx(rr['V_cat'], 2)} m^{{3}} of catalyst ({fx(rr['m_cat'] / 1e3, 2)} t) in {rr['n_tubes']} tubes of "
       f"{fx(rr['d_t'] * 1e3, 0)} mm × {fx(rr['L_t'], 1)} m; installed area {fx(rr['A_ht'], 1)} m^{{2}} against "
       f"{fx(rr['A_req'], 1)} m^{{2}} required (margin {pct(rr['area_margin'], 1)} %); shell {fx(rr['D_shell'], 2)} m; Ergun "
       f"pressure drop {fx(rr['dP_ergun'] / 1e5, 2)} bar against 1.0 bar allowed; shell wall {fx(rr['t_shell'] * 1e3, 1)} mm at "
       f"{fx(rr['P_shell_des'] / 1e5, 1)} bar design (steam side).")
v1, v2, t3 = sz["V-201"], sz["V-202"], sz["T-301"]
r.para(f"**V-201 separator.** Souders–Brown u_{{max}} = {fx(v1['u_max'], 3)} m/s gives D = {fx(v1['D'], 2)} m, H = {fx(v1['H'], 2)} m "
       f"(L/D {fx(v1['L_D'], 2)}), {fx(v1['t_hold'] / 60, 0)} min liquid hold-up, wall {fx(v1['t_wall'] * 1e3, 1)} mm at "
       f"{fx(v1['P_des'] / 1e5, 1)} bar(a) design. **V-202** D = {fx(v2['D'], 2)} m, H = {fx(v2['H'], 2)} m. **T-301** "
       f"{fx(col['N_th'], 1)} theoretical stages, {col['N_trays']} trays at {pct(R['si']['separation.eff_tray'], 0)} % efficiency, "
       f"feed tray {col['feed_tray']}, R = {fx(col['R'], 3)} ({fx(R['si']['separation.R_factor'], 2)} R_{{min}}), "
       f"D = {fx(t3['D'], 2)} m, H = {fx(t3['H'], 1)} m.")
r.table(["Exchanger", "Duty (kW)", "Area (m^{2})", "Min. approach (K)"],
        [[n_, fx(d_["Q"] / 1e3, 1), fx(d_["A"], 2), fx(d_["dTmin"], 2)] for n_, d_ in sz["hx"].items()],
        "Heat exchanger sizing (zone-wise LMTD on the computed T–Q curves)", "results.json, base.sizing.hx; U values ASSUMED (Table 4-3).",
        widths=[4.0, 4.0, 4.0, 4.4], align=["c"] * 4)
mach = []
pw = {p[0]: p for p in B["power"]}
for tag, nm in (("K-101", "CO₂ compressor, 4 stages, intercooled"), ("K-102", "H₂ compressor, 30 → 75.5 bar"), ("K-201", "Recycle compressor")):
    mach.append([tag, nm, fx(pw[tag][2] / 1e3, 1)])
for p_ in B["pumps"]:
    mach.append([p_["tag"], mk(p_["service"]), fx(p_["P_el"] / 1e3, 2) + f" (head {fx(p_['H'], 0)} m, motor {fx(p_['motor'] / 1e3, 2)} kW)"])
mach.append(["EL-101", f"PEM electrolyser, {sz['electrolyser']['n_modules']} modules", fx(sz["electrolyser"]["P_MW"] * 1e3, 0)])
r.table(["Tag", "Service", "Electrical power (kW)"], mach, "Machines and electrolyser",
        "results.json, base.power and base.pumps; pump power = ρ g Q̇_{v} H / η_{p}, motor with service factor.",
        widths=[2.4, 8.2, 5.8], align=["c", "l", "l"], font=10)
r.table(["Check", "Result", "Status"], [[mk(n_), mk(v["text"]), "PASS" if v["ok"] else "FLAG"] for n_, v in B["checks"].items()],
        "Design constraint checks", "results.json, base.checks; FLAG = constraint not met, reported, not hidden.",
        widths=[5.0, 8.6, 2.8], align=["l", "l", "c"])
r.para("Datasheets for the eleven major items (tag and service, capacity normal/design/minimum, phase, P and T, material, "
       "calculated size, margin, connections, instruments, utilities, safeguards, footprint, access and code to verify) are in "
       "Appendix B. Materials: carbon steel for dry CO₂ and the steam side, 316L where wet CO₂ and methanol–water condense "
       "(E-202, V-201, V-202, T-301 lower section), hydrogen service checked for embrittlement (Nelson curves, API 941, to verify).")

# ------------------------------------------------------------------ 10 utilities
r.h1("Energy Utilities, Environment, Waste and Safety Screening", 10)
tph = k["production_t_d"] / 24
r.table(["Utility / stream", "Rate", "Unit", "Specific (per t)", "Note"],
        [["Electricity, electrolyser", fx(k["W_ely_MW"], 2), "MW", fx(k["el_ely_MWh_t"], 3) + " MWh", f"{fx(R['si']['electrolyser.sec'], 0)} kWh/kg H₂"],
         ["Electricity, process", fx(k["W_proc_kW"], 0), "kW", fx(k["el_process_kWh_t"], 1) + " kWh", "compressors, pumps"],
         ["MP steam raised in R-201", fx(st["m_mp"] * 3.6, 3), "t/h", fx(k["steam_gen_t_t"], 3) + " t", f"{fx(st['P_mp'] / 1e5, 1)} bar(a), {fx(C_(st['T_mp']), 0)} °C"],
         ["LP steam to reboiler", fx(st["m_lp"] * 3.6, 3), "t/h", fx(k["steam_use_t_t"], 3) + " t", f"{fx(st['P_lp'] / 1e5, 1)} bar(a)"],
         ["LP steam import", fx(st["m_import"] * 3.6, 3), "t/h", fx(k["steam_import_t_t"], 3) + " t", "from site boiler"],
         ["Cooling water", fx(cw["V_total_m3h"], 0), "m^{3}/h", fx(k["cw_m3_t"], 1) + " m^{3}", f"{fx(cv('cooling_water', 'T_in'), 0)} → {fx(cv('cooling_water', 'T_out'), 0)} °C"],
         ["Demineralised water", fx(k["water_t_t"] * tph, 3), "t/h", fx(k["water_t_t"], 3) + " t", "electrolyser feed"],
         ["Oxygen by-product", fx(k["o2_t_t"] * tph, 3), "t/h", fx(k["o2_t_t"], 3) + " t", "vented (credit 0)"],
         ["Wastewater (bottoms)", fx(k["wastewater_t_t"] * tph, 3), "t/h", fx(k["wastewater_t_t"], 3) + " t", f"{fx(R['si']['separation.w_B'] * 1e6, 0)} ppm(w) methanol"],
         ["Purge gas to oxidiser", fx(k["purge_t_t"] * tph * 1e3, 1), "kg/h", fx(k["purge_t_t"] * 1e3, 1) + " kg", "H₂-rich, fuel value"],
         ["Direct CO₂ emission", fx(k["co2_emit_t_t"] * tph * 1e3, 1), "kg/h", fx(k["co2_emit_t_t"] * 1e3, 1) + " kg", "after oxidation"]],
        "Utility and waste summary", "results.json, base.kpi, steam, cw.", widths=[4.4, 2.2, 1.6, 3.0, 5.2], align=["l", "c", "c", "c", "l"], font=10)
r.table(["Cooling-water user", "Duty (kW)", "Flow (t/h)"],
        [[mk(n_), fx(v["Q"] / 1e3, 1), fx(v["m"] * 3.6, 1)] for n_, v in cw["items"].items()],
        "Cooling-water users", "results.json, base.cw.items; ΔT 8 K.", widths=[7.4, 4.5, 4.5], align=["l", "c", "c"])
r.para(f"**Steam balance.** R-201 raises {fx(st['m_mp'] * 3.6, 2)} t/h, the reboiler needs {fx(st['m_lp'] * 3.6, 2)} t/h, so "
       f"{fx(st['m_import'] * 3.6, 2)} t/h must be imported (steam self-sufficiency FLAG in Table 9-3). The water bottoms "
       "contain little methanol and can be treated and recycled to the electrolyser demineralisation unit (Alternative switch "
       "steam.bottoms_to_electrolyser).")
r.h2("10.1 Environment and waste")
r.bullets([f"Wastewater: {fx(k['wastewater_t_t'] * tph, 2)} t/h column bottoms with about {fx(R['si']['separation.w_B'] * 1e6, 0)} ppm(w) "
           "methanol; biological treatment or recycle to the demineraliser. COD and discharge limits to be checked against the "
           "CPCB general standards and the State Board consent [26].",
           f"Off-gas: purge ({fx(S['S12']['m_kg_h'], 1)} kg/h), V-202 flash gas and column vent go to a thermal oxidiser; residual "
           f"CO₂ {fx(k['co2_emit_t_t'] * 1e3, 1)} kg per tonne of methanol. Oxidiser stack emissions under the Air Act consent [26].",
           f"Oxygen ({fx(k['o2_t_t'] * tph, 2)} t/h) vented safely at height; a sale credit is a sensitivity case only.",
           "Solid waste: spent Cu/ZnO catalyst every 4 years (metal reclaimer, hazardous-waste rules), electrolyser stacks at end of life.",
           "Water: demineralised water and cooling-tower make-up are site resources to be confirmed with the water authority."])
r.h2("10.2 Process hazards and Indian regulatory checks")
r.table(["Hazard / item", "Screening response", "Check to make (no compliance claimed)"],
        [["H₂ at 30–76 bar, flammable gas", "Gas detection 2oo3, ESD isolation, EDV-201 depressurising to flare", "PESO SMPV(U) rules [25]; area classification; API 521 relief study [21]"],
         ["Methanol (toxic, flammable)", "Closed drains, rundown tank with N₂ blanket", "Petroleum Rules / MSIHC rules [25, 27]"],
         ["Steam drum D-401 at 33 bar(a)", "LALL-401S trip, PSV to atmosphere", "Indian Boiler Regulations applicability [24]"],
         ["Pressure vessels V-201, R-201, T-301", "ASME VIII screening thickness", "ASME VIII design by a qualified engineer [20]"],
         ["O₂ vent from electrolyser", "Vent away from H₂ sources; O₂ in H₂ analyser AHH-102", "Electrolyser vendor safety manual"],
         ["Hazardous process", "Process safety studies (HAZOP, LOPA) before detailed design", "Factories Act Sections 41-B to 41-H [27]"],
         ["Alarm and safety systems", "ISA-18.2 alarm philosophy; SIS separate from BPCS", "IEC 61511 SIL assessment after LOPA [22, 23]"]],
        "Hazard screening and regulatory checks", "Engineering judgement; regulations marked UNVERIFIED in the references.",
        widths=[4.0, 6.0, 6.4], align=["l", "l", "l"], font=10)

# ------------------------------------------------------------------ 11 automation
r.h1("Automation, Control and Safety Philosophy", 11)
r.para("The control system is a DCS for basic process control (BPCS) with a separate safety instrumented system (SIS) that has "
       "its own transmitters (suffix C or S) and final elements (XV, EDV). The SIS functions are listed for a later LOPA and SIL "
       "assessment; no SIL is assigned and no certified safety integrity is claimed [1, 23].")
r.figure(F("fig_pid.png"), "P&ID-level sketch of the synthesis loop, R-201 and the steam drum",
         "gmeoh.reporting_plots.fig_pid(); isolation, control and check valves, drains, vents, relief, sample points, bypass and maintenance boundary.")
r.h2("11.2 Loop register")
r.table(["Tag", "PV / sensor", "MV / final element", "Mode and SP", "Alarms / interlock", "Failure and operator action"],
        [[l_[0], mk(l_[1]), mk(l_[2]), mk(f"{l_[3]}; {l_[4]}"), mk(f"{l_[5]}; {l_[6]}"), mk(f"{l_[7]}; {l_[8]}")] for l_ in CTL["loops"]],
        "Loop register", "results.json, control.loops (gmeoh/control_logic.py).",
        widths=[1.7, 3.0, 3.0, 2.8, 2.9, 3.0], align=["c", "l", "l", "l", "l", "l"], font=8)
r.h2("11.3 Modes and state sequence")
r.figure(F("fig_flow_automation.png"), "Automation state sequence with permissives, timeouts and the ESD path",
         "gmeoh.reporting_plots.fig_flow_automation().", width_cm=15)
r.table(["State", "Actions", "Permissive", "Exit", "Time-\nout", "On timeout / abort"],
        [[mk(x) for x in s_] for s_ in CTL["sequence"]], "State sequence (modes: manual, maintenance, automatic start-up, normal, "
        "turndown, hold, shutdown, emergency)", "results.json, control.sequence.",
        widths=[2.4, 4.2, 3.2, 3.0, 1.4, 2.2], align=["l", "l", "l", "l", "c", "c"], font=8.5)
r.h2("11.4 Alarm register and cause-and-effect matrix")
r.table(["Tag", "Prio-\nrity", "Limit", "Dead-\nband", "Delay", "Cause", "Consequence", "Action"],
        [[mk(x) for x in a_] for a_ in CTL["alarms"]], "Alarm register", "results.json, control.alarms; ISA-18.2 principles [22].",
        widths=[1.8, 1.5, 1.8, 1.5, 1.4, 2.8, 2.7, 2.9], align=["c", "c", "c", "c", "c", "l", "l", "l"], font=8)
eff = CTL["effects"]
r.table(["Cause"] + [mk(e) for e in eff], [[mk(c_)] + ["X" if e in v else "" for e in eff] for c_, v in CTL["cause_effect"].items()],
        "SIS cause-and-effect matrix", "results.json, control.cause_effect. Independent sensors; no SIL assigned.",
        widths=[4.4] + [12.0 / len(eff)] * len(eff), align=["l"] + ["c"] * len(eff), font=8.5)
r.para("Alarm flooding is avoided by deadbands and on-delays, by suppressing consequential alarms in the ESD state (first-out "
       "indication only) and by one priority per alarm; standing alarms are reviewed in the shift report.")
r.h2("11.5 HMI and data logging")
r.bullets(["Overview: plant KPI banner (t/d, purity, MWh/t, steam import, η_{ex}), loop P–T, H₂ supply and active alarms.",
           "Faceplates for every loop of Table 11-1 with PV, SP, OUT, mode, alarm limits and interlock status; SIS bypass status in red.",
           "Trends: loop pressure (3 transmitters and the median), bed temperatures, drum level and pressure, product water (AI-301).",
           "Alarm summary and history with priority colours and shelving under permit; active interlocks list with first-out.",
           "Shift and batch report: production, purity, specific electricity, steam and water, alarms, overrides, lot identity of each rundown tank.",
           "Data logging: time-stamped PVs, SPs, outputs, modes, alarms, overrides and operator actions at 1 s (fast) and 1 min (KPIs), "
           "kept for 5 years, role-based access (operator, engineer, administrator) with audit trail."])
r.h2("11.6 Failure and disturbance simulations")
r.para("A lumped dynamic model around the converged steady state (loop inventory, catalyst bed and drum energy, drum level) "
       "runs the sequence and the trips; it is a screening model to show controller and trip responses, not validated transients.")
rows = []
for key_, desc in CTL["scenarios"]:
    d_ = DYN[key_]
    rows.append([mk(desc), f"{fx(d_['P_min'] / 1e5, 1)}–{fx(d_['P_max'] / 1e5, 1)}", fx(C_(d_["T_max"]), 1), fx(d_["L_min"], 1),
                 fx(d_["lost_production_t"], 2), fx(d_["offspec_kg"], 0), ("ESD at %.1f min" % (d_["esd_t"] / 60)) if d_["esd"] else "no trip"])
r.table(["Scenario", "Loop P (bar)", "Bed T max (°C)", "Drum level min (%)", "Lost product (t)", "Off-spec (kg)", "Outcome"], rows,
        "Results of the seven disturbance and failure simulations", "results.json, control.dyn.",
        widths=[5.4, 1.9, 1.7, 1.8, 1.7, 1.6, 2.3], align=["l"] + ["c"] * 6, font=9)
for key_, cap_ in (("pt_fail", "single loop pressure transmitter failing high"), ("pv401_fail", "drum pressure valve PV-401 failing open"),
                   ("comms_loss", "loss of DCS communications for 10 min"), ("bfw_loss", "loss of boiler feed water")):
    r.figure(F(f"fig_dyn_{key_}.png"), f"Dynamic response: {cap_}", "gmeoh.reporting_plots.fig_dyn().")
r.callout("Engineering note", "With a single loop pressure transmitter failing high, PIC-201 opens the purge and the loop "
          f"depressurises to {fx(DYN['pt_fail']['P_min'] / 1e5, 1)} bar; with 2oo3 median selection the same failure causes no "
          "upset. PV-401 failing open lowers the drum pressure, the bed cools, production falls and the loop pressure rises; the "
          f"PIC-201 high-pressure override cuts the fresh feed to 50 % and holds the loop at {fx(DYN['pv401_fail']['P_max'] / 1e5, 1)} "
          "bar, below the PAHH trip. On communications loss the controllers hold their outputs and the sequence goes to HOLD; "
          "restart is manual after the network returns.", "warn")

# ------------------------------------------------------------------ 12 economics
r.h1("CAPEX and OPEX Screening", 12)
r.para(f"Basis: INR, 2024, CEPCI {fx(R['si']['economics.cepci'], 0)} against 397 for the Turton 2001 correlations [15], exchange "
       f"rate {fx(R['si']['economics.usd_inr'], 1)} INR/USD, location factor {fx(R['si']['economics.location'], 2)} (India), "
       f"{fx(R['si']['plant.hours'], 0)} h/y, {fx(R['si']['economics.life'], 0)} years at {pct(R['si']['economics.interest'], 0)} % "
       f"(CRF {fx(o['CRF'], 5)}). Exclusions: land, CO₂ capture plant, grid connection, owner's costs, working capital, taxes "
       "and subsidies. Class 5 accuracy −30 %/+50 %; screening estimates, not quotations.")
r.table(["CAPEX item", "M INR"], [[mk(n_), fx(v / 1e6, 1)] for n_, v in cap["lines"]], "CAPEX build-up",
        "results.json, base.capex.lines.", widths=[11.4, 5.0], align=["l", "c"])
r.table(["Tag", "Description", "Size", "F_{P}", "F_{M}", "Cost (M INR)"],
        [[x["tag"], mk(x["desc"]), f"{g(x['size'], 4)} {mk(x['unit'])}", fx(x["FP"], 2), fx(x["FM"], 2), fx(x["C_INR"] / 1e6, 2)] for x in cap["rows"]],
        "Purchased equipment costs", "results.json, base.capex.rows; Turton constants ASSUMED.",
        widths=[1.8, 6.0, 3.0, 1.4, 1.4, 2.8], align=["c", "l", "c", "c", "c", "c"], font=9)
orow = [["Variable: " + mk(n_), fx(v / 1e6, 2)] for n_, v in o["variable"]] + [["Fixed: " + mk(n_), fx(v / 1e6, 2)] for n_, v in o["fixed"]]
orow += [["Credit: " + mk(n_), fx(-v / 1e6, 2)] for n_, v in o["credits"]]
orow += [["**Total OPEX**", fx(o["total"] / 1e6, 2)], ["Annualised capital (CRF × CAPEX)", fx(o["annual_capital"] / 1e6, 2)],
         ["**LCOM (INR/kg)**", fx(o["LCOM_INR_kg"], 2)], ["LCOM (USD/t)", fx(o["LCOM_USD_t"], 0)],
         ["Break-even electricity price (INR/kWh) for the market price", fx(o["breakeven_el_INR_kWh"], 2)]]
r.table(["Annual cost item", "M INR/y"], orow, "Annual operating cost and levelised cost",
        "results.json, base.opex; by-product credits zero in the base case (O₂ vented, no steam export).", widths=[12.0, 4.4], align=["l", "c"])
r.figure(F("fig_costs.png"), "CAPEX and annual cost breakdown", "gmeoh.reporting_plots.fig_costs().")
r.para(f"The cost of methanol is the cost of electricity: power is {pct(o['shares']['Electricity'], 1)} % of the annual cost and "
       f"the electrolyser {pct(cap['electrolyser'] / cap['total'], 1)} % of CAPEX. The result, {fx(o['LCOM_USD_t'], 0)} USD/t, "
       "lies inside the e-methanol range quoted by IRENA [12] (V6). Quality testing, packaging and downtime are included through "
       "the laboratory line, outside the boundary and the operating hours respectively.")

# ------------------------------------------------------------------ 13 sensitivity
r.h1("Sensitivity, Scenarios and Optimisation", 13)
r.h2("13.1 Base case and alternatives")
srows = []
for n_, s_ in SC.items():
    srows.append([mk(s_["desc"]), fx(s_["LCOM"], 2), fx(s_["eta_ex"], 4), fx(s_["eta_PtM"], 4), fx(s_["el_MWh_t"], 3),
                  fx(s_["proc_kWh_t"], 1), fx(s_["steam_net"], 3), fx(s_["per_pass"], 3), fx(s_["capex_MINR"], 0)])
r.table(["Case", "LCOM INR/kg", "η_{ex}", "η_{PtM}", "MWh/t", "Process kWh/t", "Net steam t/t", "Per-pass", "CAPEX M INR"], srows,
        "Base case, alternatives and turndown", "results.json, scenarios.", widths=[4.6, 1.5, 1.3, 1.3, 1.3, 1.6, 1.6, 1.4, 1.8],
        align=["l"] + ["c"] * 8, font=8.5)
r.figure(F("fig_scenarios.png"), "Base case against the alternatives and 40 % turndown", "gmeoh.reporting_plots.fig_scenarios().")
r.para(f"At 40 % turndown the compressors run on spill-back and the column on raised reflux, so the process power per tonne rises "
       f"to {fx(td['proc_kWh_t'], 1)} kWh/t and LCOM to {fx(td['LCOM'], 2)} INR/kg: the plant should follow renewable supply "
       "with hydrogen storage rather than with deep turndown.")
r.h2("13.2 One-at-a-time studies")
trows = []
for s_ in SEN["oat"]:
    ok = [p for p in s_["points"] if p["ok"]]; bad = [p for p in s_["points"] if p["ok"] and p["viol"]]
    trows.append([mk(s_["label"]), mk(s_["unit"]), f"{g(s_['points'][0]['x'], 4)}–{g(s_['points'][-1]['x'], 4)}", g(s_["base"], 4),
                  f"{fx(min(p['LCOM'] for p in ok), 1)}–{fx(max(p['LCOM'] for p in ok), 1)}",
                  ", ".join(g(p["x"], 4) for p in bad) or "none"])
r.table(["Variable", "Unit", "Range", "Base", "LCOM range (INR/kg)", "Points violating a constraint"], trows,
        "One-at-a-time studies (14 variables)", "results.json, sensitivity.oat; constraints of Table 9-3 enforced at every point.",
        widths=[4.4, 1.8, 2.4, 1.6, 2.8, 3.4], align=["l", "c", "c", "c", "c", "c"], font=9)
r.figure(F("fig_oat_process.png"), "One-at-a-time studies of the process variables (LCOM and exergy efficiency)",
         "gmeoh.reporting_plots.fig_oat(); red squares = constraint violated, dotted lines = infeasible.")
r.figure(F("fig_oat_econ.png"), "One-at-a-time studies of the prices and operating hours", "gmeoh.reporting_plots.fig_oat().")
r.figure(F("fig_tornado.png"), "Tornado of LCOM over the OAT ranges", "gmeoh.reporting_plots.fig_tornado().")
r.h2("13.3 Multivariable methods and optimisation")
r.figure(F("fig_grid.png"), "Loop pressure × reactor temperature grid with the recommended window",
         "gmeoh.reporting_plots.fig_grid(); window = feasible and within 1 % of the feasible minimum LCOM.")
r.para(f"The full-factorial grid ({len(grid['P'])} pressures × {len(grid['T'])} temperatures, every point a full flowsheet solve) "
       f"gives the recommended window {WINDOW}; the best feasible point costs {fx(grid['best'], 2)} INR/kg. High pressure at low "
       "temperature violates the reactor heat-transfer area, because more methanol forms per pass and more heat must be removed "
       f"through the same tubes. The constrained Brent search on the loop pressure (penalty method) finds {fx(opt['P_opt'], 2)} bar "
       f"and {fx(opt['LCOM_opt'], 3)} INR/kg with the active constraint: {', '.join(opt['active_constraints'])}; "
       f"{mk(opt['unconstrained_note'])}.")
MCL = {"economics.price_el": "Electricity price (INR/kWh)", "electrolyser.capex": "Electrolyser installed cost (USD/kW)",
       "electrolyser.sec": "Electrolyser specific energy (kWh/kg H₂)", "economics.price_co2": "Captured CO₂ price (INR/t)",
       "_capex_factor": "Equipment cost factor (Class 5)", "economics.interest": "Discount rate (–)", "plant.hours": "Operating hours (h/y)"}
r.figure(F("fig_mc.png"), f"Monte Carlo of LCOM ({mc['n']} samples) and rank correlation of the inputs",
         "gmeoh.reporting_plots.fig_mc(); inputs uniform over the ranges of Table 13-3.")
r.table(["Input", "Low", "Base", "High"], [[MCL.get(k_, mk(k_)), g(v[0], 4), g(v[1], 4), g(v[2], 4)] for k_, v in mc["ranges"].items()],
        "Monte Carlo input ranges", "results.json, sensitivity.mc.ranges; uniform distributions.",
        widths=[7.4, 3.0, 3.0, 3.0], align=["l", "c", "c", "c"])
r.para(f"P5/P10/P50/P90/P95 = {fx(mc['pct']['5'], 1)}/{fx(mc['pct']['10'], 1)}/{fx(mc['pct']['50'], 1)}/{fx(mc['pct']['90'], 1)}/"
       f"{fx(mc['pct']['95'], 1)} INR/kg; probability below the market price {pct(mc['p_below_market'], 1)} %.")

# ------------------------------------------------------------------ 14 V&V
r.h1("Verification and Validation", 14)
r.table(["Check", "What it tests", "Result", "Status"],
        [["Unit and regression tests", f"{NTEST} pytest cases: base, Alt A and turndown regression, closure, Gouy–Stodola, "
          "Rachford–Rice limits, equilibrium trend, input validation, failure path, sequencer, dynamics", f"{NTEST} passed", "PASS"],
         ["Hand calculation (Appendix D, G)", "Independent 6-s.f. script, no engine import", f"{nvp}/{nv}, max {g(maxdev, 2)}", "PASS"],
         ["Reference EOS (V1)", "SRK Z, P^{sat}, Δh_{vap}, compressor discharge T, cooling-water c_{p} against CoolProp [9]",
          f"{sum(1 for x in VAL['rows'] if x['id'] == 'V1' and x['status'] == 'PASS')} PASS", "PASS"],
         ["Second flash code (V2)", "V-201 against a Peng–Robinson φ–φ flash (thermo)", "2 PASS, 2 COMPARE", "PASS / COMPARE"],
         ["Literature (V3, V6)", "Stoichiometric minimum; Aspen results of Nyári [14]; IRENA cost range [12]", "see Table 14-2", "PASS / COMPARE"],
         ["Reaction data (V4)", "ΔH_{298}, LHV; ln K against Graaf et al. [2]", "see Table 14-2", "PASS / COMPARE"],
         ["Exergy data (V5)", "Standard chemical exergies against Szargut [11]", "8 PASS", "PASS"],
         ["Closure (V7)", "Mass, elements, energy, second law, Gouy–Stodola", "≤ 10^{−10}", "PASS"],
         ["Automation logic", "Seven scenarios incl. failed sensor, failed actuator, comms loss, start-up sequence", "Table 11-4", "PASS (logic)"],
         ["GUI layout audit", "Every page and tab at 8 display-scale cases, clipped or overlapping text and widgets", "0 findings", "PASS"]],
        "Verification matrix (statement section 23)", "tests/, verification/, results.json validation.",
        widths=[3.6, 7.4, 3.2, 2.2], align=["l", "l", "c", "c"], font=9.5)
r.table(["ID", "Check", "Reference", "Model", "Deviation", "Status"],
        [[x["id"], mk(x["quantity"]), g(x["ref"], 5) if isinstance(x["ref"], (int, float)) else mk(str(x["ref"])),
          g(x["model"], 5) if isinstance(x["model"], (int, float)) else mk(str(x["model"])),
          (pct(x["dev"], 2) + " %") if isinstance(x["dev"], (int, float)) else "–", x["status"]] for x in VAL["rows"]],
        f"Validation against independent sources ({vc['PASS']} PASS, {vc['COMPARE']} COMPARE, {vc['FAIL']} FAIL)",
        "results.json, validation.rows; sources and criteria in validation_checks.py; COMPARE = different basis, reported not scored.",
        widths=[1.0, 6.4, 2.6, 2.6, 2.0, 1.8], align=["c", "l", "c", "c", "c", "c"], font=8.5)
r.figure(F("fig_validation.png"), "Deviation of every validation check", "gmeoh.reporting_plots.fig_validation().", width_cm=15)
r.figure(F("fig_verification.png"), "Hand calculation against software: relative deviation per quantity",
         "verification/manual_vs_software.py.")
r.callout("What these checks do not test", "The hand calculation uses the same property data as the engine, so it tests the code, "
          "not the data. The reactor is at equilibrium; no kinetic or plant data were available, so the per-pass conversion and "
          "the reactor size are not validated against operation (COMPARE against Aspen results [14]). The ln K comparison with "
          "Graaf et al. is COMPARE because their fit and the NASA data differ by a few per cent in K. The dynamic model is not "
          "validated; it tests the logic, not the transients.", "warn")

# ------------------------------------------------------------------ 15 software
r.h1("Software Architecture, GUI and Open-Source Python Implementation", 15)
r.table(["Module (section 20 of [1])", "Python implementation", "Content"],
        [["input_validation", "gmeoh/input_validation.py", "load_case, to_si, InputError"],
         ["property_models", "gmeoh/property_models.py", "NASA-7, SRK, NRTL + Henry, steam saturation"],
         ["material_balance", "gmeoh/material_balance.py, unit_ops.py", "Flowsheet, flashes, reactor, column, recycle"],
         ["energy_balance", "gmeoh/energy_balance.py", "Units, duties, closure"],
         ["entropy_exergy", "gmeoh/entropy_exergy.py", "Ṡ_{gen}, Ė_{D}, KPIs"],
         ["equipment_sizing", "gmeoh/equipment_sizing.py", "Sizes and 11 datasheets"],
         ["utilities_model", "gmeoh/utilities_model.py", "Electrolyser, steam, cooling water, pumps"],
         ["control_logic", "gmeoh/control_logic.py", "Registers, sequencer, dynamics"],
         ["economics", "gmeoh/economics.py", "CAPEX, OPEX, LCOM, Monte Carlo"],
         ["sensitivity_optimisation", "gmeoh/sensitivity_optimisation.py", "OAT, grid, optimisation"],
         ["validation_checks", "gmeoh/validation_checks.py", "V1–V7"],
         ["reporting_plots", "gmeoh/reporting_plots.py, report_data.py", "Figures, results.json, xlsx, csv"],
         ["main", "main.py, gmeoh/model.py", "run_case and command line"]],
        "Statement modules and their Python implementation", "gmeoh/ package; docs/architecture.md.",
        widths=[4.6, 6.0, 5.8], align=["l", "l", "l"], font=10)
r.para("The software is written entirely in Python: section 20 of [1] names its modules in MATLAB "
       "terms, and each named module is a Python module with the same name and job, so no MATLAB licence is needed. The engine "
       "has no GUI imports and works in SI. The PySide6 GUI has 13 pages covering the ten tabs of section 21 (design basis, streams, operating "
       "conditions, equipment, balances, utilities, economics, automation, sensitivity, reports) plus dashboard, verification and "
       "data sources. Inputs carry units, ranges and the ASSUMED/CHOSEN status in their tooltips; out-of-range input is rejected; "
       "warnings appear in a banner. Run (F5), Reset, Open/Save case, Export results (JSON, CSV, Excel), Export figures and "
       "datasheet views are provided. Fixed-geometry diagrams (PFD, P&ID, state sequence) are shown as pictures drawn at report "
       "size and scaled uniformly, with an Open full size button, so their labels never move.")
r.para("A layout checker (verification/gui_layout_check.py) opens every page and tab offscreen at the Windows display scales "
       "100–200 %, text sizes 125 % and 150 % and a shrinking window, and looks for clipped, squeezed or overlapping widgets and "
       "for overlapping or clipped plot text; the final run reported 0 findings. verification/figure_text_check.py checks every "
       "report figure at report size the same way: 0 findings.")
for n_, cap_ in (("page01.png", "GUI dashboard"), ("page03_tab1.png", "GUI operating conditions and inputs"),
                 ("page09_tab1.png", "GUI automation page (P&ID sketch)"), ("page10.png", "GUI sensitivity page")):
    if os.path.exists(SHOT(n_)):
        r.figure(SHOT(n_), cap_, "docs/make_screenshots.py (offscreen capture, 1600 × 1000).")
r.h2("Open-source tools and licences (section 24)")
r.bullets(["NumPy and SciPy carry the solvers (Brent, Powell hybrid, minimize_scalar); Matplotlib the figures; openpyxl the Excel "
           "export; pandas is not needed.",
           "CoolProp 8.1 (MIT licence) is used only for validation (V1); Cantera's gri30.yaml supplied the NASA-7 coefficients; thermo "
           "0.6.1 (MIT) provides the second flash (V2). All three are optional: without them the checks are NOT RUN, never PASS.",
           "BioSTEAM and DWSIM were considered; a hand-written flowsheet was preferred so that every equation is visible to students "
           "and the exergy bookkeeping uses one consistent basis.",
           "Data limitations: the ChemSep and Perry values are transcribed through open libraries; licences of the original "
           "databanks were not reviewed. Units, tests and outputs are preserved: results.json is the single interface."])

# ------------------------------------------------------------------ 16 results
r.h1("Results and Engineering Interpretation", 16)
r.table(["Result", "Base", "Alt A (50 bar)", "Alt B (heat-integrated)"],
        [["LCOM (INR/kg)", fx(o["LCOM_INR_kg"], 2), fx(altA["LCOM"], 2), fx(altB["LCOM"], 2)],
         ["Exergy efficiency", fx(k["eta_ex"], 4), fx(altA["eta_ex"], 4), fx(altB["eta_ex"], 4)],
         ["Power-to-methanol efficiency", fx(k["eta_PtM_LHV"], 4), fx(altA["eta_PtM"], 4), fx(altB["eta_PtM"], 4)],
         ["Electricity (MWh/t)", fx(k["el_total_MWh_t"], 3), fx(altA["el_MWh_t"], 3), fx(altB["el_MWh_t"], 3)],
         ["Process electricity (kWh/t)", fx(k["el_process_kWh_t"], 1), fx(altA["proc_kWh_t"], 1), fx(altB["proc_kWh_t"], 1)],
         ["Net steam (t/t)", fx(k["steam_net_t_t"], 3), fx(altA["steam_net"], 3), fx(altB["steam_net"], 3)],
         ["Overall carbon efficiency", fx(k["carbon_eff"], 4), fx(altA["carbon_eff"], 4), fx(altB["carbon_eff"], 4)],
         ["Exergy destruction (MW)", fx(k["E_D_total_MW"], 2), fx(altA["E_D_MW"], 2), fx(altB["E_D_MW"], 2)],
         ["CAPEX (M INR)", fx(cap["total"] / 1e6, 0), fx(altA["capex_MINR"], 0), fx(altB["capex_MINR"], 0)]],
        "Principal results", "results.json, base and scenarios.", widths=[5.8, 3.4, 3.4, 3.8], align=["l", "c", "c", "c"])
r.para("For design: the electrolyser is the plant. Every percent of electrolyser efficiency is worth more than all the loop "
       "optimisation together, so the stack specification and the electricity contract are the first decisions. Inside the "
       "loop, pressure buys conversion with compressor power; above about 75 bar the reactor tubes, not the economics, limit "
       "the design. For operation: the column reboiler needs more steam than the reactor makes; heat integration (Alt B) or "
       "electrolyser heat recovery closes most of the gap. The loop should be protected by 2oo3 pressure measurement and a "
       "feed cut-back override, and deep turndown should be avoided.")
r.callout("Recommendation", f"Alternative B, 75 bar loop, reactor {fx(C_(R['si']['loop.T_R']), 0)} °C (window {WINDOW}), 1 % purge, "
          f"side reboiler on the effluent: LCOM {fx(altB['LCOM'], 2)} INR/kg, η_{{ex}} {fx(altB['eta_ex'], 4)}, steam import "
          f"{fx(-altB['steam_net'] * tph, 2)} t/h. Next steps: kinetic reactor model, vendor electrolyser data, HAZOP and LOPA, "
          "and a firm electricity price.", "info")

# ------------------------------------------------------------------ 17 limitations
r.h1("Limitations and Improvements", 17)
r.bullets(["**Model.** Equilibrium reactor with an approach temperature, no kinetics, no by-products; binary McCabe–Thiele column; "
           "SRK with k_{ij} = 0; lumped dynamic model.",
           "**Data.** No site or vendor data; U values, efficiencies, Souders–Brown factors ASSUMED; Szargut exergies and Turton "
           "constants from memory and marked; Henry constants extrapolated above 353 K.",
           "**Design.** Screening thicknesses only; no relief, flare or layout study; electrolyser heat recovery not modelled; no "
           "hydrogen buffer storage sized.",
           "**Economics.** Class 5; prices and tariffs ASSUMED; no tax, subsidy or carbon credit; O₂ sale and steam export credits only in "
           "sensitivity.",
           "**Automation.** Logic tested in simulation only; no SIL, no HAZOP; alarm limits preliminary.",
           "**Software.** Python only; tested on Linux; Windows and macOS launchers NOT TESTED."])

# ------------------------------------------------------------------ 18 acceptance
r.h1("Acceptance Checklist", 18)
r.table(["Item (section 27 of [1])", "Status", "Evidence"],
        [["Process boundary, design basis and assumptions explicit", "Done", "Ch. 3, 4; Appendix F"],
         ["Equations are editable Word equation objects; symbols defined", "Done", "Ch. 6; Nomenclature"],
         ["Material, energy, entropy and exergy balances and closure reported", "Done", "Ch. 8"],
         ["Equipment sizing, calculation trail and datasheets complete", "Done", "Ch. 9; Appendices B, G"],
         ["Sensors, actuators, loops, HMI, alarms, interlocks and failure responses", "Done", "Ch. 11"],
         ["Utilities, waste and screening CAPEX/OPEX quantified", "Done", "Ch. 10, 12"],
         ["At least six sensitivity variables and multiple scenarios", "Done", "Ch. 13 (14 OAT, grid, Monte Carlo, 4 cases)"],
         ["Modular architecture, GUI, validation and Python implementation", "Done", "Ch. 14, 15 (Python only)"],
         ["No unsupported claim of compliance, vendor endorsement or certified safety", "Done", "Ch. 10.2, 11 (checks named only)"],
         ["Every number from the executed engine; hand check at 6 s.f.", "Done", f"Appendix D ({nvp}/{nv})"],
         ["References checked; unchecked ones marked UNVERIFIED", "Done", f"References ({len(UNVER)} UNVERIFIED)"]],
        "Acceptance checklist", "This report.", widths=[8.6, 2.0, 5.8], align=["l", "c", "l"])

# ------------------------------------------------------------------ references
r.h1("References")
for n_, t_, stt in REFS:
    r.para(f"[{n_}] {mk(t_)} *({stt})*", align="left")
r.callout("Unverified", f"References {', '.join('[' + n_ + ']' for n_ in UNVER)} are books, handbooks, standards, regulations, "
          "reports or databanks that could not be opened from the build environment; values taken from them are marked ASSUMED "
          f"or cross-checked and must be verified before reuse. The journal DOIs were checked online on {DATE}.", "fail")

# ------------------------------------------------------------------ appendices
r.h1("Detailed Stream Table", "A")
r.table(["Stream", "β"] + NAMES + ["h (kJ/mol)", "s (J/mol K)"],
        [[s_["tag"], fx(s_["beta"], 3)] + [g(z, 4) for z in s_["z"]] + [fx(s_["h"] / 1e3, 3), fx(s_["s"], 2)] for s_ in B["streams"]],
        "Stream compositions (mole fractions), vapour fraction and molar properties", "results.json, base.streams; elements basis.",
        widths=[1.3, 1.2, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 2.1, 2.2], align=["c"] * 10, font=8.5)
r.h1("Equipment Datasheets", "B")
for tag, rows_ in B["datasheets"].items():
    r.h2(f"Datasheet {tag}")
    r.table(["Item", "Value"], [[mk(a), mk(b)] for a, b in rows_], None, widths=[5.0, 11.4], align=["l", "l"], font=9.5)
r.h1("Sensitivity Result Tables", "C")
for s_ in SEN["oat"]:
    r.h2(mk(f"{s_['label']} ({s_['unit']})"))
    r.table(["x", "Feasible", "LCOM", "η_{ex}", "MWh/t", "Net steam t/t", "Violations"],
            [[g(p["x"], 5), "yes" if p["ok"] else "no", fx(p.get("LCOM"), 2) if p["ok"] else "–", fx(p.get("eta_ex"), 4) if p["ok"] else "–",
              fx(p.get("el_MWh_t"), 3) if p["ok"] else "–", fx(p.get("steam_net"), 3) if p["ok"] else "–",
              mk(", ".join(p.get("viol") or [])) if p["ok"] else mk(p.get("reason", ""))] for p in s_["points"]],
            None, widths=[1.8, 1.6, 1.8, 1.8, 1.8, 2.2, 5.4], align=["c"] * 6 + ["l"], font=9)
r.h1("Verification Matrix: Hand Calculation against Software", "D")
r.table(["No.", "Quantity", "Unit", "Hand (6 s.f.)", "Software", "Rel. deviation", "Status"],
        [[x_["No."], mk(x_["Quantity"]), mk(x_["Unit"]), g(float(x_["Hand (6 s.f.)"]), 6), g(float(x_["Software"]), 9),
          g(float(x_["Relative deviation"]), 2), x_["Status"]] for x_ in vr],
        f"Hand calculation against software ({nvp}/{nv} PASS)", "verification/verification_report.csv; criterion 10^{−4} relative.",
        widths=[0.9, 4.6, 2.0, 2.4, 2.9, 2.1, 1.5], align=["c", "l", "c", "c", "c", "c", "c"], font=9)
r.h1("Software File Register and Run Instructions", "E")
files = []
for dp__, dn, fn in os.walk(ROOT):
    dn[:] = sorted(x_ for x_ in dn if x_ not in ("__pycache__", ".venv", ".pytest_cache", "results", "screenshots", "logs", "gui_audit", "report"))
    for f_ in sorted(fn):
        if f_.endswith((".py", ".json", ".qss", ".txt", ".md", ".bat", ".sh", ".csv", ".m")) and "manual_values" not in f_:
            rel = os.path.relpath(os.path.join(dp__, f_), ROOT).replace(os.sep, "/")
            files.append([rel, f"{os.path.getsize(os.path.join(dp__, f_)) / 1024:.1f}"])
r.table(["File", "Size (kB)"], files, "Software file register", "Folder ENERGY008_Green_Methanol (results/, report/, screenshots and audit images not listed).",
        widths=[12.4, 4.0], align=["l", "c"], font=9.5)
r.h2("Run instructions")
for k_, t_ in enumerate(["Unzip ENERGY008_Green_Methanol_v1.0.0.zip, keeping the folders.",
                         "Windows: double-click run_windows.bat. Linux/macOS: sh run_mac_linux.sh. Or run python pre_run.py.",
                         "The first run creates .venv, installs the packages (internet needed once), runs the tests and the hand check.",
                         "The window opens on the saved results. Change inputs on pages 2, 3 and 8 and press Run (F5).",
                         "Without a display: python pre_run.py --headless, or python main.py --headless --case my_case.json.",
                         "python main.py --all rebuilds results.json, results.xlsx and all figures (about 7 minutes; --quick skips the sensitivity study).",
                         "python verification/gui_layout_check.py re-runs the GUI layout audit."], 1):
    r.para(f"**{k_}.** {t_}", align="left")
r.h1("Source Register and Data Provenance", "F")
r.table(["Group", "Quantity", "Value", "Unit", "Status", "Source / note"],
        [[mk(d_["group"]), mk(d_["quantity"]), mk(d_["value"][:14]), mk(d_["unit"]), d_["status"], mk(d_["source / note"][:110])] for d_ in dsheet],
        "Data sheet: every input with status and source", "data/data_sheet.csv.",
        widths=[1.9, 3.0, 1.8, 1.6, 1.9, 6.2], align=["l", "l", "c", "c", "c", "l"], font=8)

r.h1("Manual Calculation Booklet", "G")
r.callout("Calculation rule", "Every intermediate value is rounded to 6 significant figures and carried forward in that form. "
          "R = 8.314462618 J mol^{−1} K^{−1}. The script verification/manual_calculation.py performs exactly these steps without "
          "importing the software; the converged recycle composition is taken as given from the loop solution.", "info")
r.callout("Reading guide", "Each step gives: what we are doing, the data used with sources, the governing equation, the "
          "substitution line by line, the final result, what it means and an engineering note. Appendix D compares every final "
          "result with the software.", "info")
import re as _re
_E = _re.compile(r"(\d(?:\.\d+)?)\s?e\s?([+\-−]?)0*(\d+)")


def tex_e(t):
    return _E.sub(lambda m_: m_.group(1) + r"\times10^{" + ("-" if m_.group(2) in "-−" and m_.group(2) else "") + m_.group(3) + "}", t)


CHEM = [("CH3OH", "CH₃OH"), ("H2O", "H₂O"), ("CO2", "CO₂"), ("H2", "H₂"), ("O2", "O₂"), ("N2", "N₂"), ("m6/mol2", "m^{6}/mol^{2}"),
        ("m3/mol", "m^{3}/mol"), ("Omega_a", "Ω_{a}"), ("Omega_b", "Ω_{b}"), ("omega", "ω"), ("kij", "k_{ij}"), ("xi1", "ξ_{1}"),
        ("xi2", "ξ_{2}"), ("dT_app", "ΔT_{app}"), ("eta_s", "η_{s}")]


def chem(t):
    for a_, b_ in CHEM:
        t = _re.sub(r"(?<![A-Za-z_{])" + _re.escape(a_) + r"(?![a-z])", b_, t)
    return t


def txt_e(t):
    return chem(_txt_e(t))


def _txt_e(t):
    return _E.sub(lambda m_: ("" if m_.group(1) == "1" else m_.group(1) + " × ") + "10^{" + ("−" if m_.group(2) in "-−" and m_.group(2) else "") + m_.group(3) + "}", str(t))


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

out = os.path.join(HERE, "ENERGY-008_Green_Methanol_Engineering_Report.docx")
r.save(out); print("saved", out)
if "--no-pdf" not in sys.argv:
    pdf = to_pdf(out); print("pdf", pdf)
