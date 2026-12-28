"""Hand calculation (manual_values.json, 6 s.f., independent of the engine) against the software (results/results.json
and, for pure-component parameters, the engine's property module). PASS if the relative deviation is <= 1e-4.

    python verification/manual_vs_software.py   -> verification_report.csv / .txt and results/fig_verification.png"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
TOL = 1e-4
R_GAS = 8.314462618


def software_values():
    from gmeoh.property_models import Props
    pr = Props()
    RES = json.load(open(os.path.join(ROOT, "results", "results.json"), encoding="utf-8"))
    B = RES["base"]; k = B["kpi"]; col = B["column"]; rx = B["reactor"]; sc = B["scale"]
    S = {s["tag"]: s for s in B["streams"]}
    duty = {d[0]: d[2] for d in B["duties"]}
    ED = {u["tag"]: u["E_D"] for u in B["exergy"]["units"]}
    a, _, b = pr._srk_pure(rx["T_eq"])
    nu1 = [-3, -1, 0, 1, 1, 0]; nu2 = [-1, -1, 1, 1, 0, 0]
    hR = pr.h_ig(RES["si"]["loop.T_R"])
    import math
    u = B["sizing"]["V-201"]["u_max"]
    Qv = S["S11"]["m_kg_h"] / 3600.0 / S["S11"]["rho"]
    v = {
        "m_product_kg_s": k["production_t_d"] * 1000.0 / 86400.0,
        "x_D": col["xD"], "x_B": col["xB"], "n_MeOH_product": col["D"] * col["xD"] * sc,
        "T_eq_K": rx["T_eq"],
        "dG1_J_mol": -R_GAS * rx["T_eq"] * rx["lnK"][0], "dG2_J_mol": -R_GAS * rx["T_eq"] * rx["lnK"][1],
        "lnK1": rx["lnK"][0], "lnK2": rx["lnK"][1],
        "srk_a_H2": a[0], "srk_b_H2": b[0], "srk_a_CO2": a[1], "srk_b_CO2": b[1],
        "xi1_mol_s": rx["xi"][0] * sc, "xi2_mol_s": rx["xi"][1] * sc, "n8_CO_mol_s": rx["n_out"][2] * sc,
        "y8_CH3OH": S["S8"]["z"][4], "y8_CO2": S["S8"]["z"][1], "y8_CO": S["S8"]["z"][2],
        "per_pass_CO2": k["per_pass_CO2"], "N8_mol_s": S["S8"]["N_kmol_h"] / 3.6,
        "dH1_TR": sum(nu1[i] * hR[i] for i in range(6)), "dH2_TR": sum(nu2[i] * hR[i] for i in range(6)),
        "Q_R_W": -duty["R-201"], "Q_E201_W": duty["E-201"],
        "T2s_K102_K": B["k102"]["T2s"], "T2_K102_K": B["k102"]["T2"], "w_K102_J_mol": B["k102"]["w"],
        "W_K102_W": B["k102"]["w"] * S["S3"]["N_kmol_h"] / 3.6, "ED_K102_W": ED["K-102"],
        "P2_K101_stage1": B["k101"][0]["P2"], "w_K101_stage1": B["k101"][0]["w"],
        "W_electrolyser_W": B["electrolyser"]["W"], "m_water_kg_s": B["electrolyser"]["m_water"],
        "m_O2_kg_s": B["electrolyser"]["m_o2"], "H2_t_t": k["H2_t_t"],
        "T_mp_K": B["steam"]["mp"]["T"], "P_mp_Pa": B["steam"]["mp"]["P"], "Hvap_mp_J_mol": B["steam"]["mp"]["hv"],
        "x_F": col["xF"], "D_mol_s": col["D"] * sc, "B_mol_s": col["B"] * sc,
        "rho_V_S11": S["S11"]["rho"], "u_max_V201": u, "D_req_V201": math.sqrt(4.0 * Qv / (math.pi * u)),
        "H_P401_m": B["pumps"][3]["H"], "P_shaft_P401_W": B["pumps"][3]["P_shaft"],
        "exch_H2_J_mol": B["exergy"]["std_chem"]["H2(g)"], "exch_CO2_J_mol": B["exergy"]["std_chem"]["CO2(g)"],
        "CRF": B["opex"]["CRF"], "LCOM_INR_kg": B["opex"]["LCOM_INR_kg"],
    }
    return v


LABELS = {"m_product_kg_s": "Methanol product mass flow", "x_D": "Distillate methanol mole fraction",
          "x_B": "Bottoms methanol mole fraction", "n_MeOH_product": "Methanol in product",
          "T_eq_K": "Equilibrium temperature T_R + dT_app", "dG1_J_mol": "Standard Gibbs energy of R1",
          "dG2_J_mol": "Standard Gibbs energy of R2 (RWGS)", "lnK1": "ln K1 (CO2 + 3H2 = CH3OH + H2O)",
          "lnK2": "ln K2 (CO2 + H2 = CO + H2O)", "srk_a_H2": "SRK a(T), H2", "srk_b_H2": "SRK b, H2",
          "srk_a_CO2": "SRK a(T), CO2", "srk_b_CO2": "SRK b, CO2", "xi1_mol_s": "Extent of R1", "xi2_mol_s": "Extent of R2", "n8_CO_mol_s": "CO leaving the reactor",
          "y8_CH3OH": "Reactor outlet methanol mole fraction", "y8_CO2": "Reactor outlet CO2 mole fraction",
          "y8_CO": "Reactor outlet CO mole fraction", "per_pass_CO2": "Per-pass CO2 conversion",
          "N8_mol_s": "Reactor outlet molar flow", "dH1_TR": "Reaction enthalpy R1 at T_R", "dH2_TR": "Reaction enthalpy R2 at T_R",
          "Q_R_W": "Reactor heat removed to steam (negative = released)", "Q_E201_W": "E-201 feed-effluent duty",
          "T2s_K102_K": "K-102 isentropic discharge T", "T2_K102_K": "K-102 actual discharge T",
          "w_K102_J_mol": "K-102 specific work", "W_K102_W": "K-102 shaft power", "ED_K102_W": "K-102 exergy destruction",
          "P2_K101_stage1": "K-101 stage-1 discharge pressure", "w_K101_stage1": "K-101 stage-1 specific work",
          "W_electrolyser_W": "Electrolyser power", "m_water_kg_s": "Electrolyser water feed", "m_O2_kg_s": "By-product O2",
          "H2_t_t": "H2 per t methanol", "T_mp_K": "Steam drum temperature", "P_mp_Pa": "Steam drum pressure",
          "Hvap_mp_J_mol": "Latent heat at the drum", "x_F": "Column feed methanol mole fraction",
          "D_mol_s": "Distillate flow", "B_mol_s": "Bottoms flow", "rho_V_S11": "V-201 vapour density",
          "u_max_V201": "V-201 Souders-Brown velocity", "D_req_V201": "V-201 minimum diameter", "H_P401_m": "P-401 head",
          "P_shaft_P401_W": "P-401 shaft power", "exch_H2_J_mol": "Standard chemical exergy H2",
          "exch_CO2_J_mol": "Standard chemical exergy CO2", "CRF": "Capital recovery factor", "LCOM_INR_kg": "Levelised cost of methanol"}


def main():
    hand = json.load(open(os.path.join(HERE, "manual_values.json"), encoding="utf-8"))
    sw = software_values()
    rows = []
    for i, (key, d) in enumerate(hand.items(), start=1):
        h = d["value"]; s = sw.get(key)
        if s is None:
            rows.append([i, LABELS.get(key, key), d["unit"], h, "", "", "NO SOFTWARE VALUE"]); continue
        dev = abs(h - s) / max(abs(s), 1e-300)
        rows.append([i, LABELS.get(key, key), d["unit"], h, s, dev, "PASS" if dev <= TOL else "FAIL"])
    with open(os.path.join(HERE, "verification_report.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["No.", "Quantity", "Unit", "Hand (6 s.f.)", "Software", "Relative deviation", "Status"])
        for r in rows:
            w.writerow([r[0], r[1], r[2], "%.6g" % r[3], ("%.9g" % r[4]) if r[4] != "" else "", ("%.3e" % r[5]) if r[5] != "" else "", r[6]])
    n = sum(r[6] == "PASS" for r in rows)
    with open(os.path.join(HERE, "verification_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("ENERGY-008 hand calculation vs software (tolerance %.0e relative)\n\n" % TOL)
        for r in rows:
            fh.write("%3d  %-48s %14.6g %16s  %10s  %s\n" % (r[0], r[1], r[3], ("%.9g" % r[4]) if r[4] != "" else "-",
                                                         ("%.2e" % r[5]) if r[5] != "" else "-", r[6]))
        fh.write("\n%d of %d quantities PASS\n" % (n, len(rows)))
    try:
        from gmeoh.reporting_plots import fig_verification
        fig_verification([{"rel_dev": r[5] if r[5] != "" else 1.0} for r in rows]).savefig(os.path.join(ROOT, "results", "fig_verification.png"), dpi=200)
    except Exception as e:
        print("figure not written:", e)
    for r in rows:
        if r[6] != "PASS":
            print("  %s: hand %s, software %s, dev %s" % (r[1], r[3], r[4], r[5]))
    print("hand vs software: %d of %d PASS (tolerance %.0e)" % (n, len(rows), TOL))
    return 0 if n == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
