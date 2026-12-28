#!/usr/bin/env python3
"""ENERGY-025 P22b — expected-trend and limiting checks on ENGINE outputs of one run folder (Case A).
Reads plotdata/*.csv written by main.m and p22b_engine_ins_study_A.csv (exported from anchor.mat sz.thermal.study).
Run: python3 -I p22b_engine_trends.py <run_dir>  -> p22b_engine_trends.csv"""
import csv, math, os, sys
import numpy as np
rd = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); rows = []
def rd_csv(p): r = list(csv.reader(open(p))); return r[0], np.array(r[2:], dtype=float)
def rec(i, q, v, exp, ok, note=""):
    rows.append(dict(ID=i, Quantity=q, Value=v, Expected=exp, Status="PASS" if ok else "FAIL", Note=note)); print(f"{i:<12s} {q:<62s} {v!s:<28.28s} {'PASS' if ok else 'FAIL'} {note}")
h, d = rd_csv(os.path.join(rd, "plotdata/fig_syscurve_P201.csv"))
m, dyn = d[:, 1], d[:, 4]; sel = m >= 0.3 * m.max() / 1.3
n = np.polyfit(np.log(m[sel]), np.log(dyn[sel]), 1)[0]
rec("TE-DPV2", "Engine P-201 dynamic Δp ∝ ṁⁿ (0.3–1.3 ×), turbulent n in [1.75, 2.0]", round(n, 4), "1.75–2.0", 1.75 <= n <= 2.0)
rec("TE-DP0", "Engine dynamic Δp → 0 as flow → 0 (first point/normal)", round(dyn[0] / np.interp(m.max() / 1.3, m, dyn), 5), "< 0.02",
    dyn[0] / np.interp(m.max() / 1.3, m, dyn) < 0.02)
rec("TE-STAT", "Engine static term constant with flow", float(np.ptp(d[:, 3])), "0", np.ptp(d[:, 3]) < 1e-6)
_, c1 = rd_csv(os.path.join(rd, "plotdata/fig_cooldown_min.csv")); _, c2 = rd_csv(os.path.join(rd, "plotdata/fig_cooldown_mean.csv"))
r1 = (c1[0, 1] - np.interp(16 * 3600, c1[:, 0], c1[:, 1])) / 16; r2 = (c2[0, 1] - np.interp(16 * 3600, c2[:, 0], c2[:, 1])) / 16
rec("TE-COOL", "Engine cool-down over 16 h faster at 2 °C than at 27 °C (K/h)", f"{r1:.5f} > {r2:.5f}", "min > mean", r1 > r2)
mono = all(np.diff(c1[:, 1]) <= 1e-9) and all(np.diff(c2[:, 1]) <= 1e-9)
rec("TE-COOLMON", "Engine cool-down monotonic and bounded below by ambient", mono and c1[:, 1].min() >= c1[0, 2] - 1e-6, "True",
    mono and c1[:, 1].min() >= c1[0, 2] - 1e-6)
s = np.loadtxt(os.path.join(here, "p22b_engine_ins_study_A.csv"), delimiter=",", skiprows=1)
rec("TE-INS", "Engine loss decreases monotonically with insulation 0.05–0.50 m", f"{s[0,1]:.0f} → {s[-1,1]:.0f} W", "decreasing", all(np.diff(s[:, 1]) < 0))
k = np.polyfit(np.log(s[-6:, 0]), np.log(s[-6:, 1]), 1)[0]
rec("TE-INSLIM", "Engine loss ~ 1/t at thick insulation (log-log slope)", round(k, 3), "−1.0 … −0.6", -1.0 <= k <= -0.6,
    "conduction-dominated limit (cylinder: slower than 1/t)")
with open(os.path.join(here, "p22b_engine_trends.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"SUMMARY: {len(rows)} checks, {sum(r['Status']=='PASS' for r in rows)} PASS")
