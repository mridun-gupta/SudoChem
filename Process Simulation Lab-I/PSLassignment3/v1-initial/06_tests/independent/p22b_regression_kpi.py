#!/usr/bin/env python3
"""P22b — regression of fresh engine run KPIs (results.json) against the frozen benchmarks (expected_outputs.csv, P16)
using each benchmark row's own tolerance. Run: python3 -I p22b_regression_kpi.py <run_dir> ... -> p22b_regression_kpi.csv"""
import csv, json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(here, "../.."))
E = {r["ID"]: r for r in csv.DictReader(open(os.path.join(R, "06_tests/Benchmark_Cases/expected_outputs.csv")))}
MAP = {"E_nom_MWh": "E01", "Q_loss_case_kW": "L01", "dp_P201_kPa": "H-P201-dp-N", "P201_P_in_kW": "H-P201-Pin",
       "P201_motor_kW": "H-P201-mot", "eta_rt": "E06", "eta_ex_KPI": "E07", "E_el_annual_MWh": "U01", "N2_t_yr": "U02",
       "FCI_towler_crore": "C-FCI-T", "OPEX_towler_lakh": "C-OPEX-T", "LCOH_towler": "C-LCOH-T", "LCOH_LFcal": "C-LCOH-L",
       "t_ins_m": "L05", "V_gross_m3": "V-V_gross"}
rows = []
for rd in sys.argv[1:]:
    r = json.load(open(os.path.join(rd, "results.json"))); c = r["case"]
    for k, sfx in MAP.items():
        e = E.get(f"{c}-{sfx}")
        if e is None or k not in r["kpi"]: continue
        x, y, tt, tol = float(r["kpi"][k]), float(e["Expected"]), e["Tol_type"], float(e["Tolerance"])
        dev = (x - y) / y if tt == "rel" else x - y
        ok = abs(dev) <= tol if tt != "exact" else x == y
        rows.append(dict(Run=os.path.basename(rd), ID=e["ID"], KPI=k, Engine=x, Expected=y, Tol_type=tt, Tol=tol, Deviation=dev, Status="PASS" if ok else "FAIL"))
        print(f"{e['ID']:<18s} {k:<20s} engine={x:<14.8g} exp={y:<14.8g} {tt}/{tol:<8g} {'PASS' if ok else 'FAIL'}")
with open(os.path.join(here, "p22b_regression_kpi.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"SUMMARY: {len(rows)} KPI rows, {sum(x['Status']=='PASS' for x in rows)} PASS, {sum(x['Status']=='FAIL' for x in rows)} FAIL")
