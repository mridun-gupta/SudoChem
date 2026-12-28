"""Section 4.11 (numerical method and software), references and appendices of the ENERGY-025 report (P24 Rev B)."""
import csv, os, re
from rpt_lib import n, fig, table, RUN, TESTRUN, ROOT

R = lambda c, i, f=".2f": n(("reg", c, i), f)


def rows(path):
    return list(csv.DictReader(open(os.path.join(ROOT, path), encoding="utf-8")))


def ch4_num():
    conv = []
    for c, lab in (("A", "Base"), ("B", "Alt-1"), ("C", "Alt-1 boundary"), ("D", "Alt-2")):
        mf = RUN[c] + "/manifest.json"
        conv.append((c + " " + lab, n(("re", mf, r'"hx_passes":(\d+)'), "int"), n(("re", mf, r'"hx_dP_change_Pa":([0-9.e-]+)'), ".2e"),
                     n(("re", mf, r'"pass":2,[^}]*"n_unconv":(\d+)'), "int"), n(("re", mf, r'"status":"([A-Z_]+)"'), "s")))
    ct = table(["Case", "E-201 fixed-point passes", "Last |ΔΔP| (Pa)", "Inner steps at iteration cap", "Run status"], conv,
               "Table 4.1 — Convergence record of the P23b runs (manifest.json of each run). COMPLETE_WITH_WARNINGS records the logged warnings (property extrapolation, inner iteration cap, EQ-V09 vacuum).",
               [14, 10, 12, 12, 22])
    mods = [("input_validation.m", "Schema, units to SI, bounds, provenance hashes; error IDs ENERGY025:input_validation:*"),
            ("property_models.m", "Water (IAPWS tables), T66 (SRC-03), N₂, air, solids; range checks and extrapolation warnings"),
            ("material_balance.m", "Overall and component mass balances, closure ε_m (EQ-A5.1, A7.12)"),
            ("energy_balance.m (+cycle)", "Daily cycle simulation to cyclic steady state; energy balance and KPIs"),
            ("entropy_exergy.m", "Entropy generation and exergy destruction by source; Gouy–Stodola check"),
            ("equipment_sizing.m (+vessel, +thermal, +hydraulics, +hx, +auxeq)", "Storage, heat loss, hydraulics, E-201, auxiliaries, datasheets; EQ-V09 vacuum check"),
            ("utilities_model.m", "Electricity, N₂, air, water, oil make-up, CO₂"),
            ("control_logic.m (+ctl)", "State machine, alarms, interlocks from control_config.json; CT-01…CT-25"),
            ("economics.m (+cost)", "CAPEX/OPEX/LCOH at both location factors"),
            ("sensitivity_optimisation.m (+sens)", "OAT studies S-01…S-16, M-1 LHS/PRCC, constrained optimisation"),
            ("validation_checks.m", "Closures, plausibility, constraints CON-01…16, benchmark comparison"),
            ("reporting_plots.m", "Tables, datasheets, plot data, results.json"),
            ("main.m", "Orchestration, convergence loop, run folder with manifest")]
    mt = table(["Module (A§20)", "Responsibility"], mods, "Table 4.2 — MATLAB modular architecture (05_matlab/src; full mapping in 05_matlab/docs/Module_Requirement_Map.csv).", [26, 60])
    return f"""
## 4.11 Numerical method

The workflow follows A§6 and project instructions §17 (Figure 4.1, the A§19 solver flowchart, redrawn in P24 to the as-built order of main.m; this closes DR-P24-01):

1. **Validate** inputs, units and bounds (input_validation.m); a phase check confirms the Base cushion keeps the hot water subcooled.
2. **Properties** from tabulated IAPWS-95 water data (0.02 K inverse grid), the T66 manufacturer table and solid correlations, with out-of-range errors.
3. **Size** the storage (Equations 4.1–4.6), evaluate heat loss (surface temperature by root finding to 10⁻¹⁰ K) and the hydraulic circuits (Colebrook by Newton iteration to |Δx| < 10⁻¹²).
4. **Simulate** the daily cycle with a fixed 60 s explicit step (1 440 steps), the coupled hot-zone/gas update by fixed-point iteration (tolerance 10⁻⁸ kg and 10⁻⁹ K, at most 30 iterations), repeated until **cyclic steady state** (|ΔT_end| < 10⁻⁴ K and |ΔM|/M < 10⁻⁷, at most 60 cycles; otherwise ENERGY025:cycle:notConverged).
5. **Design E-201** from the cycle flows and temperatures and feed its storage-side ΔP back to the hydraulics. Since P23b this **recycle is iterated** until two successive ΔP values differ by less than 100 Pa (at most 6 passes); otherwise the run is marked COMPLETE_NOT_CONVERGED, or stops in strict mode.
6. **Balances**, auxiliaries, utilities and economics; **validation checks**; **outputs** to a time-stamped run folder that is never overwritten.

Table 4.1 records the convergence of the four benchmark runs. In Case A, 17 of 1 440 steps per cycle reach the inner iteration cap when the vent/admission branch switches; the state is then held at the last gas evaluation, so mass is exact and the summed temperature residual is 0 K. Since P23b this is logged as a warning instead of passing silently. Convergence demonstrates that the equations are solved, not that the model is physically valid (Chapter 12).
{ct}
{fig("figures/Solver_Flowchart.png", "Figure 4.1 — Numerical solver and calculation flowchart, as built (A§19; 04_drawings/Solver_Flowchart.mmd v1.1).", height="22cm")}
## 4.12 Software architecture, GUI and Python migration

The engine is split into the 13 modules required by A§20 plus helper packages, with data, model, solver, GUI and reporting separated (Table 4.2). Each module header documents purpose, inputs, outputs, units, assumptions, dependencies, error IDs and tests. The calculation engine has no dependency on the GUI.

The GUI (05_matlab/gui/energy025_app.m) is a programmatic `uifigure` app with tabs for design basis, streams, operating conditions, storage vessel, hydraulics, equipment, balances, entropy and exergy, utilities, economics, automation, sensitivity and reports, unit-aware inputs, validation, run/reset, status and convergence messages, result tables and plots, datasheet export and warnings for assumed data. Its presenter logic passes 12 tests under Octave, but **the GUI itself has never been rendered**, because MATLAB was not available (OI-84).

A Python migration note (09_python_migration/Migration_Note.md) maps every module to NumPy, SciPy, pandas, Matplotlib and CoolProp. CoolProp covers water, N₂, air and T66; it does not cover the quartzite, sand and concrete fillers, so their tables are ported. Cantera, BioSTEAM and DWSIM were assessed and not adopted because no reaction occurs and none models stratified storage. The independent checks in Chapter 12 are already written in Python.
{mt}
"""


def references(md):
    cited = sorted(set(re.findall(r"SRC-\d+", md)), key=lambda s: int(s.split("-")[1]))
    reg = {r["Source ID"]: r for r in rows("01_registers/Source_Register.csv")}
    out = ["# References", "",
           "Only sources in 01_registers/Source_Register.csv are cited. The access status recorded in the register is given for each, because several were seen only as search snippets or are standard references that were not opened in this project.", ""]
    missing = []
    for s in cited:
        r = reg.get(s)
        if r is None:
            missing.append(s); continue
        url = r["DOI or URL (opened)"].strip()
        out.append(f"- **[{s}]** {r['Authors/organisation'].strip()}. *{r['Title'].strip()}*. {r['Publisher/journal'].strip()}, {r['Year'].strip()}."
                   + (f" {url}." if url and url.lower() not in ("n/a", "—", "-") else "") + f" Access status: {r['Status'].strip()}.")
    return "\n".join(out) + "\n", cited, missing


def appendices(md_so_far):
    rtm = [("A§1", "Purpose: modular model, reproducible calculations, feasible operating conditions", "Ch. 1, 4, 11; 05_matlab", "PASS", ""),
           ("A§2", "Design basis → flows, conditions, equipment, utilities, cost, control; base + 2 alternatives; operating window", "Ch. 1, 3, 5–11; Table 11.8", "PASS", "Window is not certified"),
           ("A§3", "Boundaries, steady state, start-up/shutdown, turndown, disturbance case, hazards", "Ch. 3, 9, 10", "PASS", ""),
           ("A§4", "Engineering inputs and data; assumptions marked and tested", "Ch. 1.4, 2.4; Appendix F; Ch. 11", "PASS", "Application, site and scale still user decisions"),
           ("A§5", "Governing equations and minimum balance/design equations", "Ch. 4 (Eq. 4.1–4.21); Appendix B", "PASS", "EQ-T01–T03 not implemented"),
           ("A§6", "Numerical algorithm incl. recycle iteration with logged residual", "Section 4.11; Table 4.1; Figure 4.1", "PASS", ""),
           ("A§7", "Material balances and closure", "Ch. 3.4, 8.2; Tables 3.1, 8.1", "PASS", "P22b-08 open (Alt medium closure)"),
           ("A§8", "Energy balance, duties, utilities", "Ch. 8.3; Table 8.2; Ch. 10", "PASS", ""),
           ("A§9", "Entropy balance", "Ch. 8.4; Table 8.3", "PASS", ""),
           ("A§10", "Exergy balance, ranking, two improvement measures", "Ch. 8.5–8.6; Tables 8.3–8.4", "PASS", ""),
           ("A§11", "Equipment selection, design calculations and datasheets", "Ch. 5–7; Appendix D; 03_calcs/Datasheets", "PASS", "Relief sizing NOT RUN (OI-41); vacuum open (OI-86)"),
           ("A§12", "PFD and P&ID-level sketch", "Figures 3.1, 3.2", "PASS", ""),
           ("A§13", "Automation and control, loop register", "Ch. 9.1–9.2; Appendix E.1", "PASS", ""),
           ("A§14", "PLC/DCS, HMI, sequence, alarms, failure simulation, BPCS vs SIS", "Ch. 9.3–9.7; Appendix E.2", "PASS", "IL-07 change awaits approval (OI-87); no SIL"),
           ("A§15", "Utilities, environment, waste, Indian regulatory checks", "Ch. 10", "PASS", "All regulatory items VERIFY"),
           ("A§16", "CAPEX screening", "Ch. 11.1–11.2", "PASS", "Class 4; LF uncertainty"),
           ("A§17", "OPEX screening", "Ch. 11.2; Table 11.3", "PASS", ""),
           ("A§18", "Sensitivity: ≥ 6 parameters, OAT and multivariable, constraints enforced", "Ch. 11.4–11.6", "PASS", "PRCC magnitudes not converged (OI-81)"),
           ("A§19", "Process, solver and automation flowcharts", "Figures 3.3, 4.1, 9.1", "PASS", "Solver flowchart redrawn as built (DR-P24-01 closed)"),
           ("A§20", "MATLAB modular architecture", "Section 4.12; 05_matlab/src", "PASS", "Run in Octave only"),
           ("A§21", "GUI prototype", "Section 4.12; 05_matlab/gui", "IN PROGRESS", "Never rendered; GT-01 NOT RUN (OI-84)"),
           ("A§22", "Variable dictionary and units", "Nomenclature; Appendix C", "PASS", ""),
           ("A§23", "Verification and validation", "Ch. 12", "PASS", "Model classified NOT VALIDATED as a whole; heat-loss validation FAIL"),
           ("A§24", "Python/open-source migration", "Section 4.12; 09_python_migration", "PASS", ""),
           ("A§25", "Technical report structure", "This report", "PASS", ""),
           ("A§26", "Final submission package", "P25", "IN PROGRESS", "Presentation and package audit follow this report"),
           ("A§27", "Acceptance checklist", "This report (OMML equations, symbols); P25 final audit", "IN PROGRESS", "Final audit in P25")]
    out = ["# Appendix A — Requirements traceability (assignment sections 1–27)", "",
           "The full matrix with 686 sub-requirements is 01_registers/RTM.csv; Table A.1 is the section-level summary updated to the P23b results. Status vocabulary per project instructions §3.", "",
           table(["Requirement", "Summary", "Evidence in this report", "Status", "Note"], rtm, "Table A.1 — Section-level requirements traceability.", [6, 34, 22, 8, 26])]
    # Appendix B equation register
    eqs = [(r["Eq ID"], r["Group"], r["MATLAB module"], r["Status"]) for r in rows("01_registers/Equation_Register.csv")]
    out += ["# Appendix B — Equation register index", "",
            "Table B.1 lists all 97 registered equations with their implementing module and the implementation status established by the P22b line-referenced audit and updated in P23b (01_registers/Equation_Register.csv; full variable definitions, units, assumptions, sources, ranges and dimensional checks are in the register).", "",
            table(["Eq ID", "Group", "Module", "Status"], eqs, "Table B.1 — Equation register status.", [8, 10, 18, 50])]
    vd = [(r["Symbol/tag"], r["Meaning"], r["SI unit"], r["MATLAB variable"], r["MATLAB module"]) for r in rows("01_registers/Variable_Dictionary.csv")]
    out += ["# Appendix C — Variable dictionary", "", "Table C.1 lists every symbol and tag with its SI unit and its MATLAB variable and module.", "", table(["Symbol / tag", "Meaning", "SI unit", "MATLAB variable", "Module"], vd,
            "Table C.1 — Variable dictionary (A§22; 01_registers/Variable_Dictionary.csv).", [10, 34, 12, 14, 14])]
    # Appendix D datasheets from engine CSVs
    out += ["# Appendix D — Equipment datasheets (engine values, P23b)", "",
            "The tables below are the numerical datasheet fields computed by the engine in the P23b runs. The descriptive fields required by A§11 (materials, connections and nozzles, instrumentation, utilities, relief and safeguards, footprint, access, standard to verify, assumptions and margins, normal and upset checks) are in the P11 datasheets in 03_calcs/Datasheets; where a P11 number differs from the engine value below, the engine value governs. DS_Base_TK-101A-D was corrected in P24 for the vacuum finding (OI-86). Values are PRELIMINARY ACADEMIC SIZING, not code-compliant (SR-6)."]
    sets = [("D.1 Base (Case A)", "A", ("TK-101A-D", "P-201A_B", "E-201", "E-701")),
            ("D.2 Alt-1 (Case B)", "B", ("TK-201", "P-101A_B", "P-201A_B", "E-201", "E-701")),
            ("D.3 Alt-2 (Case D)", "D", ("TES-301A-D", "P-201A_B", "E-201"))]
    k = 0
    listing = []
    for title, c, tags in sets:
        for tag in tags:
            k += 1; listing.append(f"Table D.{k} ({tag.replace('_', '/')}, {title.split(' ', 1)[1].split(' (')[0]})")
    out.append("The datasheets are " + ", ".join(listing) + ".")
    k = 0
    for title, c, tags in sets:
        out += ["", f"## {title}"]
        for tag in tags:
            p = f"{RUN[c]}/datasheets/{tag}.csv"
            rr = rows(p)[1:]
            k += 1
            body = []
            for r in rr:
                v = r["value"]
                try:
                    float(v); vs = n(("csv", p, {"item": r["item"]}, "value"), ".6g")
                except ValueError:
                    vs = n(("csv", p, {"item": r["item"]}, "value"), "s")
                body.append((r["item"], vs, r["unit"], r["note"]))
            out.append(table(["Item", "Value", "Unit", "Note"], body, f"Table D.{k} — {tag.replace('_', '/')} ({title.split(' ', 1)[1]}; {p.split('outputs/')[1]}).", [30, 16, 10, 30]))
    # Appendix E loop register full + alarms
    lr = [(r["Loop ID"], r["PV"], r["Sensor / principle"], r["MV"], r["Controller"], r["Alarm limits"], r["Interlocks"], r["Operator action"], r["Safe-state response"])
          for r in rows("01_registers/Loop_Register.csv")]
    out += ["# Appendix E — Loop, alarm and interlock registers", "", "Table E.1 completes the loop register of Table 9.1, and Table E.2 is the full alarm and interlock register.", "## E.1 Loop register (remaining fields)",
            table(["Loop", "PV", "Sensor / principle", "MV", "Controller", "Alarm limits", "Interlocks", "Operator action", "Safe-state response"], lr,
                  "Table E.1 — Loop register fields not shown in Table 9.1 (01_registers/Loop_Register.csv).", [6, 12, 12, 12, 10, 12, 8, 12, 12])]
    al = [(r["Tag"], r["Priority"], r["Set point"], r["Deadband"], r["Delay"], r["Cause"], r["Consequence"], r["Operator action"], r["Interlock action"], r["State-based suppression"], r["Case"])
          for r in rows("01_registers/Alarm_Interlock_Register.csv")]
    out += ["## E.2 Alarm and interlock register",
            table(["Tag", "Priority", "Set point", "Deadband", "Delay", "Cause", "Consequence", "Operator action", "Interlock", "Suppression", "Case"], al,
                  "Table E.2 — Alarm and interlock register, all 50 alarms (01_registers/Alarm_Interlock_Register.csv).", [8, 6, 10, 5, 4, 12, 12, 12, 8, 10, 4])]
    # Appendix F assumptions cited
    ids = sorted(set(re.findall(r"\bA-\d{3}r?\b", md_so_far)), key=lambda s: (int(re.sub(r"\D", "", s)), s))
    reg = {r["ID"]: r for r in rows("01_registers/Assumptions.csv")}
    af, miss = [], []
    for a in ids:
        r = reg.get(a)
        if r is None: miss.append(a); continue
        af.append((a, r["Description"], r["Value"], r["Unit"]))
    out += ["# Appendix F — Assumptions cited in this report", "",
            "Table F.1 lists every assumption ID cited in the text, with its value from 01_registers/Assumptions.csv. All are [ASSUMED-ILLUSTRATIVE] unless the register states otherwise.", "",
            table(["ID", "Description", "Value", "Unit"], af, "Table F.1 — Assumptions cited.", [6, 50, 20, 8])]
    out += ["# Appendix G — Reproduction", "",
            "From `05_matlab/` in GNU Octave 8.4 or MATLAB R2020b+: `START_HERE` (adds paths and runs Case A), `results = main('A')` (or 'B', 'C', 'D'), `run_tests('all')`. Each run writes `outputs/<stamp>_<case>_<hash>/` with tables, datasheets, plot data, `results.json`, `manifest.json` and `run.log`. The independent checks are `python3 06_tests/independent/indep_caseA.py` and `indep_p22b.py` (CoolProp 8). This report is rebuilt with `python3 07_report/src/make_figures.py && python3 07_report/src/build_report.py && python3 07_report/src/crosscheck_numbers.py` (pandoc 3.1, LibreOffice, Graphviz, mermaid-cli)."]
    return "\n".join(out) + "\n", miss
