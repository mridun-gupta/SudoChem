"""P11 drawings from editable source: Graphviz (PFD_Base/Alt1/Alt2, PID_Sketch_Base) and Mermaid (Process_Flowchart).
Also writes 01_registers/Instrument_Index.csv and 04_drawings/Tag_Consistency_Check.txt.
Render: dot -Tsvg/-Tpdf; mmdc for Mermaid. Stream IDs and data come from 01_registers/Stream_Register.csv."""
import csv, json, re, os, subprocess
B = "/home/claude/ENERGY025"; D = f"{B}/04_drawings"
SR = list(csv.DictReader(open(f"{B}/01_registers/Stream_Register.csv")))
def srow(case, sid):
    for r in SR:
        if r["Stream ID"] == sid and r["Case"].startswith(case): return r
def lab(case, sid):
    r = srow(case, sid)
    if not r or not r["Mass flow kg/s"] or float(r["Mass flow kg/s"] or 0) == 0: return sid
    T = f"{float(r['T K']) - 273.15:.0f} °C" if r["T K"] else ""
    return f"{sid}\\n{float(r['Mass flow kg/s']):.2f} kg/s {T}"
def summary_table(case, ids):
    rows = ["<TR><TD><B>Stream</B></TD><TD><B>ṁ kg/s</B></TD><TD><B>T °C</B></TD><TD><B>P bar(a)</B></TD><TD><B>Ė kW</B></TD><TD><B>Ẋ kW</B></TD><TD><B>Scenario</B></TD></TR>"]
    for sid in ids:
        r = srow(case, sid)
        if not r: continue
        m = float(r["Mass flow kg/s"] or 0); T = f"{float(r['T K']) - 273.15:.1f}" if r["T K"] else "—"; Pb = f"{float(r['P Pa']) / 1e5:.2f}" if r["P Pa"] else "—"
        sc = r["Case"].split("—")[1].split("scenario")[0].strip() if "—" in r["Case"] else "—"
        rows.append(f"<TR><TD>{sid}</TD><TD>{m:.3g}</TD><TD>{T}</TD><TD>{Pb}</TD><TD>{float(r['Energy flow W'] or 0) / 1e3:.1f}</TD><TD>{float(r['Exergy flow W'] or 0) / 1e3:.1f}</TD><TD>{sc}</TD></TR>")
    return "<<TABLE BORDER=\"1\" CELLBORDER=\"0\" CELLSPACING=\"0\" CELLPADDING=\"3\"><TR><TD COLSPAN=\"7\"><B>STREAM SUMMARY — " + case + " (CALC-10, period averages; Ė, Ẋ relative to T₀ 298.15 K, P₀)</B></TD></TR>" + "".join(rows) + "</TABLE>>"

COMMON = '''  graph [fontname="Helvetica", fontsize=10, rankdir=LR, splines=true, nodesep=0.45, ranksep=0.7, pad=0.3, newrank=true];
  node  [fontname="Helvetica", fontsize=9, shape=box, style="rounded"];
  edge  [fontname="Helvetica", fontsize=8, color="#333333"];
'''
# ====================================================================== PFD BASE
def pfd_base():
    c = "Base"; L = lambda s: lab(c, s)
    g = ["digraph PFD_Base {", COMMON,
         '  label="ENERGY-025 — PFD, Base case (pressurised-water stratified storage, TK-101A–D). PRELIMINARY / ILLUSTRATIVE (P11, Rev A). Streams per Stream_Register.csv"; labelloc=t;',
         '  HS [label="HEAT SOURCE\\n(CST field / solar heat,\\noutside boundary)", shape=box3d, style=filled, fillcolor="#f1f0ec"];',
         '  USER [label="USER PROCESS\\nHTHW 140→180 °C\\n(outside boundary)", shape=box3d, style=filled, fillcolor="#f1f0ec"];',
         '  N2S [label="PK-601\\nN₂ package\\n(PSA + booster C-601A/B,\\nreceiver V-601)", shape=component];',
         '  MUW [label="PK-704\\nmake-up water\\n(T-704, P-704A/B)", shape=component];',
         '  ATM [label="ATMOSPHERE\\n(vent, safe location)", shape=plaintext];',
         '  AMB [label="AMBIENT\\n(heat losses L-701a–d)", shape=plaintext];',
         '  DRN [label="DRAIN PIT /\\nportable cooler X-703", shape=plaintext];',
         '  MCC [label="MCC / VFD\\nSC-201A/B", shape=component];',
         '  subgraph cluster_B { label="SYSTEM BOUNDARY (Boundary_Diagram)"; style=dashed; color="#2a78d6"; fontcolor="#2a78d6";',
         '    XV101 [label="XV-101\\n+ NRV-101", shape=box]; XV102 [label="XV-102\\n3-way divert\\n(off-spec charge)", shape=diamond];',
         '    HH [label="Hot header\\n(L-101/L-102)", shape=box, style="rounded,dashed"]; CH [label="Cold header\\n(L-103/L-203)", shape=box, style="rounded,dashed"];',
         '    subgraph cluster_T { label="TK-101A–D (4 × 85.5 m³, 25 bar(g)/230 °C)"; style=solid; color="#555555";',
         '      TKA [label="TK-101A", shape=cylinder]; TKB [label="TK-101B", shape=cylinder]; TKC [label="TK-101C", shape=cylinder]; TKD [label="TK-101D", shape=cylinder]; }',
         '    GH [label="Gas-balance header\\n(N₂ + steam cushion)\\nPIC-601", shape=box, style="rounded,dashed"];',
         '    E701 [label="E-701\\nvent condenser", shape=box]; PV601B [label="PV-601B\\nvent", shape=circle, width=0.7]; PV601A [label="PV-601A\\nN₂ admit", shape=circle, width=0.7];',
         '    E201 [label="E-201  HX-D\\n3 shells (1-4), 121 m²\\n2.0 MW", shape=box, style=filled, fillcolor="#e8f0fb"];',
         '    HV201 [label="HV-201\\nbypass (LC)", shape=box];',
         '    S201 [label="S-201A/B", shape=box]; P201 [label="P-201A/B\\n2×100 %, VFD", shape=circle, width=0.9];',
         '    FV401 [label="FV-401\\nmin-flow", shape=circle, width=0.7]; XV103 [label="XV-103", shape=box];',
         '    SC701 [label="SC-701\\nsample cooler", shape=box]; PSV [label="PSV-101A–D\\nPSV-301", shape=invtriangle]; }',
         f'  HS -> XV101 [label="{L("S-101")}", color="#d62728", penwidth=2];',
         '  XV101 -> XV102 [color="#d62728", penwidth=2];',
         '  XV102 -> HH [label="on-spec", color="#d62728", penwidth=2]; XV102 -> CH [label="off-spec (SC-08)", style=dashed];',
         f'  HH -> TKA [label="{L("S-103")}", color="#d62728", penwidth=2]; HH -> TKB [color="#d62728"]; HH -> TKC [color="#d62728"]; HH -> TKD [color="#d62728"];',
         f'  TKA -> CH [label="{L("S-104")}", color="#1f77b4", penwidth=2, dir=both]; TKB -> CH [color="#1f77b4", dir=both]; TKC -> CH [color="#1f77b4", dir=both]; TKD -> CH [color="#1f77b4", dir=both];',
         f'  CH -> XV103 [label="charge return", color="#1f77b4", penwidth=2]; XV103 -> HS [label="{L("S-102")}", color="#1f77b4", penwidth=2];',
         '  CH -> E701 [label="L-104 slip-stream (coolant)", style=dotted];',
         f'  TKA -> E201 [label="{L("S-201")} (hot ports, L-201)", color="#d62728", penwidth=2];',
         '  E201 -> HV201 [dir=both, style=dotted, label="bypass"];',
         '  E201 -> S201 [label="L-202 (cold leg)", color="#1f77b4", penwidth=2]; S201 -> P201 [color="#1f77b4", penwidth=2];',
         f'  P201 -> CH [label="{L("S-202")} (L-203)", color="#1f77b4", penwidth=2];',
         '  P201 -> FV401 [label="R-401 (0 at rated flow)", style=dashed]; FV401 -> CH [style=dashed];',
         f'  USER -> E201 [label="{L("S-301")}", color="#2ca02c", penwidth=2]; E201 -> USER [label="{L("S-302")} PRODUCT", color="#2ca02c", penwidth=2];',
         '  TKA -> GH [dir=both, style=dotted]; TKB -> GH [dir=both, style=dotted]; TKC -> GH [dir=both, style=dotted]; TKD -> GH [dir=both, style=dotted];',
         f'  N2S -> PV601A [label="U-601", style=dashed]; PV601A -> GH [style=dashed]; GH -> E701 [style=dashed]; E701 -> PV601B [style=dashed]; PV601B -> ATM [label="V-702", style=dashed];',
         '  E701 -> GH [label="condensate", style=dotted];',
         f'  MUW -> CH [label="M-704", style=dashed]; TKD -> SC701 [label="sample / drain", style=dotted]; SC701 -> DRN [label="W-703", style=dashed];',
         '  MCC -> P201 [label="E-501", style=dashed, color="#eda100"]; TKA -> PSV [style=dotted]; PSV -> ATM [style=dotted];',
         '  TKC -> AMB [label="L-701a (vessels)", style=dotted, color="#888888"]; E201 -> AMB [label="L-701b/c/d (piping, HX, drives)", style=dotted, color="#888888"];',
         f'  SUM [shape=plaintext, label={summary_table(c, ["S-101", "S-103", "S-104", "S-102", "S-201", "S-202", "S-301", "S-302", "U-601", "V-702", "M-704", "W-703", "E-501", "L-701a", "L-701b"])}];',
         '  LEG [shape=plaintext, label=<<TABLE BORDER="0" CELLPADDING="2"><TR><TD ALIGN="LEFT"><FONT COLOR="#d62728">━━</FONT> hot medium  <FONT COLOR="#1f77b4">━━</FONT> cold medium  <FONT COLOR="#2ca02c">━━</FONT> user / product  - - - utilities, vent, drain  ···· internal/aux</TD></TR><TR><TD ALIGN="LEFT">E-502 heat tracing: dead legs only (0 at mean ambient). Charge and discharge circuits never run at rated flow simultaneously (DBP-32 part load only).</TD></TR></TABLE>>];',
         '  {rank=sink; SUM; LEG}', "}"]
    return "\n".join(g)

def pfd_alt(c):
    L = lambda s: lab(c, s); a1 = c == "Alt-1"
    store = ('TK [label="TK-201 thermocline\\nT66 + quartzite/sand\\nD 7.0 m, bed 7.3 m\\n+5 kPa(g) N₂ blanket", shape=cylinder, style=filled, fillcolor="#fdeee6"];' if a1
             else 'TK [label="TES-301A–D\\nconcrete modules\\n4 × 69 m³, tube register\\n(atmospheric solid)", shape=box3d, style=filled, fillcolor="#e6f6f0"];\n    TK302 [label="TK-302\\nexpansion tank\\nN₂ blanket", shape=cylinder];')
    g = ["digraph PFD_" + c.replace("-", "") + " {", COMMON,
         f'  label="ENERGY-025 — PFD, {c} ({"single-tank T66 thermocline" if a1 else "concrete modules + T66 tube register"}). PRELIMINARY / ILLUSTRATIVE (P11, Rev A)"; labelloc=t;',
         '  HS [label="HEAT SOURCE\\n(outside boundary)", shape=box3d, style=filled, fillcolor="#f1f0ec"]; USER [label="USER PROCESS\\nHTHW 140→180 °C", shape=box3d, style=filled, fillcolor="#f1f0ec"];',
         '  N2S [label="N₂ supply\\n(PCV-601)", shape=component]; ATM [label="ATMOSPHERE", shape=plaintext]; AMB [label="AMBIENT", shape=plaintext]; MCC [label="MCC / VFDs", shape=component];',
         '  subgraph cluster_B { label="SYSTEM BOUNDARY"; style=dashed; color="#2a78d6"; fontcolor="#2a78d6";',
         '    XV101 [label="XV-101"]; XV102 [label="XV-102\\ndivert", shape=diamond]; XV103 [label="XV-103"];', "    " + store,
         f'    E201 [label="E-201 HX-D\\n{"2 × 1-1 shells, 74 m²" if a1 else "2 shells (1-4), 121 m²"}", style=filled, fillcolor="#e8f0fb"];',
         '    P201 [label="P-201A/B\\n+ S-201A/B", shape=circle, width=0.9]; FV401 [label="FV-401", shape=circle, width=0.6]; TK703 [label="TK-703 / P-703\\ndrain & first fill", shape=cylinder];',
         ('    P101 [label="P-101A/B\\n+ S-101A/B", shape=circle, width=0.9]; E701 [label="E-701 / V-701\\nvent condenser\\n+ FA-701", shape=box];' if a1 else ""),
         '    PSV [label="PSV-201/301\\nPVRV", shape=invtriangle]; HT [label="HT-101…104\\nheat tracing", shape=note]; FC [label="' + ("FC-201" if a1 else "FC-301") + '\\nfoundation cooling", shape=note]; }',
         f'  HS -> XV101 [label="{L("S-101")}", color="#d62728", penwidth=2]; XV101 -> XV102 [color="#d62728", penwidth=2];',
         f'  XV102 -> TK [label="{L("S-103")}", color="#d62728", penwidth=2]; XV102 -> XV103 [label="off-spec bypass", style=dashed];',
         (f'  TK -> P101 [label="{L("S-104")}", color="#1f77b4", penwidth=2]; P101 -> XV103 [color="#1f77b4", penwidth=2];' if a1 else f'  TK -> XV103 [label="{L("S-104")}", color="#1f77b4", penwidth=2];'),
         f'  XV103 -> HS [label="{L("S-102")}", color="#1f77b4", penwidth=2];',
         f'  TK -> E201 [label="{L("S-201")}", color="#d62728", penwidth=2]; E201 -> P201 [label="L-202", color="#1f77b4", penwidth=2]; P201 -> TK [label="{L("S-202")}", color="#1f77b4", penwidth=2];',
         '  P201 -> FV401 [label="R-401", style=dashed]; FV401 -> TK [style=dashed];',
         f'  USER -> E201 [label="{L("S-301")}", color="#2ca02c", penwidth=2]; E201 -> USER [label="{L("S-302")} PRODUCT", color="#2ca02c", penwidth=2];',
         ('  N2S -> TK [label="U-601", style=dashed]; TK -> E701 [style=dashed]; E701 -> ATM [label="V-702", style=dashed]; E701 -> TK [label="condensate", style=dotted];' if a1
          else '  N2S -> TK302 [label="U-601", style=dashed]; TK302 -> ATM [label="V-702", style=dashed]; P201 -> TK302 [dir=both, style=dotted, label="expansion"];'),
         '  TK703 -> TK [label="M-704 (make-up)", style=dashed]; TK -> TK703 [label="W-703 drain", style=dotted]; MCC -> P201 [label="E-501", style=dashed, color="#eda100"];',
         '  MCC -> HT [label="E-502", style=dashed, color="#eda100"]; TK -> PSV [style=dotted]; TK -> AMB [label="L-701a–d", style=dotted, color="#888888"];',
         f'  SUM [shape=plaintext, label={summary_table(c, ["S-101", "S-103", "S-104", "S-102", "S-201", "S-202", "S-301", "S-302", "U-601", "V-702", "M-704", "W-703", "E-501"])}];',
         '  {rank=sink; SUM}', "}"]
    return "\n".join(x for x in g if x)

# ====================================================================== P&ID sketch (critical loop, base)
INSTR = [  # tag, description, principle, location, P&ID?
 ("TT-101A1…A6", "Stratification profile TK-101A (typ. B, C, D: TT-101B1…D6)", "Multipoint thermocouple in thermowell N8", "TK-101A–D"),
 ("LT-101A", "Gas/liquid interface level TK-101A (typ. B–D)", "Guided-wave radar (rated 25 bar/230 °C, VERIFY)", "TK-101A–D"),
 ("LSHH-101A", "Independent high-high level TK-101A (typ. B–D)", "Vibrating fork / DP switch (independent of LT)", "TK-101A–D"),
 ("LSLL-101A", "Independent low-low level TK-101A (typ. B–D)", "As LSHH", "TK-101A–D"),
 ("PT-101A", "Vessel pressure TK-101A (typ. B–D)", "Pressure transmitter", "TK-101A–D"),
 ("PT-601", "Gas-cushion header pressure", "Pressure transmitter", "Gas header"),
 ("PIC-601", "Cushion pressure control → PV-601A (admit) / PV-601B (vent) split range", "DCS/PLC PID", "Gas header"),
 ("PV-601A", "N₂ admission valve (fail close)", "Globe, positioner", "Gas header"),
 ("PV-601B", "Vent valve downstream of E-701 (fail close)", "Globe, positioner", "Gas header"),
 ("TT-701", "E-701 gas outlet temperature", "RTD", "E-701"),
 ("TT-101", "Charge inlet temperature S-101", "RTD", "L-101"),
 ("FT-101", "Charge flow", "Vortex / DP (150–210 °C water)", "L-104"),
 ("TT-103", "Charge return temperature S-102", "RTD", "L-104"),
 ("XV-101", "Charge inlet isolation (fail close)", "Actuated valve + ZSO/ZSC", "L-101"),
 ("XV-102", "Off-spec charge divert (3-way)", "Actuated valve + ZS", "L-101"),
 ("XV-103", "Charge outlet isolation (fail close)", "Actuated valve + ZS", "L-104"),
 ("XV-1A1", "TK-101A hot-port isolation (typ. XV-1B1…D1)", "Actuated valve + ZS", "TK-101A"),
 ("XV-1A2", "TK-101A cold-port isolation (typ. XV-1B2…D2)", "Actuated valve + ZS", "TK-101A"),
 ("TT-201", "E-201 storage inlet temperature", "RTD", "L-201"),
 ("TT-202", "E-201 storage outlet temperature", "RTD", "L-202"),
 ("PDT-201", "E-201 storage-side ΔP (fouling)", "DP transmitter", "E-201"),
 ("TT-301", "User return temperature S-301", "RTD", "User side"),
 ("TT-302", "User supply temperature S-302", "RTD", "User side"),
 ("TIC-302", "User supply temperature control → SC-201A/B speed", "DCS/PLC PID", "User side"),
 ("FT-301", "User flow (duty)", "Magnetic/vortex (VERIFY temperature)", "User side"),
 ("QI-301", "Delivered heat duty (computed FT-301 × Δh)", "Calculated", "DCS"),
 ("PDT-201A", "Strainer S-201A ΔP (typ. B)", "DP transmitter", "P-201A suction"),
 ("PT-201A", "P-201A suction pressure (typ. B)", "Pressure transmitter", "P-201A suction"),
 ("PT-202", "Pump discharge header pressure", "Pressure transmitter", "L-203"),
 ("FT-201", "Storage-side loop flow (min-flow logic)", "Vortex / DP", "L-203"),
 ("FIC-401", "Min-flow control → FV-401", "DCS/PLC PID", "R-401"),
 ("FV-401", "Min-flow recirculation valve (fail open)", "Globe, positioner", "R-401"),
 ("VT-201A", "P-201A vibration (typ. B)", "Accelerometer", "P-201A"),
 ("SC-201A", "P-201A VFD speed (typ. B)", "VFD", "MCC"),
 ("AT-701", "Water chemistry (O₂, pH, conductivity) at SC-701", "Analysers", "Sample panel"),
 ("TT-704", "Make-up temperature", "RTD", "PK-704"),
 ("LT-704", "Make-up tank T-704 level", "DP / radar", "PK-704"),
 ("AT-704", "Make-up water conductivity", "Analyser", "PK-704"),
 ("FQI-704", "Make-up water totaliser", "Flow totaliser", "PK-704"),
 ("AT-601", "O₂ content of N₂ supply", "Analyser", "PK-601"),
 ("FQI-601", "N₂ consumption totaliser (leak detection)", "Flow totaliser", "PK-601"),
 ("PSV-101A", "TK-101A relief (typ. B–D), set ≤ 25 bar(g)", "Spring PSV", "TK-101A–D"),
 ("PSV-301", "E-201 user-side relief, set 16 bar(g)", "Spring PSV", "E-201"),
 ("PSV-601", "N₂ supply relief", "Spring PSV", "PK-601 outlet"),
 ("HT-701", "Freeze tracing, instrument/drain dead legs (typ. 702–704)", "Self-regulating", "Dead legs")]
def pid_base():
    g = ["digraph PID_Sketch_Base {", COMMON.replace("rankdir=LR", "rankdir=LR").replace("nodesep=0.45", "nodesep=0.35"),
         '  label="ENERGY-025 — P&ID-level SKETCH, Base critical loop: TK-101A (typ. of A–D) + P-201A/B + E-201 + cushion. PRELIMINARY / ILLUSTRATIVE (P11, Rev A). Not for construction. ISA-5.1-style tags"; labelloc=t;',
         '  node [shape=box];',
         # vessel and gas system
         '  subgraph cluster_V { label="TK-101A (typ. B, C, D) — 25 bar(g) / 230 °C"; color="#555555";',
         '    TK [label="TK-101A\\nN1 hot diffuser (top)\\nN2 cold diffuser (bottom)\\nN9 manway DN500", shape=cylinder, height=2.2];',
         '    TT101A [label="TT\\n101A1…6", shape=circle, fixedsize=true, width=0.75, fontsize=7]; LT101A [label="LT\\n101A", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '    LSHH [label="LSHH\\n101A", shape=circle, fixedsize=true, width=0.7, fontsize=7]; LSLL [label="LSLL\\n101A", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '    PT101A [label="PT\\n101A", shape=circle, fixedsize=true, width=0.7, fontsize=7]; PSV101A [label="PSV-101A\\nset ≤25 bar(g)", shape=invtriangle];',
         '    VNT1 [label="vent DN25\\n(HV, capped)", shape=box, fontsize=7]; DRN1 [label="drain N6 DN50\\ndouble block + bleed\\n→ SC-701 / X-703", shape=box, fontsize=7];',
         '    SP1 [label="sample N10\\n→ SC-701 / AT-701", shape=box, fontsize=7]; HT1 [label="HT-701\\n(dead legs)", shape=note, fontsize=7]; }',
         '  subgraph cluster_G { label="Gas cushion (N₂ + steam) — PIC-601 split range"; color="#888888";',
         '    GH [label="gas-balance header N11", shape=box, style=dashed]; PT601 [label="PT\\n601", shape=circle, fixedsize=true, width=0.7, fontsize=7]; PIC601 [label="PIC\\n601", shape=circle, fixedsize=true, width=0.7, fontsize=7, style=filled, fillcolor="#eeeeee"];',
         '    PV601A [label="PV-601A\\nN₂ admit FC", shape=diamond]; PV601B [label="PV-601B\\nvent FC", shape=diamond]; E701 [label="E-701\\nvent condenser"]; TT701 [label="TT\\n701", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '    N2 [label="from PK-601\\n(U-601), PSV-601", shape=plaintext]; ATMV [label="V-702 to atmosphere\\n(safe location)", shape=plaintext]; }',
         # hot leg
         '  XV1A1 [label="XV-1A1\\nFC, ZSO/ZSC", shape=box]; XV1A2 [label="XV-1A2\\nFC, ZSO/ZSC", shape=box];',
         '  HH [label="hot header L-201 NPS 3", shape=box, style=dashed]; TT201 [label="TT\\n201", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '  subgraph cluster_MIB2 { label="MIB-2: E-201 maintenance isolation boundary (double block + bleed both sides)"; style=dashed; color="#d62728"; fontcolor="#d62728";',
         '    BV1 [label="BV + bleed", shape=box, fontsize=7]; E201 [label="E-201  HX-D\\n3 × (1-4) shells in series\\n121 m², tube = storage\\nshell = user", style=filled, fillcolor="#e8f0fb"];',
         '    BV2 [label="BV + bleed", shape=box, fontsize=7]; PDT201 [label="PDT\\n201", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '    PSV301 [label="PSV-301\\n16 bar(g)", shape=invtriangle]; VD2 [label="vents/drains\\neach shell", shape=box, fontsize=7]; }',
         '  HV201 [label="HV-201\\nbypass LC", shape=box]; TT202 [label="TT\\n202", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         # user side
         '  US [label="user return S-301\\n140 °C, 15 bar(a)", shape=plaintext]; UP [label="PRODUCT S-302\\n180 °C", shape=plaintext];',
         '  TT301 [label="TT\\n301", shape=circle, fixedsize=true, width=0.7, fontsize=7]; FT301 [label="FT\\n301", shape=circle, fixedsize=true, width=0.7, fontsize=7]; TT302 [label="TT\\n302", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '  TIC302 [label="TIC\\n302", shape=circle, fixedsize=true, width=0.7, fontsize=7, style=filled, fillcolor="#eeeeee"]; QI301 [label="QI\\n301", shape=circle, fixedsize=true, width=0.7, fontsize=7, style=filled, fillcolor="#eeeeee"];',
         # pumps with isolation boundaries
         '  subgraph cluster_MIB1 { label="MIB-1: P-201A isolation boundary (typ. P-201B)"; style=dashed; color="#d62728"; fontcolor="#d62728";',
         '    SV1 [label="suction BV", shape=box, fontsize=7]; S201A [label="S-201A\\nbasket strainer", shape=box]; PDT201A [label="PDT\\n201A", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '    PT201A [label="PT\\n201A", shape=circle, fixedsize=true, width=0.7, fontsize=7]; P201A [label="P-201A", shape=circle, width=0.8]; VT201A [label="VT\\n201A", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '    NRV201A [label="NRV-201A", shape=triangle, fontsize=7]; DV1 [label="discharge BV", shape=box, fontsize=7]; CD1 [label="casing vent/drain\\n+ warm-up bypass", shape=box, fontsize=7]; }',
         '  P201B [label="P-201B (standby)\\nS-201B, NRV-201B\\n(identical)", shape=circle, width=1.0];',
         '  SC201 [label="SC-201A/B\\nVFD", shape=box, style=filled, fillcolor="#fff3d6"];',
         '  PT202 [label="PT\\n202", shape=circle, fixedsize=true, width=0.7, fontsize=7]; FT201 [label="FT\\n201", shape=circle, fixedsize=true, width=0.7, fontsize=7];',
         '  FIC401 [label="FIC\\n401", shape=circle, fixedsize=true, width=0.7, fontsize=7, style=filled, fillcolor="#eeeeee"]; FV401 [label="FV-401\\nmin-flow FO", shape=diamond];',
         '  CH [label="cold header L-203 NPS 3\\n(+ M-704 make-up tie-in)", shape=box, style=dashed];',
         # main process lines
         '  edge [penwidth=2];',
         '  TK -> XV1A1 [label="N1", color="#d62728"]; XV1A1 -> HH [color="#d62728"]; HH -> TT201 [color="#d62728", arrowhead=none]; HH -> BV1 [color="#d62728"]; BV1 -> E201 [color="#d62728"];',
         '  E201 -> BV2 [color="#1f77b4"]; BV2 -> TT202 [color="#1f77b4", arrowhead=none]; BV2 -> SV1 [label="L-202 NPS 5", color="#1f77b4"]; SV1 -> S201A [color="#1f77b4"]; S201A -> P201A [color="#1f77b4"];',
         '  P201A -> NRV201A [color="#1f77b4"]; NRV201A -> DV1 [color="#1f77b4"]; DV1 -> FT201 [color="#1f77b4", arrowhead=none]; DV1 -> CH [label="L-203", color="#1f77b4"]; CH -> XV1A2 [color="#1f77b4"]; XV1A2 -> TK [label="N2", color="#1f77b4"];',
         '  BV2 -> P201B [color="#1f77b4", style=dashed]; P201B -> CH [color="#1f77b4", style=dashed];',
         '  HH -> HV201 [style=dashed, color="#d62728"]; HV201 -> BV2 [style=dashed, color="#1f77b4"];',
         '  US -> E201 [color="#2ca02c"]; E201 -> UP [color="#2ca02c"];',
         '  edge [penwidth=1];',
         '  DV1 -> FV401 [label="R-401", style=dashed]; FV401 -> CH [style=dashed];',
         '  TK -> GH [label="N11", style=dotted, dir=both]; GH -> E701 [style=dashed]; E701 -> PV601B [style=dashed]; PV601B -> ATMV [style=dashed]; E701 -> GH [label="condensate", style=dotted];',
         '  N2 -> PV601A [style=dashed]; PV601A -> GH [style=dashed]; TK -> PSV101A [style=dotted]; TK -> VNT1 [style=dotted]; TK -> DRN1 [style=dotted]; TK -> SP1 [style=dotted];',
         '  E201 -> PSV301 [style=dotted]; E201 -> VD2 [style=dotted]; P201A -> CD1 [style=dotted];',
         # signal lines
         '  edge [style=dashed, color="#6250d6", arrowhead=open, penwidth=0.8, fontcolor="#6250d6"];',
         '  TK -> TT101A; TK -> LT101A; TK -> LSHH; TK -> LSLL; TK -> PT101A; GH -> PT601; PT601 -> PIC601; PIC601 -> PV601A; PIC601 -> PV601B; E701 -> TT701;',
         '  E201 -> PDT201; US -> TT301; UP -> TT302; UP -> FT301; TT302 -> TIC302; TIC302 -> SC201 [label="speed SP"]; SC201 -> P201A; SC201 -> P201B; FT301 -> QI301; TT301 -> QI301;',
         '  S201A -> PDT201A; SV1 -> PT201A; P201A -> VT201A; DV1 -> PT202; FT201 -> FIC401; FIC401 -> FV401;',
         '  LSHH -> XV1A1 [label="IL: close XV-101 / XV-1A1"]; HT1 -> DRN1 [arrowhead=none, style=dotted];',
         '  NOTE [shape=note, fontsize=7, label="Legend: ━ red hot water (≈209 °C)  ━ blue cold water (≈150 °C)  ━ green user HTHW;  - - - process aux;  violet dashed = instrument signal;\\n○ field instrument, shaded ○ DCS/PLC function; ◇ control valve (FC fail-close, FO fail-open); ▽ relief; ▷ check valve.\\nMIB = maintenance isolation boundary: double block + bleed on 23 bar hot water (positive isolation, P14).\\nInterlocks and alarm set points: P12. PSV sizing: P14. Line sizes: Line_List.csv. All tags per Equipment_Register / Instrument_Index."];',
         "}"]
    return "\n".join(g)

# ====================================================================== §19 process flowchart (Mermaid)
FLOW = r'''%% ENERGY-025 — §19 Process flowchart (operation of the storage system, Base case; Alt cases identical in logic, tags per Equipment_Register)
%% PRELIMINARY (P11). Inputs → calculations → decisions → convergence/closure checks → alarms/interlocks → exception handling → outputs.
flowchart TD
  IN1[/"INPUTS: design basis DB-2, set points (P12), tariffs<br/>live: T_S101, ṁ_ch avail, user demand Q̇_dem, T_S301<br/>states: TT-101x profiles, LT-101x, PT-601"/]
  CALC1["CALC: state of charge SOC = Σ M_i h(T_i) − E_min (profile integration);<br/>usable energy E_use(t); heat-loss estimate; HX-D duty QI-301"]
  PERM{"Start-up permissives OK?<br/>PT-601 in band, LT in band,<br/>no active trip, N₂ available"}
  ALM0["ALARM: permissive missing → operator guidance;<br/>remain in SAFE HOLD"]
  MODE{"Mode request<br/>(schedule + demand)"}
  CHQ{"Charge available?<br/>T_S101 ≥ T_hot,set − 5 K<br/>AND SOC < SOC_max"}
  DIV["XV-102 divert to cold header<br/>(off-spec charge, SC-08)"]
  CHG["CHARGE: open XV-101/103, hot in N1, cold out N2;<br/>PIC-601 vents via E-701 as inventory heats"]
  DSQ{"Discharge demand Q̇_dem > 0<br/>AND SOC > SOC_min?"}
  DSG["DISCHARGE: start duty pump P-201A/B, VFD speed from TIC-302;<br/>FIC-401 opens FV-401 below 30 % flow"]
  TQ{"T_S302 ≥ T_min (180 °C)?"}
  OFF["ALARM off-spec delivery → user backup boiler (outside boundary);<br/>if SOC low → stop discharge (SC-09)"]
  HOLD["HOLD / STANDBY: pumps off, XVs open on gas header only;<br/>PIC-601 admits N₂ on cool-down"]
  CLOS{"End-of-cycle closure check:<br/>|ε_m| inventory vs metered flows ≤ tol;<br/>energy residual (FT/TT) ≤ tol"}
  RECON["Reconcile / flag instrument drift (FT-101, FT-201, LT, TT strings);<br/>maintenance notification"]
  IL{"Interlock condition?<br/>LSHH/LSLL-101x, PT-601 HH/LL,<br/>TSHH > 215 °C, P-201A/B low suction / low flow,<br/>VT high, PSV lift"}
  TRIP["INTERLOCK ACTION: close XV-101/103 (charge), trip P-201A/B,<br/>FV-401 fails open, PV-601A/B fail closed → SAFE STATE"]
  EXC{"Exception?<br/>utility loss (power, N₂, instrument air),<br/>sensor failure (bad PV), comms loss"}
  EXH["EXCEPTION HANDLING: on power loss all XV/PV fail to safe position;<br/>sensor fault → hold last good value + alarm, inhibit auto mode;<br/>N₂ loss → alarm, restrict cooling transients (CALC-07 cool-down ok)"]
  OUT[/"OUTPUTS: delivered heat (QI-301, MWh/day), SOC trend,<br/>KPIs η_st, η_rt, e_pump, N₂ and make-up use,<br/>alarm/event log, daily report"/]
  IN1 --> CALC1 --> PERM
  PERM -- no --> ALM0 --> PERM
  PERM -- yes --> MODE
  MODE -- charge window --> CHQ
  CHQ -- "T low" --> DIV --> HOLD
  CHQ -- yes --> CHG --> IL
  CHQ -- "SOC max" --> HOLD
  MODE -- demand --> DSQ
  DSQ -- yes --> DSG --> TQ
  TQ -- yes --> IL
  TQ -- no --> OFF --> HOLD
  DSQ -- no --> HOLD
  MODE -- idle --> HOLD --> IL
  IL -- yes --> TRIP --> EXC
  IL -- no --> EXC
  EXC -- yes --> EXH --> PERM
  EXC -- no --> CLOS
  CLOS -- "within tolerance" --> OUT
  CLOS -- "not converged / residual high" --> RECON --> OUT
  OUT --> CALC1
'''

# ====================================================================== write, render
files = {"PFD_Base.dot": pfd_base(), "PFD_Alt1.dot": pfd_alt("Alt-1"), "PFD_Alt2.dot": pfd_alt("Alt-2"), "PID_Sketch_Base.dot": pid_base()}
for fn, src in files.items():
    open(f"{D}/{fn}", "w").write(src)
    for fmt in ("svg", "pdf"):
        r = subprocess.run(["dot", f"-T{fmt}", f"{D}/{fn}", "-o", f"{D}/{fn[:-4]}.{fmt}"], capture_output=True, text=True)
        if r.returncode: print(fn, fmt, r.stderr[:500])
open(f"{D}/Process_Flowchart.mmd", "w").write(FLOW)
cfg = f"{D}/.puppeteer.json"
if not os.path.exists(cfg): open(cfg, "w").write('{"args":["--no-sandbox"]}')
for fmt in ("svg", "pdf"):
    r = subprocess.run(["mmdc", "-i", f"{D}/Process_Flowchart.mmd", "-o", f"{D}/Process_Flowchart.{fmt}", "-p", cfg, "-b", "white"], capture_output=True, text=True)
    if r.returncode: print("mmdc", fmt, r.stderr[-800:])

# ====================================================================== Instrument index
def variants(tag, desc):
    if "typ. B–D" in desc or "typ. B, C, D" in desc or "typ. B–D)" in desc:
        if tag.endswith("1…A6"): return [tag.replace("A1…A6", f"{x}1…{x}6") for x in "ABCD"]
        return [tag[:-1] + x for x in "ABCD"] if tag[-1] == "A" else [tag.replace("1A", "1" + x) for x in "ABCD"]
    if "typ. B)" in desc or "(typ. B" in desc: return [tag[:-1] + x for x in "AB"]
    return [tag]
with open(f"{B}/01_registers/Instrument_Index.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Tag", "Service / description", "Measurement principle / type", "Location", "Case", "P&ID / drawing", "Loop (P12)", "Status"])
    for tag, desc, pr, loc in INSTR:
        on_pid = not tag.startswith(("TT-101 ", "FT-101", "TT-103", "XV-101", "XV-102", "XV-103", "TT-704", "LT-704", "AT-704", "FQI-704", "AT-601", "FQI-601", "PSV-601", "HT-701", "AT-701"))
        for t in variants(tag, desc):
            w.writerow([t, desc.replace(" (typ. B–D)", "").replace(" (typ. B, C, D: TT-101B1…D6)", "").replace(" (typ. B)", "").replace(" (typ. XV-1B1…D1)", "").replace(" (typ. XV-1B2…D2)", ""),
                        pr, loc, "Base", "PID_Sketch_Base" + ("" if t.endswith(("A", "A1…A6", "1A1", "1A2")) or not t[-1] in "BCD" else " (typical)") if on_pid else "PFD_Base", "to assign in P12", "PRELIMINARY (P11)"])
    for c in ["Alt-1", "Alt-2"]:
        rows = [("TT-301", "User return temperature"), ("TT-302", "User supply temperature"), ("TIC-302", "User supply T → SC-201A/B speed"), ("FT-301", "User flow"), ("QI-301", "Delivered duty"),
                ("TT-201", "E-201 oil inlet"), ("TT-202", "E-201 oil outlet"), ("PDT-201", "E-201 oil-side ΔP"), ("FT-201", "Oil loop flow / min-flow"), ("FIC-401", "Min-flow control"),
                ("PT-201A", "P-201A suction"), ("PT-201B", "P-201B suction"), ("PT-202", "Pump discharge header"), ("PDT-201A", "Strainer S-201A ΔP"), ("PDT-201B", "Strainer S-201B ΔP"),
                ("VT-201A", "P-201A vibration"), ("VT-201B", "P-201B vibration"), ("SC-201A", "P-201A VFD"), ("SC-201B", "P-201B VFD"),
                ("LT-703", "TK-703 level"), ("TT-703", "TK-703 temperature"), ("TT-FND1", "Foundation / soil interface temperature (OI-32)"), ("AT-201", "Oil degradation sample (lab)"),
                ("TT-HT1", "Heat-tracing circuit 1 TC (typ. HT-101…104)")]
        if c == "Alt-1":
            rows += [("TT-211A1…TT-211C10", "Thermocline profile, 3 strings × 10 points"), ("LT-201", "Oil level (radar)"), ("PT-201", "Blanket pressure"), ("FT-101", "Charge flow (P-101)"),
                     ("PT-101A", "P-101A suction"), ("PT-101B", "P-101B suction"), ("PDT-101A", "Strainer S-101A ΔP"), ("PDT-101B", "Strainer S-101B ΔP"), ("VT-101A", "P-101A vibration"),
                     ("VT-101B", "P-101B vibration"), ("SC-101A", "P-101A VFD"), ("SC-101B", "P-101B VFD"), ("TT-701", "Vent condenser outlet"), ("LSH-701", "KO pot V-701 high level")]
        else:
            rows += [("TT-311A1…TT-311D6", "Embedded module TCs, 6 per module"), ("LT-302", "TK-302 level"), ("PT-302", "TK-302 blanket pressure"), ("FT-301A", "Module A flow (typ.)"),
                     ("FT-301B", "Module B flow"), ("FT-301C", "Module C flow"), ("FT-301D", "Module D flow")]
        for tag, desc in rows:
            w.writerow([tag, desc, "see datasheet", "—", c, "PFD_" + c.replace("-", ""), "to assign in P12", "PRELIMINARY (P11)"])

# ====================================================================== tag consistency check
tagre = re.compile(r"\b(?:FQI|LSH|TK|E|P|S|SC|PK|XV|HV|FV|PV|NRV|PSV|PVRV|PCV|HT|FC|TES|TT|LT|PT|PIC|FT|FIC|TIC|QI|PDT|VT|LSHH|LSLL|AT|V|FA|X|C|T)-\d{3}[A-D]?\d?\b")
def tags_in(txt): return set(tagre.findall(txt.replace("\\n", " ")))
bub = re.compile(r"\b([A-Z]{2,4})\\n(\d{3}[A-D]?\d?)")
eq = set(); [eq.update(tags_in(r["Tag"].replace("…", " ").replace("–", " ").replace("/", " ") + " " + r["Service"])) for r in csv.DictReader(open(f"{B}/01_registers/Equipment_Register.csv"))]
def expand(t):   # TK-101A–D, P-201A/B forms
    out = set(tagre.findall(t))
    for base, a, b in re.findall(r"([A-Z]+-\d{3})([A-D])[–/]([A-D])", t):
        for ch in "ABCD"[("ABCD".index(a)):("ABCD".index(b) + 1)]: out.add(base + ch)
    for base in re.findall(r"([A-Z]+-\d{3})[A-D]?/[A-D]", t): out.update({base + "A", base + "B"})
    return out
eqx = set()
for r in csv.DictReader(open(f"{B}/01_registers/Equipment_Register.csv")):
    eqx |= expand(r["Tag"] + " " + r["Service"])
ins = set(); [ins.update(expand(r["Tag"] + " " + r["Service / description"])) for r in csv.DictReader(open(f"{B}/01_registers/Instrument_Index.csv"))]
streams = {r["Stream ID"] for r in SR}
rep = ["P11 tag-consistency check (automatic): every equipment/instrument tag on each drawing must exist in Equipment_Register.csv or Instrument_Index.csv; every stream ID must exist in Stream_Register.csv.\n"]
ok_all = True
for fn in list(files) + ["Process_Flowchart.mmd"]:
    txt = open(f"{D}/{fn}").read()
    txt = txt + " " + " ".join(f"{a}-{b}" for a, b in bub.findall(txt))
    t = expand(txt) ; t = {x for x in t if not re.match(r"^(S|L|E|M|U|V|W|R)-[1-7]\d{2}[a-d]?$", x) or x in eqx or x in ins}
    unknown = sorted(x for x in t if x not in eqx and x not in ins)
    sids = set(re.findall(r"\b(?:S|R|E|U|V|W|M)-\d{3}\b|\bL-70\d[a-d]?\b", txt))
    sids = {s for s in sids if s[:2] in ("S-", "R-", "U-", "V-", "W-", "M-", "E-", "L-") and (s in streams or s.split("a")[0] in streams or s in {"L-701a", "L-701b", "L-701c", "L-701d"})}
    stream_missing = sorted(s for s in set(re.findall(r"\b(?:S-[1-3]0\d|R-401|U-601|V-702|W-703|M-704|E-50[12])\b", txt)) if s not in streams)
    status = "PASS" if not unknown and not stream_missing else "FAIL"
    ok_all &= status == "PASS"
    rep.append(f"{status}  {fn}: {len(t)} tags checked; not in registers: {unknown or 'none'}; stream IDs not in Stream_Register: {stream_missing or 'none'}")
import glob
itag = re.compile(r"\b(?:TT|LT|PT|PIC|FT|FIC|TIC|QI|PDT|VT|LSHH|LSLL|AT|FQI|LSH|SC)-\d{3}[A-D]?\d?\b")
idx = {}
for r in csv.DictReader(open(f"{B}/01_registers/Instrument_Index.csv")):
    idx.setdefault(r["Case"], set()).update(expand(r["Tag"] + " " + r["Service / description"]))
for fp in sorted(glob.glob(f"{B}/03_calcs/Datasheets/DS_*.md")):
    case = os.path.basename(fp).split("_")[1]
    tx = open(fp).read()
    found = set(itag.findall(tx)) | {x for x in expand(tx) if itag.match(x)}
    miss = sorted(x for x in found if x not in idx.get(case, set()) and not x.startswith("SC-7"))
    st = "PASS" if not miss else "FAIL"; ok_all &= st == "PASS"
    rep.append(f"{st}  {os.path.basename(fp)}: instrument tags not in Instrument_Index ({case}): {miss or 'none'}")
rep.append("\nOVERALL: " + ("PASS" if ok_all else "FAIL"))
open(f"{D}/Tag_Consistency_Check.txt", "w").write("\n".join(rep) + "\n")
print("\n".join(rep))
