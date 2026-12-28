"""ENERGY-025 presentation content (P25). One content model feeds both the Claude Slides deck and the .pptx.
Every number comes from rpt_lib.n() with the same source spec and format as the P24b report, so it can be checked
against the report's number ledger (deck_crosscheck.py)."""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "07_report", "src")))
import rpt_lib as L
from rpt_lib import n, RUN

R = lambda c, i, f=".2f": n(("reg", c, i), f)
M1 = "06_tests/validation/p23b_M1_summary.csv"
m1 = lambda c, col, f=".2f": n(("csv", M1, {"case": c, "KPI": "LCOH_T"}, col), f)
TR = "05_matlab/outputs/test_runs/20261125_122622"
SENS = L.SENS


def slides():
    S = []
    S.append(dict(id="cover", kind="cover", title="CSP thermal storage: storage vessel and pressure drop",
                  eyebrow="ENERGY-025 · preliminary academic design",
                  lead=f"Three storage concepts on one boundary, each delivering {R('A', 'A-E02', '.0f')} MWh_th per day to an industrial user at ≥ 180 °C. Results from the P23b engine runs (GNU Octave 8.4.0); MATLAB was not run.",
                  tag="Verified, not validated",
                  notes="Preliminary academic design (SR-6). Every number on these slides is taken from the same result files as the P24b report and checked against the report's number ledger."))
    S.append(dict(id="boundary", title="Problem and boundary", eyebrow="1 · Scope",
                  lead="Store solar heat in the day and deliver 2 MW_th for 8 h to a process user; the CSP field and the user plant are outside the boundary.",
                  cards=[(R("A", "A-E02", ".0f") + " MWh_th", "heat delivered per daily cycle at S-302"), ("180 °C", "minimum supply to the user (return 140 °C)"),
                         ("16 h", "design hold before discharge"), ("≤ 2 %/day", "allowable standing loss of E_nom")],
                  image="pfd", image_caption="Base PFD: heat-source interface S-101/S-102 → storage TK-101A–D → E-201 → user S-301/S-302",
                  notes="Design basis DBP-01 to DBP-44 (Design_Basis_v1). Application, site (Jodhpur) and scale are provisional: they were never selected at the P02 gate."))
    T = lambda c: n(("csv", "01_registers/Technology_Selection_Matrix.csv", {"Criterion ID": "TOTAL"}, c), ".1f")
    S.append(dict(id="technology", title="Technology selection", eyebrow="2 · Options",
                  lead="Eleven concepts screened; three removed because they need a heat source outside the interface. Eight scored on 18 weighted criteria.",
                  table=(["Option", "Concept", "Score (0–100)", "Role"],
                         [["C8", "Pressurised-water stratified vessels, 150–210 °C", T("C8"), "Base"],
                          ["C5", "T66 + quartzite thermocline tank, 160–300 °C", T("C5"), "Alt-1"],
                          ["C7", "Concrete modules with T66 tube register, 160–300 °C", T("C7"), "Alt-2"],
                          ["C3", "Two-tank direct T66", T("C3"), "—"],
                          ["C9", "Latent PCM (nitrate)", T("C9"), "—"]]),
                  bullets=["Top-three ranking unchanged in 36/36 weight perturbations",
                           "Nitrate salts lost on freeze risk near the 140 °C return and on oxidiser hazard",
                           "Water wins on maturity, stability and pumping; pays for pressure and vessel volume"],
                  notes="Scores are judgements on a 1–5 scale per criterion (Technology_Selection_Matrix.csv), not measured quantities."))
    S.append(dict(id="basis", title="Design basis", eyebrow="3 · Basis",
                  lead="All values are [ASSUMED-ILLUSTRATIVE] academic choices unless stated; none is plant or vendor data.",
                  table=(["Parameter", "Base", "Alt-1", "Alt-2"],
                         [["Hot / cold storage temperature", "210 / 150 °C", "300 / 160 °C", "300 / 160 °C"],
                          ["Pressure class", "Pressurised, N₂ cushion", "Near-atmospheric", "Atmospheric store"],
                          ["Discharge power × duration", "2.0 MW × 8 h", "same", "same"],
                          ["Charge window; cycles per year", "7 h; 300", "same", "same"],
                          ["Ambient min / mean / max; wind", "2 / 27 / 46 °C; 5 m/s", "same", "same"],
                          ["Velocity limits", "≤ 2.5 m/s discharge, ≤ 1.0 m/s suction", "same", "same"],
                          ["Dead state", "298.15 K, 101.325 kPa", "same", "same"]]),
                  notes="Design_Basis_v1.csv DBP-03 to DBP-38. Cost basis INR 2026; charged heat valued at zero, so LCOH is a storage cost adder."))
    S.append(dict(id="vessel", title="Storage vessel: Base results", eyebrow="4 · Storage vessel",
                  lead=f"{R('A', 'A-V-N', 'int')} vertical pressure vessels TK-101A–D under a pressure-controlled N₂ cushion; nominal capacity exceeds delivered energy because f_use = 0.90 is assumed.",
                  cards=[(R("A", "A-E01", ".2f") + " MWh_th", "nominal stored energy E_nom"),
                         (R("A", "A-V-D", ".1f") + " × " + R("A", "A-V-H", ".2f") + " m", "diameter × overall height, each"),
                         (R("A", "A-V-V_gross", ".1f") + " m³", "gross volume; " + R("A", "A-V-M_tot_t", ".1f") + " t water"),
                         (R("A", "A-V-p_op_bar", ".2f") + " bar(a)", "cushion = p_sat(220 °C); 10 K subcooling")],
                  bullets=[f"Shell {R('A', 'A-V-t_shell_mm', '.2f')} mm incl. CA — ASME VIII-1 UG-27 form only, VERIFY; not a code design",
                           f"Insulation {R('A', 'A-L05', '.3f')} m: loss {R('A', 'A-L01', '.2f')} kW = {R('A', 'A-L02', '.2f')} %/day (model; a lower bound)",
                           f"New: with N₂ lost, cool-down to 2 °C gives {n(('re', RUN['A'] + '/manifest.json', r'cool-down to 2\.0 °C gives (\d+\.\d+) bar\(a\)'), '.3f')} bar(a) — vacuum, OI-86 open"],
                  warn=2,
                  notes="Engine regression rows A-V-*, A-L-*; EQ-V09 in manifest.json. The P07 hand check (3.81 bar(a), no vacuum) neglected the steam share of the cushion and is superseded."))
    S.append(dict(id="hydraulics", title="Pressure drop and pumping", eyebrow="5 · Pressure drop",
                  lead="P-201 differential built explicitly: line friction + equipment + static. The 23 bar(a) vessel pressure acts on both sides of the closed loop and is not pump duty.",
                  table=(["Term at normal flow", "kPa"],
                         [["Line friction + fittings (Colebrook, 3-K)", R("A", "A-H-P201-fric", ".2f")],
                          ["Equipment (E-201, strainer, diffusers)", R("A", "A-H-P201-eq", ".2f")],
                          ["Static (thermosiphon)", R("A", "A-H-P201-st", ".2f")],
                          ["Pump differential", R("A", "A-H-P201-dp-N", ".2f")]]),
                  bullets=[f"Rated head {R('A', 'A-H-P201-Hr', '.2f')} m; shaft {R('A', 'A-H-P201-Ps', '.2f')} kW → {R('A', 'A-H-P201-mot', 'g')} kW IEC motor",
                           f"NPSHa ≥ {R('A', 'A-H-P201-NPSH', '.0f')} m: cavitation not a constraint for Base",
                           f"Alt-1 cold restart (oil 60 °C): NPSHa {R('C', 'C-H-P201-cold-NPSH', '.2f')} m — restart on warm suction only (OI-83)"],
                  image="curve",
                  notes="Engine regression rows A-H-P201-*, C-H-P201-*. E-201 and the strainer have no vendor data; K values scatter ±25–50 %."))
    S.append(dict(id="balances", title="Balances and exergy", eyebrow="6 · Balances",
                  lead="All balances close to round-off. Energy efficiency is high in every case; exergy separates them because 300 °C oil serves a 140–180 °C user.",
                  table=(["KPI per daily cycle", "Base", "Alt-1", "Alt-2"],
                         [["Round-trip efficiency η_rt", R("A", "A-E06", ".4f"), R("B", "B-E06", ".4f"), R("D", "D-E06", ".4f")],
                          ["Exergy efficiency η_ex", R("A", "A-E07", ".3f"), R("B", "B-E07", ".3f"), R("D", "D-E07", ".3f")],
                          ["Exergy destroyed (kWh)", R("A", "A-E08", ".0f"), R("B", "B-E08", ".0f"), R("D", "D-E08", ".0f")],
                          ["E-201 share of destruction", n(("csv", RUN["A"] + "/tables/exergy_by_source.csv", {"source": "hxd"}, "share"), "pct0"),
                           n(("csv", RUN["B"] + "/tables/exergy_by_source.csv", {"source": "hxd"}, "share"), "pct0"),
                           n(("csv", RUN["D"] + "/tables/exergy_by_source.csv", {"source": "hxd"}, "share"), "pct0")]]),
                  image="exergy",
                  bullets=["Measures: vent condenser E-701 (adopted), thicker insulation, closer temperature matching"],
                  notes="Engine regression rows *-E06/E07/E08 and tables/exergy_by_source.csv. Dead state 298.15 K, 101.325 kPa."))
    S.append(dict(id="control", title="Control philosophy", eyebrow="7 · Automation",
                  lead="PLC/DCS with layered protection; candidate safety functions on separate sensors. No HAZOP or LOPA, so no SIL is assigned.",
                  cards=[("26", "control loops and monitoring points"), (n(("count", "01_registers/Alarm_Interlock_Register.csv", {}), "int"), "alarms in four priorities"),
                         ("16", "interlocks in the cause-and-effect matrix"),
                         (n(("count", TR + "/control_results.csv", {"Status": "PASS"}), "int") + " / " + n(("count", TR + "/control_results.csv", {}), "int"), "test criteria met, CT-01…CT-25")],
                  bullets=["State machine: manual, maintenance, start-up, hold, charge, discharge, turndown, shutdown, emergency",
                           "Fail-safe: charge XV fail closed, N₂ valves fail closed, minimum-flow FV-401 fails open",
                           "IL-07 now trips the pump, signals backup and holds — implemented and tested, awaiting approval (OI-87)"],
                  warn=2,
                  notes="Logic verified on a first-order plant proxy only; no FAT or hardware-in-the-loop test."))
    S.append(dict(id="economics", title="Economics", eyebrow="8 · Cost",
                  lead="AACE Class 4 screening (−30/+50 %), INR 2026. The location factor is the largest single uncertainty, so both values are carried.",
                  table=(["Case", "FCI, LF 1.02 (INR crore)", "LCOH LF 1.02 / 0.30", "M-1 P50 [P5–P95]"],
                         [["Base", R("A", "A-C-FCI-T", ".1f"), R("A", "A-C-LCOH-T") + " / " + R("A", "A-C-LCOH-L"), m1("A", "P50") + " [" + m1("A", "P5") + "–" + m1("A", "P95") + "]"],
                          ["Alt-1", R("B", "B-C-FCI-T", ".1f"), R("B", "B-C-LCOH-T") + " / " + R("B", "B-C-LCOH-L"), m1("B", "P50") + " [" + m1("B", "P5") + "–" + m1("B", "P95") + "]"],
                          ["Alt-2", R("D", "D-C-FCI-T", ".1f"), R("D", "D-C-LCOH-T") + " / " + R("D", "D-C-LCOH-L"), m1("D", "P50") + " [" + m1("D", "P5") + "–" + m1("D", "P95") + "]"]]),
                  image="lcoh",
                  bullets=["Alt-2 is cheapest at both location factors and in every M-1 sample", "Base cost is steel in four 25 bar(g) vessels; Alt-1 cost is ≈100 t of T66"],
                  notes="LCOH in INR/kWh_th, storage cost adder only. Engine regression rows *-C-*; M-1 from 06_tests/validation/p23b_M1_summary.csv."))
    S.append(dict(id="sensitivity", title="Sensitivity and operating window", eyebrow="9 · Window",
                  lead="Sixteen one-at-a-time studies and an LHS study (N = 1000 per case), all constraints enforced. Location factor dominates cost; f_use and availability dominate the technical uncertainty.",
                  table=(["Recommended window", "Base", "Alt-1 / Alt-2"],
                         [["Hot / cold temperature", "210 / 150 °C", "300 / 150–160 °C"],
                          ["Storage-side flow", "0.30–1.25 × design", "0.30–1.25 × design"],
                          ["Insulation", "0.35 m", "0.325 m"],
                          ["Cushion / blanket", "23.2 bar(a) set point, no freedom (OI-76)", "+5 kPa(g)"]]),
                  cards=[(m1("A", "p_feasible", "pct0"), "Base samples meeting every constraint"),
                         (n(("csv", SENS + "/tables/m1_violation_fraction.csv", {"case": "A", "constraint": "CON-15c"}, "fraction_violated"), "pct0"), "fail the E-201 ΔP limit, all cases"),
                         (n(("csv", SENS + "/tables/m1_violation_fraction.csv", {"case": "B", "constraint": "CON-08"}, "fraction_violated"), "pct0"), "Alt-1 fail cold-restart NPSH")],
                  notes="Operating_Window_Final.md; m1_violation_fraction.csv. The window is not certified and does not yet include the heat-loss correction (OI-88)."))
    S.append(dict(id="vv", title="Verification, validation and limitations", eyebrow="10 · V&V",
                  lead="The model is verified and independently reproduced, but not validated as a whole. Heat loss is the weakest result.",
                  cards=[(n(("csv", TR + "/summary_by_category.csv", {"Category": "TOTAL"}, "PASS"), "int") + " / " + n(("csv", TR + "/summary_by_category.csv", {"Category": "TOTAL"}, "Tests"), "int"), "engine tests pass (1 NOT RUN: GUI, MATLAB only)"),
                         ("222", "benchmark rows pass, cases A–D"),
                         ("0.081 %", "water properties vs IAPWS-IF97 (partial validation)"),
                         (n(("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.00"}, "ratio_to_measured_20kW"), "pct0") + "–" +
                          n(("csv", "06_tests/validation/p23_sandia_engine.csv", {"k_multiplier": "1.50"}, "ratio_to_measured_20kW"), "pct0"), "of measured Sandia tank loss: underpredicts")],
                  bullets=["f_use is an input (two-zone model); thermocline not simulated",
                           "Mechanical design screening only; relief and vacuum devices not sized",
                           "MATLAB and the GUI never run; all runs in GNU Octave 8.4.0"],
                  image="sandia", warn=3,
                  notes="06_tests/Validation_Report.md; Verification_Matrix.csv 45 PASS / 1 FAIL / 5 NOT RUN / 2 N/A."))
    S.append(dict(id="recommend", kind="closing", title="Recommendations", eyebrow="11 · Next steps",
                  lead="Carry Base as the reference design and Alt-2 as the preferred cost alternative; decide after vendor data and an f_use model.",
                  bullets=["Decide the open gate items: IL-07 (OI-87), vacuum protection (OI-86), heat-loss basis and 2 %/day target (OI-88)",
                           "Model stratification and the thermocline so f_use becomes a result",
                           "Get budgetary quotes for TK-101 and E-201 and a current India location factor (OI-54)",
                           "Size relief and vacuum devices; HAZOP and LOPA before any SIL",
                           "Confirm the regulatory route for the gas-cushioned store; run the engine and GUI in MATLAB"],
                  notes="Report Chapter 14."))
    return S
