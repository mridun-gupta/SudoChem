"""write_all(outdir, case): runs the base case, the alternatives, sensitivity, Monte Carlo, validation and dynamics,
then writes results.json, stream_table.csv, results.xlsx and every figure (PNG). The report and the GUI read
results.json only."""
import csv
import json
import os
import time

import numpy as np

from .model import run_case, scenario_case, SCENARIO_DEFS, props
from .input_validation import load_case
from . import sensitivity_optimisation as so
from . import validation_checks as vc
from . import control_logic as cl
from . import unit_ops as uo
from .material_balance import NAMES

VERSION = "1.0.0"


def js(o):
    """Convert numpy types recursively to plain JSON types."""
    if isinstance(o, dict):
        return {str(k): js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [js(v) for v in o]
    if isinstance(o, np.ndarray):
        return js(o.tolist())
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, float) and (o != o or o in (float("inf"), float("-inf"))):
        return None
    return o


def stream_rows(pr, S):
    out = []
    order = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S9b", "S10", "S11", "S12", "S13", "S14", "S15",
             "S16", "S17", "S18", "S19", "S20", "S20b", "S21"]
    for k in order:
        if k not in S:
            continue
        s = S[k]
        N = s["N"]
        z = (s["n"] / N).tolist() if N > 0 else [0.0] * 6
        w = (s["n"] * pr.MW / s["m"]).tolist() if s.get("m", 0) > 0 else [0.0] * 6
        out.append({"tag": k, "desc": s["desc"], "T": s["T"], "P": s["P"], "N_kmol_h": N * 3.6, "m_kg_h": s.get("m", 0) * 3600,
                    "n_kmol_h": (s["n"] * 3.6).tolist(), "z": z, "w": w, "beta": s["beta"], "phase": s["phase"],
                    "h": s.get("h", 0.0), "s": s.get("s", 0.0), "rho": s.get("rho"), "H_kW": s.get("H", 0) / 1e3,
                    "x": list(s["x"]), "y": list(s["y"])})
    return out


def pack(r, full=True):
    """Plain-JSON summary of one run_case result."""
    pr = props()
    mb, eb, sz = r["mb"], r["eb"], r["sz"]
    col = mb["column"]
    d = {"case_name": r.get("case_name", ""), "status": r["status"], "streams": stream_rows(pr, eb["streams"]),
         "kpi": r["kpi"], "plant": r["plant"], "warnings": r["warnings"], "checks": r["checks"],
         "capex": {k: v for k, v in r["capex"].items() if k != "rows"} | {"rows": r["capex"]["rows"]},
         "opex": {k: v for k, v in r["opex"].items()},
         "steam": {k: v for k, v in eb["steam"].items() if k not in ("mp", "lp")} | {"mp": eb["steam"]["mp"], "lp": eb["steam"]["lp"]},
         "electrolyser": eb["electrolyser"], "cw": eb["cw"], "duties": eb["duties"], "power": eb["power"],
         "pumps": eb["pumps"], "Q_side": eb["Q_side"], "spill": eb["spill"],
         "units": [{k: v for k, v in u.items()} for u in eb["units"]],
         "exergy": {"units": r["xa"]["units"], "rank": r["xa"]["rank"], "E_D_total": r["xa"]["E_D_total"],
                    "std_chem": r["xa"]["std_chem"], "mu": r["xa"]["mu"], "ex": r["xa"]["ex"]},
         "column": {k: v for k, v in col.items() if k not in ("n_vent",)},
         "reactor": {"n_out": mb["reactor"]["n"], "xi": mb["reactor"]["xi"], "lnK": mb["reactor"]["lnK"],
                     "T_eq": mb["reactor"]["T"], "P": mb["reactor"]["P"]},
         "k101": mb["k101"], "k102": mb["k102"], "k201": mb["k201"], "pressures": mb["P"], "scale": mb["scale"],
         "convergence": mb["convergence"], "runtime_s": r.get("runtime_s")}
    szd = {k: v for k, v in sz.items() if k not in ("hx", "design")}
    szd["hx"] = {k: {a: b for a, b in v.items()} for k, v in sz["hx"].items()}
    d["sizing"] = szd
    if full:
        d["datasheets"] = r["datasheets"]
        d["loop_register"] = r["loop_register"]
    return js(d)


def equilibrium_map(pr, base):
    """Equilibrium CO2 conversion of the base reactor feed vs temperature at several pressures."""
    S7 = base["eb"]["streams"]["S7"]
    n = S7["n"] / S7["N"]
    Ts = np.arange(473.15, 573.16, 5.0)
    out = {"T": Ts.tolist(), "P": [], "X": []}
    for P in (30e5, 50e5, 75e5, 100e5):
        X = []
        for T in Ts:
            r = uo.reactor_eq(pr, n, T, P)
            X.append(1 - r["n"][1] / n[1])
        out["P"].append(P); out["X"].append(X)
    return out


def vle_curve(pr, P):
    xs = np.linspace(0.0, 1.0, 41)
    out = {"x": [], "y": [], "T": []}
    for x in xs:
        T, y, _ = uo.bubble_T(pr, float(x), P)
        out["x"].append(float(x)); out["y"].append(y); out["T"].append(T)
    return out


def dyn_pack(d):
    log = d["log"]
    keep = slice(None, None, 3)
    lg = {k: (np.asarray(v)[keep].tolist() if k != "state" else list(v)[keep]) for k, v in log.items()}
    return {"scenario": d["scenario"], "log": lg, "alarms": d["alarms"], "esd": d["esd"], "esd_t": d["esd_t"],
            "P_min": d["P_min"], "P_max": d["P_max"], "T_max": d["T_max"], "L_min": d["L_min"],
            "offspec_kg": d["offspec_kg"], "lost_production_t": d["lost_production_t"]}


def write_all(outdir="results", case=None, quick=False, log=print):
    t0 = time.time()
    os.makedirs(outdir, exist_ok=True)
    case = case or load_case()
    pr = props()
    log("base case ...")
    base = run_case(case, dynamics=True, mc=0 if quick else 4000)
    if base["status"] != "OK":
        raise RuntimeError("base case infeasible: " + base["reason"])
    base["case_name"] = case["case_name"]
    R = {"meta": {"version": VERSION, "project": "ENERGY-008", "title": "Green methanol synthesis - utility integration and energy KPIs",
                  "generated": time.strftime("%Y-%m-%d %H:%M:%S"), "case_name": case["case_name"], "components": NAMES},
         "inputs": case, "si": {k: v for k, v in base["c"].items() if not k.startswith("_")}}
    R["base"] = pack(base)
    log("scenarios ...")
    sc = {}
    runs = {"Base": base}
    for name in SCENARIO_DEFS:
        if name == "Base":
            r = base
        else:
            r = run_case(scenario_case(case, name), dynamics=False)
            r["case_name"] = SCENARIO_DEFS[name][0]
        runs[name] = r
        sc[name] = {"desc": SCENARIO_DEFS[name][0], "status": r["status"]}
        if r["status"] == "OK":
            sc[name].update(so.summary(r)); sc[name]["kpi"] = js(r["kpi"]); sc[name]["warnings"] = r["warnings"]
            sc[name]["checks"] = js(r["checks"]); sc[name]["opex_total"] = r["opex"]["total"]
            sc[name]["streams"] = stream_rows(pr, r["eb"]["streams"]) if name != "Base" else None
            sc[name]["capex_total"] = r["capex"]["total"]
            sc[name]["duties"] = js(r["eb"]["duties"]); sc[name]["power"] = js(r["eb"]["power"])
            sc[name]["exergy_units"] = js([{k: u[k] for k in ("tag", "E_D", "share")} for u in r["xa"]["units"]])
        else:
            sc[name]["reason"] = r["reason"]
    R["scenarios"] = js(sc)
    log("validation ...")
    R["validation"] = js(vc.run_all(base, runs["Alt A"]))
    log("control ...")
    R["control"] = js({"loops": base["loop_register"], "alarms": cl.ALARMS, "cause_effect": cl.CAUSE_EFFECT,
                       "effects": cl.EFFECTS, "sequence": cl.SEQUENCE, "sequence_log": base["sequence_log"],
                       "scenarios": cl.SCENARIOS, "dyn": {k: dyn_pack(v) for k, v in base["dyn"].items()},
                       "params": {k: v for k, v in base["dyn"]["h2_dip"]["params"].items()}})
    R["equilibrium_map"] = js(equilibrium_map(pr, base))
    R["vle"] = js(vle_curve(pr, base["c"]["separation.P_col"]))
    if not quick:
        log("sensitivity (OAT) ...")
        oat = so.oat(case, base, progress=lambda i, n, l: log("  OAT %d/%d %s" % (i, n, l)))
        log("grid ...")
        gr = so.grid(case, progress=None)
        log("optimisation ...")
        opt = so.optimise_pressure(case)
        mc = base["mc"]
        R["sensitivity"] = js({"oat": oat, "tornado": so.tornado(oat), "grid": gr, "opt": opt,
                               "mc": {k: v for k, v in mc.items() if k != "LCOM"} | {"LCOM": mc["LCOM"]}})
    R["meta"]["runtime_s"] = time.time() - t0
    json.dump(R, open(os.path.join(outdir, "results.json"), "w"), indent=0)
    write_tables(R, outdir)
    log("figures ...")
    from . import reporting_plots as rp
    rp.save_all(R, outdir)
    log("done in %.1f s" % (time.time() - t0))
    return R


def write_tables(R, outdir):
    B = R["base"]
    with open(os.path.join(outdir, "stream_table.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Stream", "Description", "T (degC)", "P (bar a)", "Phase", "vapour frac.", "F (kmol/h)", "m (kg/h)"]
                   + ["%s (kmol/h)" % n for n in NAMES] + ["%s (mass frac.)" % n for n in NAMES])
        for s in B["streams"]:
            w.writerow([s["tag"], s["desc"], round(s["T"] - 273.15, 3), round(s["P"] / 1e5, 4), s["phase"], round(s["beta"], 5),
                        round(s["N_kmol_h"], 5), round(s["m_kg_h"], 4)] + [round(v, 6) for v in s["n_kmol_h"]]
                       + [round(v, 6) for v in s["w"]])
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except Exception:
        return
    wb = Workbook()
    hdr_font = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="1F4E79")

    def sheet(name, header, rows, first=False):
        ws = wb.active if first else wb.create_sheet(name)
        ws.title = name
        ws.append(header)
        for c in ws[1]:
            c.font = hdr_font; c.fill = fill; c.alignment = Alignment(wrap_text=True, vertical="center")
        for r in rows:
            ws.append(r)
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(max(len(str(col[0].value)) + 2, 11), 48)
        ws.freeze_panes = "A2"
    k = B["kpi"]
    sheet("KPIs", ["KPI", "Value"], [[a, b] for a, b in k.items()], first=True)
    sheet("Streams", ["Stream", "Description", "T (degC)", "P (bar a)", "Phase", "F (kmol/h)", "m (kg/h)"] + ["%s (kmol/h)" % n for n in NAMES],
          [[s["tag"], s["desc"], s["T"] - 273.15, s["P"] / 1e5, s["phase"], s["N_kmol_h"], s["m_kg_h"]] + s["n_kmol_h"] for s in B["streams"]])
    sheet("Duties", ["Item", "Service", "Duty (kW)", "Utility"], [[a, b, c / 1e3, d] for a, b, c, d in B["duties"]])
    sheet("Power", ["Item", "Service", "Electric power (kW)"], [[a, b, c / 1e3] for a, b, c in B["power"]])
    sheet("Entropy-Exergy", ["Unit", "Name", "S_gen (W/K)", "E_D = T0 S_gen (kW)", "E_D exergy balance (kW)", "Share"],
          [[u["tag"], u["name"], u["S_gen"], u["E_D"] / 1e3, u["E_D_x"] / 1e3, u["share"]] for u in B["exergy"]["units"]])
    sheet("Energy closure", ["Unit", "H in (kW)", "H out (kW)", "Q (kW)", "W (kW)", "Closure (W)"],
          [[u["tag"], u["H_in"] / 1e3, u["H_out"] / 1e3, u["Q_sum"] / 1e3, u["W"] / 1e3, u["closure_W"]] for u in B["units"]])
    sheet("CAPEX", ["Line", "MINR"], [[a, b / 1e6] for a, b in B["capex"]["lines"]])
    sheet("Equipment cost", ["Tag", "Description", "Size", "Unit", "FP", "FM", "Purchased (MINR)", "Note"],
          [[r["tag"], r["desc"], r["size"], r["unit"], r["FP"], r["FM"], r["C_INR"] / 1e6, r["note"]] for r in B["capex"]["rows"]])
    sheet("OPEX", ["Item", "Type", "MINR/y"], [[a, "variable", b / 1e6] for a, b in B["opex"]["variable"]]
          + [[a, "fixed", b / 1e6] for a, b in B["opex"]["fixed"]] + [[a, "credit", -b / 1e6] for a, b in B["opex"]["credits"]])
    sc = R["scenarios"]
    sheet("Scenarios", ["Case", "Description", "LCOM (INR/kg)", "Exergy eff.", "PtM LHV eff.", "Electricity (MWh/t)",
                        "Process el. (kWh/t)", "Net steam (t/t)", "Per-pass CO2 conv.", "CAPEX (MINR)"],
          [[n, v["desc"], v.get("LCOM"), v.get("eta_ex"), v.get("eta_PtM"), v.get("el_MWh_t"), v.get("proc_kWh_t"),
            v.get("steam_net"), v.get("per_pass"), v.get("capex_MINR")] for n, v in sc.items()])
    sheet("Loop register", ["Loop", "PV / sensor", "MV / final element", "Controller", "SP / range", "Alarms", "Interlock",
                            "Failure position", "Operator action"], R["control"]["loops"])
    sheet("Alarm register", ["Tag", "Priority", "Limit", "Deadband", "Delay", "Cause", "Consequence", "Action"], R["control"]["alarms"])
    sheet("Validation", ["ID", "Quantity", "Reference", "Model", "Deviation", "Criterion", "Status", "Source", "Note"],
          [[r["id"], r["quantity"], r["ref"], r["model"], r["dev"], r["criterion"], r["status"], r["source"], r["note"]]
           for r in R["validation"]["rows"]])
    if "sensitivity" in R:
        rows = []
        for s in R["sensitivity"]["oat"]:
            for p in s["points"]:
                rows.append([s["label"], p["x"], s["unit"], p["ok"], p.get("LCOM"), p.get("eta_ex"), p.get("el_MWh_t"),
                             p.get("steam_net"), ", ".join(p.get("viol", [])) or p.get("reason", "")])
        sheet("Sensitivity OAT", ["Parameter", "Value", "Unit", "Feasible", "LCOM (INR/kg)", "Exergy eff.", "Electricity (MWh/t)",
                                  "Net steam (t/t)", "Violations / reason"], rows)
    for tag, rows in B["datasheets"].items():
        sheet("DS " + tag, ["Field", "Value"], [list(r) for r in rows])
    wb.save(os.path.join(outdir, "results.xlsx"))
