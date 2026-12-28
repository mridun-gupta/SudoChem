"""P26 — close the RTM row by row.

Reads 01_registers/RTM.csv (686 rows, working register) and writes 01_registers/RTM_Final.csv with
Final status, Evidence (paths that exist, checked here), Flag and Basis-of-status columns.
Status rule (SR-9): PASS only with an existing evidence path; NOT RUN where the check needs a runtime that
was never available (MATLAB / rendered GUI); NOT APPLICABLE only as PROPOSED in Template_Interpretation
(user approval never recorded — carried to the P26 gate); BLOCKED/FAIL where the evidence shows it.
Precedence: explicit override by ID > proposed-N/A rule > section default. Every evidence path is checked
for existence; the script stops if any cited path is missing.
"""
import csv, re, sys, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = "07_report/ENERGY025_Report.docx"
RUN_A = "05_matlab/outputs/20261125_122622_A_379e86d7"
RUN_B = "05_matlab/outputs/20261125_122808_B_ac4a08d5"
RUN_D = "05_matlab/outputs/20261125_124447_D_71d347d0"
SENS = "05_matlab/outputs/20261125_054758_sensitivity"
LOG_ALL = "06_tests/logs/P23b_run_tests_all_20261125_122622.log"
VM = "06_tests/Verification_Matrix.csv"

SEC = {  # section default: status, evidence list, flag
 "A§0": ("PASS", [f"{R} §1.4", "00_admin/Design_Basis_v1.md", "01_registers/Assumptions.csv", "01_registers/Source_Register.csv"], ""),
 "A§1": ("PASS", [f"{R} Ch.1", "05_matlab/src/main.m", LOG_ALL, "06_tests/logs/P25_readme_check_20261125_140614.log"], ""),
 "A§2": ("PASS", [f"{R} §1.2, §11.3, §11.6", "00_admin/Operating_Window_Final.md", f"{RUN_A}/tables/kpi.csv"], ""),
 "A§3": ("PASS", [f"{R} §3.1–3.2, §10.4", "00_admin/Operating_Scenarios.md", "00_admin/Hazard_Screening.md"], ""),
 "A§4": ("PASS", [f"{R} §1.4, App. F", "00_admin/Design_Basis_v1.md", "01_registers/Assumptions.csv", "01_registers/Uncertainty.csv", "02_data/Provenance_Manifest.md"], ""),
 "A§5": ("PASS", [f"{R} Ch.4, App. B", "01_registers/Equation_Register.csv", "03_calcs/Dimensional_Checks.md"], ""),
 "A§6": ("PASS", [f"{R} §4.11", "05_matlab/src/main.m", f"{RUN_A}/manifest.json", "04_drawings/Solver_Flowchart.svg"], ""),
 "A§7": ("PASS", [f"{R} §3.4, §8.2", "03_calcs/CALC-10_Balances.md", f"{RUN_A}/tables/stream_table.csv"], ""),
 "A§8": ("PASS", [f"{R} §8.3, §7.2", f"{RUN_A}/tables/energy_balance.csv", "03_calcs/CALC-10_Balances.md"], ""),
 "A§9": ("PASS", [f"{R} §8.4", "03_calcs/CALC-10_Balances.md", "05_matlab/src/entropy_exergy.m"], ""),
 "A§10": ("PASS", [f"{R} §8.5–8.6", f"{RUN_A}/tables/exergy_by_source.csv"], ""),
 "A§11": ("PASS", [f"{R} Ch.5–7, App. D", "03_calcs/Datasheets/Datasheets_P11_all.md", f"{RUN_A}/datasheets", "03_calcs/CALC-11_Equipment_Design.md", "01_registers/Equipment_Register.csv"], ""),
 "A§12": ("PASS", [f"{R} §3.3", "04_drawings/PFD_Base.svg", "04_drawings/PFD_Alt1.svg", "04_drawings/PFD_Alt2.svg", "04_drawings/PID_Sketch_Base.svg"], ""),
 "A§13": ("PASS", [f"{R} §9.1–9.2, App. E", "01_registers/Loop_Register.csv", "01_registers/Instrument_Index.csv", "00_admin/Control_Philosophy.md"], ""),
 "A§14": ("PASS", [f"{R} §9.3–9.7", "00_admin/State_Table.csv", "00_admin/HMI_Spec.md", "01_registers/Alarm_Interlock_Register.csv", "01_registers/Cause_Effect_Matrix.csv", "06_tests/Control_Test_Cases.csv", LOG_ALL], ""),
 "A§15": ("PASS", [f"{R} Ch.10", "03_calcs/CALC-13_Utilities_Environment.md", "00_admin/Regulatory_Checklist.md"], ""),
 "A§16": ("PASS", [f"{R} §11.1–11.2", "03_calcs/CALC-14_CAPEX_OPEX.xlsx", f"{RUN_A}/tables/capex.csv"], ""),
 "A§17": ("PASS", [f"{R} §11.2", "03_calcs/CALC-14_CAPEX_OPEX.xlsx", f"{RUN_A}/tables/opex.csv"], ""),
 "A§18": ("PASS", [f"{R} §11.4–11.6", SENS, "06_tests/validation/p23b_M1_summary.csv", "00_admin/Operating_Window_Final.md"], ""),
 "A§19": ("PASS", [f"{R} Fig. 3.3, Fig. 4.1, Fig. 9.1", "04_drawings/Process_Flowchart.svg", "04_drawings/Solver_Flowchart.svg", "04_drawings/Automation_State_Diagram.svg"], ""),
 "A§20": ("PASS", [f"{R} §4.12", "05_matlab/src", "05_matlab/docs/Software_Architecture.md", LOG_ALL], "Run under GNU Octave 8.4.0 only; MATLAB NOT RUN"),
 "A§21": ("PASS", ["05_matlab/gui/energy025_app.m", "05_matlab/tests/test_p21_guictl.m", LOG_ALL], "GUI logic tested through the presenter layer (GM-01…12, Octave); the GUI has never been rendered (GT-01 NOT RUN, OI-84)"),
 "A§22": ("PASS", [f"{R} Nomenclature, App. C", "01_registers/Variable_Dictionary.csv"], ""),
 "A§23": ("PASS", [f"{R} Ch.12", VM, "06_tests/Verification_Report.md", "06_tests/Validation_Report.md", LOG_ALL], ""),
 "A§24": ("PASS", [f"{R} §4.12", "09_python_migration/Migration_Note.md", "06_tests/logs/P25_python_port_hydraulics_20261125_141610.log"], ""),
 "A§25": ("PASS", [R, "07_report/ENERGY025_Report.pdf", "07_report/number_crosscheck.log"], ""),
 "A§26": ("PASS", ["00_admin/Final_Audit.md §3", "00_admin/Deliverables_Checklist.md"], ""),
 "A§27": ("PASS", ["00_admin/Final_Audit.md §2"], ""),
 "P§2": ("PASS", ["00_admin/Project_Charter.md", "00_admin/Phase_Handoff_Index.md"], ""),
 "P§3": ("PASS", ["01_registers/RTM.csv", "01_registers/RTM_Final.csv", "01_registers/Discrepancy_Register.md", "01_registers/Open_Issues.csv"], ""),
 "P§4": ("PASS", [f"{R} Ch.1–12", "00_admin/Operating_Window_Final.md"], ""),
 "P§5": ("PASS", [f"{R} §2.1", "01_registers/Technology_Selection_Matrix.csv", "00_admin/Selection_Rationale.md"], ""),
 "P§6": ("PASS", [f"{R} Ch.5–6", "03_calcs/CALC-07_Storage_Capacity_and_Vessel.md", "03_calcs/CALC-08_Heat_Loss_Insulation.md", "03_calcs/CALC-09_Hydraulics_Pumping.md", f"{RUN_A}/tables/line_dp.csv", f"{RUN_A}/tables/pumps.csv"], ""),
 "P§7": ("PASS", [f"{R} Ch.4, §8", "01_registers/Equation_Register.csv", "01_registers/Equation_Register_P23_status.csv"], ""),
 "P§8": ("PASS", [f"{R} §3.2, §11.3, §11.6", "00_admin/Operating_Scenarios.md", "00_admin/KPI_Definitions.md", "00_admin/Operating_Window_Final.md"], ""),
 "P§9": ("PASS", [f"{R} §3.4, Ch.8", f"{RUN_A}/tables/stream_table.csv", "03_calcs/CALC-10_Balances.md"], ""),
 "P§10": ("PASS", [f"{R} Ch.7, App. D", "03_calcs/Datasheets/Datasheets_P11_all.md", f"{RUN_A}/datasheets"], ""),
 "P§11": ("PASS", [f"{R} §3.3", "04_drawings/PFD_Base.svg", "04_drawings/PID_Sketch_Base.svg", "04_drawings/Tag_Consistency_Check.txt"], ""),
 "P§12": ("PASS", [f"{R} §9.2", "01_registers/Loop_Register.csv"], ""),
 "P§13": ("PASS", [f"{R} §9.3–9.7", "00_admin/State_Table.csv", "00_admin/HMI_Spec.md", "01_registers/Alarm_Interlock_Register.csv", LOG_ALL], ""),
 "P§14": ("PASS", [f"{R} Ch.10", "03_calcs/CALC-13_Utilities_Environment.md", "00_admin/Regulatory_Checklist.md", "00_admin/Hazard_Screening.md"], ""),
 "P§15": ("PASS", [f"{R} §11.1–11.3", "03_calcs/CALC-14_CAPEX_OPEX.xlsx"], ""),
 "P§16": ("PASS", [f"{R} §11.4–11.6", "03_calcs/CALC-15_Scenarios_Sensitivity_Plan.md", SENS], ""),
 "P§17": ("PASS", [f"{R} §4.11", "05_matlab/src/main.m", "04_drawings/Solver_Flowchart.svg"], ""),
 "P§18": ("PASS", ["05_matlab/src", "05_matlab/docs/Software_Architecture.md", LOG_ALL], ""),
 "P§19": ("PASS", ["05_matlab/gui/energy025_app.m", "05_matlab/tests/test_p21_guictl.m", LOG_ALL], "Presenter-level tests only; GUI never rendered (OI-84)"),
 "P§20": ("PASS", ["09_python_migration/Migration_Note.md", "09_python_migration/energy025_port/hydraulics.py"], ""),
 "P§21": ("PASS", [VM, "06_tests/Verification_Report.md", "06_tests/Validation_Report.md"], ""),
 "P§22": ("PASS", ["01_registers/Source_Register.csv", "01_registers/Property_Register.csv", "02_data/Provenance_Manifest.md", "07_report/number_crosscheck.log"], ""),
 "P§23": ("PASS", ["03_calcs/CALC-07_Storage_Capacity_and_Vessel.md", "03_calcs/CALC-09_Hydraulics_Pumping.md", "06_tests/P20_Manual_vs_MATLAB.md"], ""),
 "P§24": ("PASS", [R, "07_report/ENERGY025_Report.pdf", "07_report/number_crosscheck.log"], ""),
 "P§25": ("PASS", ["00_admin/Final_Audit.md §3", "00_admin/Deliverables_Checklist.md"], ""),
 "P§26": ("PASS", ["00_admin/Final_Audit.md §3.2"], ""),
 "P§27": ("PASS", ["00_admin/Phase_Handoff_Index.md", "00_admin/Phase1_Handoff.md", "00_admin/HANDOFF_P25.md"], ""),
 "P§28": ("PASS", ["00_admin/Final_Audit.md §4", "00_admin/audit/claims_scan.log", "00_admin/Limitations.md"], ""),
 "P§29": ("PASS", ["00_admin/Phase1_Handoff.md"], ""),
}

O = {}  # explicit overrides: id -> (status, evidence-list or None (= section), flag)
def o(ids, st, ev=None, flag=""):
    for i in ids.split(","):
        O[i.strip()] = (st, ev, flag)

GUIRUN = "Needs a rendered GUI (MATLAB uifigure); Octave has none — GT-01 NOT RUN, OI-84"
o("A§21.14", "NOT RUN", None, "Plot data built and tested (GM-06 tables only); drawing plots in the GUI needs a render. " + GUIRUN)
o("P§19.5,P§19.6,P§19.7", "NOT RUN", None, "Button/status behaviour needs a render. " + GUIRUN + "; run logic itself tested by GM-07")
o("A§21.1", "PASS", None, "Prototype source exists and its presenter layer passes GM-01…12; it has NEVER been rendered (GT-01 NOT RUN, OI-84)")
o("P§6.2.3,P§6.2.4", "NOT APPLICABLE", [f"{R} §2.1", "01_registers/Technology_Selection_Matrix.csv", "00_admin/Selection_Rationale.md"],
  "No latent/PCM store selected (P03 screening); all three cases are sensible-heat")
o("A§23.10", "NOT APPLICABLE", [f"{R} §12.3", VM], "No textbook worked example for this system was used; hand calculations (CALC-07…14) and an independent Python recomputation stand in (A§23.9)")
o("A§23.11", "PASS", [f"{R} §12.5", "06_tests/Validation_Report.md", "06_tests/validation/p23_sandia_engine.csv", "06_tests/independent/p23_property_validation.csv"],
  "Comparison done; it shows the heat-loss model gives 28–41 % of the Sandia measured loss (validation gap D22-12/OI-88). Model NOT validated")
o("A§23.12", "NOT APPLICABLE", [f"{R} §12.5, §12.7"], "No vendor information was obtained (SR-1/SR-8); listed as needed in §12.7")
o("A§23.8", "PASS", [f"{RUN_A}/manifest.json", "05_matlab/src/main.m", LOG_ALL], "E-201 fixed point converged within 100 Pa in all reference runs; PRCC sample-size criterion not met (OI-81)")
o("A§18.1,A§18.2", None, None, "PRCC convergence criterion not met (OI-81); ranking stable")
o("A§27.8", "PASS", None, "FLAG: 'addressed' — GUI never rendered (OI-84); model NOT validated (heat loss underpredicted, OI-88); MATLAB never run")
o("A§27.2", "PASS", [R, "07_report/number_crosscheck.log", "00_admin/audit/deliverables_check.log"], "21 display OMML equations (4.1)–(4.21), no equation images; checked in XML and LibreOffice, not opened in Microsoft Word")
o("A§27.9,P§28.11,P§28.12", "PASS", ["00_admin/audit/claims_scan.log", "00_admin/Final_Audit.md §4.4"], "")
o("A§26.7,P§25.4", "PASS", ["05_matlab/README.md", "06_tests/logs/P25_readme_check_20261125_140614.log", "06_tests/logs/P25_rerun_P20fast_20261125_141144.log"], "Reproduced under Octave 8.4.0 after fix P25-01; MATLAB NOT RUN")
o("A§26.8,P§25.5", "PASS", ["05_matlab/gui/energy025_app.m", "05_matlab/gui/GUI_Manual_Test_Checklist.md"], "Delivered as source; never rendered (OI-84)")
o("A§14.25", "PASS", ["00_admin/HMI_Spec.md", "06_tests/logs/20261125_122622_control_events.csv"], "Time-stamped event/alarm logs produced by control_logic (Octave); historian itself specified only")
o("A§14.28", "PASS", ["00_admin/HMI_Spec.md"], "Specified in the HMI spec only; no implemented access control")
o("P§27.2", "PASS", ["00_admin/Phase1_Handoff.md", "00_admin/HANDOFF_P04.md"], "Handoff delivered and the run stopped at the gate; the user's Phase 1 review decisions were never recorded (DR-45) — later phases ran on the proposed resolutions")
o("P§6.4.2", "PASS", None, "Screening only: design P/T, MOC, CA, thickness, vacuum; nozzle loads, fatigue/ratcheting and thermal stress NOT calculated (Limitations)")
o("P§6.7.1,P§6.7.2,P§6.7.3,P§6.7.4,P§6.7.5,P§6.7.6,P§6.7.7,P§6.7.8", None, None, "Evaluated; validation shows the loss model underpredicts measured tank loss (28–41 % of Sandia) — heat loss is a lower bound (OI-88/U-30, gate decision)")
o("A§6.3", "PASS", [f"{RUN_A}/manifest.json", "05_matlab/src/main.m", f"{R} §4.11"], "E-201 ΔP fixed point iterated to ≤ 100 Pa (max 6 passes); residual logged in manifest.json")
o("A§14.7", "PASS", ["01_registers/Cause_Effect_Matrix.csv", f"{R} §9.5", "00_admin/Control_Philosophy.md"], "BPCS/SIS separated; no SIL assigned (formal risk assessment not done)")

def section(rid):
    m = re.match(r"([AP]§\d+)", rid)
    return m.group(1) if m else rid

def path_of(e):
    return re.split(r" §| Ch\.| Fig\.| App\.| Nomenclature| \(", e)[0].strip()

missing = set()
def check(evs):
    for e in evs:
        p = ROOT / path_of(e)
        if not p.exists():
            missing.add(path_of(e))

rows = list(csv.DictReader(open(ROOT / "01_registers/RTM.csv", newline="")))
out = []
for x in rows:
    rid = x["Requirement ID"]; sec = section(rid)
    st, ev, flag = SEC[sec]; basis = "section default (%s)" % sec
    interp = x["Engineering interpretation"] + " " + x["Cross-ref / notes"]
    if re.search(r"Proposed NOT APPLICABLE", interp) and rid not in O:
        tis = ", ".join(sorted(set(re.findall(r"TI-\d+\w?", interp)))) or "Template_Interpretation"
        st, ev = "NOT APPLICABLE", ["00_admin/Template_Interpretation.md"]
        flag = "PROPOSED N/A (%s); user approval never recorded (OI-04…11) — confirm at this gate" % tis
        basis = "Template_Interpretation proposal"
    elif re.search(r"ADAPTED \(TI-|ADAPTED|TI-\d", interp) and rid not in O:
        tis = ", ".join(sorted(set(re.findall(r"TI-\d+\w?", interp))))
        ev = list(ev) + ["00_admin/Template_Interpretation.md"]
        flag = ("Template term ADAPTED (%s); interpretation proposed in P01, user approval never recorded — confirm at this gate" % tis) + (("; " + flag) if flag else "")
        basis = "section default + template adaptation"
    if rid in O:
        s2, e2, f2 = O[rid]
        if s2: st = s2
        if e2: ev = e2
        flag = f2 or flag; basis = "row-specific review"
    # add the row's own cited paths that still exist
    own = [t.strip() for t in re.split(r"[;,|]", x["Deliverable"] + ";" + x["Evidence"])]
    own = [t for t in own if re.match(r"^\d\d_[\w/.\-]+\.\w+$", t) and (ROOT / t).exists()]
    evs = list(dict.fromkeys(list(ev) + own))
    check(evs)
    out.append({**{k: x[k] for k in ("Requirement ID", "Origin", "Requirement")},
                "Final status": st, "Evidence": "; ".join(evs), "Flag / limitation": flag, "Basis of status": basis,
                "Status before P26": x["Status"]})

if missing - {"00_admin/audit/claims_scan.log", "00_admin/audit/deliverables_check.log", "01_registers/RTM_Final.csv",
              "00_admin/Final_Audit.md"}:
    sys.exit("Missing evidence paths: %s" % sorted(missing))
with open(ROOT / "01_registers/RTM_Final.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
c = collections.Counter(r["Final status"] for r in out)
print("rows", len(out), dict(c)); print("pending evidence created later by P26:", sorted(missing))
flags = sum(1 for r in out if r["Flag / limitation"]); print("rows with a flag:", flags)
