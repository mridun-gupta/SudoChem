"""P25 port test: Python hydraulics port vs the MATLAB/Octave engine, Case A (Base, P-201 circuit).

Reference values are read (not typed) from the P23b engine run outputs:
  outputs/20261125_122622_A_379e86d7/tables/pumps.csv     (dp_normal, dp_friction, dp_equipment, dp_static)
  outputs/20261125_122622_A_379e86d7/tables/line_dp.csv   (velocity at 1.25 x flow per P-201 line, NPS)
  outputs/test_runs/20261125_122622/regression_p19_A.csv   (A-H-P201-* rows, Model column; min/max flow cases)
Upstream inputs to the module (also read from the same run): mdot_normal (pumps.csv), E-201 storage-side
ΔP (results.json kpi E201_dp_storage_kPa), vessel N / p_op (datasheet TK-101A-D.md), z_top_b (network
dz rule of L-101 = z_top_b, which the engine wrote into hydraulic_network.json).
Tolerance: relative 1e-6 (same equations, same tables; residual is floating-point only).
Run:  python3 test_hydraulics_port.py   (from this folder; exit code 0 = all PASS)
"""
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hydraulics as hyd  # noqa: E402

ROOT = HERE.parents[1]
ML = ROOT / "05_matlab"
RUN = ML / "outputs" / "20261125_122622_A_379e86d7"
REG = ML / "outputs" / "test_runs" / "20261125_122622" / "regression_p19_A.csv"
TOL = 1e-6


def read_table(p):
    with open(p, newline="") as fh:
        rd = list(csv.DictReader(fh))
    return rd[1:]  # skip units row


def main():
    pumps = {r["pump"]: r for r in read_table(RUN / "tables" / "pumps.csv")}["P-201"]
    lines = {r["segment"]: r for r in read_table(RUN / "tables" / "line_dp.csv")}
    kpi = json.loads((RUN / "results.json").read_text())["kpi"]
    ds = (RUN / "datasheets" / "TK-101A-D.md").read_text()
    N = int(re.search(r"\| Number of vessels \| (\d+) \|", ds).group(1))
    p_op = float(re.search(r"\| Operating pressure \(ullage\) \| ([0-9.e+]+) \|", ds).group(1))
    net = json.loads((ML / "config" / "hydraulic_network.json").read_text())["network"]["Base"]
    z_top_b = next(s["dz"] for s in net if s["tag"] == "L-101")       # dz_rule 'z_top_b'
    E201 = kpi["E201_dp_storage_kPa"]
    E201 = E201["value"] if isinstance(E201, dict) else E201
    inputs = dict(flow_dis=float(pumps["mdot_normal"]), dp_hx_n=float(E201) * 1e3, p_op=p_op, N=N, z_top_b=z_top_b)

    H = hyd.load_base(ML, inputs)
    out = []

    def chk(tid, label, py, ref, unit):
        rel = abs(py - ref) / max(abs(ref), 1e-30)
        out.append((tid, label, py, ref, unit, rel, "PASS" if rel <= TOL else "FAIL"))

    c = hyd.circuit_base_p201(H, "normal")
    chk("PT-01", "P-201 line friction + minor (normal)", c["fric"] / 1e3, float(pumps["dp_friction"]), "kPa")
    chk("PT-02", "P-201 equipment ΔP (normal)", c["equip"] / 1e3, float(pumps["dp_equipment"]), "kPa")
    chk("PT-03", "P-201 static (normal)", c["static"] / 1e3, float(pumps["dp_static"]), "kPa")
    chk("PT-04", "P-201 circuit Δp (normal)", c["dp_pump"] / 1e3, float(pumps["dp_normal"]), "kPa")

    reg = {r["ID"]: float(r["Model"]) for r in csv.DictReader(open(REG, newline=""))}
    cmin = hyd.circuit_base_p201(H, "min"); cmax = hyd.circuit_base_p201(H, "max")
    chk("PT-05", "P-201 circuit Δp (min flow, 0.30x)", cmin["dp_pump"] / 1e3, reg["A-H-P201-dp-Tn"], "kPa")
    chk("PT-06", "P-201 circuit Δp (max flow, 1.25x)", cmax["dp_pump"] / 1e3, reg["A-H-P201-dp-Mx"], "kPa")
    chk("PT-07", "Max suction velocity at 1.25x", cmax["vmax_s"], reg["A-H-P201-vs"], "m/s")
    chk("PT-08", "Max discharge velocity at 1.25x", cmax["vmax_d"], reg["A-H-P201-vd"], "m/s")

    seg = {s["tag"]: s for s in H["segs"]}
    for i, tag in enumerate(("L-201", "L-202", "L-203", "R-401"), start=9):
        s = seg[tag]
        chk("PT-%02d" % i, "%s sized velocity at max flow (NPS %s; engine NPS %s)" % (tag, s["nps"], lines[tag]["NPS"]),
            s["v_size"], float(lines[tag]["v_at_1.25x"]), "m/s")
        if s["nps"] != lines[tag]["NPS"]:
            out.append(("PT-%02db" % i, "%s NPS selection" % tag, 0, 0, "-", 1.0, "FAIL"))

    # pump power: P_hyd = Δp·Q, Q = ṁ/ρ_suction (not compared to an engine row; sanity only, reported)
    rho_s, _ = hyd.fluid(H, "water", H["vessel_base"]["T_cold"])
    P_hyd, _ = hyd.pump_power(c["dp_pump"], c["m"] / rho_s, 1.0)

    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    log = ROOT / "06_tests" / "logs" / ("P25_python_port_hydraulics_%s.log" % ts)
    lines_out = ["ENERGY-025 P25 — Python port of +hydraulics vs MATLAB/Octave engine (Case A, Base, P-201)",
                 "Engine run: %s ; regression: %s" % (RUN.name, REG.relative_to(ML)),
                 "Python %s ; NumPy %s ; tolerance rel %.0e" % (sys.version.split()[0], hyd.np.__version__, TOL),
                 "Inputs taken from the run: " + json.dumps(inputs), "",
                 "%-8s %-62s %16s %16s %-5s %10s %s" % ("ID", "Quantity", "Python", "Engine", "Unit", "rel err", "Status")]
    for r in out:
        lines_out.append("%-8s %-62s %16.9g %16.9g %-5s %10.2e %s" % r)
    nf = sum(1 for r in out if r[-1] != "PASS")
    lines_out += ["", "Info (not compared): P-201 hydraulic power at normal flow = %.4f kW" % (P_hyd / 1e3),
                  "Line regimes (normal): " + "; ".join("%s Re=%.0f %s" % (s["tag"], r["Re"], r["regime"]) for s, r in c["rows"]),
                  "", "RESULT: %d checks, %d PASS, %d FAIL" % (len(out), len(out) - nf, nf)]
    log.write_text("\n".join(lines_out) + "\n")
    (HERE / "port_test_results.csv").write_text(
        "ID,Quantity,Python,Engine,Unit,Rel_err,Status\n" +
        "".join('%s,"%s",%.12g,%.12g,%s,%.3e,%s\n' % r for r in out))
    print("\n".join(lines_out)); print("log:", log.relative_to(ROOT))
    return 1 if nf else 0


if __name__ == "__main__":
    sys.exit(main())
