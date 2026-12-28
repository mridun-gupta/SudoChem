"""Hand calculation (manual_values.json, 6 s.f., independent of the engine) against the software (results/results.json
and, for property values, the engine's property module). PASS if the relative deviation is <= 1e-4.

    python verification/manual_vs_software.py   -> verification_report.csv / .txt and results/fig_verification.png"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
TOL = 1e-4


def software_values():
    from cspstore.property_models import Salt, C2K
    s = Salt("solar_salt")
    RES = json.load(open(os.path.join(ROOT, "results", "results.json"), encoding="utf-8"))
    B = RES["base"]; si = RES["si"]; k = B["kpi"]; sz = B["sizing"]; hc = B["hc"]; dp = B["dp"]
    Th, Tc = si["salt.T_hot"], si["salt.T_cold"]
    seg = {g["seg"]: g for g in sz["segments"]}
    tk = sz["tanks"]["hot"]
    fl = tk["loss"]["floor"]
    P101 = sz["pumps"]["P-101"]
    return {
        "rho_hot": s.rho(Th), "rho_cold": s.rho(Tc), "cp_hot": s.cp(Th), "dh_storage": s.hT(Th) - s.hT(Tc),
        "E_use_J": B["E_use"], "M_use_kg": B["M_use"], "m_charge_design": si["plant.SM"] * si["plant.Q_sgs"] / (s.hT(Th) - s.hT(Tc)),
        "m_discharge_design": si["plant.Q_sgs"] / (s.hT(Th) - s.hT(Tc)),
        "ID_riser": sz["pipes"]["riser"]["ID"], "v_riser_design": sz["pipes"]["riser"]["v"], "ID_hot": sz["pipes"]["hot"]["ID"],
        "A_tank": tk["A"], "D_tank": tk["D"], "t_design_course1_hot": tk["courses"][0]["t_design"],
        "hoop_MPa_hot": tk["hoop_stress_bottom"] / 1e6,
        "Re_riser": seg["riser_rack"]["Re"], "f_riser": seg["riser_rack"]["f"], "dp_riser_rack": seg["riser_rack"]["dp_f"],
        "dp_down_vert": seg["down_vert"]["dp_f"], "v_tube_panel1": hc["receiver"]["panels"][0]["v"], "dp_receiver": hc["receiver"]["dp"],
        "P_rec_in": hc["P_rec_in"], "P_dis_P101": hc["P_dis"], "H_P101": hc["H_pump"], "Pshaft_P101": dp["P101_sh"],
        "Pel_P101": dp["P101_el"], "P_downcomer_base": hc["P_down_base"], "dp_PV102": hc["dp_pv"], "W_PV102": dp["W_pv"],
        "NPSHa_heel_P101": P101["NPSHa_heel"],
        "h_rec_in": s.h(dp["T_rin"], hc["P_rec_in"]) - 0.0, "m_rec_check": dp["m_rec"],
        "ex_hot": s.ex(Th), "ex_cold": s.ex(Tc), "ex_ratio": (s.ex(Th) - s.ex(Tc)) / (s.hT(Th) - s.hT(Tc)),
        "R_floor": fl["R"], "q_floor_hot_at_Thot": None,
        "CRF": B["opex"]["CRF"], "E_cycled_kWh": B["opex"]["E_cycled_kWh"], "LCOS": B["opex"]["lcos"],
        "salt_cost": B["capex"]["salt"],
    }


LABELS = {"rho_hot": "Salt density at T_hot", "rho_cold": "Salt density at T_cold", "cp_hot": "Salt c_p at T_hot",
          "dh_storage": "Stored sensible heat per kg", "E_use_J": "Usable storage energy", "M_use_kg": "Usable salt mass",
          "m_charge_design": "Design charge flow", "m_discharge_design": "Design discharge flow", "ID_riser": "Riser inside diameter",
          "v_riser_design": "Riser velocity at design flow", "ID_hot": "Hot-line inside diameter", "A_tank": "Tank floor area",
          "D_tank": "Tank diameter", "t_design_course1_hot": "Hot tank bottom course t_d (one-foot)",
          "hoop_MPa_hot": "Hot tank hoop stress, corroded bottom course", "Re_riser": "Reynolds number, riser rack",
          "f_riser": "Darcy friction factor, riser rack", "dp_riser_rack": "Friction loss, riser rack",
          "dp_down_vert": "Friction loss, downcomer vertical", "v_tube_panel1": "Tube velocity, panel 1",
          "dp_receiver": "Receiver pressure drop", "P_rec_in": "Receiver inlet pressure", "P_dis_P101": "P-101 discharge pressure",
          "H_P101": "P-101 head", "Pshaft_P101": "P-101 shaft power", "Pel_P101": "P-101 electric power",
          "P_downcomer_base": "Pressure at downcomer base", "dp_PV102": "PV-102 pressure drop", "W_PV102": "PV-102 dissipated power",
          "NPSHa_heel_P101": "P-101 NPSHa at heel level", "h_rec_in": "Receiver inlet enthalpy", "m_rec_check": "Receiver flow",
          "ex_hot": "Flow exergy of hot salt", "ex_cold": "Flow exergy of cold salt", "ex_ratio": "Exergy / energy of stored heat",
          "R_floor": "Floor thermal resistance", "q_floor_hot_at_Thot": "Floor heat flux at T_hot", "CRF": "Capital recovery factor",
          "E_cycled_kWh": "Heat cycled per year", "LCOS": "Levelised cost of storage", "salt_cost": "Salt inventory cost"}


def main():
    hand = json.load(open(os.path.join(HERE, "manual_values.json"), encoding="utf-8"))
    sw = software_values()
    # the floor flux at T_hot is not an engine output at that exact temperature: compare with the engine's own floor model
    try:
        from cspstore.equipment_sizing import floor_loss
        from cspstore.input_validation import load_case, load_db, to_si
        c = to_si(load_case()); db = load_db()
        sw["q_floor_hot_at_Thot"] = floor_loss(db, c, c["salt.T_hot"], 1.0, c["site.T_amb"])[1]["q"]
    except Exception as e:
        print("floor model not evaluated:", e)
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
        fh.write("ENERGY-025 hand calculation vs software (tolerance %.0e relative)\n\n" % TOL)
        for r in rows:
            fh.write("%3d  %-48s %14.6g %16s  %10s  %s\n" % (r[0], r[1], r[3], ("%.9g" % r[4]) if r[4] != "" else "-",
                                                         ("%.2e" % r[5]) if r[5] != "" else "-", r[6]))
        fh.write("\n%d of %d quantities PASS\n" % (n, len(rows)))
    try:
        from cspstore.reporting_plots import fig_verification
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
