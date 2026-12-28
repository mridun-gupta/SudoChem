"""Hand calculation (6 s.f., manual_values.json) against the software (results/results.json or a fresh run).
PASS if the relative deviation is 1e-4 or less. Writes verification_report.csv and verification_report.txt.

    python verification/manual_vs_software.py
"""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
TOL = 1e-4


def software_values(R):
    from hpsep.process import components
    from hpsep import srk, nrtl
    c = components()
    names = R["components"]
    fl = R["flash"]; d = fl["detail"]; s = {x["name"].split()[0]: x for x in R["streams"]}
    T = fl["T"]; T0 = s["S1"]["T"]; z = np.array(s["S1"]["z"])
    a, da, b = srk.pure_params(c, T)
    v = {"F_mol_s": s["S1"]["F"], "MW_feed": s["S1"]["MW"], "m_feed_kg_s": s["S1"]["m"], "T_flash_K": T,
         "srk_A": d["A_v"], "srk_B": d["B_v"], "Z_vapour": d["Z_v"], "beta": fl["beta"],
         "recovery_EtOH": R["recoveries"]["ethanol_to_vapour"], "V_mol_s": s["S4"]["F"], "L_mol_s": s["S5"]["F"],
         "h_vapour": s["S4"]["h"], "h_liquid": s["S5"]["h"],
         "hE_liquid": nrtl.hE(np.array(fl["x"]), T, c.nrtl_b, c.nrtl_alpha, c.R),
         "v_feed": float(np.dot(z, c.v_liq(T0))), "W_pump_shaft": R["duties"]["W_pump_shaft"],
         "W_pump_elec": R["duties"]["W_pump_elec"], "Q_pump_m3_h": R["units"]["P101"]["Q_m3_h"], "h_feed": s["S1"]["h"],
         "Q_E101": R["duties"]["Q_E101"], "T_steam": R["units"]["E101"]["Ts"], "m_steam": R["units"]["E101"]["m_steam"],
         "T_condensate": s["S6"]["T"], "Q_E102": R["duties"]["Q_E102"], "m_cw": R["units"]["E102"]["m_cw"],
         "rho_V": R["units"]["V101"]["rhoV"], "rho_L": R["units"]["V101"]["rhoL"], "u_max": R["units"]["V101"]["u_max"],
         "Qv_m3_s": R["units"]["V101"]["Qv"], "D_req": R["units"]["V101"]["D_req"], "H_liq": R["units"]["V101"]["H_liq"],
         "t_shell_mm": R["units"]["V101"]["t_shell_mm"]}
    vl = c.v_liq(T)
    for i, n in enumerate(names):
        v["Psat_%s" % n] = d["psat"][i]; v["gamma_%s" % n] = d["gamma"][i]
        v["srk_a_%s" % n] = float(a[i]); v["srk_b_%s" % n] = float(b[i])
        v["phiV_%s" % n] = d["phi_v"][i]; v["phisat_%s" % n] = d["phi_sat"][i]; v["poynting_%s" % n] = d["poynting"][i]
        v["vL_%s" % n] = float(vl[i]); v["K_%s" % n] = fl["K"][i]
        v["x_%s" % n] = fl["x"][i]; v["y_%s" % n] = fl["y"][i]
    return v


def compare(R):
    hand = json.load(open(os.path.join(HERE, "manual_values.json"), encoding="utf-8"))
    sw = software_values(R)
    rows = []
    for k, hv in hand.items():
        if k not in sw:
            continue
        h = hv["value"]; s = float(sw[k])
        rel = abs(h - s) / max(abs(s), 1e-300)
        rows.append({"name": k, "unit": hv["unit"], "hand": h, "software": s, "rel_dev": rel,
                     "status": "PASS" if rel <= TOL else "FAIL"})
    return rows


def main():
    p = os.path.join(ROOT, "results", "results.json")
    if os.path.exists(p) and "--fresh" not in sys.argv:
        R = json.load(open(p, encoding="utf-8"))
    else:
        from hpsep.process import run_case
        from hpsep.report_data import jsonable
        R = jsonable(run_case())
    rows = compare(R)
    with open(os.path.join(HERE, "verification_report.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["No.", "Quantity", "Unit", "Hand (6 s.f.)", "Software", "Relative deviation", "Status"])
        for k, r in enumerate(rows, 1):
            w.writerow([k, r["name"], r["unit"], "%.6g" % r["hand"], "%.10g" % r["software"], "%.3e" % r["rel_dev"], r["status"]])
    npass = sum(r["status"] == "PASS" for r in rows)
    worst = max(rows, key=lambda r: r["rel_dev"])
    txt = ["CPS-22 hand calculation vs software", "=" * 60,
           "Tolerance: relative deviation <= %.0e" % TOL,
           "Result: %d of %d quantities PASS" % (npass, len(rows)),
           "Largest deviation: %s = %.3e" % (worst["name"], worst["rel_dev"]), ""]
    for k, r in enumerate(rows, 1):
        txt.append("%3d  %-22s %14.6g %16.10g  %.2e  %s" % (k, r["name"], r["hand"], r["software"], r["rel_dev"], r["status"]))
    open(os.path.join(HERE, "verification_report.txt"), "w", encoding="utf-8").write("\n".join(txt) + "\n")
    print("\n".join(txt[:3] + [txt[4], txt[3]]))
    return 0 if npass == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
