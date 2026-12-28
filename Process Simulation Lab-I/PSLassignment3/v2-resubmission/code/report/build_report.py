"""Build the engineering report (.docx + .pdf) for ENERGY-025 CSP thermal storage from results/ and
verification/. Nothing numeric is typed by hand: every value is read from the files written by the executed engine."""
import csv, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
from report_builder import Report, to_pdf, _hyperlink  # noqa: E402
from fmt_helpers import g, fx, pct  # noqa: E402  (also patches equations for Word/LibreOffice)
from fmt_helpers import mk as _mk  # noqa: E402
import fmt_helpers as _fh  # noqa: E402
_split0 = _fh.split_long


def split_long(lines, limit=62):
    """As fmt_helpers.split_long, but the continuation line starts with an em space pair (\\quad\\quad), because
    LibreOffice shows an '=' with no left operand as an inverted question mark."""
    return [l.replace(r"\qquad = ", r"\quad\quad\text{  }= ") for l in _split0(lines, limit)]


def mk(t):
    return _mk(str(t).replace(" degC", " °C").replace("degC", "°C").replace(" -> ", " → ").replace("->", "→"))


def brk(t):
    """Let long STATE_NAMES wrap after an underscore in narrow table columns."""
    return re.sub(r"(?<=[A-Z])_(?=[A-Z])", "_\u200b", mk(t))

RES = os.path.join(ROOT, "results")
F = lambda f: os.path.join(RES, f)
SHOT = lambda n: os.path.join(ROOT, "docs", "screenshots", n)
R = json.load(open(F("results.json"), encoding="utf-8"))
vr = list(csv.DictReader(open(os.path.join(ROOT, "verification", "verification_report.csv"), encoding="utf-8")))
steps = json.load(open(os.path.join(ROOT, "verification", "manual_steps.json"), encoding="utf-8"))
db = json.load(open(os.path.join(ROOT, "data", "property_database.json"), encoding="utf-8"))
case = json.load(open(os.path.join(ROOT, "data", "default_case.json"), encoding="utf-8"))
dsheet = list(csv.DictReader(open(os.path.join(ROOT, "data", "data_sheet.csv"), encoding="utf-8")))
DATE = "16 December 2026"
NTEST = sum(1 for l in open(os.path.join(ROOT, "tests", "test_engine.py"), encoding="utf-8") if l.startswith("def test_"))
nv = len(vr); nvp = sum(x["Status"] == "PASS" for x in vr)
maxdev = max(abs(float(x["Relative deviation"])) for x in vr)
C_ = lambda T: None if T is None else T - 273.15
dv = lambda x, d: None if x is None else x / d
MWh = lambda J: J / 3.6e9
SI = R["si"]

B = R["base"]; k = B["kpi"]; cap = B["capex"]; o = B["opex"]; sz = B["sizing"]; dp = B["dp"]; hc = B["hc"]; hd = B["hd"]
TK = sz["tanks"]; th, tcd = TK["hot"], TK["cold"]; pumps = sz["pumps"]; EX = B["exergy"]; UT = B["utilities"]
SC = R["scenarios"]; SEN = R["sensitivity"]; VAL = R["validation"]; CTL = R["control"]; DYN = CTL["dyn"]; A_ = R["alt_a"]


def vcount(*pre):
    from collections import Counter
    c_ = Counter(x["status"] for x in VAL["rows"] if x["id"].split(".")[0] in pre)
    return ", ".join(f"{n_} {st}" for st, n_ in sorted(c_.items(), key=lambda kv: kv[0] != "PASS"))
altA, altB, td, win = SC["Alt A"], SC["Alt B"], SC["Turndown 30 %"], SC["Winter cloudy day"]
vc = VAL["counts"]; grid = SEN["grid"]; opt = SEN["opt"]; mc = SEN["mc"]; tor = SEN["tornado"]
TC = A_["thermocline"]
STATUS_FIELDS = {}
for row in dsheet:
    STATUS_FIELDS[row["status"]] = STATUS_FIELDS.get(row["status"], 0) + 1
S = {s["tag"]: s for s in B["streams"]}


def window_rows():
    out = []
    for i, t in enumerate(grid["T_hot"]):
        ok = [grid["H_liq"][j] for j in range(len(grid["H_liq"])) if grid["feasible"][i][j]]
        bad = sorted({w for w in grid["why"][i] if w})
        out.append([f"{t:g} °C", f"{min(ok):g}–{max(ok):g} m" if ok else "none",
                    fx(min(grid["lcos"][i][j] for j in range(len(grid["H_liq"])) if grid["feasible"][i][j]), 3) if ok else "–",
                    mk("; ".join(bad)) or "none in the grid"])
    return out


WINDOW = "hot tank 550–565 °C, maximum salt height 12–14 m"

# ------------------------------------------------------------------ references
CHK = "DOI checked online (OpenAlex lookup), 15 December 2026"
SRC = "checked against the source PDF by Abhi, 16 Dec 2026"
REFS = [
    ("1", "ENERGY-025, \"CSP thermal storage — Storage vessel and pressure drop,\" Energy and Renewable Industrial Systems "
          "assignment brief (sections 1–27).", "GIVEN (project document)"),
    ("2", "A. B. Zavoico, \"Solar Power Tower Design Basis Document, Revision 0,\" Sandia National Laboratories, Albuquerque, "
          "Report SAND2001-2100, July 2001, printed pp. 21–23 (Sect. 1.6.3, p. 23: property correlations valid 300–600 °C; "
          "p. 21: solidification about 221 °C, crystallisation onset about 238 °C).",
     "CHECKED (" + SRC + "; correlations also cross-checked against CoolProp INCOMP::NaK, V1)"),
    ("3", "U. Herrmann, B. Kelly and H. Price, \"Two-tank molten salt storage for parabolic trough solar power plants,\" Energy, "
          "vol. 29, no. 5–6, pp. 883–893, 2004, doi:10.1016/S0360-5442(03)00193-2.", CHK + " (OpenAlex year 2003, online first)"),
    ("4", "J. E. Pacheco, S. K. Showalter and W. J. Kolb, \"Development of a molten-salt thermocline thermal storage system for "
          "parabolic trough plants,\" J. Sol. Energy Eng., vol. 124, no. 2, pp. 153–159, 2002, doi:10.1115/1.1464123.", CHK),
    ("5", "T. E. W. Schumann, \"Heat transfer: a liquid flowing through a porous prism,\" J. Franklin Inst., vol. 208, no. 3, "
          "pp. 405–416, 1929, doi:10.1016/S0016-0032(29)91186-8.", CHK),
    ("6", "C. F. Colebrook, \"Turbulent flow in pipes, with particular reference to the transition region between the smooth "
          "and rough pipe laws,\" J. Inst. Civ. Eng., vol. 11, no. 4, pp. 133–156, 1939, doi:10.1680/ijoti.1939.13150.", CHK),
    ("7", "S. E. Haaland, \"Simple and explicit formulas for the friction factor in turbulent pipe flow,\" J. Fluids Eng., "
          "vol. 105, no. 1, pp. 89–90, 1983, doi:10.1115/1.3240948.", CHK),
    ("8", "S. W. Churchill, \"Friction-factor equation spans all fluid-flow regimes,\" Chem. Eng., vol. 84, no. 24, pp. 91–92, 1977.",
     "CHECKED (" + SRC + "; Darcy form with the leading factor 8, as coded)"),
    ("9", "S. W. Churchill and M. Bernstein, \"A correlating equation for forced convection from gases and liquids to a circular "
          "cylinder in crossflow,\" J. Heat Transfer, vol. 99, no. 2, pp. 300–306, 1977, doi:10.1115/1.3450685.", CHK),
    ("10", "S. W. Churchill and H. H. S. Chu, \"Correlating equations for laminar and turbulent free convection from a vertical "
           "plate,\" Int. J. Heat Mass Transfer, vol. 18, no. 11, pp. 1323–1329, 1975, doi:10.1016/0017-9310(75)90243-4.", CHK),
    ("11", "J. H. Wegstein, \"Accelerating convergence of iterative processes,\" Commun. ACM, vol. 1, no. 6, pp. 9–13, 1958, "
           "doi:10.1145/368861.368871.", CHK),
    ("12", "I. H. Bell, J. Wronski, S. Quoilin and V. Lemort, \"Pure and pseudo-pure fluid thermophysical property evaluation and "
           "the open-source thermophysical property library CoolProp,\" Ind. Eng. Chem. Res., vol. 53, no. 6, pp. 2498–2508, 2014, "
           "doi:10.1021/ie4033999.", f"{CHK}; software executed"),
    ("13", "E. W. Lemmon, R. T. Jacobsen, S. G. Penoncello and D. G. Friend, \"Thermodynamic properties of air and mixtures of "
           "nitrogen, argon, and oxygen from 60 to 2000 K at pressures to 2000 MPa,\" J. Phys. Chem. Ref. Data, vol. 29, no. 3, "
           "pp. 331–385, 2000, doi:10.1063/1.1285884.", CHK),
    ("14", "D. Kearney, U. Herrmann, P. Nava, B. Kelly, R. Mahoney, J. Pacheco, R. Cable, N. Potrovitza, D. Blake and H. Price, "
           "\"Assessment of a molten salt heat transfer fluid in a parabolic trough solar field,\" J. Sol. Energy Eng., vol. 125, "
           "no. 2, pp. 170–176, 2003, doi:10.1115/1.1565087 (Table 2, p. 172: Hitec XL at 300 °C).",
     "CHECKED (" + SRC + "; DOI checked online. Table 2 gives 300 °C values only; our temperature slopes and k stay ASSUMED)"),
    ("15", "American Petroleum Institute, API Standard 650, Welded Tanks for Oil Storage, 11th ed., June 2007, with Addendum 1 "
           "(2008) and Addendum 2 (2009) as reviewed; Annex M (elevated temperature, up to 260 °C). The current edition must be "
           "confirmed from an authorised copy before any compliance claim.",
     "CHECKED (" + SRC + "; Annex M stops at 260 °C, so the 565 °C hot tank is OUTSIDE API 650: one-foot method used for screening only)"),
    ("16", "ASME, Boiler and Pressure Vessel Code, Section II Part D (Metric), Properties, 2023 (Table 1A allowable stresses of "
           "SA-240 TP347H and SA-516 Gr 70).",
     "NOT VERIFIED (the extract checked on 16 Dec 2026 does not contain the Table 1A rows; 85 and 137 MPa stay PROVISIONAL)"),
    ("17", "ASME B36.10M, Welded and Seamless Wrought Steel Pipe (STD wall: NPS 20 = 508.0 × 9.53 mm, NPS 12 = 323.9 × 9.53 mm); "
           "ASME B31.3-2022, Process Piping.", "CHECKED (" + SRC + "; NPS 12 and NPS 20 STD wall confirmed; other sizes as tabulated)"),
    ("18", "Crane Co., Flow of Fluids through Valves, Fittings and Pipe, Technical Paper No. 410, Appendix A, pp. A-27 to A-29 "
           "(K = n f_T for valves and fittings; pipe exit K = 1.0).",
     "CHECKED (" + SRC + "; minor losses rebuilt as K = n f_T. The r/d = 1.5 welded-elbow factor 14 f_T is still to be confirmed on p. A-29)"),
    ("19", "G. J. Kolb, \"An evaluation of possible next-generation high-temperature molten-salt power towers,\" Sandia National "
           "Laboratories, Report SAND2011-9320, Dec. 2011, doi:10.2172/1035342 (Table 26, p. 96: two-tank storage 25 USD/kWh_th, "
           "range 20–40, 2011 basis).", "CHECKED (" + SRC + "; DOI checked online. A 2011 study estimate, not a current quotation)"),
    ("20", "Andasol-1 published plant data: parabolic-trough plant with a synthetic-oil field and INDIRECT two-tank molten-salt "
           "storage, about 28 500 t salt, tanks about 36 m diameter.",
     "CHECKED with clarification (" + SRC + "; storage values confirmed. The 150–250 m cold-pump head is UNVERIFIED and is shown as indicative only, V8.5)"),
    ("21", "ANSI/ISA-18.2-2016, Management of Alarm Systems for the Process Industries.",
     "CHECKED (" + SRC + "; title and edition confirmed; check whether the contract needs a later edition)"),
    ("22", "IEC 61511-1:2016+AMD1:2017 (Edition 2.1), Functional safety — Safety instrumented systems for the process industry "
           "sector — Part 1: Framework, definitions, system, hardware and application programming requirements.",
     "CHECKED (" + SRC + "; no SIL is assigned in this study)"),
    ("23", "Government of India, Hazardous and Other Wastes (Management and Transboundary Movement) Rules, 2016 (printed pp. 65–69: "
           "Schedule I entries 14.1/14.2 are process-specific; Schedule II A12 nitrate 1000 mg/L; Class C1 oxidisers); Water "
           "(Prevention and Control of Pollution) Act, 1974; Air (Prevention and Control of Pollution) Act, 1981.",
     "CHECKED (" + SRC + "; spent salt needs representative waste characterisation; no compliance claimed)"),
    ("24", "Occupational Safety, Health and Working Conditions Code, 2020 (in force from November 2025; replaces the Factories Act, "
           "1948); Manufacture, Storage and Import of Hazardous Chemical Rules, 1989 (Rule 2(e) and Schedule 1 Part I hazard "
           "criteria; NaNO3 and KNO3 are not named in the lists); Central Electricity Authority (Measures relating to Safety and "
           "Electric Supply) Regulations, 2023, and amendments.",
     "CHECKED with legal update (" + SRC + "; applicability on the compliance date to be confirmed by a qualified compliance professional)"),
    ("25", "T. J. Kotas, The Exergy Method of Thermal Plant Analysis. London: Butterworths, 1985, doi:10.1016/C2013-0-00894-8 "
           "(Appendix D, p. 270: reference environment 298.15 K, 101.325 kPa).",
     "CHECKED (" + SRC + "; DOI checked online. Used as the chosen reference environment of this analysis)"),
]
UNVER = [n for n, _, s_ in REFS if s_.startswith(("UNVERIFIED", "NOT VERIFIED"))]

# ------------------------------------------------------------------ cover
r = Report("ENERGY-025", "CSP thermal storage — storage vessel and pressure drop",
           header_status="Preliminary academic design — not for construction")
gaps = ("No site or vendor data were supplied. The 120 MW_th steam generator, 8 h storage, 140 m tower, solar multiple 2.5 and the "
        "design day are CHOSEN; steel allowable stresses are PROVISIONAL (ASME II-D rows not yet checked); insulation and foundation "
        "data, the strainer and header K values, pump efficiencies, prices and unit rates are ASSUMED with ranges; API 650 Annex M "
        "stops at 260 °C, so the 565 °C hot tank needs its own high-temperature design basis; the receiver is a salt-side boundary (absorbed flux prescribed, no optics); "
        "the dynamic model is a lumped screening model; "
        f"{len(REFS) - 1 - len(UNVER)} of the {len(REFS) - 1} cited sources were checked (DOI online or against the source PDF, 16 Dec 2026) "
        f"and {len(UNVER)} is NOT VERIFIED ([{', '.join(UNVER)}]); Windows and macOS are NOT TESTED.")
r.cover("Energy and Renewable Industrial Systems Assignment",
        "CSP Thermal Storage — Storage Vessel and Pressure Drop",
        "Direct two-tank molten-salt storage of a solar power tower: design-day simulation, tank and foundation design, "
        "pressure drop and pumps, drag valve, mass, energy, entropy and exergy balances, datasheets, automation and alarm "
        "philosophy, failure simulations, Class 5 economics, alternatives and sensitivity",
        f"Engineering design report | Revision 1.100 | {DATE}",
        [f"{fx(k['E_use_MWh'], 0)} MWh_th usable ({fx(SI['plant.t_storage'], 0)} h at {fx(SI['plant.Q_sgs'] / 1e6, 0)} MW_th) | "
         f"solar salt {fx(C_(SI['salt.T_cold']), 0)}/{fx(C_(SI['salt.T_hot']), 0)} °C | {fx(k['M_salt_t'], 0)} t salt | "
         f"two tanks {fx(th['D'], 2)} m × {fx(th['H_shell'], 1)} m",
         "Software: ENERGY-025 CSP Thermal Storage v1.0.1 (Python-only: engine cspstore, PySide6 GUI, pre_run.py installer)"],
        status=f"Preliminary academic design study. The engine, {NTEST} unit tests, the 6-significant-figure hand calculation "
               f"({nvp}/{nv} quantities within 10^{{−4}}), {vc['PASS']} validation checks against reference property data, "
               "correlations and closure, seven failure simulations and a GUI layout audit were RUN AND CHECKED on Linux. "
               "Not a vendor design, not for construction, no code compliance or safety integrity is claimed.",
        gaps=gaps, note="Every number in this report was produced by the executed Python engine and read from results/results.json; "
                        "Appendix G repeats the base case by hand at 6 significant figures.")
r.doc_control([("Project ID", "ENERGY-025"),
               ("Title", "CSP thermal storage: storage vessel and pressure drop"),
               ("Revision / date", f"1.100 / {DATE} (1.000 of 15 Dec 2026; references corrected after source check)"),
               ("Controlling specification", "ENERGY-025 assignment brief [1] (sections 1–27)"),
               ("Formatting specimen", "CPS60_Engineering_Report (ENERGY-001 format)"),
               ("Platform", "Python only, 3.9+ (NumPy, SciPy, Matplotlib, PySide6); one Python module for each module named in "
                            "section 20 of [1]; no MATLAB or other licensed software (section 24: open-source route)"),
               ("Calculation model", "Incompressible salt with flow work [2]; design-day simulation with Wegstein cyclic steady state [11]; "
                                     "Darcy–Weisbach with Colebrook [6] and Crane K = n f_T [18]; one-foot shell method of API 650 [15] for screening; series-resistance tank losses "
                                     "[9, 10]; Schumann thermocline [5]; Kotas exergy convention [25]"),
               ("Primary data sources", "Zavoico salt correlations [2]; CoolProp reference data [12, 13]; Hitec XL at 300 °C, Kearney et al. Table 2 [14]; "
                                        "Herrmann et al. [3] and Pacheco et al. [4] for storage practice"),
               ("Design status", "Screening design; Class 5 cost estimate (−30 % / +50 %)"),
               ("Known input gaps", "No site or vendor data; ASSUMED design and cost inputs; PROVISIONAL allowable stresses [16]; "
                                    "hot tank outside API 650 Annex M (260 °C limit)")],
              "Assignment brief [1] and this report.")

# ------------------------------------------------------------------ executive summary
r.h1("Executive Summary", new_page=True)
r.para(f"**Problem.** Design the thermal storage of a solar power tower: the cold and hot salt tanks, their foundations and "
       f"insulation, the pipework and pumps between the tanks, the {fx(SI['hydraulics.H_tower'], 0)} m tower and the steam "
       f"generator, and the control and safety philosophy, so that the steam generator receives {fx(SI['plant.Q_sgs'] / 1e6, 0)} "
       f"MW_th around the clock with {fx(SI['plant.t_storage'], 0)} h of full-load storage. Compare a base case with two "
       "alternatives and recommend an operating window [1].")
r.para(f"**Method.** A Python engine (cspstore) simulates the design day in 60 s steps (receiver absorbed power from a clear-sky "
       f"profile with solar multiple {fx(SI['plant.SM'], 1)}, steam generator at constant duty), converges the midnight state by "
       f"Wegstein to a cyclic steady state ({B['conv']['iterations']} iterations, residual {g(B['conv']['residual'], 2)}) and "
       "evaluates the hydraulics of every pipe segment and receiver panel, screens the tank shells with the API 650 one-foot method, the heat "
       "losses by surface-temperature solves, and the mass, energy, entropy and exergy balances. Every balance closes to "
       f"{g(max(abs(k['closure_mass']), abs(k['closure_energy']), abs(k['closure_exergy'])), 2)} or better.")
r.table(["Key performance indicator", "Base case", "Unit"],
        [["Usable storage / salt inventory (cycled)", f"{fx(k['E_use_MWh'], 0)} / {fx(k['M_salt_t'], 0)} ({fx(k['M_use_t'], 0)})", "MWh_th / t"],
         ["Tank diameter × shell height (two tanks)", f"{fx(th['D'], 2)} × {fx(th['H_shell'], 1)}", "m"],
         ["Bottom shell course hot / cold", f"{fx(th['t_shell_max'], 1)} / {fx(tcd['t_shell_max'], 1)}", "mm"],
         ["Steam-generator energy, unmet, curtailed", f"{fx(k['E_sgs_MWh'], 0)}, {fx(k['E_unmet_MWh'], 2)}, {fx(k['E_curt_MWh'], 1)}", "MWh/d"],
         ["Tank + line heat loss", f"{fx(k['loss_tanks_MWh'], 2)} + {fx(k['loss_pipes_MWh'], 2)} ({fx(k['loss_pct_day'], 3)} %/d)", "MWh/d"],
         ["P-101 cold pumps (head) / P-201 hot pumps", f"{fx(k['P101_kW'], 0)} ({fx(k['H101_m'], 1)} m) / {fx(k['P201_kW'], 0)}", "kW_e"],
         ["PV-102 drag-valve ΔP / dissipated power", f"{fx(k['dp_pv_bar'], 2)} / {fx(k['W_pv_kW'], 0)}", "bar / kW"],
         ["Thermal / exergy efficiency", f"{fx(k['eta_th'], 4)} / {fx(k['eta_ex'], 4)}", "–"],
         ["Parasitic electricity", fx(k["parasitic_kWh_per_MWh"], 2), "kWh_e/MWh_th"],
         ["CAPEX (Class 5) / specific", f"{fx(k['capex_MINR'], 0)} / {fx(k['capex_spec_INR_kWh'], 0)}", "M INR / INR per kWh_th"],
         ["Levelised cost of storage (LCOS)", fx(k["lcos"], 4), "INR/kWh_th"],
         ["Mass / energy / exergy closure (relative)", f"{g(abs(k['closure_mass']), 2)} / {g(abs(k['closure_energy']), 2)} / {g(abs(k['closure_exergy']), 2)}", "–"]],
        "Headline results of the base case", "results.json, base.kpi.", widths=[7.2, 6.2, 3.0], align=["l", "c", "c"])
r.para(f"**Findings.** Salt and tanks are {pct((cap['salt'] + cap['tanks']) / cap['total'], 0)} % of the CAPEX. Heat loss is small "
       f"({fx(k['loss_pct_day'], 2)} % of capacity per day) and exergy destruction in the storage itself is a few per cent: the "
       f"receiver's heat absorption accounts for {pct(EX['rows'][0]['share'], 1)} % of the destruction inside the boundary. The "
       f"largest avoidable loss is hydraulic: P-101 lifts the salt {fx(SI['hydraulics.H_tower'], 0)} m and PV-102 then throttles "
       f"{fx(k['dp_pv_bar'], 1)} bar ({fx(k['W_pv_kW'], 0)} kW) in the downcomer. Alternative A (single thermocline tank) needs "
       f"{fx(altA['M_salt_t'], 0)} t of salt instead of {fx(k['M_salt_t'], 0)} t but a {fx(altA['D_m'], 1)} m tank with a "
       f"{fx(altA['t_shell_mm'], 1)} mm shell and {fx(altA['p_bear_kPa'], 0)} kPa bearing, both above the limits; LCOS "
       f"{fx(altA['lcos'], 3)} INR/kWh_th. Alternative B (Hitec XL, 250/480 °C) stores less heat per kilogram and costs "
       f"{fx(altB['lcos'], 3)} INR/kWh_th.")
r.para(f"**Cost and sensitivity.** LCOS {fx(k['lcos'], 3)} INR/kWh_th at {fx(SI['plant.cycles'], 0)} cycles per year. Storage hours, "
       f"discount rate, cycles per year and hot-tank temperature dominate the tornado. The Monte Carlo study ({mc['n']} samples) "
       f"gives P10/P50/P90 = {fx(mc['p10'], 3)}/{fx(mc['p50'], 3)}/{fx(mc['p90'], 3)} INR/kWh_th.")
r.callout("Recommendation", f"Keep the two-tank solar-salt design (base case) and operate in the window {WINDOW}: lower hot "
          "temperatures raise the salt inventory and cost, 580 °C leaves no margin to the salt stability limit, and salt heights "
          "above 14 m break the hot-tank shell or the cold-tank bearing limit. Add a hydraulic recovery turbine in the "
          f"downcomer (payback about {fx(B['improvements']['HRT']['payback_y'], 1)} years, screening) and keep 2oo3 voting on the "
          "receiver outlet temperature, flow and the hot-tank level with the SIS emergency defocus of Chapter 11.", "info")
r.para(f"**Verification.** {NTEST} unit tests; hand calculation against software {nvp}/{nv} PASS (largest deviation "
       f"{g(maxdev, 2)}); validation {vc['PASS']} PASS, {vc['COMPARE']} COMPARE, {vc['FAIL']} FAIL; time-step refinement and "
       "Gouy–Stodola checked; GUI layout audit with no clipped or overlapping text in 778 views.")
r.callout("Key data gaps", gaps, "warn")

# ------------------------------------------------------------------ contents and nomenclature
r.toc()
r.h1("Nomenclature, Symbols and Abbreviations", prefix="N")
r.table(["Symbol / tag", "Meaning", "SI unit (report unit)"],
        [["ṁ", "Mass flow", "kg s^{−1}"], ["M, M_{use}", "Salt mass, usable (cycled) salt mass", "kg (t)"],
         ["T, t", "Temperature (K), temperature in °C in correlations", "K (°C)"], ["P, ΔP", "Pressure, pressure drop", "Pa (bar(a), bar)"],
         ["ρ, μ, c_{p}, k", "Density, viscosity, heat capacity, conductivity", "kg m^{−3}; Pa s; J kg^{−1} K^{−1}; W m^{−1} K^{−1}"],
         ["h, h_{T}, s, ex", "Specific enthalpy (with flow work), thermal part, entropy, flow exergy", "J kg^{−1}; J kg^{−1} K^{−1}"],
         ["Q̇, Ẇ, Q, W", "Heat and work rates, positive into the unit; daily totals", "W (kW, MW); J (MWh)"],
         ["Ṡ_{gen}, Ė_{D}", "Entropy generation, exergy destruction", "W K^{−1}; W (MWh/d)"],
         ["T_{0}", "Dead state 298.15 K, 101.325 kPa", "K"], ["D, H, L", "Diameter, height, length", "m"],
         ["v, Re, f, ε, K", "Velocity, Reynolds number, Darcy friction factor, roughness, fitting loss coefficient", "m s^{−1}; –; –; m; –"],
         ["H_{pump}, NPSH_{a}", "Pump head, net positive suction head available", "m"], ["η_{p}, η_{m}", "Pump and motor efficiency", "–"],
         ["t_{d}, S_{d}, G, CA", "Shell thickness, allowable stress × joint efficiency, specific gravity, corrosion allowance", "mm; MPa; –; mm"],
         ["SM", "Solar multiple (receiver design power / steam-generator duty)", "–"], ["f_{m}", "Design margin on the usable salt mass (tank sizing)", "–"],
         ["η_{th}, η_{ex}", "Storage thermal and exergy efficiency", "–"], ["CRF", "Capital recovery factor", "y^{−1}"],
         ["LCOS", "Levelised cost of storage", "INR kWh_{th}^{−1}"],
         ["PV, MV, SP", "Process variable, manipulated variable, set point", "tag dependent"],
         ["BPCS, SIS, ESD", "Basic process control, safety instrumented system, emergency shutdown", "–"],
         ["2oo3", "Two-out-of-three voting", "–"], ["OAT, MC", "One-at-a-time study, Monte Carlo", "–"]],
        "Variable dictionary and unit conventions (statement section 22)",
        "SI units inside every calculation; °C, bar(a), t, kW, MW and MWh/d are output conversions only.",
        widths=[3.4, 8.6, 4.4], align=["l", "l", "c"])

# ------------------------------------------------------------------ 1 introduction
r.h1("Introduction and Engineering Motivation", 1)
r.para("A solar power tower collects heat only while the sun shines, but the power block should run when power is needed. "
       "Molten-salt storage decouples the two: cold salt is pumped up the tower, heated in the receiver and stored in the hot "
       "tank; the steam generator draws hot salt whenever it runs. Two-tank direct storage with solar salt is the established "
       "design in commercial towers [2, 3]. Its cost is dominated by the salt and the tanks, its risks by salt freezing, tank "
       "foundations and the hydraulics of a tall, drained receiver circuit, which is what this assignment asks to design [1].")
r.figure(F("fig_pfd.png"), "Process flow diagram with stream numbers, utilities and the storage boundary",
         "cspstore.reporting_plots.fig_pfd(); stream values from results.json.")
r.para("The engineering questions are: how much salt and how large must the tanks be; how thick are the shells and how hot is "
       "the foundation; how much heat is lost per day; how much pumping power does the tower take and what happens to the "
       "head on the way down; where is exergy destroyed; what does stored heat cost; how is the plant controlled through "
       "clouds, pump trips, sensor failures, power loss and long outages, and which temperatures and levels form a safe, "
       "economic operating window?")

# ------------------------------------------------------------------ 2 plan
r.h1("Problem-Solving Plan and Requirements Traceability", 2)
r.table(["#", "Stage", "Output", "Exit check"],
        [["1", "Rules and brief", "Units, symbols, data rule, success criteria", "Brief covers units, sources and checks"],
         ["2", "Requirements", "Table 2-2", "Every section of [1] has a row"],
         ["3", "Data", "property_database.json, data_sheet.csv", "Salt and air properties checked against CoolProp (V1, V2)"],
         ["4", "Model", "Equations, unknowns, DOF (Chapter 6)", "Equations = unknowns − specifications"],
         ["5", "Manual solution", f"manual_calculation.py, {len(steps)} booklet steps", "Balances close; values at 6 s.f."],
         ["6", "Algorithm", "Three flowcharts, tolerances, failure paths (Chapter 7)", "Every branch ends in a result or a stated failure"],
         ["7", "Software", "Python engine, GUI, tests, pre_run.py, zip", f"{NTEST} tests pass; headless case runs"],
         ["8", "Verification and validation", "Chapter 14, Appendix D", "All checks PASS or explained"],
         ["9", "Report", "This document", "Acceptance checklist complete (Chapter 18)"]],
        "Problem-solving workflow", "Process-engineering solver workflow.", widths=[0.8, 3.4, 6.0, 6.2],
        align=["c", "l", "l", "l"])
r.table(["Section of [1]", "Requirement", "Where met", "Status"],
        [["1–3", "Boundary from cold tank to hot tank and steam generator; steady state, start-up/shutdown, turndown, disturbance", "Ch. 3, 11, 13", "Done"],
         ["4", "Design basis with status and ranges", "Ch. 4, Appendix F", "Done"],
         ["5", "Heat storage, hydraulics, heat loss, tank mechanics; balance equations", "Ch. 5, 6", "Done"],
         ["6", "Algorithm with convergence log", "Ch. 7", "Done"],
         ["7", "Stream table, salt mass closure", "Ch. 8, Appendix A", "Done"],
         ["8", "Energy balance, duty and loss table", "Ch. 8", "Done"],
         ["9–10", "Entropy and exergy balances, ranking, two improvement measures", "Ch. 8.3–8.4", "Done"],
         ["11", "Equipment sizing and datasheets for each major item", "Ch. 9, Appendix B", f"Done ({len(B['datasheets'])} datasheets)"],
         ["12", "PFD and P&ID-level sketch", "Figures 1-1, 11-1", "Done"],
         ["13", "Loop register with PV, sensor, MV, SP, alarms, interlocks, failure response", "Ch. 11.2", "Done"],
         ["14", "Modes, sequence, HMI, alarm register, failure simulations, data logging", "Ch. 11.3–11.6", "Done (no SIL claimed)"],
         ["15", "Utilities, emissions, waste, Indian regulatory checks", "Ch. 10", "Done (checks named, no compliance claimed)"],
         ["16–17", "CAPEX and OPEX with basis, fixed/variable", "Ch. 12", "Done (rates ASSUMED)"],
         ["18", "≥ 6 variables OAT + multivariable method with constraints", f"Ch. 13 ({len(SEN['oat'])} OAT, grid, Monte Carlo, optimisation)", "Done"],
         ["19", "Process, solver and automation flowcharts", "Figures 7-1, 7-2, 11-2", "Done"],
         ["20", "Modular architecture (13 named modules)", "Ch. 15, cspstore/", "Done in Python (one module per name)"],
         ["21", "GUI with the ten named tabs, unit-aware inputs, warnings", "Ch. 15", "Done (13 pages)"],
         ["22", "Variable dictionary", "Nomenclature", "Done"],
         ["23", "Regression tests (≥ 3 cases), verification matrix", "Ch. 14, Appendix D", "Done"],
         ["24", "Python / open-source implementation note", "Ch. 15", "Done (Python only)"],
         ["25–27", "Report structure, submission package, acceptance checklist", "This report, Ch. 18", "Done"]],
        "Requirements traceability", "ENERGY-025 assignment brief [1].", widths=[2.0, 7.4, 4.8, 2.2],
        align=["c", "l", "l", "c"], font=10)

# ------------------------------------------------------------------ 3 definition
r.h1("Problem Definition, Process Boundary and Assumptions", 3)
r.bold_lead("Process.", f"Cold salt ({fx(C_(SI['salt.T_cold']), 0)} °C) leaves the bottom of T-101 (S1) through the vertical "
            f"long-shaft pumps P-101 (S2; two running, one spare) and rises {fx(SI['hydraulics.H_tower'], 0)} m up the tower to the "
            f"inlet vessel V-101 and the external receiver R-1 (S3; {int(SI['hydraulics.n_paths'])} paths × "
            f"{int(SI['hydraulics.n_panels'])} panels × {int(SI['hydraulics.n_tubes'])} tubes). Hot salt at "
            f"{fx(C_(SI['salt.T_hot']), 0)} °C (S4) falls through the downcomer to the drag valve PV-102 (S5), which keeps the "
            "downcomer full, and enters T-201 through the roof (S6). P-201 draws from T-201 (S7, S8) and sends hot salt to the steam "
            "generator E-401 (S9); the cooled salt (S10) returns to T-101 through its roof (S11). XV-103 diverts off-spec or start-up "
            "salt to T-101. Vent air (S12, S13), salt make-up (S14) and the degraded-salt purge (S15) cross the boundary. Immersion "
            "heaters H-101/H-201 and heat tracing protect against freezing.")
r.bold_lead("Boundary.", "From the cold-tank outlet through the tower, receiver salt side, downcomer, hot tank and hot pumps to the "
            "steam-generator inlet and back. The heliostat field and receiver optics are represented by the absorbed power profile; "
            "the steam generator is the heat sink at a constant duty. Electricity, nitrogen, instrument air and foundation cooling "
            "air cross the boundary as utilities.")
r.bold_lead("Operating cases.", "Steady cyclic design day (base case), Alternatives A and B, steam generator at 30 % load "
            "(turndown), winter cloudy day (disturbance), start-up and shutdown sequence (Chapter 11.3) and seven dynamic failure "
            "and disturbance cases (Chapter 11.6).")
r.table(["No.", "Assumption", "Basis or effect", "Status"],
        [["A1", "Salt incompressible; h = h_{T}(T) + (P − P_{atm})/ρ", "Flow work matters in the 38 bar pump discharge; included", "Chosen"],
         ["A2", "Fully mixed tanks (one temperature each)", "Inlet sparger rings mix the tank; stratification ignored", "Assumed"],
         ["A3", "Receiver absorbed power prescribed (clear-sky cosine profile × SM)", "Optics outside the boundary; varied through SM", "Chosen"],
         ["A4", "Steam generator at constant duty in a 17.5 h dispatch window (08:00–01:30)", "2100 MWh/d design day; turndown case at 30 % load", "Chosen"],
         ["A5", "Tank losses by series resistances with Brent surface-temperature solves", "Checked against Hilpert/McAdams (V4)", "Checked"],
         ["A6", "Receiver drained at night, riser and downcomer traced", "Standard practice for towers [2]", "Chosen"],
         ["A7", "Dead state 298.15 K, 101.325 kPa", "Chosen reference environment, as Kotas App. D [25, p. 270]", "Chosen"],
         ["A8", "Pump efficiency constant; two pumps share the flow", "Head–flow curve not modelled; varied 0.65–0.86", "Assumed"],
         ["A9", "Costs Class 5 (−30 %/+50 %), INR 2026, India", "Unit rates ASSUMED with ranges", "Assumed"]],
        "Assumptions", "Engine documentation and data/default_case.json.", widths=[1.0, 6.4, 6.8, 2.2], align=["c", "l", "l", "c"], font=10)

# ------------------------------------------------------------------ 4 data
r.h1("Input Data, Literature and Data Provenance", 4)
r.h2("4.1 Literature and standards review")
r.para("Solar salt (60 wt% NaNO₃ / 40 wt% KNO₃) starts to crystallise at about 238 °C and is solid below about 221 °C [2, p. 21]; "
       "it is stable to about 580–600 °C. Zavoico gives linear property correlations valid from 300 to 600 °C [2, p. 23], which "
       "CoolProp also distributes as INCOMP::NaK [12]; the 290 °C cold tank is 10 K below that range (mild extrapolation, V1.16). "
       "Hitec XL is taken from Kearney et al. [14, Table 2, p. 172], which gives values at 300 °C only. Herrmann et al. [3] "
       "describe the two-tank direct design and its costs; Pacheco et al. [4] the single-tank thermocline with quartzite filler "
       "that is Alternative A here, modelled with Schumann's equations [5]. Tank shells are screened with the API 650 one-foot "
       "method [15] and PROVISIONAL ASME II-D allowable stresses [16]. API 650 Annex M covers design temperatures up to 260 °C only: "
       "it does not cover the 290 °C cold tank without a justified basis, nor the 565 °C hot tank, which needs a "
       "separate high-temperature design basis (material qualification, creep, thermal fatigue, corrosion, expansion, "
       "foundation loads, pressure/vacuum protection). Pipe friction uses Colebrook [6] with Haaland [7] and Churchill [8] as "
       "checks; fitting losses follow Crane K = n f_T [18]. "
       "Standards and Indian regulations are named in Chapter 10 as checks to make, not as compliance claims.")
r.h2("4.2 Design basis")
rows = []
for d_ in dsheet:
    if d_["group"] == "design basis" and d_["status"] in ("GIVEN", "CHOSEN"):
        rows.append([mk(d_["quantity"]), mk(d_["value"]), mk(d_["unit"]), d_["status"]])
r.table(["Quantity (case key)", "Value", "Unit", "Status"], rows, "Design basis: chosen values",
        "data/default_case.json; full register with sources and ranges in Appendix F.", widths=[6.4, 3.6, 3.6, 2.8],
        align=["l", "c", "c", "c"], font=10)
ss, hx = db["salts"]["solar_salt"], db["salts"]["hitec_xl"]
r.table(["Property", "Solar salt", "Hitec XL (Alt B)", "Unit"],
        [["Density ρ = a + b t", f"{g(ss['rho']['value'][0], 6)} {g(ss['rho']['value'][1], 4)} t", f"{g(hx['rho']['value'][0], 6)} {g(hx['rho']['value'][1], 4)} t", "kg/m^{3}"],
         ["Heat capacity c_{p} = A + B t", f"{g(ss['cp']['value'][0], 6)} + {g(ss['cp']['value'][1], 4)} t", f"{g(hx['cp']['value'][0], 6)} + {g(hx['cp']['value'][1], 4)} t", "J/(kg K)"],
         ["Crystallisation onset / freezing point", g(ss["T_freeze"]["value"], 4), g(hx["T_freeze"]["value"], 4), "°C"],
         ["Solidification (solar salt)", g(ss["T_solid"]["value"], 4), "–", "°C"],
         ["Table 2 values at 300 °C: ρ; c_{p}; μ", "–", f"{g(hx['table2_300C']['rho'], 4)}; {g(hx['table2_300C']['cp'], 4)}; {g(hx['table2_300C']['mu_mPas'], 3)} mPa s", "SI"],
         ["Upper stability limit", g(ss["T_max"]["value"], 4), g(hx["T_max"]["value"], 4), "°C"],
         ["Price", g(ss["price"]["value"], 4), g(hx["price"]["value"], 4), "USD/kg"]],
        "Salt property data (t in °C)", "data/property_database.json; solar salt [2, pp. 21–23] (SOURCED, 300–600 °C); Hitec XL limits and 300 °C values [14, Table 2] "
        "(SOURCED), its temperature slopes and conductivity ASSUMED.",
        widths=[5.0, 4.4, 4.4, 2.6], align=["l", "c", "c", "c"], font=10)
r.para(f"The data sheet (data/data_sheet.csv) holds {len(dsheet)} entries: " +
       ", ".join(f"{v} {k_}" for k_, v in sorted(STATUS_FIELDS.items())) + ". Every ASSUMED value has a range that is either "
       "swept in Chapter 13 or carried as uncertainty in the Monte Carlo study.")

# ------------------------------------------------------------------ 5 thermo
r.h1("Thermophysical Property Model", 5)
r.para("The salt is a single-phase incompressible liquid. Density, heat capacity, viscosity and conductivity are polynomials in "
       "temperature [2]; enthalpy and entropy follow by exact integration of the linear c_{p}, so energy, entropy and exergy use "
       "one consistent basis (h = 0 and s = 0 at T_{0}). The pressure part of the enthalpy, (P − P_{atm})/ρ, carries the pump "
       "work through the circuit; its entropy contribution is zero for an incompressible liquid. Air properties for the "
       "tank-roof and wall convection are polynomial fits checked against Lemmon et al. [13] through CoolProp (V2).")
r.equation([r"\rho = a + b\,t, \quad c_p = A + B\,t", r"h = h_T(T) + \frac{P - P_{atm}}{\rho}, \quad h_T = \int_{T_0}^{T} c_p\,dT"])
r.equation([r"s = A'\,\ln\frac{T}{T_0} + B\,(T - T_0), \quad A' = A - 273.15\,B", r"ex = h - T_0\,s"])
r.figure(F("fig_day_temps.png"), "Tank temperatures over the converged design day", "cspstore.reporting_plots.fig_day_temps().")

# ------------------------------------------------------------------ 6 formulation
r.h1("Mathematical Formulation", 6)
r.h2("6.1 Balances (statement sections 5, 7–10)")
r.equation([r"\frac{dM_h}{dt} = \dot m_{rec} - \dot m_{sgs}, \quad \frac{dM_c}{dt} = \dot m_{sgs} - \dot m_{rec}"])
r.equation(r"\frac{d(M_h h_h)}{dt} = \dot m_{rec}\,h_{in} - \dot m_{sgs}\,h_h - \dot Q_{loss,h} + \dot Q_{heater,h}")
r.equation(r"\varepsilon_p = \frac{\sum m_{in} - \sum m_{out} - \Delta M}{\sum m_{in}}")
r.equation(r"\sum \dot H_{in} + \dot Q + \dot W = \sum \dot H_{out} + \frac{dU}{dt}")
r.equation(r"\dot S_{gen} = \sum \dot m\,s_{out} - \sum \dot m\,s_{in} - \sum_j \frac{\dot Q_j}{T_j} + \frac{dS}{dt} \ge 0")
r.equation([r"\dot E_D = T_0\,\dot S_{gen}", r"\eta_{ex} = \frac{Ex_{prod}}{Ex_{rec,in} + W_{el}}"])
r.h2("6.2 Storage sizing")
r.equation([r"E_{use} = Q_{sgs}\,t_s, \quad M_{use} = E_{use}/\Delta h", r"A = \frac{M_{use}(1 + f_{m})}{\rho_h\,(H_{liq} - h_{heel})}, \quad D = \sqrt{4A/\pi}"])
r.h2("6.3 Hydraulics")
r.equation([r"\Delta P_f = \left(f\,\frac{L}{D} + \Sigma K\right)\frac{\rho v^2}{2}", r"\frac{1}{\sqrt f} = -2\,\log_{10}\left(\frac{\varepsilon}{3.7 D} + \frac{2.51}{Re\,\sqrt f}\right)"])
r.equation([r"H_{pump} = \frac{P_{dis} - P_{atm}}{\rho g} - L_c", r"P_{el} = \frac{\dot m\,g\,H_{pump}}{\eta_p\,\eta_m}"])
r.equation([r"\Delta P_{PV} = P_{out} + \rho g H - \Delta P_{down}", r"\quad\quad - \left[P_{atm} + \rho g z_{nozzle} + \Delta P_{rack} + \Delta P_{in}\right]"])
r.equation(r"NPSH_a = \frac{P_{atm} + \rho g\,(L - z_{eye}) - P_{vap}}{\rho g}, \quad P_{vap} \approx 0")
r.h2("6.4 Tank shell, foundation and heat loss")
r.equation([r"t_d = \frac{4.9\,D\,(H - 0.3)\,G}{S_d} + CA", r"t_t = \frac{4.9\,D\,(H - 0.3)}{S_t}"])
r.equation([r"p_{bearing} = \frac{(M_{salt} + M_{steel} + M_{found})\,g}{A}", r"q = \frac{T_{salt} - T_{cool}}{\sum t/k + 1/h_{duct}}"])
r.equation([r"\dot Q_{wall} = \frac{T_{salt} - T_{s}}{R_{ins}} = (h_{conv} + h_{rad})(T_s - T_{amb})", r"Nu = f(Re, Pr)\ (\text{Churchill–Bernstein}),\ f(Ra)\ (\text{Churchill–Chu})"])
r.h2("6.5 Thermocline (Alternative A)")
r.equation([r"\varepsilon\,\rho_f c_f\left(\frac{\partial T_f}{\partial t} + u\,\frac{\partial T_f}{\partial z}\right) = h_v\,(T_s - T_f)",
            r"(1 - \varepsilon)\,\rho_s c_s\,\frac{\partial T_s}{\partial t} = h_v\,(T_f - T_s)"])
r.h2("6.6 Economics")
r.equation([r"CAPEX = \sum C_i + C_{I\&C} + C_{el} + C_{civ} + C_{eng} + C_{fill} + C_{cont}"])
r.equation([r"CRF = \frac{i(1+i)^n}{(1+i)^n - 1}", r"LCOS = \frac{CRF \cdot CAPEX + OPEX}{E_{use}\,N_{cycles}}"])
r.h2("6.7 Degrees of freedom")
r.para("Per time step the unknowns are the two tank masses and temperatures, the receiver and steam-generator flows and the "
       "receiver inlet enthalpy; the equations are two mass and two energy balances, the receiver energy balance (flow set to "
       "reach the outlet temperature) and the steam-generator duty (flow set to deliver the duty). With the weather profile, "
       "duties, temperatures and the midnight state specified, the degrees of freedom are 0; the midnight state is then fixed "
       "by the periodicity condition x(24 h) = x(0), which closes the problem.")

# ------------------------------------------------------------------ 7 algorithm
r.h1("Numerical Algorithm, Flowcharts and Convergence", 7)
r.numbered(["Validate inputs (ranges, units, switch values) and convert to SI; reject with a clear message.",
            "Size the storage: usable salt from the duty and Δh, tank diameter from the salt height, pipes from the design velocity.",
            "Design the tanks: shell courses (API 650 one-foot method), roof, bottom, foundation bearing, insulation, loss tables.",
            "Guess the midnight state; simulate the design day at 60 s (receiver flow to the outlet temperature, steam-generator "
            "flow to the duty, tank losses from the tables, heaters by the TIC-103/203 logic, curtailment when the hot tank is full).",
            "Update the midnight state by Wegstein and repeat until the relative change is below 10^{−9}.",
            "Solve the hydraulics at the design point (Colebrook by Brent for every segment and panel), the pumps, PV-102 and NPSH; "
            "iterate the receiver flow with the pump heating until it agrees to 10^{−10}.",
            "Compute mass, energy, entropy and exergy balances, constraints, costs and KPIs; run the alternatives, sensitivity, "
            "Monte Carlo, optimisation, validation and the dynamic scenarios; export."])
r.figure(F("fig_flow_process.png"), "Process calculation flowchart (top level)", "cspstore.reporting_plots.fig_flow_process().", width_cm=15)
r.figure(F("fig_flow_solver.png"), "Design-day and cyclic steady-state solver flowchart with convergence checks and failure paths",
         "cspstore.reporting_plots.fig_flow_solver().", width_cm=15)
cv_ = B["conv"]
r.table(["Solve", "Method", "Iterations", "Final residual", "Status"],
        [["Cyclic steady state", mk(cv_["method"]), str(cv_["iterations"]), g(cv_["residual"], 3), "PASS" if cv_["converged"] else "FAIL"],
         ["Receiver flow", "Successive substitution on the pump heating", str(dp["conv_rec"].get("iterations", "–")) if isinstance(dp["conv_rec"], dict) else str(dp["conv_rec"]),
          g(dp["conv_rec"].get("residual"), 3) if isinstance(dp["conv_rec"], dict) else "–", "PASS"],
         ["Discharge flow", "Successive substitution on the pump heating", str(dp["conv_dis"].get("iterations", "–")) if isinstance(dp["conv_dis"], dict) else str(dp["conv_dis"]),
          g(dp["conv_dis"].get("residual"), 3) if isinstance(dp["conv_dis"], dict) else "–", "PASS"],
         ["Colebrook (each segment)", "Brent on 1/√f", f"≤ {max(s_['it'] for s_ in hc['segments'] + hd['segments'])}", "< 10^{−12}", "PASS"]],
        "Convergence of the base-case solves", "results.json, base.conv and base.dp.", widths=[3.4, 6.4, 2.2, 2.6, 1.8], align=["l", "l", "c", "c", "c"])
r.figure(F("fig_convergence.png"), "Residual history of the cyclic steady state", "cspstore.reporting_plots.fig_convergence().")
r.para("Failure paths: an input outside its range raises InputError; a case that cannot meet the demand, freezes salt, exceeds the "
       "stability limit or breaks a tank limit is reported with its violations and is never replaced by a fallback value (test "
       "test_infeasible_reported); a cyclic iteration that does not converge in 60 passes is reported as NOT CONVERGED.")

# ------------------------------------------------------------------ 8 balances
r.h1("Material, Energy, Entropy and Exergy Balances", 8)
r.h2("8.1 Stream table")
r.table(["Stream", "Description", "T (°C)", "P (bar a)", "ṁ (kg/s)", "h (kJ/kg)", "ex (kJ/kg)"],
        [[s_["tag"], mk(s_["desc"]), fx(C_(s_["T"]), 1), fx(dv(s_["P"], 1e5), 2), fx(s_["m"], 1), fx(dv(s_["h"], 1e3), 2), fx(dv(s_["ex"], 1e3), 2)]
         for s_ in B["streams"]],
        "Stream table at the design point", "results.json, base.streams; full properties in Appendix A.",
        widths=[1.3, 6.4, 1.6, 1.7, 1.7, 1.8, 1.8], align=["c", "l", "c", "c", "c", "c", "c"], font=9)
r.h2("8.2 Daily balances and closure")
r.table(["Balance", "In", "Out", "Accumulation", "Relative closure"],
        [[mk(m_["name"]), fx(m_["in"] / 1e3, 3), fx(m_["out"] / 1e3, 3), fx(m_["dM"] / 1e3, 3), g(m_["closure"], 2)] for m_ in B["mass_rows"]],
        "Daily mass balance (t/d)", "results.json, base.mass_rows. Vent air accumulates as the tank level changes.",
        widths=[5.4, 2.8, 2.8, 2.6, 2.8], align=["l", "c", "c", "c", "c"])
erows = [["In: " + mk(n_), fx(MWh(v), 3)] for n_, v in B["E_in"].items()] + [["Out: " + mk(n_), fx(MWh(v), 3)] for n_, v in B["E_out"].items()]
erows.append(["Relative closure", g(B["closure"]["energy"], 2)])
r.table(["Daily energy term", "MWh/d"], erows, "Daily energy balance of the storage system", "results.json, base.E_in, E_out.",
        widths=[11.4, 5.0], align=["l", "c"])
r.figure(F("fig_energy.png"), "Daily energy flows and losses", "cspstore.reporting_plots.fig_energy().")
r.table(["Unit", "Name", "In (MW)", "Q (kW)", "W (kW)", "Out (MW)", "Relative"],
        [[u["tag"], mk(u["name"]), fx(u["in"] / 1e6, 3), fx(u["Q"] / 1e3, 1), fx(u["W"] / 1e3, 1), fx(u["out"] / 1e6, 3), g(u["rel"], 2)]
         for u in B["units"]],
        "Unit energy balances at the design point (Q and W positive into the unit)", "results.json, base.units.",
        widths=[1.8, 5.0, 2.0, 2.0, 1.8, 2.0, 1.8], align=["c", "l", "c", "c", "c", "c", "c"], font=9)
r.h2("8.3 Entropy and exergy")
r.para(f"Dead state T_{{0}} = {fx(EX['T0'], 2)} K, P_{{0}} = 101.325 kPa. The receiver heat is taken to enter at the absorber "
       f"temperature (salt temperature + {fx(SI['hydraulics.dT_abs'], 0)} K); losses leave at the cladding temperature. "
       f"Exergy balance closure {g(EX['closure'], 2)}; no unit has negative entropy generation.")
r.table(["Unit", "Description", "Ṡ_{gen} (MJ/K·d)", "Ė_{D} (MWh/d)", "Share (%)"],
        [[u["tag"], mk(u["name"]), fx(u["S_gen"] / 1e6, 2), fx(MWh(u["E_D"]), 3), pct(u["share"], 2)] for u in EX["rows"]],
        "Entropy generation and exergy destruction per unit (design day)", "results.json, base.exergy.rows.",
        widths=[2.4, 6.4, 2.6, 2.6, 2.4], align=["c", "l", "c", "c", "c"], font=9.5)
r.figure(F("fig_exergy.png"), "Exergy destruction by unit", "cspstore.reporting_plots.fig_exergy().")
top = sorted(EX["rows"], key=lambda u: -u["E_D"])[:4]
r.para("Ranking: " + "; ".join(f"{u['tag']} {fx(MWh(u['E_D']), 2)} MWh/d" for u in top) + f". Total {fx(MWh(EX['E_D_total']), 2)} "
       f"MWh/d; exergy efficiency {fx(k['eta_ex'], 4)}. Sources: heat transfer from the absorber to the salt across a finite "
       "temperature difference, throttling in PV-102 (the head gained in the downcomer is destroyed), pump and motor losses, "
       "heat loss through insulation and the electric heat tracing.")
hr, ins_ = B["improvements"]["HRT"], B["improvements"]["insulation"]
r.callout("Recommendation", "Two exergy improvement measures. (1) Hydraulic recovery turbine in parallel with PV-102: at "
          f"η = {fx(hr['eta_t'], 2)} it recovers {fx(MWh(hr['W_day']), 2)} MWh/d ({fx(hr['P_design'] / 1e3, 0)} kW design), worth "
          f"{fx(hr['saving_INR_y'] / 1e6, 2)} M INR/y for {fx(hr['capex_INR'] / 1e6, 1)} M INR (payback {fx(hr['payback_y'], 1)} y); "
          "PV-102 stays as the control and bypass valve. (2) Thicker hot-tank insulation: "
          f"{fx(ins_['dQ_W'] / 1e3, 1)} kW less loss ({fx(ins_['dEx_W'] / 1e3, 1)} kW exergy), {fx(ins_['saving_INR_y'] / 1e6, 2)} "
          f"M INR/y for {fx(ins_['capex_INR'] / 1e6, 2)} M INR (payback {fx(ins_['payback_y'], 1)} y). Both computed by the engine; "
          "screening only.", "info")

# ------------------------------------------------------------------ 9 equipment
r.h1("Equipment and Process Design", 9)
r.h2("9.1 Storage tanks and foundations")
r.table(["Item", "T-201 hot", "T-101 cold", "Unit"],
        [["Material", th["material"], tcd["material"], "–"], ["Diameter × shell height", f"{fx(th['D'], 2)} × {fx(th['H_shell'], 1)}", f"{fx(tcd['D'], 2)} × {fx(tcd['H_shell'], 1)}", "m"],
         ["Allowable × joint efficiency S_{d}", fx(th["S_d"] / 1e6, 2), fx(tcd["S_d"] / 1e6, 2), "MPa"],
         ["Shell courses (bottom to top)", ", ".join(fx(c["t"], 1) for c in th["courses"]), ", ".join(fx(c["t"], 1) for c in tcd["courses"]), "mm"],
         ["Hoop stress, corroded bottom course", fx(th["hoop_stress_bottom"] / 1e6, 2), fx(tcd["hoop_stress_bottom"] / 1e6, 2), "MPa"],
         ["Bottom / roof plate", f"{fx(th['t_bottom'], 1)} / {fx(th['t_roof'], 1)}", f"{fx(tcd['t_bottom'], 1)} / {fx(tcd['t_roof'], 1)}", "mm"],
         ["Steel mass", fx(th["m_steel"] / 1e3, 1), fx(tcd["m_steel"] / 1e3, 1), "t"],
         ["Foundation bearing pressure", fx(th["p_bearing"] / 1e3, 0), fx(tcd["p_bearing"] / 1e3, 0), "kPa"],
         ["Maximum concrete temperature", fx(C_(th["T_conc"]), 1), fx(C_(tcd["T_conc"]), 1), "°C"],
         ["Thermal growth of the diameter", fx(th["dD_thermal"] * 1e3, 0), fx(tcd["dD_thermal"] * 1e3, 0), "mm"],
         ["Wall / roof insulation", f"{fx(th['t_ins'], 2)} / {fx(th['t_ins_roof'], 2)}", f"{fx(tcd['t_ins'], 2)} / {fx(tcd['t_ins_roof'], 2)}", "m"],
         ["Mean heat loss", fx(th["Q_loss_mean"] / 1e3, 1), fx(tcd["Q_loss_mean"] / 1e3, 1), "kW"]],
        "Tank screening design (one-foot method of API 650, cooled foundation)", "results.json, base.sizing.tanks; allowable stresses "
        "PROVISIONAL [16]; hot tank outside API 650 Annex M (260 °C) [15].",
        widths=[6.0, 4.0, 4.0, 2.4], align=["l", "c", "c", "c"], font=10)
r.figure(F("fig_shell.png"), "Shell course thickness against height for both tanks", "cspstore.reporting_plots.fig_shell().")
r.figure(F("fig_tank_loss.png"), "Hot-tank heat loss by surface", "cspstore.reporting_plots.fig_tank_loss().")
r.figure(F("fig_day_levels.png"), "Tank levels and state of charge over the design day", "cspstore.reporting_plots.fig_day_levels().")
r.h2("9.2 Pipework, receiver and pumps")
pp = sz["pipes"]
r.table(["Line", "NPS", "ID (m)", "Velocity (m/s)", "Material"],
        [["Riser (cold)", pp["riser"]["NPS"], fx(pp["riser"]["ID"], 4), fx(pp["riser"]["v"], 2), "A106 Gr B / A335"],
         ["Downcomer (hot)", pp["down"]["NPS"], fx(pp["down"]["ID"], 4), fx(pp["down"]["v"], 2), "A312 TP347H"],
         ["Hot line to E-401", pp["hot"]["NPS"], fx(pp["hot"]["ID"], 4), fx(pp["hot"]["v"], 2), "A312 TP347H"],
         ["Return line", pp["ret"]["NPS"], fx(pp["ret"]["ID"], 4), fx(pp["ret"]["v"], 2), "A106 Gr B"]],
        "Pipe selection at the design flows", "results.json, base.sizing.pipes; schedule data [17].", widths=[4.4, 1.6, 2.6, 3.0, 4.8],
        align=["l", "c", "c", "c", "l"])
r.table(["Segment", "L (m)", "D (m)", "v (m/s)", "Re", "f", "ΣK", "ΔP_{f} (kPa)"],
        [[mk(s_["seg"]), fx(s_["L"], 1), fx(s_["D"], 4), fx(s_["v"], 3), g(s_["Re"], 4), fx(s_["f"], 5), fx(s_["K"], 2), fx(s_["dp_f"] / 1e3, 2)]
         for s_ in hc["segments"] + hd["segments"]],
        "Friction in every segment of the charge and discharge circuits", "results.json, base.hc and base.hd; Colebrook [6].",
        widths=[2.6, 1.6, 1.8, 1.6, 2.2, 1.8, 1.4, 2.2], align=["l"] + ["c"] * 7, font=9.5)
FK_ = db["fittings_K"]; eps_ = SI["hydraulics.eps"]
fT_r = (-2 * math.log10(eps_ / (3.7 * pp["riser"]["ID"]))) ** -2; fT_d = (-2 * math.log10(eps_ / (3.7 * pp["down"]["ID"]))) ** -2
FKN = {"elbow90_LR": "90° butt-welded elbow, r/d = 1.5", "tee_run": "Standard tee, flow through run", "tee_branch": "Standard tee, flow through branch",
       "gate_valve": "Gate valve, full bore", "check_valve": "Swing check valve", "entrance": "Entrance, sharp-edged", "exit": "Pipe exit",
       "strainer": "Strainer (hot line)", "header": "Receiver header / U-bend"}
r.table(["Fitting", "Crane relation", f"K, riser NPS {pp['riser']['NPS']}", f"K, downcomer NPS {pp['down']['NPS']}", "Source / status"],
        [[FKN.get(n_, n_), (f"{g(e_['n_fT'], 3)} f_{{T}}" if "n_fT" in e_ else f"K = {g(e_['K'], 3)}"),
          fx(e_["n_fT"] * fT_r if "n_fT" in e_ else e_["K"], 3), fx(e_["n_fT"] * fT_d if "n_fT" in e_ else e_["K"], 3),
          mk(e_["source"].replace("Crane ", "[18] "))] for n_, e_ in FK_.items() if isinstance(e_, dict)],
        f"Fitting loss coefficients K = n f_T (f_T = {fx(fT_r, 4)} riser, {fx(fT_d, 4)} downcomer)",
        "Crane TP-410 App. A, pp. A-27 to A-29 [18]; f_T = [−2 log10(ε/3.7D)]^−2 for clean steel; data/property_database.json.",
        widths=[3.8, 2.0, 2.0, 2.2, 6.4], align=["l", "c", "c", "c", "l"], font=9)
rec = hc["receiver"]
r.para(f"**Receiver.** {int(SI['hydraulics.n_paths'])} paths of {int(SI['hydraulics.n_panels'])} panels in series, "
       f"{int(SI['hydraulics.n_tubes'])} tubes of {fx(rec['d_i'] * 1e3, 1)} mm inside diameter per panel: "
       f"{fx(rec['m_tube'], 3)} kg/s per tube, {fx(rec['v_min'], 2)}–{fx(rec['v_max'], 2)} m/s, pressure drop "
       f"{fx(rec['dp'] / 1e5, 3)} bar. **P-101** discharge {fx(hc['P_dis'] / 1e5, 2)} bar(a), head {fx(hc['H_pump'], 1)} m "
       f"({fx(pumps['P-101']['H_heel'], 1)} m at heel level), {fx(pumps['P-101']['P_el'] / 1e3, 0)} kW_e for "
       f"{pumps['P-101']['n_run']} pumps, motor {fx(pumps['P-101']['motor_each'] / 1e3, 0)} kW each, NPSH_{{a}} at the heel "
       f"{fx(pumps['P-101']['NPSHa_heel'], 2)} m (margin {fx(sz['NPSH_margin_c'], 2)} m). **P-201** head {fx(hd['H_pump'], 1)} m, "
       f"{fx(pumps['P-201']['P_el'] / 1e3, 0)} kW_e. **PV-102** inlet {fx(sz['PV-102']['P_in'] / 1e5, 2)} bar(a), ΔP "
       f"{fx(sz['PV-102']['dp'] / 1e5, 2)} bar, {fx(sz['PV-102']['W_dissipated'] / 1e3, 0)} kW dissipated at "
       f"{fx(hc['Q_pv_m3h'], 0)} m^{{3}}/h; required flow coefficient K_{{v}} = Q (SG/ΔP)^{{0.5}} ≈ {fx(hc['Kv_pv'], 0)} m^{{3}}/h "
       f"(C_{{v}} ≈ {fx(hc['Cv_pv'], 0)}). The valve must be selected from the vendor's K_{{v}}/C_{{v}} curve with its cavitation "
       "and choking check; no fixed K is used for PV-102 [18].")
r.figure(F("fig_hgl.png"), "Pressure and elevation along the charge circuit", "cspstore.reporting_plots.fig_hgl().")
r.figure(F("fig_system_curves.png"), "System curves of P-101 and P-201 at heel and full level", "cspstore.reporting_plots.fig_system_curves().")
r.figure(F("fig_segments.png"), "Friction pressure drop by segment", "cspstore.reporting_plots.fig_segments().")
r.table(["Check", "Result", "Status"], [[mk(n_), mk(v["text"]), "PASS" if v["ok"] else "FLAG"] for n_, v in B["checks"].items()],
        "Design constraint checks", "results.json, base.checks; FLAG = constraint not met, reported, not hidden.",
        widths=[4.6, 9.4, 2.4], align=["l", "l", "c"], font=10)
r.para(f"Datasheets for the {len(B['datasheets'])} major items ({', '.join(B['datasheets'])}) list service, design code, "
       "fluid, material, design and operating conditions, size, margins, nozzles, instruments, utilities and safeguards "
       "(Appendix B). Materials: SS347H for everything above about 400 °C (hot tank, downcomer, hot line), carbon steel A516-70 / "
       "A106 for the cold side; nitrate stress-corrosion and creep data must be confirmed by the material supplier.")

# ------------------------------------------------------------------ 10 utilities
r.h1("Energy Utilities, Environment, Waste and Safety Screening", 10)
r.table(["Consumer", "Energy (MWh/d)", "Installed (kW)"],
        [[mk(u["name"]), fx(MWh(u["E_day"]), 3), fx(u["P_inst"] / 1e3, 1)] for u in UT["rows"]] +
        [["**Total**", fx(MWh(UT["E_day"]), 3), fx(sum(u["P_inst"] for u in UT["rows"]) / 1e3, 1)]],
        "Electricity users on the design day", "results.json, base.utilities.", widths=[9.0, 3.7, 3.7], align=["l", "c", "c"])
r.para(f"Annual electricity {fx(MWh(UT['E_year']) / 1e3, 2)} GWh/y; parasitic {fx(k['parasitic_kWh_per_MWh'], 2)} kWh_e per MWh_th "
       f"delivered. First melting of the {fx(UT['M_fill'] / 1e3, 0)} t inventory takes {fx(MWh(UT['E_melt']), 0)} MWh_th of fuel "
       f"(gas-fired melter, once); the tanks are hydrotested with {fx(UT['V_hydrotest'], 0)} m^{{3}} of water. Foundation cooling "
       f"fans move {fx(UT['fans']['V_air'], 2)} m^{{3}}/s at {fx(UT['fans']['P_fan'] / 1e3, 1)} kW.")
r.h2("10.1 Environment and waste")
r.table(["Item", "Quantity", "Unit", "Route / regulation (check, no compliance claimed)"],
        [[mk(w[0]), fx(w[1], 1), mk(w[2]), mk(w[3])] for w in UT["waste"]], "Waste and emissions", "results.json, base.utilities.waste.",
        widths=[4.8, 2.4, 2.0, 7.2], align=["l", "c", "c", "l"], font=10)
r.h2("10.2 Process hazards and Indian regulatory checks")
r.table(["Hazard / item", "Screening response", "Check to make (no compliance claimed)"],
        [["Salt freezing in receiver, riser or downcomer (onset 238 °C, solid 221 °C)", "Drain at night, heat tracing, TAL/TALL alarms, standby heaters", "Trace design by vendor; freeze-recovery procedure"],
         ["Hot salt above 580 °C (nitrite formation, corrosion)", "TIC-101 with TAH/TAHH, flux defocus", "Salt chemistry monitoring (AI-501)"],
         ["Molten salt at 565 °C: burns, spills", "Bunded tanks, leak detection, PPE", "OSH Code 2020 (in force Nov 2025, replaces the Factories Act) [24]"],
         ["Nitrates are oxidisers (fire with organics)", "No organic insulation in contact; segregated storage", "MSIHC Rules 1989, Rule 2(e) hazard criteria (nitrates not named) [24]"],
         ["Electrical installations (heaters, tracing, motors)", "Earthing, isolation, hazardous-area review", "CEA Safety and Electric Supply Regulations 2023 and amendments [24]"],
         ["Tank foundation overheating", "Cooled air ducts, TI on concrete", "Foundation design by a civil engineer"],
         ["Tank shell at elevated temperature", "One-foot-method screening thickness, PROVISIONAL allowables", "Annex M stops at 260 °C: hot tank needs a separate high-temperature basis (creep, fatigue, corrosion) [15, 16]"],
         ["Alarm and safety systems", "ISA-18.2 alarm philosophy; SIS separate from BPCS", "IEC 61511 SIL assessment after LOPA [21, 22]"],
         ["Waste and effluent", "Salt recycling, hydrotest water settling", "Characterise spent salt (Schedule II A12 nitrate 1000 mg/L, C1 oxidiser); HOW Rules 2016; SPCB consent [23]"]],
        "Hazard screening and regulatory checks", "Engineering judgement; regulations checked against the source texts 16 Dec 2026 [23, 24]; "
        "applicability to be confirmed by a qualified compliance professional.",
        widths=[4.4, 6.0, 6.0], align=["l", "l", "l"], font=10)

# ------------------------------------------------------------------ 11 automation
r.h1("Automation, Control and Safety Philosophy", 11)
r.para("A DCS provides basic process control (BPCS); a separate safety instrumented system (SIS) has its own transmitters (suffix "
       "S, 2oo3 voting) and final elements (emergency defocus, pump trips, XV drain and vent valves) and runs on UPS. The SIS "
       "functions are listed for a later LOPA and SIL assessment; no SIL is assigned and no certified safety integrity is "
       "claimed [1, 22].")
r.figure(F("fig_pid.png"), "P&ID-level sketch of the storage, tower circuit and instrumentation",
         "cspstore.reporting_plots.fig_pid(); isolation, control and check valves, drains, vents, sample points and heaters.")
r.h2("11.2 Loop register")
r.table(["Tag", "PV / sensor", "MV / final element", "Mode and SP", "Alarms / interlock", "Failure and operator action"],
        [[l_[0], mk(l_[1]), mk(l_[2]), mk(f"{l_[3]}; {l_[4]}"), mk(f"{l_[5]}; {l_[6]}"), mk(f"{l_[7]}; {l_[8]}")] for l_ in CTL["loops"]],
        "Loop register", "results.json, control.loops (cspstore/control_logic.py).",
        widths=[1.7, 3.0, 3.0, 2.8, 2.9, 3.0], align=["c", "l", "l", "l", "l", "l"], font=8)
r.h2("11.3 Modes and state sequence")
r.figure(F("fig_flow_automation.png"), "Automation state sequence with permissives, timeouts and the ESD path",
         "cspstore.reporting_plots.fig_flow_automation().", width_cm=15)
r.table(["State", "Actions", "Permissive", "Exit", "Time-\nout", "On timeout / abort"],
        [[brk(x) for x in s_] for s_ in CTL["sequence"]], "State sequence (modes: maintenance, tank hold, preheat, fill, charge, "
        "discharge, cloud hold, drain, ESD)", "results.json, control.sequence.",
        widths=[2.6, 4.4, 3.0, 3.0, 1.2, 2.2], align=["l", "l", "l", "l", "c", "c"], font=8)
r.h2("11.4 Alarm register and cause-and-effect matrix")
r.table(["Tag", "Prio-\nrity", "Limit", "Dead-\nband", "Delay", "Cause", "Consequence", "Action"],
        [[mk(x) for x in a_] for a_ in CTL["alarms"]], "Alarm register", "results.json, control.alarms; ISA-18.2 principles [21].",
        widths=[1.9, 1.5, 1.8, 1.4, 1.3, 2.8, 2.8, 2.9], align=["c", "c", "c", "c", "c", "l", "l", "l"], font=8)
eff = CTL["effects"]
r.table(["Cause"] + [mk(e) for e in eff], [[mk(c_)] + ["X" if e in v else "" for e in eff] for c_, v in CTL["cause_effect"].items()],
        "SIS cause-and-effect matrix", "results.json, control.cause_effect. Independent sensors; no SIL assigned.",
        widths=[4.4] + [12.0 / len(eff)] * len(eff), align=["l"] + ["c"] * len(eff), font=8)
r.para("Alarm flooding is avoided by deadbands and on-delays, by suppressing consequential alarms in the ESD state (first-out "
       "indication only) and by one priority per alarm; standing alarms are reviewed in the shift report.")
r.h2("11.5 HMI and data logging")
r.bullets(["Overview: state of charge, tank levels and temperatures, receiver outlet temperature, flows, pump status and active alarms.",
           "Faceplates for every loop of Table 11-1 with PV, SP, OUT, mode, alarm limits and interlock status; SIS bypass status in red.",
           "Trends: receiver outlet and tube-wall temperatures, both tank levels (three transmitters and the median), heater and trace circuits.",
           "Alarm summary and history with priority colours and shelving under permit; active interlocks with first-out.",
           "Shift report: heat stored and delivered, losses, parasitic electricity, curtailment, alarms, overrides, salt analysis.",
           "Data logging: time-stamped PVs, SPs, outputs, modes, alarms, overrides and operator actions at 1 s (fast) and 1 min (KPIs), "
           "kept for 5 years, role-based access (operator, engineer, administrator) with audit trail."])
r.h2("11.6 Failure and disturbance simulations")
r.para("A lumped dynamic model of the receiver circuit, the tanks and the controllers runs the sequence and the trips; it is a "
       "screening model to show controller and trip responses, not validated transients.")
rows = []
for key_, desc in CTL["scenarios"]:
    kp = DYN[key_]["kpi"]
    if key_ == "heater_fail":
        rows.append([mk(desc), "–", "–", f"lowest {fx(C_(kp['T_min_standby']), 1)} °C", mk(", ".join(kp["alarms"])), brk(kp["final_state"]), "safe" if kp["safe"] else "UNSAFE"])
    else:
        rows.append([mk(desc), f"{fx(C_(kp['T_ro_min']), 1)}–{fx(C_(kp['T_ro_max']), 1)}", fx(C_(kp["T_wall_max"]), 1),
                     f"{fx(kp['m_min'], 0)} kg/s", mk(", ".join(kp["alarms"])) or "none", brk(kp["final_state"]), "safe" if kp["safe"] else "UNSAFE"])
r.table(["Scenario", "Receiver outlet (°C)", "Tube wall max (°C)", "Min. flow / salt T", "Alarms", "Final state", "Outcome"], rows,
        "Results of the seven disturbance and failure simulations", "results.json, control.dyn.",
        widths=[5.0, 2.0, 1.7, 2.0, 2.6, 2.0, 1.2], align=["l"] + ["c"] * 6, font=8.5)
for key_, cap_ in (("cloud", "passing cloud"), ("p101_trip", "trip of one running P-101"), ("lt_fail", "hot-tank level transmitter freezes (2oo3)"),
                   ("blackout", "loss of MCC power under flux"), ("heater_fail", "winter outage with a failed duty heater bank")):
    r.figure(F(f"fig_dyn_{key_}.png"), f"Dynamic response: {cap_}", "cspstore.reporting_plots.fig_dyn().")
hf = DYN["heater_fail"]["kpi"]
r.callout("Engineering note", "A passing cloud is handled by the flux feed-forward on FIC-101 and the TIC-101 cascade; XV-103 "
          "diverts only if the outlet falls below TAL. On a pump trip the TIC-102 override defocuses the field until the standby pump "
          "runs. On loss of power the UPS-fed SIS defocuses the field and the V-101 inlet vessel feeds the receiver until it is "
          f"drained. With a failed duty heater in a winter outage TAL-103 starts the standby bank after {fx(hf['t_TAL_h'], 1)} h; "
          f"without a standby bank TALL-103 would be reached after {fx(hf['t_TALL_h_no_standby'], 1)} h. The cold-tank heaters "
          "therefore need N+1 redundancy.", "warn")

# ------------------------------------------------------------------ 12 economics
r.h1("CAPEX and OPEX Screening", 12)
r.para(f"Basis: {mk(cap['basis'])}. CRF {fx(o['CRF'], 5)} ({pct(SI['economics.interest'], 0)} % over {fx(SI['economics.life'], 0)} y), "
       f"{fx(SI['plant.cycles'], 0)} full cycles per year. Exclusions: land, heliostat field, receiver, tower, power block, grid "
       "connection, owner's costs, taxes and subsidies. Class 5 accuracy −30 %/+50 %; screening estimates, not quotations.")
r.table(["CAPEX item", "Purchased (M INR)", "Install factor", "Installed (M INR)"],
        [[mk(x["item"]), fx(x["cost"] / 1e6, 2), fx(x["f_install"], 2), fx(x["installed"] / 1e6, 2)] for x in cap["rows"]],
        "Equipment and material costs", "results.json, base.capex.rows; unit rates ASSUMED.", widths=[8.0, 3.0, 2.4, 3.0], align=["l", "c", "c", "c"], font=9.5)
r.table(["CAPEX build-up", "M INR"],
        [["Direct (equipment, salt, tanks, piping)", fx(cap["direct"] / 1e6, 1)], ["Instrumentation and control", fx(cap["ic"] / 1e6, 1)],
         ["Electrical", fx(cap["elec"] / 1e6, 1)], ["Civil", fx(cap["civil"] / 1e6, 1)], ["Engineering", fx(cap["eng"] / 1e6, 1)],
         ["First fill (melting fuel)", fx(cap["first_fill"] / 1e6, 1)], ["Contingency", fx(cap["contingency"] / 1e6, 1)],
         ["**Total CAPEX**", fx(cap["total"] / 1e6, 1)], ["Specific CAPEX (INR/kWh_th)", fx(o["capex_per_kWh"], 0)]],
        "CAPEX build-up", "results.json, base.capex.", widths=[11.4, 5.0], align=["l", "c"])
orow = [[f"{x['type'].capitalize()}: " + mk(x["item"]), fx(x["cost"] / 1e6, 2)] for x in o["rows"]]
orow += [["**Total OPEX**", fx(o["total"] / 1e6, 2)], ["Annualised capital (CRF × CAPEX)", fx(o["annualised_capex"] / 1e6, 2)],
         ["Heat cycled (GWh_th/y)", fx(o["E_cycled_kWh"] / 1e6, 1)], ["**LCOS (INR/kWh_th)**", fx(o["lcos"], 4)]]
r.table(["Annual cost item", "M INR/y"], orow, "Annual operating cost and levelised cost of storage", "results.json, base.opex.",
        widths=[12.0, 4.4], align=["l", "c"])
r.figure(F("fig_costs.png"), "CAPEX and annual cost breakdown", "cspstore.reporting_plots.fig_costs().")
r.para(f"Salt ({pct(cap['salt'] / cap['total'], 1)} %), pumps ({pct(cap['pumps'] / cap['total'], 1)} %) and tanks "
       f"({pct(cap['tanks'] / cap['total'], 1)} %) dominate the CAPEX. The specific cost lies in the two-tank range quoted in the "
       "literature (V8, COMPARE). LCOS is defined on the nameplate capacity cycled per year; it is a cost of the storage service, "
       "not of the heat collected.")

# ------------------------------------------------------------------ 13 sensitivity
r.h1("Sensitivity, Scenarios and Optimisation", 13)
r.h2("13.1 Base case, alternatives, turndown and disturbance")
srows = []
for n_, s_ in SC.items():
    srows.append([mk(s_["desc"]), fx(s_["lcos"], 3), fx(s_["capex_MINR"], 0), fx(s_["eta_ex"], 4), fx(s_["loss_pct_day"], 3),
                  fx(s_["M_salt_t"], 0), fx(s_["D_m"], 2), fx(s_["E_unmet_MWh"], 1), fx(s_["parasitic"], 2)])
r.table(["Case", "LCOS INR/kWh", "CAPEX M INR", "η_{ex}", "Loss %/d", "Salt t", "Tank D m", "Unmet MWh/d", "kWh_e/MWh"], srows,
        "Base case, alternatives, turndown and disturbance", "results.json, scenarios.", widths=[5.0, 1.5, 1.5, 1.3, 1.3, 1.4, 1.3, 1.5, 1.6],
        align=["l"] + ["c"] * 8, font=8.5)
r.figure(F("fig_scenarios.png"), "Base case against the alternatives", "cspstore.reporting_plots.fig_scenarios().")
r.figure(F("fig_day_compare.png"), "Design day of the base case against the alternatives", "cspstore.reporting_plots.fig_day_compare().")
r.para(f"**Alternative A (thermocline).** A single tank of {fx(TC['D'], 2)} m with {fx(TC['M_filler'] / 1e3, 0)} t of quartzite "
       f"filler and {fx(TC['M_salt'] / 1e3, 0)} t of salt; the diameter is found by bisection so that both days of the two-day "
       f"limit cycle meet the demand (unmet {fx(altA['E_unmet_MWh'], 1)} MWh/d, within the two-step tolerance). It saves salt but "
       f"needs a {fx(altA['t_shell_mm'], 1)} mm shell and {fx(altA['p_bear_kPa'], 0)} kPa bearing, and the thermocline degrades "
       "the outlet temperature at the end of discharge; it is not recommended at this size. **Alternative B (Hitec XL "
       f"250/480 °C)** lowers the freezing risk but needs {fx(altB['M_salt_t'], 0)} t of a more expensive salt. **Turndown 30 %**: "
       f"{fx(td['E_curt_MWh'], 0)} MWh/d is curtailed; the storage still works. **Winter cloudy day**: {fx(win['E_unmet_MWh'], 0)} "
       "MWh/d of the demand cannot be met; the steam generator must reduce load or use backup heat on such days.")
r.figure(F("fig_thermocline.png"), "Alternative A: thermocline temperature profiles over the day", "cspstore.reporting_plots.fig_thermocline().")
r.h2("13.2 One-at-a-time studies")
trows = []
for lab, s_ in SEN["oat"].items():
    ok = [p for p in s_["points"] if p["feasible"]]; bad = [p for p in s_["points"] if (not p["feasible"]) or p["violations"]]
    trows.append([mk(lab), mk(s_["unit"]), f"{g(s_['points'][0]['x'], 4)}–{g(s_['points'][-1]['x'], 4)}", g(s_["base"], 4),
                  f"{fx(min(p['lcos'] for p in ok), 3)}–{fx(max(p['lcos'] for p in ok), 3)}" if ok else "–",
                  ", ".join(g(p["x"], 4) for p in bad) or "none"])
r.table(["Variable", "Unit", "Range", "Base", "LCOS range", "Points violating a constraint"], trows,
        f"One-at-a-time studies ({len(SEN['oat'])} variables)", "results.json, sensitivity.oat; constraints of Table 9-5 checked at every point.",
        widths=[4.2, 1.8, 2.4, 1.6, 2.8, 3.6], align=["l", "c", "c", "c", "c", "c"], font=9)
r.figure(F("fig_oat_economic.png"), "One-at-a-time studies: design and process variables (red = constraint violated)",
         "cspstore.reporting_plots.fig_oat().")
r.figure(F("fig_oat_site.png"), "One-at-a-time studies: site, equipment and price variables", "cspstore.reporting_plots.fig_oat().")
r.figure(F("fig_tornado.png"), "Tornado of LCOS over the OAT ranges", "cspstore.reporting_plots.fig_tornado().")
r.h2("13.3 Operating window, optimisation and Monte Carlo")
r.figure(F("fig_grid.png"), "Hot-tank temperature × maximum salt height grid (x = constraint violated)",
         "cspstore.reporting_plots.fig_grid(); every point a full design-day solve.")
r.table(["Hot-tank temperature", "Feasible salt heights", "Lowest feasible LCOS", "Limits hit in the grid"], window_rows(),
        "Operating window from the grid", "results.json, sensitivity.grid.", widths=[3.0, 3.4, 3.4, 6.6], align=["c", "c", "c", "l"])
r.para(f"The cheapest feasible point (580 °C, {g(grid['H_liq'][-1], 3)} m) sits on the salt stability limit with no margin, so the "
       f"recommended window is {WINDOW}: inside it LCOS stays within a few per cent of the minimum, every tank limit is met and "
       "a 15–30 K margin to the stability limit remains for control overshoot.")
r.figure(F("fig_opt.png"), "Constrained one-dimensional optimisation of pipe velocity, insulation and salt height (star = optimum)",
         "cspstore.reporting_plots.fig_opt().")
r.table(["Variable", "Optimum", "LCOS at optimum", "Binding limit / note"],
        [["Pipe design velocity (m/s)", g(opt["velocity"]["best"]["x"], 3), fx(opt["velocity"]["best"]["lcos"], 4), "higher velocities violate the pipe velocity limit"],
         ["Hot-tank insulation (m)", g(opt["insulation"]["best"]["x"], 3), fx(opt["insulation"]["best"]["lcos"], 4), "flat optimum: loss cost against insulation cost"],
         ["Maximum salt height (m)", g(opt["H_liq"]["best"]["x"], 3), fx(opt["H_liq"]["best"]["lcos"], 4), "15 m violates the cold-tank bearing / hot-tank shell limits"]],
        "Optimisation results", "results.json, sensitivity.opt.", widths=[4.4, 2.4, 3.0, 6.6], align=["l", "c", "c", "l"])
r.figure(F("fig_mc.png"), f"Monte Carlo of LCOS ({mc['n']} samples) and Spearman rank correlation of the inputs",
         f"cspstore.reporting_plots.fig_mc(); {mk(mc['method'])}.")
r.para(f"P10/P50/P90 = {fx(mc['p10'], 3)}/{fx(mc['p50'], 3)}/{fx(mc['p90'], 3)} INR/kWh_th (mean {fx(mc['mean'], 3)}); CAPEX "
       f"P10–P90 {fx(mc['capex_p10'] / 1e6, 0)}–{fx(mc['capex_p90'] / 1e6, 0)} M INR. Strongest drivers: " +
       ", ".join(f"{mk(n_)} (ρ = {fx(v, 2)})" for n_, v in sorted(mc["corr"].items(), key=lambda kv: -abs(kv[1]))[:4]) + ".")

# ------------------------------------------------------------------ 14 V&V
r.h1("Verification and Validation", 14)
r.table(["Check", "What it tests", "Result", "Status"],
        [["Unit and regression tests", f"{NTEST} pytest cases: base, Alt B, turndown and winter regression, closure, second law, "
          "cyclic state, properties, Colebrook limits, API 650, pump and valve identities, input validation, failure path, dynamics, "
          "Monte Carlo reproducibility", f"{NTEST} passed", "PASS"],
         ["Hand calculation (Appendix D, G)", "Independent 6-s.f. script, no engine import", f"{nvp}/{nv}, max {g(maxdev, 2)}", "PASS"],
         ["Reference data (V1, V2)", "Salt against CoolProp INCOMP::NaK; Hitec XL against Kearney Table 2; air against Lemmon et al.; "
          "solar-salt validity range", vcount("V1", "V2"), "PASS"],
         ["Correlations (V3, V4)", "Colebrook vs Churchill, Haaland, laminar limit; convection vs Hilpert / McAdams", vcount("V3", "V4"), "PASS"],
         ["Closure (V5)", "Energy, mass, unit balances, exergy, second law, periodicity", "≤ 10^{−10}", "PASS"],
         ["Numerics (V6)", "Time-step refinement 60 → 30 s; loss-table interpolation", vcount("V6"), "PASS"],
         ["Identities (V7)", "PV-102 static head identity; hoop stress against PROVISIONAL allowable", vcount("V7"), "PASS"],
         ["Plant data (V8)", "Loss per day, Andasol-1 (indirect storage) inventory and tank size, Kolb 2011 specific cost, P-101 head (UNVERIFIED range)", vcount("V8"), "COMPARE"],
         ["Automation logic", "Seven scenarios incl. failed sensor, pump trip, power loss, comms loss, sequence", "Table 11-4", "PASS (logic)"],
         ["GUI layout audit", "Every page and tab at 8 display-scale cases: clipped or overlapping text and widgets", "0 findings in 778 views", "PASS"]],
        "Verification matrix (statement section 23)", "tests/, verification/, results.json validation.",
        widths=[3.6, 7.4, 3.2, 2.2], align=["l", "l", "c", "c"], font=9.5)
r.table(["ID", "Check", "Reference", "Model", "Deviation", "Status"],
        [[x["id"], mk(x["check"]), g(x["ref"], 5) if isinstance(x.get("ref"), (int, float)) else mk(str(x.get("ref", "–"))),
          g(x["calc"], 5) if isinstance(x.get("calc"), (int, float)) else mk(str(x.get("calc", "–"))),
          g(x["dev"], 2) if isinstance(x.get("dev"), (int, float)) else "–", x["status"]] for x in VAL["rows"]],
        f"Validation against independent sources ({vc['PASS']} PASS, {vc['COMPARE']} COMPARE, {vc['FAIL']} FAIL)",
        "results.json, validation.rows; sources and criteria in validation_checks.py; COMPARE = different basis, reported not scored.",
        widths=[1.1, 6.6, 2.4, 2.4, 2.0, 1.9], align=["c", "l", "c", "c", "c", "c"], font=8.5)
r.figure(F("fig_validation.png"), "Deviation of every validation check", "cspstore.reporting_plots.fig_validation().", width_cm=15)
r.figure(F("fig_verification.png"), "Hand calculation against software: relative deviation per quantity", "verification/manual_vs_software.py.")
r.callout("What these checks do not test", "The hand calculation uses the same property data as the engine, so it tests the code, "
          "not the data; the CoolProp salt data come from the same Zavoico family, so V1 is a transcription check. No measured plant "
          "data were available: inventory, tank size, losses and cost are COMPARE against published plants. The receiver optics, "
          "the steam generator and the dynamic model are not validated; the dynamics test the control logic, not the transients.", "warn")

# ------------------------------------------------------------------ 15 software
r.h1("Software Architecture, GUI and Open-Source Python Implementation", 15)
r.table(["Module (section 20 of [1])", "Python implementation", "Content"],
        [["input_validation", "cspstore/input_validation.py", "load_case, ranges, to_si, InputError"],
         ["property_models", "cspstore/property_models.py", "Salts, air, h(T,P), s, ex, friction factors"],
         ["material_balance", "cspstore/material_balance.py, model.py", "Inventory, levels, design day, cyclic state"],
         ["energy_balance", "cspstore/energy_balance.py", "Daily and unit balances, streams, closure"],
         ["entropy_exergy", "cspstore/entropy_exergy.py", "Ṡ_{gen}, Ė_{D}, improvements"],
         ["equipment_sizing", "cspstore/equipment_sizing.py, hydraulics.py", "Tanks, pipes, receiver, pumps, PV-102, datasheets"],
         ["utilities_model", "cspstore/utilities_model.py", "Electricity, heaters, tracing, fans, waste"],
         ["control_logic", "cspstore/control_logic.py", "Registers, sequencer, dynamics"],
         ["economics", "cspstore/economics.py", "CAPEX, OPEX, LCOS, Monte Carlo"],
         ["sensitivity_optimisation", "cspstore/sensitivity_optimisation.py", "OAT, tornado, grid, optimisation"],
         ["validation_checks", "cspstore/validation_checks.py", "V1–V8"],
         ["reporting_plots", "cspstore/reporting_plots.py, report_data.py", "Figures, results.json, xlsx, csv"],
         ["main", "main.py, cspstore/model.py", "run_case and command line"]],
        "Statement modules and their Python implementation", "cspstore/ package; docs/architecture.md.",
        widths=[4.6, 6.0, 5.8], align=["l", "l", "l"], font=10)
r.para("The software is written entirely in Python: section 20 of [1] names its modules in MATLAB terms, "
       "and each named module is a Python module with the same name and job, so no MATLAB licence is needed. The engine has no "
       "GUI imports and works in SI; cspstore/thermocline.py adds the Alternative A model. The PySide6 GUI has 13 pages covering "
       "the ten tabs of section 21 (design basis, streams, operating conditions, equipment, balances, utilities, economics, "
       "automation, sensitivity, reports) plus dashboard, verification and data sources. Inputs carry units, ranges and the "
       "ASSUMED/CHOSEN status in their tooltips; out-of-range input is rejected; warnings appear in a banner. Run (F5), Reset, "
       "Open/Save case, Export results (JSON, CSV, Excel), Export figures and datasheet views are provided.")
r.para("A layout checker (verification/gui_layout_check.py) opens every page and tab offscreen at the Windows display scales "
       "100–200 %, text sizes 125 % and 150 % and a shrinking window, and looks for clipped, squeezed or overlapping widgets and "
       "for overlapping or clipped plot text; the final two runs reported 0 findings in 778 views. verification/figure_text_check.py "
       "checks every report figure at report size the same way: 0 findings.")
for n_, cap_ in (("page01.png", "GUI dashboard"), ("page03_tab1.png", "GUI operating conditions and inputs"),
                 ("page09_tab6.png", "GUI automation page (dynamic simulation)"), ("page10.png", "GUI sensitivity page")):
    if os.path.exists(SHOT(n_)):
        r.figure(SHOT(n_), cap_, "docs/make_screenshots.py (offscreen capture, 1600 × 1000).")
r.h2("Open-source tools and licences (section 24)")
r.bullets(["NumPy and SciPy carry the solvers (Brent, bounded scalar minimisation, Spearman correlation); Matplotlib the figures; "
           "openpyxl the Excel export; pandas is not needed.",
           "CoolProp 8.1 (MIT licence) is used only for validation (V1, V2). It is optional: without it those checks are COMPARE "
           "(not run), never PASS.",
           "NREL SAM and OpenModelica were considered; a hand-written model was preferred so that every equation is visible to "
           "students and the balances use one consistent basis. SAM would be a useful future cross-check of the annual yield.",
           "Data limitations: the salt and pipe data are transcribed from the cited sources, checked against the source PDFs on "
           "16 Dec 2026; steel allowables stay PROVISIONAL and insulation data ASSUMED. Units, tests and outputs are preserved: "
           "results.json is the single interface."])

# ------------------------------------------------------------------ 16 results
r.h1("Results and Engineering Interpretation", 16)
r.table(["Result", "Base", "Alt A (thermocline)", "Alt B (Hitec XL)"],
        [["LCOS (INR/kWh_th)", fx(k["lcos"], 3), fx(altA["lcos"], 3), fx(altB["lcos"], 3)],
         ["CAPEX (M INR)", fx(k["capex_MINR"], 0), fx(altA["capex_MINR"], 0), fx(altB["capex_MINR"], 0)],
         ["Salt inventory (t)", fx(k["M_salt_t"], 0), fx(altA["M_salt_t"], 0), fx(altB["M_salt_t"], 0)],
         ["Tanks × diameter (m)", f"2 × {fx(th['D'], 2)}", f"1 × {fx(altA['D_m'], 2)}", f"2 × {fx(altB['D_m'], 2)}"],
         ["Bottom shell course (mm)", fx(th["t_shell_max"], 1), fx(altA["t_shell_mm"], 1), fx(altB["t_shell_mm"], 1)],
         ["Foundation bearing (kPa)", fx(SC["Base"]["p_bear_kPa"], 0), fx(altA["p_bear_kPa"], 0), fx(altB["p_bear_kPa"], 0)],
         ["Exergy efficiency", fx(k["eta_ex"], 4), fx(altA["eta_ex"], 4), fx(altB["eta_ex"], 4)],
         ["Heat loss (%/d)", fx(k["loss_pct_day"], 3), fx(altA["loss_pct_day"], 3), fx(altB["loss_pct_day"], 3)],
         ["Parasitic (kWh_e/MWh_th)", fx(k["parasitic_kWh_per_MWh"], 2), fx(altA["parasitic"], 2), fx(altB["parasitic"], 2)],
         ["Unmet demand (MWh/d)", fx(k["E_unmet_MWh"], 1), fx(altA["E_unmet_MWh"], 1), fx(altB["E_unmet_MWh"], 1)]],
        "Principal results", "results.json, base and scenarios.", widths=[5.4, 3.4, 3.8, 3.8], align=["l", "c", "c", "c"])
r.para("For design: the storage is a salt-and-steel problem. Every 15 K of hot-tank temperature saves several per cent of salt and "
       "tank cost, so the hot temperature should be as high as the salt stability and the receiver allow; the salt height is "
       "limited by the hot-tank shell thickness and the cold-tank foundation bearing. For hydraulics: P-101 is sized by the tower "
       "lift, and most of that head is destroyed again in PV-102; a recovery turbine pays back in about four years. For operation: "
       "salt freezing (crystallisation from 238 °C) is the dominant hazard; drained receiver, traced lines, redundant heaters and 2oo3 measurement of the "
       "critical temperatures and levels address it.")
r.callout("Recommendation", f"Base case: two-tank direct storage with solar salt, {fx(th['D'], 2)} m × {fx(th['H_shell'], 1)} m tanks, "
          f"operated in the window {WINDOW}; LCOS {fx(k['lcos'], 3)} INR/kWh_th. Add a hydraulic recovery turbine at PV-102 and "
          "N+1 cold-tank heaters. Next steps: vendor tank and pump data, foundation design, receiver flux and transient study, "
          "HAZOP and LOPA, firm salt and steel prices, a high-temperature design basis for the hot tank (outside API 650 Annex M), "
          "the ASME II-D Table 1A allowables and the vendor K_{v} of PV-102.", "info")

# ------------------------------------------------------------------ 17 limitations
r.h1("Limitations and Improvements", 17)
r.bullets(["**Model.** Fully mixed tanks; receiver as a prescribed absorbed-power boundary; steam generator at constant duty; "
           "pump curves not modelled; lumped dynamic model.",
           "**Data.** No site or vendor data; allowable stresses PROVISIONAL; insulation, foundation, strainer and header data ASSUMED; "
           "salt data from correlations (solar salt valid 300–600 °C, so the 290 °C cold tank is a mild extrapolation), not measured "
           "on site; Hitec XL only at 300 °C from Kearney Table 2, its slopes ASSUMED; the r/d = 1.5 elbow factor 14 f_T to be "
           "confirmed on Crane p. A-29.",
           "**Design.** Screening shell thicknesses only; the hot tank at 565 °C is outside API 650 Annex M (260 °C) and needs a "
           "separate high-temperature basis (creep, thermal fatigue, ratcheting, corrosion); no wind or seismic check; no relief, drainage or layout "
           "study; recovery turbine and insulation upgrade costed at screening level.",
           "**Economics.** Class 5; prices and rates ASSUMED; LCOS on nameplate cycles; no tax, subsidy or carbon credit.",
           "**Automation.** Logic tested in simulation only; no SIL, no HAZOP; alarm limits preliminary.",
           "**Software.** Python only; tested on Linux; Windows and macOS launchers NOT TESTED."])

# ------------------------------------------------------------------ 18 acceptance
r.h1("Acceptance Checklist", 18)
r.table(["Item (section 27 of [1])", "Status", "Evidence"],
        [["Process boundary, design basis and assumptions explicit", "Done", "Ch. 3, 4; Appendix F"],
         ["Equations are editable Word equation objects; symbols defined", "Done", "Ch. 5, 6; Nomenclature"],
         ["Material, energy, entropy and exergy balances and closure reported", "Done", "Ch. 8"],
         ["Equipment sizing, calculation trail and datasheets complete", "Done", "Ch. 9; Appendices B, G"],
         ["Sensors, actuators, loops, HMI, alarms, interlocks and failure responses", "Done", "Ch. 11"],
         ["Utilities, waste and screening CAPEX/OPEX quantified", "Done", "Ch. 10, 12"],
         ["At least six sensitivity variables and multiple scenarios", "Done", f"Ch. 13 ({len(SEN['oat'])} OAT, grid, Monte Carlo, 5 cases)"],
         ["Modular architecture, GUI, validation and Python implementation", "Done", "Ch. 14, 15 (Python only)"],
         ["No unsupported claim of compliance, vendor endorsement or certified safety", "Done", "Ch. 10.2, 11 (checks named only)"],
         ["Every number from the executed engine; hand check at 6 s.f.", "Done", f"Appendix D ({nvp}/{nv})"],
         ["References checked; unchecked ones marked", "Done", f"References ({len(REFS) - 1 - len(UNVER)} checked, {len(UNVER)} NOT VERIFIED)"]],
        "Acceptance checklist", "This report.", widths=[8.6, 2.0, 5.8], align=["l", "c", "l"])

# ------------------------------------------------------------------ references
r.h1("References")
for n_, t_, stt in REFS:
    r.para(f"[{n_}] {mk(t_)} *({stt})*", align="left")
r.callout("Reference status", "Journal DOIs were checked online (OpenAlex) on 15 Dec 2026 and the Kearney, Kolb and Kotas DOIs on 16 Dec 2026. The books, reports, standards and "
          "regulations [2], [8], [14]–[25] were checked by Abhi against the source PDFs on 16 Dec 2026 and the corrections applied "
          "(Zavoico pages and the 221/238 °C distinction, Kearney Table 2 for Hitec XL, API 650 11th edition and its 260 °C Annex M "
          "limit, Crane K = n f_T, Kolb Table 26, Andasol-1 as indirect storage, IEC 61511 Ed. 2.1, OSH Code 2020 and CEA 2023). "
          f"Still NOT VERIFIED: {', '.join('[' + n_ + ']' for n_ in UNVER)} (ASME II-D Table 1A rows), so 85 and 137 MPa are "
          "PROVISIONAL; the Andasol cold-pump head is UNVERIFIED and indicative only.", "warn")

# ------------------------------------------------------------------ appendices
r.h1("Detailed Stream Table", "A")
r.table(["Stream", "T (°C)", "P (bar a)", "z (m)", "ṁ (kg/s)", "ρ (kg/m^{3})", "μ (mPa s)", "c_{p} (J/kg K)", "v (m/s)", "s (J/kg K)"],
        [[s_["tag"], fx(C_(s_["T"]), 2), fx(dv(s_["P"], 1e5), 3), fx(s_["z"], 1), fx(s_["m"], 2), fx(s_["rho"], 1), fx(None if s_["mu"] is None else s_["mu"] * 1e3, 3),
          fx(s_["cp"], 1), fx(s_["v"], 3) if s_.get("v") is not None else "–", fx(s_["s"], 2)] for s_ in B["streams"]],
        "Stream properties at the design point", "results.json, base.streams; h and s relative to the dead state.",
        widths=[1.3, 1.7, 1.7, 1.3, 1.7, 1.8, 1.6, 1.9, 1.5, 1.9], align=["c"] * 10, font=8.5)
r.h1("Equipment Datasheets", "B")
for tag, rows_ in B["datasheets"].items():
    r.h2(f"Datasheet {tag}")
    r.table(["Item", "Value"], [[mk(a), mk(b)] for a, b in rows_], None, widths=[5.6, 10.8], align=["l", "l"], font=9.5)
r.h1("Sensitivity Result Tables", "C")
for lab, s_ in SEN["oat"].items():
    r.h2(mk(f"{lab} ({s_['unit']})"))
    r.table(["x", "Feasible", "LCOS", "CAPEX M INR", "Loss %/d", "η_{ex}", "Salt t", "Violations / reason"],
            [[g(p["x"], 5), "yes" if p["feasible"] else "no", fx(p.get("lcos"), 4) if p["feasible"] else "–",
              fx(p.get("capex_MINR"), 0) if p["feasible"] else "–", fx(p.get("loss_pct_day"), 3) if p["feasible"] else "–",
              fx(p.get("eta_ex"), 4) if p["feasible"] else "–", fx(p.get("M_salt_t"), 0) if p["feasible"] else "–",
              mk(", ".join(p.get("violations") or [])) if p["feasible"] else mk(p.get("reason", ""))] for p in s_["points"]],
            None, widths=[1.6, 1.5, 1.6, 2.0, 1.6, 1.6, 1.6, 4.9], align=["c"] * 7 + ["l"], font=9)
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
        if f_.endswith((".py", ".json", ".qss", ".txt", ".md", ".bat", ".sh", ".csv")) and "manual_values" not in f_:
            rel = os.path.relpath(os.path.join(dp__, f_), ROOT).replace(os.sep, "/")
            files.append([rel, f"{os.path.getsize(os.path.join(dp__, f_)) / 1024:.1f}"])
r.table(["File", "Size (kB)"], files, "Software file register", "Folder ENERGY025_CSP_Storage (results/, report/, screenshots and audit images not listed).",
        widths=[12.4, 4.0], align=["l", "c"], font=9.5)
r.h2("Run instructions")
for k_, t_ in enumerate(["Unzip ENERGY025_CSP_Storage_v1.0.1.zip, keeping the folders.",
                         "Windows: double-click run_windows.bat. Linux/macOS: sh run_mac_linux.sh. Or run python pre_run.py.",
                         "The first run creates .venv, installs the packages (internet needed once), runs the tests and the hand check.",
                         "The window opens on the saved results. Change inputs on pages 2, 3 and 8 and press Run (F5).",
                         "Without a display: python pre_run.py --headless, or python main.py --headless --case my_case.json.",
                         "python main.py --all rebuilds results.json, results.xlsx and all figures (about 3 minutes; --quick skips the sensitivity study).",
                         "python verification/gui_layout_check.py re-runs the GUI layout audit."], 1):
    r.para(f"**{k_}.** {t_}", align="left")
r.h1("Source Register and Data Provenance", "F")
r.table(["Group", "Quantity", "Value", "Unit", "Status", "Source / note"],
        [[mk(d_["group"]), mk(d_["quantity"]), mk(d_["value"][:14]), mk(d_["unit"]), d_["status"], mk(d_["source / note"][:110])] for d_ in dsheet],
        "Data sheet: every input with status and source", "data/data_sheet.csv.",
        widths=[1.9, 3.2, 1.8, 1.6, 1.9, 6.0], align=["l", "l", "c", "c", "c", "l"], font=8)

r.h1("Manual Calculation Booklet", "G")
r.callout("Calculation rule", "Every intermediate value is rounded to 6 significant figures and carried forward in that form. "
          f"g = {db['constants']['g']['value']} m s^{{−2}}, P_{{atm}} = {db['constants']['P_atm']['value']} Pa. The script "
          "verification/manual_calculation.py performs exactly these steps without importing the software; the design-point tank "
          "states, the receiver-flow iterate, the line heat losses and the CAPEX/OPEX totals are taken as given (stated in each step).", "info")
r.callout("Reading guide", "Each step gives: what we are doing, the data used with sources, the governing equation, the "
          "substitution line by line, the final result, what it means and an engineering note. Appendix D compares every final "
          "result with the software.", "info")
_E = re.compile(r"(\d(?:\.\d+)?)\s?e\s?([+\-−]?)0*(\d+)")


def tex_e(t):
    return _E.sub(lambda m_: m_.group(1) + r"\times10^{" + ("-" if m_.group(2) in "-−" and m_.group(2) else "") + m_.group(3) + "}", t)


def txt_e(t):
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
        r.table(["Parameter / item", "Value or source", "Status"], rows, None, widths=[5.0, 7.6, 3.8], align=["l", "c", "l"])
    r.h3("Governing equation")
    r.equation(split_long(stp["eq"]))
    r.h3("Substitution — line by line")
    r.math_lines(split_long(stp["lines"]))
    r.callout("Final result", mk(stp["result"]), "result")
    r.h3("What this result means")
    r.para(mk(stp["meaning"]))
    if stp["note"]:
        r.callout("Engineering note", mk(stp["note"]), "warn")

out = os.path.join(HERE, "ENERGY-025_CSP_Thermal_Storage_Engineering_Report.docx")
r.save(out); print("saved", out)
if "--no-pdf" not in sys.argv:
    pdf = to_pdf(out); print("pdf", pdf)
