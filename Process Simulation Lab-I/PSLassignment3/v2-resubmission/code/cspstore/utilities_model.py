"""Utilities, environment and waste (statement Section 20 module utilities_model; Section 15).

Electricity: P-101 and P-201 (from the design-day integration), immersion heaters, heat tracing of drained or idle
lines, foundation cooling fans (24 h), auxiliaries (instrument air, DCS/SIS, lighting: P_aux, ASSUMED).
One-off: first-fill salt melting (solid heating + fusion + liquid heating to T_cold, gas-fired melter eta 0.80,
CHOSEN) and hydrotest water (both tanks filled with water once; discharged after testing).
Waste: degraded salt purge (make-up rate x inventory), spent salt at decommissioning (recyclable as fertiliser-grade
nitrate), insulation and cladding at end of life. Indirect CO2 of the parasitic electricity (grid factor ASSUMED).
"""

G = 9.80665


def utilities(P, day, dp, sz):
    c, s = P["c"], P["salt"]; I = day["I"]
    fans = sz["fans"]
    E_fan = fans["P_fan"] * 86400.0
    E_aux = c["economics.P_aux"] * 86400.0
    E_pumps = I["W_el_c"] + I["W_el_h"]
    E_heat = I["Q_heat_h"] + I["Q_heat_c"]
    E_day = E_pumps + E_heat + I["E_trace"] + E_fan + E_aux
    cyc = c["plant.cycles"]
    rows = [
        ("P-101 cold-salt pumps", I["W_el_c"], dp["P101_el"] if "P101_el" in dp else 0.0),
        ("P-201 hot-salt pumps", I["W_el_h"], dp.get("P201_el", 0.0)),
        ("Immersion heaters H-101/H-201", E_heat, sum(h["P_installed"] for h in sz["heaters"].values())),
        ("Heat tracing (idle/drained lines)", I["E_trace"], sum(t["P_installed"] for t in sz["trace"].values())),
        ("Foundation cooling fans", E_fan, fans["P_fan"]),
        ("Auxiliaries (instrument air, DCS, lighting)", E_aux, c["economics.P_aux"]),
    ]
    # first-fill melting (one-off)
    Tm = s.T_freeze; Tc = c["salt.T_cold"]
    M = P["M_tot"] if day["concept"] == "two-tank" else day["M_salt"]
    q_melt = s.cp_solid * (Tm - (25 + 273.15)) + s.h_fus + (s.hT(Tc) - s.hT(Tm))
    E_melt = M * q_melt / 0.80
    V_hydro = sum(t["V_shell"] for t in sz["tanks"].values())
    m_purge = c["salt.makeup"] * M                                   # kg/y
    co2 = E_day * cyc / 3.6e9 * c["economics.grid_co2"]                # t/y
    return {"rows": [{"name": n, "E_day": e, "P_inst": p} for n, e, p in rows], "E_day": E_day, "E_aux_day": E_fan + E_aux,
            "E_year": E_day * cyc, "E_melt": E_melt, "q_melt": q_melt, "M_fill": M, "V_hydrotest": V_hydro,
            "m_purge_y": m_purge, "co2_y": co2, "fans": fans,
            "waste": [("Degraded salt / sludge purge", m_purge / 1e3, "t/y", "characterise first; authorised recycler (HOW Rules 2016: Sch. II A12, C1 oxidiser)"),
                      ("Spent salt at decommissioning", M / 1e3, "t (once)", "recycle as fertiliser-grade nitrate"),
                      ("Hydrotest water", V_hydro, "m3 (once)", "test, settle, discharge under SPCB consent"),
                      ("Mineral wool and cladding at end of life", sum(t["V_ins"] for t in sz["tanks"].values()), "m3 (once)", "segregated C&D waste"),
                      ("Indirect CO2 of parasitic electricity", co2, "t/y", "grid factor %.2f t/MWh (ASSUMED)" % c["economics.grid_co2"])]}
