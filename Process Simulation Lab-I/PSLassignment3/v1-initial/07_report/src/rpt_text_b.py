"""Chapters 5–8 of the ENERGY-025 report (P24 Rev B): storage vessel, pressure drop, equipment, balances."""
from rpt_lib import n, eq, fig, table, RUN, SENS

R = lambda c, i, f=".2f": n(("reg", c, i), f)
C7 = "03_calcs/CALC-07_results.json"; C11 = "03_calcs/CALC-11_results.json"; C9 = "03_calcs/CALC-09_results.json"
J = lambda p, jp, f=".2f": n(("json", p, jp), f)
DSA = RUN["A"] + "/datasheets/TK-101A-D.csv"
D = lambda path, item, f, scale=None: n(("csv", path, {"item": item}, "value"), f) if scale is None else \
    n(("expr", f"v*{scale}", {"v": ("csv", path, {"item": item}, "value")}), f)


def ch5():
    cap = table(["Quantity", "Base (A)", "Alt-1 (B)", "Alt-2 (D)", "Source"], [
        ("Usable fraction f_use (input)", "0.90 (A-051)", "0.69 (SRC-06)", "0.75 (A-068)", "Assumption register"),
        ("η_dis (f_use − f_hold), engine", R("A", "A-E12", ".4f"), R("B", "B-E12", ".4f"), R("D", "D-E12", ".4f"), "regression rows *-E12"),
        ("Nominal stored energy E_nom (MWh_th)", R("A", "A-E01"), R("B", "B-E01"), R("D", "D-E01"), "*-E01"),
        ("Charge heat per cycle E_ch (MWh_th)", R("A", "A-E03"), R("B", "B-E03"), R("D", "D-E03"), "*-E03"),
        ("Storage discharge per cycle E_dis (MWh_th)", R("A", "A-E04", ".3f"), R("B", "B-E04", ".3f"), R("D", "D-E04", ".3f"), "*-E04"),
        ("Storage medium", R("A", "A-V-M_tot_t", ".1f") + " t water", R("B", "B-V-filler_t", ".0f") + " t filler + " + R("B", "B-V-oil_t", ".1f") + " t oil",
         R("D", "D-V-concrete_t", ".0f") + " t concrete + " + R("D", "D-V-oil_inventory", ".2f") + " m³ oil", "*-V-* rows"),
        ("Store volume (m³)", R("A", "A-V-V_gross", ".1f"), R("B", "B-V-V_bed", ".1f"), R("D", "D-V-V_storage", ".1f"), "*-V-* rows"),
        ("Volumetric storage density (kWh/m³)", n(("expr", "e*1000/v", {"e": ("reg", "A", "A-E01"), "v": ("reg", "A", "A-V-V_gross")}), ".1f") + " (gross vessel)",
         R("B", "B-V-e_v_kWh_m3", ".1f") + " (bed)", R("D", "D-V-e_v_kWh_m3", ".1f") + " (module)", "derived / *-e_v"),
        ("Gross volume per usable MWh (m³/MWh)", R("A", "A-K-vE", ".2f"), R("B", "B-K-vE", ".2f"), R("D", "D-K-vE", ".2f"), "*-K-vE"),
    ], "Table 5.1 — Capacity, nominal versus usable energy and storage inventory (engine P23b, regression_p19_*.csv).", [26, 16, 22, 22, 12])
    surf = []
    for s in ("shell", "top head", "bottom head"):
        surf.append((s, n(("csv", RUN["A"] + "/plotdata/fig_heatloss_surfaces.csv", {"surface": s}, "A_out"), ".2f"),
                     n(("csv", RUN["A"] + "/plotdata/fig_heatloss_surfaces.csv", {"surface": s}, "Q_per_unit"), ".1f"),
                     n(("expr", "t-273.15", {"t": ("csv", RUN["A"] + "/plotdata/fig_heatloss_surfaces.csv", {"surface": s}, "T_surface")}), ".1f")))
    st = table(["Surface (one vessel)", "Outer area (m²)", "Loss (W)", "Surface T (°C)"], surf,
               "Table 5.2 — Base heat loss by surface for one TK-101 vessel at 27 °C, 5 m/s, before the 15 % thermal-bridge allowance (engine plotdata/fig_heatloss_surfaces.csv).", [20, 12, 10, 12])
    q_sum = n(("expr", "4*(a+b+c)/1000", {"a": ("csv", RUN["A"] + "/plotdata/fig_heatloss_surfaces.csv", {"surface": "shell"}, "Q_per_unit"),
                                           "b": ("csv", RUN["A"] + "/plotdata/fig_heatloss_surfaces.csv", {"surface": "top head"}, "Q_per_unit"),
                                           "c": ("csv", RUN["A"] + "/plotdata/fig_heatloss_surfaces.csv", {"surface": "bottom head"}, "Q_per_unit")}), ".2f")
    cool16 = n(("expr", "483.15 - t", {"t": ("csv", RUN["A"] + "/plotdata/fig_cooldown_mean.csv", {"t": "57600"}, "T_storage")}), ".2f")
    cool72 = n(("expr", "483.15 - t", {"t": ("csv", RUN["A"] + "/plotdata/fig_cooldown_min.csv", {"t": "259200"}, "T_storage")}), ".2f")
    return f"""
# 5 Storage vessel design

This chapter covers the first of the two central topics (project instructions §6.1–6.4, 6.7; A§11). The Base vessels are treated in full; the Alt-1 tank and the Alt-2 modules follow in Section 5.7. Every number is the P23b engine value; the P07/P08 hand calculations (CALC-07, CALC-08) were reproduced by the engine within the benchmark tolerances (06_tests/P18–P20_Manual_vs_MATLAB.md).

## 5.1 Required capacity: nominal versus usable

**Objective and basis.** Deliver E_del = 2.0 MW_th × 8 h = 16 MWh_th per cycle at S-302 (DBP-03/04) after a 16 h hold (DBP-18), with a discharge-path efficiency η_dis = 0.98 (A-049) and, in the sizing step, the hold loss taken at the allowable 2 %/day (DBP-24).

**Substitution (Equation 4.1, Base).** f_hold = 0.02 × 16/24 = {n(("expr", "0.02*16/24", {}), ".5f")}; η_dis(f_use − f_hold) = 0.98 × (0.90 − 0.01333) = {R("A", "A-E12", ".5f")}; E_nom = 16 / {R("A", "A-E12", ".5f")} = **{R("A", "A-E01", ".2f")} MWh_th**. The usable capacity is E_use = 0.90 × {R("A", "A-E01", ".2f")} = {n(("expr", "0.9*e", {"e": ("reg", "A", "A-E01")}), ".2f")} MWh_th. Dimensional check: MWh/(–·–) = MWh.

**Active mass (Equation 4.2).** At the ullage pressure p_op = p_sat(220 °C) = {J(C7, "base/p_op_bar", ".3f")} bar(a), h(210 °C) − h(150 °C) = Δh = {n(("expr", "d/1000", {"d": ("json", C7, "base/dh")}), ".2f")} kJ/kg (IAPWS-95). Hence M_act = E_nom/Δh = {R("A", "A-E01", ".2f")} × 3.6×10⁹ J / {n(("json", C7, "base/dh"), ".0f")} J/kg = **{R("A", "A-V-M_act_t", ".1f")} t**. With a constant cₚ at the mean temperature the mass would be {J(C7, "base/M_cst_t", ".1f")} t ({n(("expr", "100*(a/b-1)", {"a": ("json", C7, "base/M_cst_t"), "b": ("json", C7, "base/M_act_t")}), ".2f")} % more), so the constant-property approximation is acceptable for checking but the integral form is used (project instructions §6.2).

**Interpretation.** Nominal capacity exceeds delivered energy by {n(("expr", "100*(e/16-1)", {"e": ("reg", "A", "A-E01")}), ".1f")} % for Base, {n(("expr", "100*(e/16-1)", {"e": ("reg", "B", "B-E01")}), ".1f")} % for Alt-1 and {n(("expr", "100*(e/16-1)", {"e": ("reg", "D", "D-E01")}), ".1f")} % for Alt-2. The difference is set almost entirely by f_use, which is an input in all three cases (Section 4.10, U-27). Table 5.1 summarises the three stores.
{cap}
The Base volumetric density of the gross vessel volume is lower than the bed density of the oil–rock store, but the Base energy density of the water itself (ρ_c Δh ≈ 67 kWh/m³) is of the same order as the published Heineken figure of about 85 kWh/m³ over a wider ΔT (SRC-14/16; plausibility only).

## 5.2 Inventory, volumes, thermal expansion and fill levels

The water inventory comprises the active mass, a 5 % design margin (A-050), a 5 % dead zone above the top and below the bottom diffuser (A-052) and about 3 m³ in the external loop (A-054): **{R("A", "A-V-M_tot_t", ".1f")} t** in total. Because all the water stays in the vessels (single-medium direct storage), the largest liquid volume occurs in the all-hot state. Using ρ(210 °C) = {J(C7, "base/rho_h", ".2f")} kg/m³ and ρ(150 °C) = {J(C7, "base/rho_c", ".2f")} kg/m³ at p_op (Equation 4.4), the thermal expansion between all-cold and all-hot is **ΔV = {R("A", "A-V-dV", ".2f")} m³**. With a minimum ullage of 5 % of gross volume in the all-hot state (A-053), the gross volume is **{R("A", "A-V-V_gross", ".1f")} m³**; the fill fraction swings between ϕ_max = {J(C7, "base/phi_max", ".2f")} (all hot) and ϕ_min = {R("A", "A-V-phi_min", ".3f")} (all cold). The minimum operating inventory is the dead-zone water plus the diffuser submergence; the vessels run liquid-full under the gas cushion, so no separate pump heel is needed.

## 5.3 Vessel number, geometry and orientation

Vertical vessels with 2:1 ellipsoidal heads were chosen because height favours stratification. The search covered N = 3, 4, 5, 6 and 8 vessels with D = 3.2, 3.6 and 4.0 m under the constraints D ≤ 4.0 m (road transport, A-057), overall height ≤ 18 m and 2.5 ≤ H/D ≤ 4.5, and selected the feasible option with the least steel (CALC-07 CB.7). The result is **{R("A", "A-V-N", "int")} × TK-101A–D**, D = {R("A", "A-V-D", ".1f")} m, tangent length {R("A", "A-V-L_shell", ".2f")} m, overall height {R("A", "A-V-H", ".2f")} m, {R("A", "A-V-V_each", ".1f")} m³ each, steel (shell and heads only) {R("A", "A-V-steel_t", ".1f")} t. The vessels are connected in parallel with balanced manifolds and a common gas header (nozzle N11). The P20 cost optimiser found that 3 vessels of about 3.2–3.3 m would lower LCOH by about 0.58 INR/kWh_th with H/D at its 4.5 limit (Section 11.7); whether N may be changed is a user decision (OI-79).

## 5.4 Pressure classification and mechanical screening

**Classification (project instructions §6.4).** The Base store is **pressurised storage**: the ullage is held at p_op = {R("A", "A-V-p_op_bar", ".2f")} bar(a), the saturation pressure at 220 °C, which keeps the 210 °C water 10 K subcooled; the vessel is an unfired pressure vessel. The design pressure is 25 bar(g) at the top (DBP-38 placeholder; 12 % above p_op) and the design temperature 230 °C (T_h + 20 K, A-055). The design temperature is a metal temperature; at the design pressure the saturation temperature is about 226 °C, well above the 210 °C maximum water temperature, so the stored water stays subcooled at all operating states. Alt-1 is **near-atmospheric** (+5 kPa(g) N₂ blanket) and Alt-2 is an **atmospheric** solid store whose only pressure parts are the tube register and headers.

**Thickness screening (Equation 4.6, EQ-V10; ASME VIII-1 UG-27 form, VERIFY).** At the bottom the design pressure is P = 25 bar(g) + ρ_c g H = {D(DSA, "Bottom design pressure", ".4g", 1e-5)} bar(g). With R = 1.6 m, S = 138 MPa for SA-516 Gr 70 at 230 °C (secondary source SRC-43, VERIFY in ASME II-D, OI-21), E = 0.85 (spot radiography, A-058) and CA = 1.5 mm (A-059):

t_shell = 2.6005×10⁶ × 1.6 / (138×10⁶ × 0.85 − 0.6 × 2.6005×10⁶) + 0.0015 = {n(("expr", "(p*1.6/(138e6*0.85-0.6*p)+0.0015)*1000", {"p": ("csv", DSA, {"item": "Bottom design pressure"}, "value")}), ".2f")} mm,

which matches the engine value **{R("A", "A-V-t_shell_mm", ".2f")} mm** (heads {D(DSA, "Head thickness incl. CA (PRELIMINARY)", ".1f", 1000)} mm). The hydrostatic share of the bottom design pressure is {D(DSA, "Hydrostatic share at bottom", ".1f", 100)} %: the vessel pressure is dominated by the cushion, not by the liquid head. **This is vessel internal pressure; it is not a line pressure drop** (SR-4).

**Not evaluated (VERIFY for detailed design):** thermal-cycling fatigue (about 7 500 cycles of the stratified front moving through the shell over 25 years), nozzle loads, seismic (IS 1893) and wind (IS 875) loads, PWHT and toughness, hydrotest loads on foundations, and the skirt hot-box detail. No code compliance is claimed.

## 5.5 Gas cushion, inventory management and vacuum on cool-down

The ullage must stay above p_op at every state of charge. Four concepts were compared in CALC-07 CB.6: a closed N₂ cushion needs an impractically large gas volume (82–2 516 m³ depending on design pressure), a spill-back expansion tank rejects about 1.5 MWh per cycle, and a steam pad may bring the vessel within the Boilers Act (RC-01). The **pressure-controlled N₂ cushion** was selected: N₂ is admitted on cool-down and the gas (N₂ plus steam) is vented through E-701 as the water expands. The engine gives an annual N₂ use of {R("A", "A-U02", ".1f")} t/yr.

**Vacuum (EQ-V09, Equation 4.7, new in P23b).** If N₂ admission is lost and the closed store cools to the 2 °C minimum ambient, the gas space keeps only its N₂: at 210 °C the cushion is mostly steam (p_v(210 °C) ≈ 19 bar of the 23.2 bar(a)), so the N₂ partial pressure is only about 4 bar. As the water contracts and the steam condenses, the Base gas space falls to **{n(("re", RUN["A"] + "/manifest.json", r"cool-down to 2\.0 °C gives (\d+\.\d+) bar\(a\)"), ".3f")} bar(a)**, {n(("re", RUN["A"] + "/manifest.json", r"bar\(a\) gas pressure \((\d+\.\d+) bar below atmosphere"), ".3f")} bar below atmosphere. The Alt-1 tank reaches **{n(("re", RUN["B"] + "/manifest.json", r"cool-down to 2\.0 °C gives (\d+\.\d+) bar\(a\)"), ".3f")} bar(a)**. Alt-2 was not evaluated. The P07 hand calculation (CALC-07 CB.6) reported {J(C7, "base_cooldown_p_end_bar", ".2f")} bar(a) and "no vacuum"; it treated the whole cushion as N₂ and is **superseded**. The P11 datasheet DS_Base_TK-101A-D was corrected in P24. The Base vessels therefore need one of: a reliable N₂ backup with an interlocked low-pressure alarm (PAL-601 exists), a vacuum-relief device, or an external-pressure rating. This is OI-86, open (Chapter 10).

## 5.6 Insulation, heat loss and cool-down

**Model and boundary conditions (project instructions §6.7).** Each vessel surface is a conduction layer of mineral wool, k(T) from SRC-45 at the layer mean temperature, with aluminium cladding (ε = 0.15, A-043). The outer surface loses heat by mixed convection and radiation (Equation 4.8). The design case is the whole store at T_h; ambient 27 °C, wind 5 m/s (DBP-28/30). Internal film and steel wall resistances are below 0.5 % of the insulation resistance and are neglected (CALC-08 §1.1). Nozzles, supports and skirts are covered by a 15 % thermal-bridge allowance (A-078); they are not calculated individually.

**Thickness selection.** The thickness is the largest of three criteria, rounded up to 25 mm: personnel protection (surface ≤ 60 °C at 49 °C calm, ASTM C1055 basis, SRC-47), the 2 %/day loss limit (DBP-24) and an economic optimum with illustrative costs. For Base the first two both give **{R("A", "A-L05", ".3f")} m**. Figure 5.1 shows the daily loss and the surface temperature against thickness for the three cases (P20 OAT study S-04).
{fig("figures/fig_insulation.png", "Figure 5.1 — Daily standing loss (left) and outer surface temperature at 49 °C calm ambient (right) versus insulation thickness; CON-10 and CON-09 limits marked (05_matlab/outputs/" + SENS.split("/")[-1] + "/plotdata/fig_oat_S-04_*.csv).")}
**Results.** Table 5.2 gives the loss by surface for one vessel. The four vessels lose {q_sum} kW before the allowance and **{R("A", "A-L01", ".2f")} kW** after it, which is **{R("A", "A-L02", ".2f")} % of E_nom per day** — just inside the 2 %/day limit. The maximum surface temperature at the 46 °C design maximum ambient is {R("A", "A-L03", ".1f")} °C.
{st}
**Cool-down.** Figure 5.2 shows the lumped store temperature after isolation. The mean temperature falls by {cool16} K during the 16 h design hold at 27 °C and by {cool72} K in a 72 h outage at 2 °C. Water cannot freeze in the store, since the design minimum ambient is 2 °C and the record minimum 1.8 °C (SRC-25); exposed instrument dead legs need freeze-protection tracing (A-085). A lumped temperature understates how long the *outlet* temperature of a stratified store stays usable, so these times are conservative indicators.
{fig("figures/fig_cooldown.png", "Figure 5.2 — Lumped cool-down of the Base store after isolation, at 2 °C and 27 °C ambient (engine plotdata/fig_cooldown_*.csv).")}
**Reliability of the loss result.** These are model values. Applied to the only usable published tank, the same functions give 28–41 % of the measured loss (Section 12.5). The loss and insulation results are therefore **lower bounds**; with the correction implied by that comparison the Base store would lose about 4–7 %/day and miss DBP-24 (OI-88).

## 5.7 Alternative stores

**Alt-1, TK-201 (thermocline).** A single flat-bottom tank, D = {R("B", "B-V-D", ".1f")} m, bed height {R("B", "B-V-H_bed", ".2f")} m (H/D ≈ 1.04), shell height {R("B", "B-V-H_shell", ".2f")} m, holding {R("B", "B-V-filler_t", ".0f")} t of quartzite and sand (porosity 0.25, A-035r) and {R("B", "B-V-oil_t", ".1f")} t of T66 (Equation 4.3: e_v = {R("B", "B-V-e_v_kWh_m3", ".1f")} kWh/m³ of bed). Floor bearing is {R("B", "B-V-bearing_kPa", ".0f")} kPa against an assumed 200 kPa limit (A-064, no geotechnical data). The oil expands by {R("B", "B-V-dV_oil", ".1f")} m³ between 160 and 300 °C; the ullage is N₂-blanketed at +5 kPa(g), and the oil vapour vented on heat-up (saturated ullage y ≈ 0.29 at 300 °C) makes a vent condenser mandatory. Insulation {R("B", "B-L05", ".3f")} m gives {R("B", "B-L01", ".2f")} kW ({R("B", "B-L02", ".2f")} %/day). Without cooling, the soil under the hot floor would reach {R("B", "B-L04", ".0f")} °C against a 90 °C criterion (A-077), so foundation air cooling is required. The shell was screened with the API 650 one-foot method only as an indication ({D(RUN['B'] + '/datasheets/TK-201.csv', 'One-foot bottom course (SCREENING)', '.2f', 1000)} mm bottom course): at 300 °C the tank is outside API 650 Annex M and API 620 (DR-55), so a project-specific design basis is needed. Thermal ratcheting of the wall against the settling filler is not calculated (R-04).

**Alt-2, TES-301A–D (concrete).** {R("D", "D-V-N_modules", "int")} modules of {R("D", "D-V-V_module", ".2f")} m³ (12.0 × 2.4 × 2.4 m, A-071), {R("D", "D-V-V_storage", ".1f")} m³ in total with {R("D", "D-V-concrete_t", ".0f")} t of concrete and {R("D", "D-V-tube_km", ".1f")} km of 18 mm tube (tube density from SRC-09); e_v = {R("D", "D-V-e_v_kWh_m3", ".1f")} kWh/m³. The store is atmospheric; the oil (≈ {R("D", "D-V-oil_inventory", ".1f")} m³) is held at pump pressure in the register and expands into the N₂-blanketed tank TK-302 ({R("D", "D-V-V_exp_tank", ".2f")} m³). A hoop check of the tube at 10 bar(g) gives a required wall far below the 2 mm wall, so the tube wall is set by fabrication and corrosion. Insulation {R("D", "D-L05", ".3f")} m gives {R("D", "D-L01", ".2f")} kW; the soil interface would reach {R("D", "D-L04", ".0f")} °C without cooling. First-heating moisture release and concrete–tube thermal stress are not calculated.

## 5.8 Nozzles, supports, access and foundations (Base)

Each TK-101 vessel has a top radial diffuser N1 (hot port) and a bottom radial diffuser N2 (cold port; ≤ 1.0 m/s at pump suction), sized for the larger of the charge and discharge flows divided equally among the vessels; N3 N₂ cushion (DN25); N4 PSV (size not run, OI-41); N5 vent to E-701 (DN50); N6 bottom drain (DN50); N7a/b level taps; N8 multipoint thermocouple well (≥ 6 points, stratification profile); N9 DN500 manway; N10 sample point; N11 gas-balance header. The vessels stand on skirts on reinforced-concrete pads with 1.5 m spacing for insulation and maintenance (A-057); the operating weight is about 1 020 kN per vessel, and wind and seismic loads are not calculated. One vessel can be isolated for inspection while three remain in service.
"""


def ch6():
    rows = []
    P = RUN["A"] + "/tables/line_dp.csv"
    for seg in ("L-101", "L-102", "L-103", "L-104", "L-201", "L-202", "L-203", "R-401"):
        g = lambda col, f: n(("csv", P, {"segment": seg}, col), f)
        rows.append((seg, g("circuit", "s"), g("service", "s"), g("T", ".0f"), g("L", ".0f"), g("NPS", "g"), g("ID", ".4f"), g("v_at_1.25x", ".2f"), g("dz", ".2f")))
    lt = table(["Line", "Circuit", "Service", "T (°C)", "L (m)", "NPS", "ID (m)", "v at 1.25 × flow (m/s)", "Δz (m)"], rows,
               "Table 6.1 — Base line list with selected sizes and velocities at 1.25 × normal flow (engine tables/line_dp.csv; all velocities within DBP-25).", [6, 16, 8, 5, 5, 4, 6, 9, 6])
    pr = []
    for lab, c, pfx in (("Base P-201", "A", "A-H-P201"), ("Alt-1 P-201", "B", "B-H-P201"), ("Alt-2 P-201", "D", "D-H-P201")):
        pr.append((lab, R(c, pfx + "-fric", ".1f"), R(c, pfx + "-eq", ".1f"), R(c, pfx + "-st", ".2f"), R(c, pfx + "-dp-N", ".1f"), R(c, pfx + "-dp-Tn", ".1f"),
                   R(c, pfx + "-dp-Mx", ".1f"), R(c, pfx + "-H", ".2f"), R(c, pfx + "-Hr", ".2f"), R(c, pfx + "-Ps", ".2f"), R(c, pfx + "-mot", "g"),
                   R(c, pfx + "-Pin", ".2f"), R(c, pfx + "-NPSH", ".1f")))
    pr.append(("Alt-1 P-101 (charge return)", n(("csv", RUN["B"] + "/tables/pumps.csv", {"pump": "P-101", "condition": "design"}, "dp_friction"), ".1f"),
               n(("csv", RUN["B"] + "/tables/pumps.csv", {"pump": "P-101", "condition": "design"}, "dp_equipment"), ".1f"),
               n(("csv", RUN["B"] + "/tables/pumps.csv", {"pump": "P-101", "condition": "design"}, "dp_static"), ".2f"),
               R("B", "B-H-P101-dp", ".1f"), "–", "–", "–", R("B", "B-H-P101-H_r", ".2f"), R("B", "B-H-P101-P_shaft_kW", ".2f"), R("B", "B-H-P101-mot", "g"),
               R("B", "B-H-P101-P_in_normal_kW", ".2f"), R("B", "B-H-P101-NPSH", ".1f")))
    pt = table(["Pump", "Friction + fittings (kPa)", "Equipment (kPa)", "Static (kPa)", "Δp normal (kPa)", "Δp min (kPa)", "Δp max (kPa)", "H normal (m)",
                "H rated (m)", "P_shaft rated (kW)", "Motor (kW)", "P_in normal (kW)", "NPSHa min (m)"], pr,
               "Table 6.2 — Pump differential build-up (Equation 4.11), head, power and NPSH for each pumped circuit (engine regression rows *-H-*; Alt-1 P-101 from tables/pumps.csv). The P-101 static term is negative because it includes the 495 kPa end-pressure rise to the S-102 interface less the elevation gain.",
               [12, 7, 7, 6, 7, 6, 6, 6, 6, 7, 5, 6, 6])
    cold = table(["Quantity (Alt-1, oil at 60 °C)", "Turndown 0.30", "Normal", "Max 1.25"], [
        ("P-201 Δp (kPa)", R("C", "C-H-P201-cold-dp-Tn", ".2f"), R("C", "C-H-P201-cold-dp-N", ".1f"), R("C", "C-H-P201-cold-dp-Mx", ".1f")),
        ("Minimum Reynolds number", R("C", "C-H-P201-cold-Re-Tn", ".0f"), R("C", "C-H-P201-cold-Re-N", ".0f"), R("C", "C-H-P201-cold-Re-Mx", ".0f"))],
        "Table 6.3 — Alt-1 cold restart with all oil at 60 °C (boundary Case C, engine regression rows C-H-*).", [26, 12, 12, 12])
    return f"""
# 6 Pressure drop, pumping and hydraulic equipment

This is the second central topic (project instructions §6.5–6.6). The chapter keeps three different pressures apart throughout: **line pressure drop** (friction and fittings in pipes), **equipment and storage-medium pressure loss** (E-201, strainer, diffusers, packed bed, tube register) and **vessel internal pressure** (cushion or blanket plus hydrostatic head, Chapter 5). They are added only where Equation 4.11 builds an explicit pump differential (SR-4).

## 6.1 Hydraulic network and line sizing

The Base network has four circuits: the **charge circuit** L-101 to L-104 (driven by the field pump outside the boundary; the storage side only sets the differential the field pump must supply), the **discharge circuit** L-201 (hot leg from the top headers to E-201), L-202 (pump suction) and L-203 (cold return to the bottom headers), and the **minimum-flow recirculation** R-401. Lines are ASME B36.10M Schedule 40 carbon steel with ε = 0.045 mm (A-045). For each line the smallest NPS meeting the velocity limits of DBP-25 at 1.25 × normal flow (A-087) was chosen from three candidates; L-202 was then enlarged to NPS 5 for suction velocity. Table 6.1 lists the result.
{lt}
## 6.2 Flow regime, friction and minor losses

At normal flow all Base segments are fully turbulent (the regime counter of CALC-09 found 0 laminar and 0 transitional segment-cases in {J(C9, "seg_cases", "g")} evaluated), so Colebrook (Equation 4.10) applies inside its range; Haaland and Churchill agree with it within 1.4 % (CALC-09). Fittings use the 3-K method (Darby, SRC-36/48) with coefficients for flanged 90° elbows, gate valves, swing checks and tees; entrance K = 0.5 and exit K = 1.0 (A-091). Published K values scatter by ±25–50 % (SRC-52, U-14); this scatter is carried as K_scale 0.75–1.5 in the uncertainty study.

## 6.3 Base P-201 discharge circuit: worked build-up

**Objective.** Pump differential for P-201 at normal discharge flow ṁ = {n(("csv", RUN["A"] + "/tables/pumps.csv", {"pump": "P-201"}, "mdot_normal"), ".3f")} kg/s ({n(("expr", "q/1.25", {"q": ("csv", RUN["A"] + "/tables/pumps.csv", {"pump": "P-201"}, "Q_rated")}), ".1f")} m³/h).

**Substitution (Equation 4.11).** The loop starts and ends in the same vessels, so p_end − p_start = 0. Line friction and fittings over L-201, L-202 and L-203: **{R("A", "A-H-P201-fric", ".2f")} kPa**. Equipment: E-201 storage side {n(("expr", "p/1000", {"p": ("json", C11, "hx/Base/dP_tube")}), ".2f")} kPa (from its own rating, Section 7.2), suction strainer 10.00 kPa (A-093) and the two diffusers (K = 2 on nozzle velocity, A-092): **{R("A", "A-H-P201-eq", ".2f")} kPa** in total. Static term: only the hot/cold density difference over the loop height acts (thermosiphon), **{R("A", "A-H-P201-st", ".2f")} kPa**. Total:

Δp_pump = 0 + {R("A", "A-H-P201-fric", ".2f")} + {R("A", "A-H-P201-eq", ".2f")} + {R("A", "A-H-P201-st", ".2f")} = **{R("A", "A-H-P201-dp-N", ".2f")} kPa**, i.e. H = Δp/(ρg) = **{R("A", "A-H-P201-H", ".2f")} m** at the 150 °C suction density.

**Interpretation.** E-201 is {n(("expr", "100*(h/1000)/d", {"h": ("json", C11, "hx/Base/dP_tube"), "d": ("reg", "A", "A-H-P201-dp-N")}), ".0f")} % of the pump duty and the strainer {n(("expr", "100*10/d", {"d": ("reg", "A", "A-H-P201-dp-N")}), ".0f")} %; both are equipment terms without vendor data. The 23.2 bar(a) vessel pressure does not appear: it raises NPSHa and the piping design pressure, not the pump head. The circuit Δp is far inside the 3.0 bar budget of DBP-26.

## 6.4 System curve

Figure 6.1 is the P-201 system curve from the engine: total differential, its dynamic part and the static thermosiphon term against storage-side flow. The minimum (0.30 ×), normal and maximum (1.25 ×) points are {R("A", "A-H-P201-dp-Tn", ".1f")}, {R("A", "A-H-P201-dp-N", ".1f")} and {R("A", "A-H-P201-dp-Mx", ".1f")} kPa; the rated point adds a 10 % head margin at maximum flow (A-090). The log-log slope of the dynamic part is close to 2 (1.99 in the P22b trend test), as expected for turbulent flow with Q²-scaled equipment terms.
{fig("figures/fig_system_curve.png", "Figure 6.1 — P-201 system curve, Base (engine plotdata/fig_syscurve_P201*.csv).")}
## 6.5 Pump selection, power and NPSH

Table 6.2 compares all pumped circuits. For Base, the rated point (Q = {n(("csv", RUN["A"] + "/tables/pumps.csv", {"pump": "P-201"}, "Q_rated"), ".1f")} m³/h, H = {R("A", "A-H-P201-Hr", ".2f")} m) needs P_shaft = ρ g Q_v H/η_p = **{R("A", "A-H-P201-Ps", ".2f")} kW** at η_p = 0.60 (A-094). SF × P_shaft = 1.15 × {R("A", "A-H-P201-Ps", ".3f")} = {n(("expr", "1.15*p", {"p": ("reg", "A", "A-H-P201-Ps")}), ".2f")} kW, so the next IEC motor is **{R("A", "A-H-P201-mot", "g")} kW**. At normal flow the electrical input is {R("A", "A-H-P201-Pin", ".2f")} kW (η_m 0.90, η_VFD 0.95). NPSHa is at least {R("A", "A-H-P201-NPSH", ".0f")} m because the suction is under the 23 bar(a) cushion and 70 K subcooled; cavitation is not a constraint for Base. The pump is a horizontal centrifugal hot-water pump, 2 × 100 % (duty/standby, A-100), placed on the **cold leg** after E-201 so that seals and suction see 150 °C rather than 210 °C. No vendor curve was used; pump efficiency at the duty point must be confirmed before purchase (the M-1 study found the 4 kW motor too small only if η_p < 0.5, Section 12.6).
{pt}
**Flow control.** A VFD on each pump is recommended instead of a throttling valve: at 30 % turndown the screening comparison gives 2.32 kW throttled against 0.06 kW with a VFD for Base (CALC-09 §6; the VFD figure is optimistic because motor and drive efficiency fall at low load). The case rests on controllability and minimum-flow margin rather than energy, since all values are a few kW. The minimum-flow line R-401 with FV-401 opens below 30 % of normal flow.

## 6.6 Charge circuit

The charge flow is driven by the heat-source pump outside the boundary. The storage side requires a differential at S-101/S-102 of **{R("A", "A-H-CH-dp", ".1f")} kPa** at normal flow for Base, {R("D", "D-H-CH-dp", ".1f")} kPa for Alt-2 (through the tube registers) and {R("B", "B-H-CH-dp", ".1f")} kPa for Alt-1, whose charge inflow discharges into an atmospheric tank and whose return oil is pumped back to the 5 bar(g) interface by P-101 (A-086). These are boundary conditions for the heat-source side.

## 6.7 Temperature, viscosity and cold-restart effects

For water the property effect is small: re-evaluating every Base segment at the end temperatures of its range changes the P-201 differential by −3.0 % to +0.9 % (CALC-09 §7). For the oil cases, viscosity dominates below about 60 °C. Table 6.3 shows the Alt-1 restart with all oil at 60 °C: the flow becomes laminar at turndown and transitional at normal flow (flagged), the differential rises above the normal-temperature value and NPSHa falls to {R("C", "C-H-P201-cold-NPSH", ".2f")} m. The installed 3 kW motor still covers the cold-restart rated point ({R("C", "C-H-P201-cold-Ps", ".2f")} kW shaft). In the M-1 uncertainty study, however, 85 % of Alt-1 samples violated the cold-restart NPSH margin (CON-08), so restart should be on warmed suction lines only (OI-83).
{cold}
## 6.8 Separation of vessel pressure, equipment loss and line pressure drop

Table 6.4 lists, for each case, the four pressure quantities side by side.

| Case | (a) Vessel internal pressure | (b) Line friction + fittings | (c) Equipment / storage-medium loss | (d) Static term | Pump differential |
|---|---|---|---|---|---|
| Base | {R("A", "A-V-p_op_bar", ".2f")} bar(a) cushion; design 25 bar(g); +{D(DSA, "Hydrostatic share at bottom", ".1f", 100)} % hydrostatic at bottom | {R("A", "A-H-P201-fric", ".1f")} kPa | {R("A", "A-H-P201-eq", ".1f")} kPa (E-201, strainer, diffusers) | {R("A", "A-H-P201-st", ".2f")} kPa | {R("A", "A-H-P201-dp-N", ".1f")} kPa |
| Alt-1 (P-201) | +5 kPa(g) blanket; oil column at floor | {R("B", "B-H-P201-fric", ".1f")} kPa | {R("B", "B-H-P201-eq", ".1f")} kPa (E-201, strainer, distributors, Ergun bed) | {R("B", "B-H-P201-st", ".2f")} kPa | {R("B", "B-H-P201-dp-N", ".1f")} kPa |
| Alt-2 (P-201) | Atmospheric store; register design 10 bar(g) | {R("D", "D-H-P201-fric", ".1f")} kPa | {R("D", "D-H-P201-eq", ".1f")} kPa (E-201, register, headers) | {R("D", "D-H-P201-st", ".2f")} kPa | {R("D", "D-H-P201-dp-N", ".1f")} kPa |

Table: Table 6.4 — Vessel pressure, line pressure drop, equipment loss and pump differential kept separate (SR-4); quantities are summed only in the last column.
"""


def ch7():
    hx = []
    for case, lab in (("Base", "Base"), ("Alt-1", "Alt-1"), ("Alt-2", "Alt-2")):
        g = lambda k, f: n(("json", C11, f"hx/{case}/{k}"), f)
        hx.append((lab, g("type", "s") + ", N = " + g("N", "g") + ", Np = " + g("Np", "g"), n(("expr", "q/1e6", {"q": ("json", C11, f"hx/{case}/Q")}), ".3f"),
                   g("LMTD", ".2f"), g("F", ".3f"), g("U_clean", ".0f") + " / " + g("U", ".0f"), g("A_req", ".1f"), g("A_inst", ".1f"), g("Nt", "g") + " × " + g("L", ".2f") + " m",
                   n(("expr", "p/1000", {"p": ("json", C11, f"hx/{case}/dP_tube")}), ".1f"), n(("expr", "p/1000", {"p": ("json", C11, f"hx/{case}/dP_shell")}), ".1f")))
    ht = table(["Case", "Arrangement", "Duty (MW)", "LMTD (K)", "F (–)", "U clean / service (W/m²K)", "A required (m²)", "A installed (m²)", "Tubes × length",
                "Tube-side ΔP (kPa)", "Shell-side ΔP (kPa)"], hx,
               "Table 7.2 — Discharge heat exchanger E-201 design (03_calcs/CALC-11_results.json; Base storage water on the tube side, Alt cases user water on the tube side).",
               [6, 14, 6, 6, 5, 10, 7, 7, 9, 7, 7])
    eq_rows = [("TK-101A–D", "Pressurised hot-water storage vessels (Base)", "Vertical, 2:1 heads, skirt", "Section 5.1–5.6", "Appendix D.1"),
               ("P-201A/B", "Discharge circulation pump (all cases)", "Horizontal centrifugal, VFD, 2 × 100 %", "Section 6.3–6.5", "Appendix D.1–D.3"),
               ("E-201", "Discharge heat exchanger (all cases)", "Shell-and-tube", "Section 7.2", "Appendix D.1–D.3"),
               ("E-701", "Vent condenser (Base, Alt-1)", "Double pipe, cooled by cold-leg slip stream", "Section 7.3", "Appendix D.1, D.2"),
               ("PK-601", "N₂ PSA package with booster (Base)", "Package", "Section 7.3", "03_calcs/Datasheets/DS_Base_PK-601.md"),
               ("PK-704", "Make-up water package (Base)", "Package", "Section 7.3", "DS_Base_PK-704.md"),
               ("S-201A/B", "Suction strainers", "Basket, duplex", "Section 6.3", "DS_Base_S-201A-B.md"),
               ("PSV-101A–D, PSV-601", "Relief devices", "Spring PSV", "Section 10.4", "DS_Base_PSV-Base.md (sizing NOT RUN, OI-41)"),
               ("TK-201", "Thermocline tank (Alt-1)", "Vertical flat-bottom tank", "Section 5.7", "Appendix D.2"),
               ("P-101A/B", "Charge-return pump (Alt-1)", "Horizontal centrifugal", "Section 6.5", "Appendix D.2"),
               ("TES-301A–D, TK-302", "Concrete modules; oil expansion tank (Alt-2)", "Cast modules; N₂-blanketed tank", "Section 5.7", "Appendix D.3")]
    el = table(["Tag", "Service", "Type", "Design in", "Datasheet"], eq_rows, "Table 7.1 — Major equipment and where it is designed (01_registers/Equipment_Register.csv, 57 tags).", [14, 26, 18, 10, 18])
    return f"""
# 7 Equipment design calculations and datasheets

## 7.1 Equipment list

Table 7.1 lists the major equipment. Every item has a P11 datasheet with all A§11 / project §10 fields (tag and service, type, capacity and range, flows, normal and design T and P, material, dimensions, duty and area, ΔP and head, power, insulation, allowances, connections, instruments, utilities, relief and safeguards, footprint, access, standard to verify, assumptions and margins, governing equations and normal/upset checks) in 03_calcs/Datasheets. The numerical fields that the engine computes are re-issued from the P23b runs in Appendix D; where they differ from P11, the engine values govern.
{el}
## 7.2 Discharge heat exchanger E-201

**Objective.** Transfer 2.0 MW to the user (HTHW 140 → 180 °C at 15 bar(a), A-103) plus the casing loss (A-104), with the storage-side ΔP inside the 0.5 bar allowance (A-119) and at least 15 % area margin (A-115).

**Method.** ε-NTU design with the LMTD check (Equation 4.13). Tubes 19.05 × 1.65 mm on a 1.25 d_o triangular pitch, fouling 0.0002 m²K/W each side (A-116). Tube-side h by Gnielinski–Petukhov (valid 3×10³ ≤ Re ≤ 5×10⁶), shell-side h and ΔP by Kern. The search covered 1-2N shells in series with F ≥ 0.80 and true counterflow 1-1 shells, tube lengths 2.44–6.10 m and baffle spacing 0.3–1.0 D_s, and took the fewest shells, then the least area.

**Base substitution.** ΔT₁ = 208.9 − 180 = {n(("json", C11, "hx/Base/dT1"), ".2f")} K, ΔT₂ = 150 − 140 = {n(("json", C11, "hx/Base/dT2"), ".1f")} K, so ΔT_lm = ({n(("json", C11, "hx/Base/dT1"), ".2f")} − 10)/ln({n(("json", C11, "hx/Base/dT1"), ".2f")}/10) = {n(("json", C11, "hx/Base/LMTD"), ".2f")} K. The capacity ratio C_r = {n(("json", C11, "hx/Base/Cr"), ".3f")} and ε = {n(("json", C11, "hx/Base/eps"), ".3f")} give NTU = {n(("json", C11, "hx/Base/NTU_cf"), ".2f")} in counterflow; a single 1-2 shell cannot reach this (temperature cross), two give F = 0.45, so **three 1-4 shells in series** (F = {n(("json", C11, "hx/Base/F"), ".3f")}) are needed. With U = {n(("json", C11, "hx/Base/U"), ".0f")} W/m²K: A = Q/(U F ΔT_lm) = 2.002×10⁶ / ({n(("json", C11, "hx/Base/U"), ".1f")} × {n(("json", C11, "hx/Base/F"), ".4f")} × {n(("json", C11, "hx/Base/LMTD"), ".3f")}) = {n(("json", C11, "hx/Base/A_req"), ".1f")} m²; installed {n(("json", C11, "hx/Base/A_inst"), ".1f")} m² ({n(("json", C11, "hx/Base/margin"), "pct0")} margin). Storage-side ΔP {n(("expr", "p/1000", {"p": ("json", C11, "hx/Base/dP_tube")}), ".1f")} kPa. The independent P22b re-rating from the datasheet geometry gave 41.46 kPa (+0.11 %) and the same area.

Table 7.2 summarises the three exchangers.

**Interpretation.** The Base water/water duty has a small LMTD because the storage window (210 → 150 °C) is only about 29 K and 10 K above the user window at the two ends. That is why E-201 is large and why it dominates exergy destruction less in Base than in the oil cases (Chapter 8). The oil cases have a large LMTD but low shell-side coefficients (oil), and need two shells each.
{ht}
**Materials and code (VERIFY).** Carbon-steel shell and tubes for Base (treated water both sides); carbon steel for the oil cases. TEMA type and ASME VIII-1 to verify. **Tube rupture** in Base sends storage water at 23 bar(a) into the 15 bar(a) user circuit (HZ-18); the user-side relief must cover this case.

## 7.3 Auxiliary equipment

**E-701 vent condenser (Base).** Condenses the steam in the vented cushion gas with a 1 kg/s slip stream of cold-leg water: design duty {n(("expr", "q/1000", {"q": ("json", C11, "aux/E-701 Base/Q_des")}), ".1f")} kW, U = 500 W/m²K (lower-bound literature value, SRC-54), LMTD {n(("json", C11, "aux/E-701 Base/LMTD"), ".1f")} K, installed area {n(("json", C11, "aux/E-701 Base/A_inst"), ".2f")} m². It recovers about {n(("json", C11, "aux/E-701 Base/cond"), ".0f")} kg of steam per cycle to the cold zone (measure M4, Section 8.6). For Alt-1 a vent condenser is mandatory for flammable-vapour control.

**PK-601 N₂ package (Base).** PSA generator plus booster to the cushion pressure; design {n(("json", C11, "aux/PK-601/design_kg_h"), ".1f")} kg/h (peak {n(("json", C11, "aux/PK-601/peak"), ".1f")} kg/h), about {n(("json", C11, "aux/PK-601/day_kg"), ".0f")} kg/day.

**PK-704 make-up water (Base).** Deaerated, demineralised make-up; {n(("json", C11, "aux/PK-704/with_M4"), ".1f")} kg/cycle with E-701 in service against {n(("json", C11, "aux/PK-704/without_M4"), ".0f")} kg/cycle without it.

**Control valves (preliminary Kv).** FV-401 minimum-flow valve (Base): Kv required {n(("json", C11, "aux/FV-401/Kv"), ".2f")}, selected {n(("json", C11, "aux/FV-401/Kv_sel"), ".2f")}. The flow-control valve is omitted because the pumps are on VFDs.

**Heat tracing (Alt cases).** Self-regulating tracing on oil lines that cannot drain back: {n(("json", C11, "aux/HT oil lines/q_W_m"), ".2f")} W/m, {n(("json", C11, "aux/HT oil lines/P_alt1_kW"), ".2f")} kW (Alt-1) and {n(("json", C11, "aux/HT oil lines/P_alt2_kW"), ".2f")} kW (Alt-2), used only after outages longer than about 68 h below 11 °C.
"""


def ch8():
    eb = []
    terms = [("E_ch", "Charge heat E_ch (S-101 − S-102)", "in"), ("W_el", "Pump electricity W_el", "in"), ("E_use", "Heat delivered to user E_del", "out"),
             ("Q_tank", "Vessel heat loss", "out"), ("Q_line", "Line heat loss (incl. idle-line cool-down)", "out"), ("Q_hx", "E-201 casing loss", "out"),
             ("Q_drive", "Motor and VFD losses", "out")]
    for t, lab, d in terms:
        eb.append((lab, d, *[n(("expr", "v*1000", {"v": ("csv", RUN[c] + "/tables/energy_balance.csv", {"term": t}, "value")}), ".1f") for c in ("A", "B", "D")]))
    oth = lambda c: n(("expr", "1000*((a+b)-(u+q1+q2+q3+q4))", {k: ("csv", RUN[c] + "/tables/energy_balance.csv", {"term": t}, "value") for k, t in
                                                                (("a", "E_ch"), ("b", "W_el"), ("u", "E_use"), ("q1", "Q_tank"), ("q2", "Q_line"), ("q3", "Q_hx"), ("q4", "Q_drive"))}), ".1f")
    eb.append(("Vent gas (V-702), make-up and drain enthalpy, by difference", "out", oth("A"), oth("B"), oth("D")))
    eb.append(("η_st = E_dis/E_ch", "KPI", *[n(("csv", RUN[c] + "/tables/energy_balance.csv", {"term": "eta_st"}, "value"), ".4f") for c in ("A", "B", "D")]))
    eb.append(("η_rt = E_del/E_ch", "KPI", *[n(("csv", RUN[c] + "/tables/energy_balance.csv", {"term": "eta_rt"}, "value"), ".4f") for c in ("A", "B", "D")]))
    eb.append(("Energy-balance closure (max relative residual)", "check", *[n(("csv", RUN[c] + "/tables/energy_balance.csv", {"term": "closure_max_rel"}, "value"), ".1e") for c in ("A", "B", "D")]))
    ebt = table(["Term (kWh per daily cycle)", "Direction", "Base", "Alt-1", "Alt-2"], eb,
                "Table 8.2 — Daily energy balance over the overall boundary (engine tables/energy_balance.csv). The vent/make-up line is the remainder of the listed terms; the engine's full balance including these streams closes to the residual in the last row.",
                [36, 8, 10, 10, 10])
    mb = []
    for lab, sfx in (("Total inventory ε_m,t", "R-eps_t"), ("Storage medium ε_m,o", "R-eps_o"), ("N₂ ε_m,N2", "R-eps_N2")):
        mb.append((lab, *[R(c, f"{c}-{sfx}", ".1e") for c in ("A", "B", "C", "D")]))
    mb.append(("Energy residual of medium (kWh/cycle)", *[R(c, f"{c}-R-E_res_o", ".1e") for c in ("A", "B", "C", "D")]))
    mbt = table(["Closure residual (Equation 4.14, %)", "Base A", "Alt-1 B", "Alt-1 C", "Alt-2 D"], mb,
                "Table 8.1 — Mass-balance closure per daily cycle (criterion |ε_m| ≤ 0.01 %; engine regression rows *-R-*).", [30, 12, 12, 12, 12])
    lab = {"tank_loss": "Vessel heat loss to ambient", "tank_internal": "Internal mixing / solid–oil transfer", "line_loss": "Line heat loss",
           "friction_pump": "Friction (pumping)", "drive": "Motor and VFD", "hxd": "E-201 finite-ΔT heat transfer", "vent_throttle": "Vent throttling and mixing"}
    xr = []
    for s, l in lab.items():
        xr.append((l, *[n(("expr", "v*1000", {"v": ("csv", RUN[c] + "/tables/exergy_by_source.csv", {"source": s}, "X_destroyed")}), ".1f") + " (" +
                        n(("csv", RUN[c] + "/tables/exergy_by_source.csv", {"source": s}, "share"), "pct0") + ")" for c in ("A", "B", "D")]))
    xr.append(("Total, Gouy–Stodola (kWh)", *[n(("expr", "v*1000", {"v": ("csv", RUN[c] + "/tables/exergy_by_source.csv", {"source": "TOTAL (Gouy-Stodola)"}, "X_destroyed")}), ".1f") for c in ("A", "B", "D")]))
    xr.append(("Entropy generation per cycle (kJ/K)", R("A", "A-E09", ".0f"), R("B", "B-E09", ".0f"), R("D", "D-E09", ".0f")))
    xr.append(("Exergy efficiency η_ex (–)", R("A", "A-E07", ".4f"), R("B", "B-E07", ".4f"), R("D", "D-E07", ".4f")))
    xt = table(["Exergy destruction source (kWh per cycle, share)", "Base", "Alt-1", "Alt-2"], xr,
               "Table 8.3 — Exergy destruction by source and entropy generation (engine tables/exergy_by_source.csv; regression rows *-E07, *-E09).", [34, 16, 16, 16])
    return f"""
# 8 Material, energy, entropy and exergy balances

## 8.1 Boundary, control volumes and method

The overall boundary is that of Figure 3.1. Control volumes are each storage vessel or tank (with its gas space), the discharge loop, E-201 and the auxiliary packages. The engine simulates the daily cycle (D1 discharge 2 h, C charge 7 h, H1 hold 1 h, D2 discharge 6 h, H2 hold 8 h; A-106) with a fixed 60 s step until cyclic steady state, and evaluates the balances over the converged cycle. Streams include feeds (S-101 charge supply), products (S-302), returns (S-102, S-301), utilities (U-601 N₂, M-704 make-up, electricity) and wastes (V-702 vent, W-703 drains). There is no reaction, so the component balances are water, N₂ and (Alt) oil and solids. Sign conventions are those of Section 4.1.

## 8.2 Material balance and closure

The Base storage medium circulates; per daily cycle {n(("csv", RUN["A"] + "/tables/stream_table.csv", {"stream": "S-101"}, "mass_per_cycle"), ".4g")} kg pass through the charge circuit and {n(("csv", RUN["A"] + "/tables/stream_table.csv", {"stream": "S-201"}, "mass_per_cycle"), ".4g")} kg through the discharge loop (Table 3.2). Net external flows are small: {n(("csv", RUN["A"] + "/tables/stream_table.csv", {"stream": "V-702"}, "mass_per_cycle"), ".1f")} kg/cycle vented (steam and N₂), {n(("csv", RUN["A"] + "/tables/stream_table.csv", {"stream": "U-601"}, "mass_per_cycle"), ".1f")} kg N₂ admitted, {n(("csv", RUN["A"] + "/tables/stream_table.csv", {"stream": "M-704"}, "mass_per_cycle"), ".1f")} kg water made up and {n(("csv", RUN["A"] + "/tables/stream_table.csv", {"stream": "W-703"}, "mass_per_cycle"), ".0f")} kg drained for sampling (without the vent condenser credit, which is a recommended measure). Table 8.1 gives the closure residuals; all are at round-off level. For Alt-1 and Alt-2 the oil-inventory change is computed from boundary flows rather than from the zone states, so their medium closure checks circulation and vapour bookkeeping but not the liquid inventory itself (open defect P22b-08, low severity).
{mbt}
## 8.3 Energy balance

Table 8.2 gives the daily energy balance. Storage efficiency is {R("A", "A-E05", ".3f")} for Base against about {R("B", "B-E05", ".3f")} for the oil stores; the Base store loses more because four small vessels have more surface per unit of stored energy than one large tank, and because the cushion vent carries steam (about 166 kWh per cycle in CALC-10). Piping losses are comparable to vessel losses, and most of them come from liquid-full lines cooling during idle periods. Pump work is below 0.1 % of the charge heat in Base. The duty of each heat-transfer item is: charge {R("A", "A-E03", ".2f")} MWh_th over 7 h (≈ 2.37 MW average, direct, no exchanger), E-201 2.002 MW during discharge, E-701 up to 25 kW.
{ebt}
## 8.4 Entropy balance

Entropy generation (Equation 4.16) is evaluated by source: heat loss across the insulation to ambient (heat crossing at the ambient temperature), finite-temperature-difference heat transfer in E-201, mixing and internal transfer in the store, friction in lines and equipment (Ṡ = ṁΔp/(ρT) for the pumped liquid, with the pump work dissipated in the fluid), motor and drive losses, and the throttling and mixing of the vent gas. Every source is non-negative in all cases (P22b check V-22.15). The total per cycle is {R("A", "A-E09", ".0f")} kJ/K for Base and about 2.6 times more for the oil cases (Table 8.3). The Gouy–Stodola residual |Ė_D(balance) − T₀S_gen|/Ė_D is {R("A", "A-E10", ".1e")} (Base), {R("B", "B-E10", ".1e")} (Alt-1) and {R("D", "D-E10", ".1e")} (Alt-2).

## 8.5 Exergy balance and destruction ranking

The reference environment is T₀ = 298.15 K, P₀ = 101.325 kPa; physical exergy only, since there is no chemical change and electricity enters as pure exergy. Figure 8.1 and Table 8.3 rank the sources. **E-201 heat transfer dominates every case** — {n(("csv", RUN["A"] + "/tables/exergy_by_source.csv", {"source": "hxd"}, "share"), "pct0")} of Base destruction and {n(("csv", RUN["B"] + "/tables/exergy_by_source.csv", {"source": "hxd"}, "share"), "pct0")} for Alt-1 — because storage at 300 °C serves a 140 → 180 °C user. This is the reason the oil stores, despite their higher storage efficiency, have a lower exergy efficiency ({R("B", "B-E07", ".3f")} and {R("D", "D-E07", ".3f")} against {R("A", "A-E07", ".3f")}). The second Alt-2 source is the 10 K solid–oil approach inside the concrete (internal transfer).
{fig("figures/fig_exergy.png", "Figure 8.1 — Exergy destroyed per daily cycle by source (engine tables/exergy_by_source.csv, runs A, B, D).")}
{xt}
## 8.6 Measures to reduce exergy destruction

The measures below were quantified in CALC-10 §9 by re-simulation (M1–M3) or screening (M4–M5).

| Measure | Effect (Base unless stated) | Status |
|---|---|---|
| M4 Vent condenser E-701 on the cushion vent, cooled by the cold leg | ≈ −53 kWh/cycle exergy destruction, ≈ −118 kWh/cycle energy, ≈ 60 t/yr less make-up water; for Alt-1 it recovers ≈ 3.7 t/yr of oil and is needed anyway for vapour control | **Recommended, included in the design** (E-701) |
| M1 Insulation +100 mm on vessels and +50 mm on lines | −32.5 kWh/cycle (Base), −24 (Alt-1), −22 (Alt-2); +0.5 points η_ex | Recommended; the P20 window already moves Base to 0.35 m (OI-82) |
| M5 Match the storage window to the user (e.g. Base 190 → 150 °C) | Halves E-201 destruction (30 → 16 kWh per MWh delivered) but needs 51 % more water and vessel volume | Reported as a trade-off; not adopted |
| M3 Move the cushion gas to the cold side | Small net effect (−4 kWh/cycle); 79 % less steam venting but 3.7 × the N₂ | Not adopted |
| M2 VFD instead of throttling | Throttling would add 4 kWh/cycle | Adopted |

Table: Table 8.4 — Measures to reduce exergy destruction (03_calcs/CALC-10_Balances.md §9).
"""
