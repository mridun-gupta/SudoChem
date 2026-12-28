"""Chapters 9–14 of the ENERGY-025 report (P24 Rev B): automation, utilities/safety, economics, V&V, limitations, recommendations."""
import csv, os
from rpt_lib import n, eq, fig, table, RUN, SENS, TESTRUN, ROOT

R = lambda c, i, f=".2f": n(("reg", c, i), f)
M1 = "06_tests/validation/p23b_M1_summary.csv"
m1 = lambda c, k, col, f=".2f": n(("csv", M1, {"case": c, "KPI": k}, col), f)


def rows(path):
    return list(csv.DictReader(open(os.path.join(ROOT, path), encoding="utf-8")))


def ch9():
    lr = [(r["Loop ID"], r["PV"], r["Final element"], r["Set point / range"], r["Failure position"], r["Case"]) for r in rows("01_registers/Loop_Register.csv")]
    lt = table(["Loop", "Process variable", "Final element", "Set point / range", "Failure position", "Case"], lr,
               "Table 9.1 — Control-loop register, condensed (01_registers/Loop_Register.csv, 26 loops; all fields including sensor, controller, alarm limits, interlocks, operator action and safe state are in Appendix E.1).",
               [7, 22, 18, 24, 14, 6])
    st = [(r["State"], r["Name"], r["Entry conditions / permissives"], r["Exit / transitions"], r["Timeouts"], r["Abort → target"]) for r in rows("00_admin/State_Table.csv")]
    stt = table(["State", "Name", "Entry conditions / permissives", "Exit / transitions", "Timeouts", "Abort → target"], st,
                "Table 9.2 — Operating state machine (00_admin/State_Table.csv; restart conditions, alarm handling and safe state per state are in the source file).",
                [4, 12, 24, 26, 14, 14])
    ce = []
    for r in rows("01_registers/Cause_Effect_Matrix.csv"):
        acts = [k for k, v in r.items() if k not in ("Interlock", "Cause", "Classification") and v and v.strip().startswith("X")]
        ce.append((r["Interlock"], r["Cause"], "; ".join(f"{a} ({r[a].strip()})" if r[a].strip() != "X" else a for a in acts), r["Classification"]))
    cet = table(["Interlock", "Cause", "Effects (actions marked X in the matrix)", "Classification"], ce,
                "Table 9.4 — Cause-and-effect matrix written as action lists (01_registers/Cause_Effect_Matrix.csv; IL-07 includes the P23b change pending approval, OI-87).",
                [6, 26, 46, 12])
    al = [(r["Tag"], r["Set point"], r["Deadband"], r["Delay"], r["Cause"], r["Operator action"], r["Interlock action"])
          for r in rows("01_registers/Alarm_Interlock_Register.csv") if r["Priority"].startswith("1")]
    alt = table(["Tag", "Set point", "Deadband", "Delay", "Cause", "Operator action", "Interlock"], al,
                "Table 9.3 — Priority-1 (critical) alarms (01_registers/Alarm_Interlock_Register.csv; all 50 alarms with priority, consequence, suppression and first-out group are in Appendix E.2).",
                [9, 16, 5, 5, 22, 20, 12])
    ct = []
    cr = rows(TESTRUN + "/control_results.csv")
    summ = {r["Test_ID"]: r["Status"] for r in rows(TESTRUN + "/summary.csv")}
    for r in rows("06_tests/Control_Test_Cases.csv"):
        tid = r["Test ID"]
        crit = [x for x in cr if x["Test_ID"] == tid]
        ct.append((tid, r["Scenario"], r["Case"], r["Expected final state"],
                   n(("count", TESTRUN + "/control_results.csv", {"Test_ID": tid, "Status": "PASS"}), "int") + "/" + n(("count", TESTRUN + "/control_results.csv", {"Test_ID": tid}), "int"),
                   n(("csv", TESTRUN + "/summary.csv", {"Test_ID": tid}, "Status"), "s")))
    ctt = table(["Test", "Scenario", "Case", "Expected final state", "Criteria met", "Status"], ct,
                "Table 9.5 — Control-logic test results, P23b run (06_tests/Control_Test_Cases.csv; outputs/test_runs/20261125_122622/control_results.csv and summary.csv).",
                [5, 34, 5, 22, 6, 6])
    return f"""
# 9 Automation philosophy, loop register, sequence and alarm matrix

## 9.1 Control philosophy

The system is controlled by a PLC or DCS with remote I/O and a SCADA/HMI server (00_admin/Control_Philosophy.md). Protection is layered: (1) process design (cold-leg pumps, subcooling, minimum ullage); (2) the basic process control system (BPCS) with regulatory loops, sequences, alarms and interlocks IL-01…IL-17; (3) alarms with operator response; (4) **candidate** independent safety functions SIF-1…SIF-5 and ESD-1 on separate sensors and logic; (5) mechanical relief; (6) mitigation. The safety functions are **candidates only**: no HAZOP, LOPA or SIL determination has been made, so no SIL is assigned and no risk reduction is claimed (A§14).

Final elements fail to a safe position: charge isolation XV-101/103 fail closed, divert XV-102 fails to divert, N₂ admit and vent valves PV-601A/B fail closed, the minimum-flow valve FV-401 fails open and the pumps stop on loss of power or I/O. The heat source (outside the boundary) receives a remote flow set point and a heartbeat and must divert or stop by its own logic when XV-101 closes (interface agreement OI-43). The user plant receives a "storage available / off-spec / backup required" signal.

## 9.2 Loop register

Table 9.1 lists the 26 loops and monitoring points: charge flow (FIC-101), delivered temperature by VFD speed (TIC-302 cascading to SIC-201), cushion pressure split-range admit/vent (PIC-601), vessel levels (LIC-101), minimum flow (FIC-401), differential pressure across strainers and E-201 (PDI-201/202), pump vibration (VI-201), stratification profiles (TI-101), vent-condenser and gas analysis (TIC-701, AI-701, AI-601 oxygen for N₂ asphyxiation), make-up level, heat tracing, foundation temperature (Alt), valve position monitoring and ESD-1.
{lt}
## 9.3 Operating modes and state machine

The modes required by A§14 and project instructions §13 (manual, maintenance, automatic, start-up, normal, charging, holding, discharging, shutdown, emergency) are implemented as the state machine of Table 9.2 and Figure 9.1, with permissives, transitions, timeouts and abort targets. Cleaning/regeneration is interpreted as drain-down and refill for inspection (S10).
{stt}
{fig("figures/Automation_State_Diagram.png", "Figure 9.1 — Automation state and sequence diagram (A§19; 04_drawings/Automation_State_Diagram.mmd).", width="16.5cm")}
## 9.4 Alarms

The alarm philosophy follows an ISA-18.2-style structure (VERIFY): four priorities, a dead band and on-delay for every alarm, state-based suppression (charge alarms only in charging states, pump alarms masked while the pump is stopped), first-out groups and consequential-alarm suppression after a trip. Critical alarms are never suppressed; shelving is time-limited and audited. The register holds {n(("count", "01_registers/Alarm_Interlock_Register.csv", {}), "int")} alarms: {n(("count", "01_registers/Alarm_Interlock_Register.csv", {"Priority": "1-Critical"}), "int")} critical, {n(("count", "01_registers/Alarm_Interlock_Register.csv", {"Priority": "2-High"}), "int")} high, {n(("count", "01_registers/Alarm_Interlock_Register.csv", {"Priority": "3-Medium"}), "int")} medium and {n(("count", "01_registers/Alarm_Interlock_Register.csv", {"Priority": "4-Low"}), "int")} low. Table 9.3 lists the critical ones.
{alt}
## 9.5 Interlocks and cause-and-effect matrix

Table 9.4 gives the 16 interlocks. **IL-07 (low-low discharge flow)** was changed in P23b after test CT-09 failed in P22b: the C&E parser had silently dropped the qualified pump-trip mark, and the FALL-201 set point (1.5 kg/s) lay below the 20 % demand flow (1.54 kg/s), so a stuck-closed minimum-flow valve at turndown was never detected. IL-07 now trips the running pump, signals the user backup and sends the sequence to HOLD, and FALL-201 for Base is 1.9 kg/s (1.5 kg/s for the oil cases). This change is implemented and tested but **awaits user approval (OI-87)**.
{cet}
## 9.6 HMI and records

The HMI (00_admin/HMI_Spec.md) has an overview with state of charge and active mode, equipment faceplates (vessels, pumps, E-201, cushion system), trends (stratification profiles, cushion pressure, delivered temperature, ΔP across E-201 and strainers), an alarm summary with active interlocks and first-out indication, operator guidance per state, and time-stamped cycle reports (the assignment's "batch/shift report" and "lot identity" are interpreted as the daily cycle). Access is role-based with an audit trail of set-point changes, overrides and shelving.

## 9.7 Simulated failures and control tests

The control logic is tested against a first-order plant proxy (logic verification, not process dynamics). The 25 test cases cover utility loss (power, heat tracing, N₂, communications), sensor failure (frozen, out-of-range, drift), actuator failure, pump trip, off-spec operation, level, pressure and temperature excursions and ESD (Table 9.5). In the P23b run all 25 pass ({n(("count", TESTRUN + "/control_results.csv", {"Status": "PASS"}), "int")} of {n(("count", TESTRUN + "/control_results.csv", {}), "int")} criteria). CT-09 now reaches the safe HOLD state (S4) {n(("re", TESTRUN + "/control_results.csv", r'CT-09,Base,"time to final state","[^"]*","(\d+\.\d+) s"'), ".1f")} s after the condition onset, against a 20 s criterion. These results verify the logic as configured; they do not validate it against a plant, a FAT or hardware-in-the-loop testing.
{ctt}
"""


def ch10():
    ut = table(["Utility or output (per year)", "Base", "Alt-1", "Alt-2", "Basis"], [
        ("Electricity, all TES loads (MWh_e)", R("A", "A-U01", ".1f"), R("B", "B-U01", ".1f"), R("D", "D-U01", ".1f"), "Pumps, N₂ generation, controls (1.5 kW assumed, A-132), tracing, fans"),
        ("  of which circulation pumps (MWh_e)", n(("expr", "w*300", {"w": ("reg", "A", "A-E11")}), ".2f"), n(("expr", "w*300", {"w": ("reg", "B", "B-E11")}), ".2f"),
         n(("expr", "w*300", {"w": ("reg", "D", "D-E11")}), ".2f"), "W_el per cycle × 300 cycles"),
        ("Inert gas N₂ (t)", R("A", "A-U02", ".2f"), R("B", "B-U02", ".2f"), R("D", "D-U02", ".3f"), "Base cushion; Alt blankets"),
        ("Instrument air (Nm³)", n(("json", "03_calcs/CALC-13_results.json", "Base/annual/IA_Nm3"), ".0f"), n(("json", "03_calcs/CALC-13_results.json", "Alt-1/annual/IA_Nm3"), ".0f"),
         n(("json", "03_calcs/CALC-13_results.json", "Alt-2/annual/IA_Nm3"), ".0f"), "Spring-return pneumatic actuators (A-135)"),
        ("Demineralised water (t)", n(("json", "03_calcs/CALC-13_results.json", "Base/water/DM_total_t_yr"), ".1f"), "0", "0", "Base make-up with E-701 plus one vessel refill per year"),
        ("Cooling water (m³)", n(("json", "03_calcs/CALC-13_results.json", "Base/water/CW_SC701_m3_yr"), ".1f"), "0", "0", "Sample cooler only"),
        ("Heat-transfer oil make-up (t)", "0", n(("json", "03_calcs/CALC-13_results.json", "Alt-1/consumables/oil_makeup_t_yr_with_E701_return"), ".2f"),
         n(("json", "03_calcs/CALC-13_results.json", "Alt-2/consumables/oil_makeup_t_yr_with_E701_return"), ".3f"), "Degradation 1 %/yr (A-111) plus vent loss"),
        ("Thermal loss to ambient (MWh_th)", R("A", "A-U03", ".1f"), R("B", "B-U03", ".1f"), R("D", "D-U03", ".1f"), "Vessels and lines, model values (lower bound)"),
        ("Grid CO₂ of TES electricity (t)", R("A", "A-U04", ".1f"), R("B", "B-U04", ".1f"), R("D", "D-U04", ".1f"), "Grid factor 0.675 tCO₂/MWh (SRC-21; CALC-13), sensitivity 0.71 (SRC-63)"),
        ("Spent oil (hazardous waste, t)", "0", n(("json", "03_calcs/CALC-13_results.json", "Alt-1/waste/spent_oil_t_yr_if_condensate_returned"), ".2f"),
         n(("json", "03_calcs/CALC-13_results.json", "Alt-2/waste/spent_oil_t_yr"), ".3f"), "Used oil under HOWM Rules 2016 (SRC-58)"),
        ("Steam / fuel / refrigeration / solvents", "0", "0", "0", "Not applicable: no fired equipment or solvents inside the boundary"),
    ], "Table 10.1 — Annual utilities and environmental outputs (engine regression rows *-U01…U04 and *-E11; other rows 03_calcs/CALC-13_results.json).", [26, 9, 9, 9, 34])
    hz = [("HZ-03", "Overpressure of the gas-cushioned vessels", "Base", "PIC-601 split range, PAHH-601 → SIF-3 candidate, PSV-101A–D (sizing NOT RUN, OI-41)"),
          ("HZ-05", "Vacuum on cool-down (N₂ supply lost)", "All", "**New P23b finding:** Base 0.62 bar(a), Alt-1 0.16 bar(a) at 2 °C (EQ-V09). PAL/PALL-601 alarms; N₂ backup, vacuum relief or external-pressure rating to decide (OI-86)"),
          ("HZ-06", "Hot-water leak (21 % of released hot-zone water flashes)", "Base", "LALL-101x → SIF-2 candidate; isolation XV-1x1/x2; personnel exclusion"),
          ("HZ-07/11", "Hot-oil spill and fire (oil above flash and fire points)", "Alt-1/2", "Bunding (≈135 m³ for Alt-1), fire-safe valves, no porous insulation at leak points, fire protection to define (RC-13)"),
          ("HZ-08", "Medium degradation (oil cracking; water chemistry)", "All", "TAHH limits, sampling, vent condenser; oil analysis"),
          ("HZ-09", "Freezing / cold oil", "All", "Tracing on dead legs (Base); drain-back and tracing after > 68 h outages below 11 °C (Alt)"),
          ("HZ-10", "Thermal burns", "All", "Personnel-protection insulation (surface ≤ 60 °C at 49 °C calm, CON-09); guarded sample points"),
          ("HZ-13", "Loss of circulation", "All", "Standby pump, IL-07 (P23b change), user-backup signal"),
          ("HZ-14", "Thermal cycling, fatigue, ratcheting", "All", "Not calculated; VERIFY in detailed design (≈ 7 500 cycles; Alt-1 ratcheting R-04)"),
          ("HZ-15", "Foundation overheating", "Alt-1/2", "Foundation air cooling FC-301 must run while the store is hot (soil 119/129 °C uncooled)"),
          ("HZ-16", "Pump dry-running / cavitation", "All", "PALL-201, LALL, minimum-flow line; Alt-1 restart only on warm suction (OI-83)"),
          ("HZ-18", "E-201 tube rupture", "All", "Base: 23 bar(a) storage water into 15 bar(a) user side → user-side relief; Alt: water flashing in hot oil"),
          ("HZ-19", "Asphyxiation by N₂", "Mainly Base", "AAH-601 oxygen monitoring, vent routing, confined-space procedures"),
          ("HZ-20", "Water hammer / steam pockets after cushion loss", "Base", "PALL-601 → IL-04, SIF-5 candidate")]
    hzt = table(["ID", "Hazard", "Case", "Safeguards and status"], hz,
                "Table 10.2 — Preliminary hazard screening, principal items (00_admin/Hazard_Screening.md, 21 items; not a HAZOP).", [6, 26, 7, 50])
    return f"""
# 10 Utilities, environmental considerations and safety screening

## 10.1 Utilities

Table 10.1 summarises the annual utilities. The system needs no steam, fuel or refrigeration inside the boundary: heat comes from the CSP interface (about {R("A", "A-E03", ".1f")} MWh_th per cycle for Base). Electricity is small. In Base and Alt-2 the largest electrical load is not pumping but controls and instrumentation (1.5 kW assumed continuously, A-132); Base also spends about 7 MWh/yr generating N₂ for the cushion. Alt-1 is dominated by the charge-return pump P-101, which lifts the return oil to the 5 bar(g) interface.
{ut}
## 10.2 Environment and waste

The main environmental output is heat loss to ambient, {R("A", "A-U03", ".0f")} MWh_th/yr for Base (model value; Chapter 12 suggests the real value may be 2–3.5 times higher). Other outputs are small: vented N₂ and steam through E-701 (Base), oil vapour condensed and returned (Alt-1), drains from sampling and the annual inspection refill (Base, about 69 t/yr of hot water to be cooled before discharge, RC-08), spent heat-transfer oil, which is "used oil" under the Hazardous and Other Wastes Rules 2016 (RC-09), and maintenance waste (insulation, filters). Recovery measures already in the design are the vent condenser (water and oil recovery), VFD pumping and drain-back of oil lines. The CPCB category of a storage plant attached to a host industry was not determined (RC-07, VERIFY).

## 10.3 Indian regulatory and standards checks

Section 2.3 lists the items that could change the design. None is confirmed; all 26 items in the checklist are VERIFY and need professional review. In particular, whether the Base gas-cushioned store falls under the Boilers Act 2025 or the SMPV(U) Rules 2016 (RC-01, RC-02) affects cost, approval time and possibly the choice of pressurisation. No compliance with any statute or standard is claimed.

## 10.4 Preliminary hazard screening

The screening (00_admin/Hazard_Screening.md) covers the hazards named in project instructions §14 and the technology-specific ones: overtemperature, overpressure, **vacuum**, leakage, degradation, freezing, burns, fire, loss of circulation, thermal cycling, foundation overheating, cavitation, electrical, tube rupture, asphyxiation, water hammer and loss of instrument air or communications. Table 10.2 lists the principal items. Nitrate-salt hazards are not applicable because no salt case was selected. **This is a screening, not a HAZOP**; no quantified risk assessment was performed, and relief devices are not sized (OI-41). The vacuum item (HZ-05) changed status in P23b: the earlier screening relied on the P07 cool-down result, which has been superseded.
{hzt}
"""


def ch11():
    cap = []
    for c, lab in (("A", "Base"), ("B", "Alt-1"), ("D", "Alt-2")):
        cap.append((lab, R(c, f"{c}-C-FCI-T", ".2f"), R(c, f"{c}-C-OPEX-T", ".1f"), R(c, f"{c}-C-LCOH-T", ".2f"), R(c, f"{c}-C-FCI-L", ".2f"),
                    R(c, f"{c}-C-OPEX-L", ".1f"), R(c, f"{c}-C-LCOH-L", ".2f"), n(("expr", "s/1000", {"s": ("reg", c, f"{c}-C-SPEC")}), ".1f")))
    ct = table(["Case", "FCI (INR crore), LF 1.02", "OPEX (INR lakh/yr), LF 1.02", "LCOH (INR/kWh_th), LF 1.02", "FCI, LF 0.30", "OPEX, LF 0.30", "LCOH, LF 0.30",
                "Specific CAPEX (INR thousand per usable kWh_th)"], cap,
               "Table 11.1 — Screening CAPEX, OPEX and levelised storage cost at the two location factors (engine regression rows *-C-*; CRF " + R("A", "A-C-CRF", ".4f") + ").",
               [7, 9, 9, 9, 8, 8, 8, 12])
    lines = []
    P = RUN["A"] + "/tables/capex.csv"
    for code in ("C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10"):
        lines.append((code, n(("csv", P, {"LF_basis": "towler", "line": code}, "description"), "s"), n(("csv", P, {"LF_basis": "towler", "line": code}, "cost_crore"), ".3f")))
    for r in rows(P)[1:]:
        if r["LF_basis"] == "towler" and r["line"] not in ("C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10", "item") and r["line"].startswith("C"):
            lines.append((r["line"], n(("csv", P, {"LF_basis": "towler", "line": r["line"]}, "description"), "s"), n(("csv", P, {"LF_basis": "towler", "line": r["line"]}, "cost_crore"), ".3f")))
    capt = table(["Line", "CAPEX item (Base, LF 1.02)", "INR crore"], lines, "Table 11.2 — Base CAPEX build-up by line (engine tables/capex.csv, LF 1.02 basis).", [6, 40, 10])
    op = []
    P = RUN["A"] + "/tables/opex.csv"
    for r in rows(P)[1:]:
        if r["LF_basis"] == "towler" and r["class"] in ("variable", "fixed"):
            op.append((r["class"], n(("csv", P, {"LF_basis": "towler", "class": r["class"], "item": r["item"]}, "item"), "s"),
                       n(("csv", P, {"LF_basis": "towler", "class": r["class"], "item": r["item"]}, "cost_lakh_per_yr"), ".2f")))
    opxt = table(["Class", "OPEX item (Base, LF 1.02)", "INR lakh/yr"], op, "Table 11.3 — Base OPEX by line, fixed and variable (engine tables/opex.csv, LF 1.02 basis).", [8, 40, 10])
    tor = []
    for r in rows(SENS + "/tables/tornado_all.csv")[1:]:
        if r["case"] == "A":
            tor.append((r["study"], r["param"], n(("csv", SENS + "/tables/tornado_all.csv", {"case": "A", "study": r["study"], "param": r["param"]}, "lo"), ".4g"),
                        n(("csv", SENS + "/tables/tornado_all.csv", {"case": "A", "study": r["study"], "param": r["param"]}, "hi"), ".4g"),
                        n(("csv", SENS + "/tables/tornado_all.csv", {"case": "A", "study": r["study"], "param": r["param"]}, "LCOH_min"), ".2f"),
                        n(("csv", SENS + "/tables/tornado_all.csv", {"case": "A", "study": r["study"], "param": r["param"]}, "LCOH_max"), ".2f"),
                        n(("csv", SENS + "/tables/tornado_all.csv", {"case": "A", "study": r["study"], "param": r["param"]}, "n_infeasible"), "int")))
    tort = table(["Study", "Parameter", "Low (SI)", "High (SI)", "LCOH min", "LCOH max", "Infeasible points"], tor,
                 "Table 11.4 — One-at-a-time sensitivity of the Base LCOH (INR/kWh_th) over each justified range (engine " + SENS.split("/")[-1] + "/tables/tornado_all.csv; ranges and step sizes in 03_calcs/Sensitivity_Plan.csv).",
                 [6, 12, 10, 10, 8, 8, 8])
    mk = []
    for k, lab, f, sc in (("LCOH_T", "LCOH, LF 1.02 (INR/kWh_th)", ".2f", None), ("Q_loss", "Standing loss (kW)", ".1f", 1e-3), ("dp_dis", "P-201 Δp, discharge (kPa)", ".1f", 1e-3),
                          ("eta_ex", "Exergy efficiency (–)", ".3f", None), ("eta_rt", "Round-trip efficiency (–)", ".4f", None)):
        def cell(c, col):
            if sc is None: return m1(c, k, col, f)
            return n(("expr", f"v*{sc}", {"v": ("csv", M1, {"case": c, "KPI": k}, col)}), f)
        mk.append((lab, *[cell(c, "P5") + " / " + cell(c, "P50") + " / " + cell(c, "P95") for c in ("A", "B", "D")]))
    mk.append(("Fraction of samples meeting every constraint", m1("A", "LCOH_T", "p_feasible", ".3f"), m1("B", "LCOH_T", "p_feasible", ".3f"), m1("D", "LCOH_T", "p_feasible", ".3f")))
    mkt = table(["KPI, P5 / P50 / P95", "Base", "Alt-1", "Alt-2"], mk,
                "Table 11.5 — Multivariable study M-1: Latin hypercube, N = 1000 per case, seed 20261122, 14 cost and 9 technical inputs from Uncertainty.csv (06_tests/validation/p23b_M1_summary.csv).",
                [26, 18, 18, 18])
    pr = []
    for r in rows("06_tests/validation/p23b_M1_prcc_top.csv"):
        if int(r["rank"]) <= 3:
            pr.append((r["case"], r["KPI"], r["rank"], r["input"], n(("csv", "06_tests/validation/p23b_M1_prcc_top.csv", {"case": r["case"], "KPI": r["KPI"], "rank": r["rank"]}, "PRCC"), ".3f")))
    prt = table(["Case", "KPI", "Rank", "Input", "PRCC"], pr, "Table 11.6 — Three strongest drivers of each KPI by partial rank correlation (06_tests/validation/p23b_M1_prcc_top.csv).", [6, 10, 5, 14, 8])
    opt = []
    for r in rows(SENS + "/tables/opt_summary.csv")[1:]:
        if r["variable"] in ("evaluations (infeasible)",): continue
        opt.append((r["case"], r["variable"], n(("csv", SENS + "/tables/opt_summary.csv", {"case": r["case"], "variable": r["variable"]}, "start"), ".5g"),
                    n(("csv", SENS + "/tables/opt_summary.csv", {"case": r["case"], "variable": r["variable"]}, "optimum"), ".5g"), r["unit"]))
    optt = table(["Case", "Variable", "Anchor", "Constrained optimum", "Unit"], opt,
                 "Table 11.7 — Constrained LCOH optimisation (block-coordinate grid then compass search, infeasible points rejected; " + SENS.split("/")[-1] + "/tables/opt_summary.csv).", [6, 14, 12, 14, 10])
    return f"""
# 11 CAPEX and OPEX, sensitivity and optimisation

## 11.1 Basis of estimate

Currency INR, estimate year 2026, location Jodhpur. Purchased equipment uses the Towler and Sinnott correlations (2010 US Gulf Coast, SRC-64) escalated by CEPCI 532.9 → 812.8 (2025 annual average, SRC-24/65), the location factor and the FBIL exchange rate (SRC-22) (Equation 4.18). Towler's installation factors for fluid-processing plant cover erection on all equipment and electrical, civil and structures on process equipment; piping, valves, instruments, insulation, foundations and storage media are costed bottom-up. The estimate is **AACE Class 4** (−30 % / +50 %; SRC-66), and Class 5 ranges cannot be ruled out. Exclusions: land, the solar field and heat source, the user plant, taxes and duties, owner's costs, interest during construction and decommissioning. The value of charged heat is zero (DBP-34), so LCOH is the **storage cost adder** only. These are screening estimates, not quotations.

**Location factor.** Towler's India factor 1.02 dates from 2003 data. One TK-101 vessel was costed bottom-up from 2026 Indian market rates (SRC-71), giving a market-calibrated factor of 0.30. Both are carried (DR-69, OI-54), and the conclusions are tested against both.

## 11.2 CAPEX and OPEX

Table 11.1 gives the result for the three cases; Tables 11.2 and 11.3 itemise Base. The four 25 bar(g) vessels dominate the Base cost: storage equipment alone is the largest CAPEX line, and through erection, offsites, engineering, contingency and commissioning they carry most of the FCI. Capital is about 80 % of the annualised cost in every case, and maintenance at 2 % of FCI is the largest OPEX line; electricity is a few per cent of OPEX.
{ct}
{capt}
{opxt}
## 11.3 Levelised cost and ranking

Figure 11.1 shows the deterministic LCOH at the two location factors and the M-1 uncertainty bands. **Alt-2 is cheapest at both location factors and in every M-1 sample**; Base ranks third at LF 1.02 and second at LF 0.30, because its cost is steel that scales with LF while the Alt-1 cost is dominated by about 100 t of T66 priced at Indian market rates (SRC-67). In M-1, Base is cheaper than Alt-1 in 18.6 % of samples.
{fig("figures/fig_lcoh.png", "Figure 11.1 — LCOH (storage cost adder) by case: deterministic values at LF 1.02 and LF 0.30 and the M-1 P5–P95 band with P50 (06_tests/validation/p23b_M1_summary.csv; engine kpi.csv).")}
## 11.4 One-at-a-time sensitivity

Sixteen studies (S-01…S-16) were run around each anchor; the ranges, step sizes, fixed variables and constraints are in 03_calcs/Sensitivity_Plan.csv and CALC-15. Each point is evaluated with all constraints CON-01…CON-16 (thermal performance, hydraulics, equipment, safety); infeasible points are counted, not clipped. Table 11.4 and Figure 11.2 give the Base results. The studies were run in P20 on anchors that reproduce the P23b runs exactly (KPI regression 47/47, Section 12.3).

**Interpretation.** The location factor dominates (S-14). Scale and duration (S-01, S-03) move LCOH strongly but are design-basis choices, not uncertainties; the Base family has no admissible vessel set above the design duty (CON-02). Usable fraction (S-16) and availability (S-12) are the largest technical uncertainties. Pump efficiency, electricity price and insulation thickness hardly affect cost, so their choice should be made on robustness (motor margin, loss limit, surface temperature) rather than on LCOH.
{fig("figures/fig_tornado_base.png", "Figure 11.2 — One-at-a-time sensitivity of the Base LCOH; vertical line = anchor (" + SENS.split("/")[-1] + "/tables/tornado_all.csv).")}
{tort}
## 11.5 Multivariable uncertainty study

M-1 samples 14 cost inputs and 9 technical inputs jointly from the ranges of 01_registers/Uncertainty.csv (Latin hypercube, N = 1000 per case, with an independent N = 500 check). It was re-executed in P23b on the post-fix anchors and reproduces the P20 percentiles. Table 11.5 gives the KPI percentiles and Table 11.6 the dominant drivers. The PRCC sample-size criterion (|ΔPRCC| < 0.02 between N = 1000 and N = 500) is not met (0.09–0.13, OI-81), but the top-five ranking is identical, so the driver ranking is reliable while the PRCC magnitudes carry about ±0.1.

**Constraint feasibility.** Only {m1("A", "LCOH_T", "p_feasible", "pct0")} (Base), {m1("B", "LCOH_T", "p_feasible", "pct0")} (Alt-1) and {m1("D", "LCOH_T", "p_feasible", "pct0")} (Alt-2) of samples meet every constraint (P20 table m1_violation_fraction.csv): the E-201 storage-side ΔP limit CON-15c fails in {n(("csv", SENS + "/tables/m1_violation_fraction.csv", {"case": "A", "constraint": "CON-15c"}, "fraction_violated"), "pct0")} of samples in every case because the sampled E-201 ΔP range extends above the 0.5 bar allowance; for Base, the surface-temperature and loss limits CON-09/CON-10 fail in {n(("csv", SENS + "/tables/m1_violation_fraction.csv", {"case": "A", "constraint": "CON-09"}, "fraction_violated"), "pct0")} and {n(("csv", SENS + "/tables/m1_violation_fraction.csv", {"case": "A", "constraint": "CON-10"}, "fraction_violated"), "pct0")}; for Alt-1 the cold-restart NPSH limit CON-08 fails in {n(("csv", SENS + "/tables/m1_violation_fraction.csv", {"case": "B", "constraint": "CON-08"}, "fraction_violated"), "pct0")}. These are robustness warnings for the recommended operating window, not cost results.
{mkt}
{prt}
## 11.6 Optimisation and recommended operating window

The constrained optimiser minimises LCOH with every constraint enforced (Table 11.7). For Base it moves from 4 to 3 vessels and to NPS 5 discharge lines; for the oil cases it thins the insulation to the 0.30 m minimum and raises the hot temperature slightly above the design supply, which no constraint yet prevents (OI-80).
{optt}
The recommended operating window (00_admin/Operating_Window_Final.md) adds engineering judgement where the optimum sits on an uncertain constraint:

| Variable | Base | Alt-1 | Alt-2 |
|---|---|---|---|
| Hot temperature | 210 °C (capped by the design pressure; OI-76) | 300 °C (optimum above the design supply, OI-80) | 300 °C |
| Cold temperature | 150 °C (user return 140 °C + 10 K) | 150–160 °C | 160 °C (E-201 cross at 150 °C) |
| Cushion / blanket | 23.2 bar(a) set point; **no operating freedom** between subcooling and relief margin (OI-76) | +5 kPa(g) | +5 kPa(g) on TK-302 |
| Storage-side flow | 0.30–1.25 × design | 0.30–1.25 × design | 0.30–1.25 × design |
| Discharge line size | NPS 4 or 5 (NPS 5 allows a 2.2 kW motor) | NPS 3 | NPS 3 |
| Insulation | 0.35 m (one step above the 0.325 m minimum, OI-82) | 0.325 m | 0.325 m |
| Vessels | 3 × 3.2–3.3 m preferred to 4 × 3.2 m (−0.58 INR/kWh_th; OI-79) | Bed H/D 1.2–1.4 | — |
| Ambient / wind | 2–46 °C, 0–10 m/s, all feasible | all feasible; restart only on warm suction (OI-83) | all feasible; foundation cooling must run |

Table: Table 11.8 — Recommended operating window (00_admin/Operating_Window_Final.md). It is not a certified operating envelope (SR-6), and the insulation entries do not yet include the heat-loss correction of OI-88.
"""


def ch12():
    cat = []
    for r in rows(TESTRUN + "/summary_by_category.csv"):
        cat.append((r["Category"], *[n(("csv", TESTRUN + "/summary_by_category.csv", {"Category": r["Category"]}, col), "int") for col in ("Tests", "PASS", "FAIL", "NOT_RUN")]))
    catt = table(["Test category", "Tests", "PASS", "FAIL", "NOT RUN"], cat,
                 "Table 12.1 — Engine test suite run_tests('all'), P23b, GNU Octave 8.4.0 (outputs/test_runs/20261125_122622/summary_by_category.csv).", [20, 8, 8, 8, 8])
    vm = [(s, n(("count", "06_tests/Verification_Matrix.csv", {"Status": s}), "int")) for s in ("PASS", "FAIL", "NOT RUN", "NOT APPLICABLE")]
    dl = [(r["Defect ID"], r["Severity"], r["Area"], r["Status after P23b"]) for r in rows("06_tests/Defect_List.csv")]
    dlt = table(["Defect", "Severity", "Area", "Status after P23b"], dl, "Table 12.3 — Defects found in independent verification (P22b) and their status after P23b (06_tests/Defect_List.csv).", [8, 10, 18, 50])
    val = [
        ("Water ρ, h, cₚ, p_sat (engine tables)", "IAPWS-IF97, independent industrial formulation", "140–225 °C, 23.2 bar(a)",
         "max |dev| ρ 0.0012 %, Δh 0.078 %, cₚ 0.081 %, p_sat 0.018 %", "Partial validation"),
        ("T66 ρ, cₚ, k, μ", "CoolProp INCOMP::T66 (same manufacturer data)", "27–360 °C", "ρ 0.23 %, cₚ 0.39 %, k 0.20 %, μ 6.0 %", "Plausibility only"),
        ("Base energy density", "Heineken Seville (SRC-14/16)", "wider ΔT", "67.4 vs 84.5 kWh/m³", "Plausibility"),
        ("Alt-2 energy density", "DLR module 25.6 kWh/m³ at 40 K (SRC-09), scaled to 140 K", "—", "+2.8 %", "Plausibility (linear scaling assumed)"),
        ("Tank heat loss", "Sandia 2.3 MWh tank: 20 kW measured, 12 kW predicted by authors (SRC-06)", "340 °C, 20 °C, 2 m/s",
         n(("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.00"}, "Q_total_with_floor_W"), ".0f") + "–" +
         n(("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.50"}, "Q_total_with_floor_W"), ".0f") + " W = " +
         n(("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.00"}, "ratio_to_measured_20kW"), ".2f") + "–" +
         n(("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.50"}, "ratio_to_measured_20kW"), ".2f") + " of measured", "**Not validated — underpredicts**"),
        ("Pump-circuit ΔP", "No published loop data", "—", "Correlations agree within 1.4 %", "Not validated"),
        ("E-201 ΔP and U", "No vendor rating", "—", "Independent re-rating +0.11 % (verification)", "Not validated"),
        ("Thermocline / stratification profile", "Solar One, Heineken", "—", "Not simulated (two-zone model)", "Not applicable"),
        ("Cost", "One bottom-up Indian vessel cost", "—", "Factor 3.4 on the dominant item", "Not validated (Class 4)"),
        ("Control logic", "No plant, FAT or HIL data", "—", "Logic verified on proxy plant", "Not validated")]
    valt = table(["Quantity", "Reference data", "Conditions", "Metric / result", "Level"], val,
                 "Table 12.4 — Validation evidence and classification (06_tests/Validation_Report.md; 06_tests/validation/).", [16, 26, 12, 24, 14])
    uq = table(["Loss multiplier applied to the model", "Daily loss P5 / P50 / P95 (% E_nom)", "P(loss > 2 %/day)"], [
        ("None (model only)", n(("csv", "06_tests/independent/p23_uq_summary.csv", {"KPI": "loss_pct_day_model"}, "P5"), ".2f") + " / " +
         n(("csv", "06_tests/independent/p23_uq_summary.csv", {"KPI": "loss_pct_day_model"}, "P50"), ".2f") + " / " +
         n(("csv", "06_tests/independent/p23_uq_summary.csv", {"KPI": "loss_pct_day_model"}, "P95"), ".2f"),
         n(("csv", "06_tests/independent/p23_uq_summary.csv", {"KPI": "P(loss > 2 %/day), model only"}, "P50"), ".2f")),
        ("U-30 register range ×1–3", n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"U-30 \[1,3\][^=]*= (\d+\.\d+) /"), ".2f") + " / " +
         n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"U-30 \[1,3\][^=]*= \d+\.\d+ / (\d+\.\d+) /"), ".2f") + " / " +
         n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"U-30 \[1,3\][^=]*= \d+\.\d+ / \d+\.\d+ / (\d+\.\d+)"), ".2f"),
         n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"U-30 \[1,3\][^\n]*P\(>2 %/day\) = (\d+\.\d+)"), ".3f")),
        ("Sandia-implied ×2.1–3.5", n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"Sandia-implied[^=]*= (\d+\.\d+) /"), ".2f") + " / " +
         n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"Sandia-implied[^=]*= \d+\.\d+ / (\d+\.\d+) /"), ".2f") + " / " +
         n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"Sandia-implied[^=]*= \d+\.\d+ / \d+\.\d+ / (\d+\.\d+)"), ".2f"),
         n(("re", "06_tests/validation/p23b_loss_multiplier_variant.log", r"Sandia-implied[^\n]*P\(>2 %/day\) = (\d+\.\d+)"), ".3f"))],
        "Table 12.5 — Propagated uncertainty of the Base daily standing loss (06_tests/independent/p23_uq_summary.csv; 06_tests/validation/p23b_loss_multiplier_variant.log).", [24, 26, 12])
    return f"""
# 12 Verification and validation

## 12.1 Definitions and evidence rules

**Verification** asks whether the implementation solves the stated equations correctly; **validation** asks whether the model represents the real system (A§23, project instructions §21). A converged solver or a clean test run is verification evidence only. Every PASS below has an executed and observed result with an evidence path (SR-9). All engine runs used GNU Octave 8.4.0; **MATLAB was never run**, and the GUI test GT-01 is therefore NOT RUN.

## 12.2 Test suite and verification matrix

The P23b run of the full suite executed {n(("csv", TESTRUN + "/summary_by_category.csv", {"Category": "TOTAL"}, "Tests"), "int")} tests: {n(("csv", TESTRUN + "/summary_by_category.csv", {"Category": "TOTAL"}, "PASS"), "int")} PASS, {n(("csv", TESTRUN + "/summary_by_category.csv", {"Category": "TOTAL"}, "FAIL"), "int")} FAIL and {n(("csv", TESTRUN + "/summary_by_category.csv", {"Category": "TOTAL"}, "NOT_RUN"), "int")} NOT RUN (Table 12.1). The categories cover input validation and invalid inputs, unit conversion, property checkpoints, limiting cases (zero flow, zero loss, infinite insulation and others), expected trends, closures, benchmark regression for four cases, sensitivity reproducibility (fixed seeds), the P23b fixes and the control logic.
{catt}
The verification matrix (06_tests/Verification_Matrix.csv) has {n(("count", "06_tests/Verification_Matrix.csv", {}), "int")} rows: {vm[0][1]} PASS, {vm[1][1]} FAIL, {vm[2][1]} NOT RUN and {vm[3][1]} NOT APPLICABLE. The one FAIL is the heat-loss validation (Section 12.5); the NOT RUN items are the GUI smoke test (MATLAB only), loop-ΔP validation (no data) and items that need MATLAB or external data.

Table 12.2 maps each verification check required by the assignment to its evidence.

| Check (A§23 / project instructions §21) | Evidence | Result |
|---|---|---|
| Dimensional consistency and unit conversion | Equation register dimensional check column; unit tests (27); all independent rows in SI | PASS |
| Mass-balance closure | Table 8.1; VC-M checks in every run | PASS (round-off level) |
| Energy-balance closure | Table 8.2; closure ≤ 1.6×10⁻⁸ relative | PASS |
| Entropy and exergy consistency | S_gen ≥ 0 per source; Σ sources = total; Gouy–Stodola residual | PASS |
| Pressure drop, pump power, vessel volume | Independent recomputation (Section 12.3) | PASS |
| Physical plausibility and limiting cases | 18 limiting tests; plausibility checks in validation_checks | PASS |
| Expected trends | Δp ∝ v² (slope 1.99), loss falls with insulation, faster cool-down at low ambient | PASS |
| Solver convergence | Cyclic steady state enforced; E-201 fixed point enforced to 100 Pa (P23b) | PASS |
| Start-up/shutdown, sensor and actuator failure, utility disturbances | CT-01…CT-25 (Table 9.5) | PASS (logic only) |
| Regression | Four benchmark cases, frozen expected outputs | PASS |
| GUI | GT-01 smoke test | NOT RUN (no MATLAB) |

Table: Table 12.2 — Verification checks required by the assignment and their result.

## 12.3 Benchmark cases and independent recomputation

Four reproducible cases are frozen in 06_tests/Benchmark_Cases: **A** Base design point, **B** Alt-1 design point, **C** Alt-1 boundary case (2 °C ambient, cold restart with oil at 60 °C) and **D** Alt-2 design point. In P23b all four ran to completion; the E-201 fixed point converged in two passes with changes of {n(("re", RUN["A"] + "/manifest.json", r'"hx_dP_change_Pa":([0-9.e-]+)'), ".3f")} Pa (A), {n(("re", RUN["B"] + "/manifest.json", r'"hx_dP_change_Pa":([0-9.e-]+)'), ".4f")} Pa (B), {n(("re", RUN["C"] + "/manifest.json", r'"hx_dP_change_Pa":([0-9.e-]+)'), ".4f")} Pa (C) and {n(("re", RUN["D"] + "/manifest.json", r'"hx_dP_change_Pa":([0-9.e-]+)'), ".4f")} Pa (D) against the 100 Pa tolerance; all 222 benchmark rows pass and every run's own validation checks pass. A fresh-run KPI regression matched 47 of 47 headline KPIs.

An independent Python implementation (06_tests/independent/indep_caseA.py and indep_p22b.py, CoolProp properties, own integration and root finding) recomputed capacity, vessel geometry and thickness, the discharge circuit ΔP, head and power, NPSH, the E-201 rating, shell heat loss, closures, exergy totals and LCOH for Cases A and B (49 compared rows, 0 failures). Examples: P-201 Δp {n(("csv", "06_tests/independent/indep_caseA_results.csv", {"ID": "A-H-P201-dp-N"}, "Independent"), ".3f")} kPa against the engine's {R("A", "A-H-P201-dp-N", ".3f")} kPa; E_nom {n(("csv", "06_tests/independent/indep_caseA_results.csv", {"ID": "A-E01"}, "Independent"), ".4f")} against {R("A", "A-E01", ".4f")} MWh_th. The independent total heat loss reads 3.8 % high; the plane-area treatment of the heads is one identified contributor (D22-11, open). The hand calculations of P07–P15 were reproduced by the engine and compared row by row in 06_tests/P18–P20_Manual_vs_MATLAB.md.

## 12.4 Defects and their resolution

Independent verification in P22b found 18 defects or open items; P23b fixed the code defects and corrected the registers (Table 12.3). The most serious, P22b-01 (CT-09, pump protection), is described in Section 9.5. Others: the E-201 fixed point now iterates to tolerance and reports non-convergence; a missing motor-range guard was added; the saturation temperature at the cushion pressure is now computed rather than assigned; silent inner-iteration non-convergence is logged; the EQ-V09 vacuum check was implemented (and produced the finding of Section 5.5); and the equation register was corrected to show that the transient thermocline models are not implemented. Five items remain open with reasons recorded.
{dlt}
## 12.5 Validation

Table 12.4 classifies each quantity. Only the water property layer reaches **partial validation**: the tables the engine actually reads agree with IAPWS-IF97 within 0.081 % over the operating range. Capacity densities pass plausibility checks against published systems. **Heat loss is not validated, and the evidence contradicts the model**: applied to the Sandia 2.3 MWh thermocline tank (D 3.0 × H 6.1 m, 23 cm insulation, 340 °C; dimensions marked VERIFY), the engine's surface functions give {n(("expr", "q/1000", {"q": ("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.00"}, "Q_total_with_floor_W")}), ".2f")}–{n(("expr", "q/1000", {"q": ("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.50"}, "Q_total_with_floor_W")}), ".2f")} kW, including a floor proxy and with insulation conductivity raised by up to 50 %, against about 20 kW measured (Figure 12.1). The implied model-to-reality factor is about 2.4–3.5 (2.1–3.1 if the 15 % bridge allowance is added). It is a single tank of different size, insulation and age, so it does not fix a correction factor, but it shows that the low end of the register multiplier U-30 (×1) is not supported. Pump-circuit ΔP, E-201, cost and control have no validation data; the thermocline cannot be validated because it is not simulated.
{fig("figures/fig_sandia_validation.png", "Figure 12.1 — Heat-loss validation against the Sandia tank: measured and authors' predicted loss (SRC-06) and the engine surface model at three insulation-conductivity multipliers (06_tests/validation/p23_sandia_engine.csv).")}
{valt}
## 12.6 Uncertainty in the headline results

Cost uncertainty is in Section 11.5. For the technical KPIs of Base, the independent propagation (N = 1000, inputs from Uncertainty.csv) gives a P-201 normal Δp of {n(("csv", "06_tests/independent/p23_uq_summary.csv", {"KPI": "dp_pump_normal_kPa"}, "P5"), ".1f")}–{n(("csv", "06_tests/independent/p23_uq_summary.csv", {"KPI": "dp_pump_normal_kPa"}, "P95"), ".1f")} kPa (P5–P95), so hydraulics and pump sizing are robust; the 4 kW motor is too small in {n(("csv", "06_tests/independent/p23_uq_summary.csv", {"KPI": "P(4 kW motor insufficient)"}, "P50"), "pct0")} of samples, all with pump efficiency below about 0.5. The daily loss is not robust (Table 12.5, Figure 12.2): the deterministic value sits just under the limit, its median exceeds the limit even without a correction, and with the Sandia-implied correction every sample exceeds it.
{uq}
{fig("figures/fig_loss_uncertainty.png", "Figure 12.2 — Base daily standing loss: model-only and U-30-multiplied LHS samples, and the deterministic value scaled by the Sandia-implied 2.1–3.5 (06_tests/independent/p23_uq_samples.csv).")}

## 12.7 What would raise the validation level

A commissioning cool-down test of TK-101 with the profile thermocouples; measured loss data for a comparable insulated pressure vessel; a 1-D stratification/thermocline model checked against published profiles; vendor ratings for E-201, the strainer and the pumps; independent measured T66 data; budgetary quotations for TK-101 and E-201; and FAT or hardware-in-the-loop testing of the PLC logic.
"""


def ch13():
    return """
# 13 Limitations

The full limitations statement is 00_admin/Limitations.md (Rev B). The points that most affect how the results should be used are:

1. **Not validated.** The model is verified against its equations and reproduced independently, but only the water properties are partially validated. Heat loss is contradicted by the one usable data point (factor 2.4–3.5 underprediction). Results must not be read as plant performance.
2. **Usable fraction is an input.** The engine is a two-zone model (EQ-T00). Stratification in the water vessels and the Alt-1 thermocline are not simulated, so f_use (0.90 / 0.69 / 0.75) is assumed, and the capacity, vessel size and cost scale with it. The Base value exceeds the single published implication (≈ 0.83).
3. **Heat loss and insulation are lower bounds.** Thermal bridges are an allowance, and workmanship, moisture and ageing are not modelled. With the Sandia-implied correction the Base store would miss the 2 %/day target.
4. **Hydraulic layout and equipment ΔP are illustrative.** Line lengths, fittings and routing are assumed (A-086). E-201 is rated by Kern/Gnielinski (±25 %) and the strainer ΔP is assumed. The Ergun equation is applied to a bimodal bed outside its established range.
5. **Mechanical design is screening only.** Thicknesses use code formula forms with secondary allowable stresses. Fatigue (≈ 7 500 cycles), nozzle loads, seismic and wind loads, PWHT and toughness, and Alt-1 ratcheting are not evaluated. Relief devices are not sized. **Vacuum on cool-down is unresolved (OI-86).** No code compliance is claimed, and the Alt-1 tank at 300 °C has no clear code route.
6. **Safety and regulation.** The hazard review is a screening, not a HAZOP. No SIL is assigned. All 26 regulatory items are unverified.
7. **Control.** The logic is tested on a proxy plant; there are no process dynamics, FAT or hardware tests. The IL-07 change awaits approval.
8. **Cost.** AACE Class 4 (−30/+50 %) or worse; the location factor alone changes LCOH by about 2.7×; one bottom-up calibration point.
9. **Software.** Executed only in GNU Octave 8.4.0; MATLAB and the GUI have never been run (OI-84). PRCC magnitudes are not converged (OI-81).
10. **Design basis.** Application, site and scale were never selected by the user (DB-2 provisional), and the charged heat is valued at zero.
"""


def ch14():
    return """
# 14 Recommendations

**Technology.** On the present evidence **Alt-2 (concrete modules with T66) has the lowest cost in every scenario and sample**, while **Base (pressurised water) has the best exergy match to a 140–180 °C user, the most mature evidence and no flammable inventory**. Alt-1 has no decisive advantage. Because Alt-2's capacity rests on an assumed f_use and pilot-scale evidence, and because its technical risks (first-heating moisture damage, concrete–tube stress, foundation cooling) are not quantified, the recommendation is to **carry Base as the reference design and Alt-2 as the preferred cost alternative into the next design stage**, with a decision after vendor data and an f_use model are available.

**Before the report is finalised (gate decisions):**

1. Approve or amend the IL-07 change (OI-87).
2. Resolve vacuum on cool-down (OI-86): either an N₂ backup with a low-pressure interlock and a vacuum-relief device (preferred for Base, which is already a pressure vessel) or an external-pressure rating.
3. Decide the heat-loss basis (OI-88): adopt a correction band of about 2–3.5 and re-select insulation, revise the 2 %/day target, or obtain measured data. Revise U-30 accordingly.

**Next engineering steps:**

4. Implement a 1-D multi-node stratification model (EQ-T03) and the Schumann thermocline model (EQ-T01) so that f_use becomes a result; check them against published profiles.
5. Obtain budgetary quotations for TK-101 and E-201 and a current India location factor (OI-54); this decides the Base/Alt-1 order and the Base cost.
6. Re-optimise the Base vessel set (3 × 3.2–3.3 m, OI-79) and the design pressure that would give the cushion an operating window (OI-76).
7. Size relief and vacuum devices (OI-41) and carry out a HAZOP and LOPA before assigning any SIL.
8. Confirm the regulatory route for the gas-cushioned store (Boilers Act, SMPV(U)) and a code basis for any 300 °C atmospheric tank.
9. Run the engine and GUI in MATLAB R2020b or later (OI-84) and confirm the test suite there.

**Exergy:** keep the vent condenser E-701 (largest Base improvement per cycle) and the thicker insulation (M1); evaluate a lower Base hot temperature (M5) only together with vessel cost.
"""
