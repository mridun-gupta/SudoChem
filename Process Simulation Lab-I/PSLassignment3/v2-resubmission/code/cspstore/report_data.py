"""write_all(outdir, case): runs the base case, the alternatives, validation, dynamics, sensitivity and Monte Carlo,
then writes results.json, stream_table.csv, results.xlsx and every figure (PNG). The report and the GUI read
results.json only (plain JSON types)."""
import csv
import json
import os
import time

import numpy as np

from .model import run_case, scenario_case, SCENARIO_DEFS
from .input_validation import load_case
from . import sensitivity_optimisation as so
from . import validation_checks as vc
from . import control_logic as cl
from . import equipment_sizing as es
from . import energy_balance as ebm
from .property_models import C2K

VERSION = "1.0.1"


def js(o):
    """Convert numpy types recursively to plain JSON types (NaN/inf -> None)."""
    if isinstance(o, dict):
        return {str(k): js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [js(v) for v in o]
    if isinstance(o, np.ndarray):
        return js(o.tolist())
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        o = float(o)
    if isinstance(o, float) and (o != o or o in (float("inf"), float("-inf"))):
        return None
    return o


def _thin(ser, step):
    return {k: (list(v)[::step]) for k, v in ser.items()}


def summary(r):
    """Headline numbers of one solved case (scenario table)."""
    k, P = r["kpi"], r["P"]
    tks = r["sz"]["tanks"]
    return {"lcos": k["lcos"], "capex_MINR": k["capex_MINR"], "opex_MINR": k["opex_MINR"], "eta_th": k["eta_th"],
            "eta_ex": k["eta_ex"], "loss_pct_day": k["loss_pct_day"], "M_salt_t": k["M_salt_t"],
            "W_el_MWh": k["W_el_MWh"], "parasitic": k["parasitic_kWh_per_MWh"], "E_unmet_MWh": k["E_unmet_MWh"],
            "E_curt_MWh": k["E_curt_MWh"], "E_sgs_MWh": k["E_sgs_MWh"], "P101_kW": k["P101_kW"], "P201_kW": k["P201_kW"],
            "D_m": max(t["D"] for t in tks.values()), "n_tanks": len(tks),
            "t_shell_mm": max(t["t_shell_max"] for t in tks.values()),
            "p_bear_kPa": max(t["p_bearing"] for t in tks.values()) / 1e3,
            "T_hot": r["c"]["salt.T_hot"] - C2K, "T_cold": r["c"]["salt.T_cold"] - C2K, "salt": P["salt"].name,
            "E_use_MWh": k["E_use_MWh"], "E_D_MWh": k["E_D_MWh"], "capex_spec": k["capex_spec_INR_kWh"]}


def pack(r):
    """Plain-JSON record of one run_case result (everything the GUI and the report need)."""
    P, day, dp, sz = r["P"], r["day"], r["dp"], r["sz"]
    c = r["c"]
    I = day["I"]
    d = {"status": r["status"], "concept": day["concept"], "kpi": r["kpi"], "warnings": r["warnings"], "checks": r["checks"],
         "summary": summary(r), "streams": ebm.stream_table(P, dp), "units": r["eb"]["units"],
         "E_in": r["eb"]["E_in"], "E_out": r["eb"]["E_out"], "closure": r["eb"]["closure"], "mass_rows": r["eb"]["mass_rows"],
         "exergy": {k: v for k, v in r["xa"].items() if k != "improvements"}, "improvements": r["xa"]["improvements"],
         "utilities": r["ut"], "capex": r["capex"], "opex": r["opex"], "I": I, "conv": {k: v for k, v in day["conv"].items()},
         "dp": {k: v for k, v in dp.items() if k not in ("hc", "hd")},
         "hc": dp["hc"], "hd": dp["hd"], "runtime_s": r.get("runtime_s"),
         "E_use": P["E_use"], "M_use": P["M_use"], "M_tot": P["M_tot"], "M_circ": P["M_circ"], "H_shell": P["H_shell"],
         "lens": P["lens"], "salt_name": P["salt"].name,
         "datasheets": es.datasheets(P, sz, dp, day)}
    szd = {k: v for k, v in sz.items() if k != "tanks"}
    szd["tanks"] = {}
    for w, tk in sz["tanks"].items():
        t2 = {k: v for k, v in tk.items() if k != "loss"}
        L = tk["loss"]
        t2["loss"] = {k: v for k, v in L.items() if not isinstance(v, dict)}
        t2["loss"]["floor"] = {k: v for k, v in L["floor"].items() if not isinstance(v, (dict, list))} if isinstance(L.get("floor"), dict) else None
        szd["tanks"][w] = t2
    d["sizing"] = szd
    if day["concept"] == "two-tank":
        d["series"] = _thin(day["ser"], 5)
    else:
        d["series"] = _thin(day["ser"], 5)
        d["thermocline"] = {"D": day["D"], "bp": day["bp"], "profiles": day["profiles"], "Tf": day["Tf"], "Ts": day["Ts"],
                            "sizing_log": day["sizing_log"], "M_salt": day["M_salt"], "M_filler": day["M_filler"],
                            "dp_bed_max": day["dp_bed_max"], "E_cap_bed": day["E_cap_bed"]}
    # hydraulic grade line through the charge circuit at the design point
    d["hgl"] = hgl(P, dp)
    # pump curves (system vs flow) from the build-time hydraulic table
    ht = P["hyd_tab"]
    d["hyd_tab"] = {k: list(v) for k, v in ht.items() if hasattr(v, "__len__")}
    return js(d)


def hgl(P, dp):
    """Pressure along the charge circuit: tank -> P-101 -> riser -> receiver -> downcomer -> PV-102 -> T-201."""
    c = P["c"]; hc = dp["hc"]; s = P["salt"]
    Pa = s.P_atm
    H = c["hydraulics.H_tower"]
    pts = [("T-101 bottom", 0.0, Pa + s.rho(dp["Tc"]) * 9.80665 * dp["Lc"], 0.0),
           ("P-101 discharge", 0.0, hc["P_dis"], 0.0),
           ("receiver inlet", H, hc["P_rec_in"], P["lens"]["riser"]),
           ("receiver outlet", H, hc["P_rec_out"], P["lens"]["riser"] + 2 * c["hydraulics.L_panel"] * c["hydraulics.n_panels"] / max(c["hydraulics.n_paths"], 1) / 2),
           ("PV-102 inlet", 0.0, hc["P_down_base"], None),
           ("PV-102 outlet", 0.0, hc["P_down_base"] - hc["dp_pv"], None),
           ("T-201 roof nozzle", P["H_shell"] + 1.0, Pa, None)]
    x = 0.0; out = []
    seglen = [0.0, 1.0, P["lens"]["riser"], c["hydraulics.L_panel"] * c["hydraulics.n_panels"],
              P["lens"]["down"], 1.0, 30.0]
    for (nm, z, p, _), L in zip(pts, seglen):
        x += L
        out.append({"point": nm, "x": x, "z": z, "P": p})
    return out


def dyn_pack(d):
    if d["scenario"] == "heater_fail":
        return {"scenario": d["scenario"], "series": d["series"], "kpi": d["kpi"], "params": d["params"]}
    return {"scenario": d["scenario"], "series": _thin(d["series"], 2), "kpi": d["kpi"], "params": d["params"]}


def write_all(outdir="results", case=None, quick=False, log=print, mc_n=4000):
    t0 = time.time()
    os.makedirs(outdir, exist_ok=True)
    case = case or load_case()
    log("base case ...")
    base = run_case(case, dynamics=True, mc=0 if quick else mc_n)
    if base["status"] != "OK":
        raise RuntimeError("base case infeasible: " + base["reason"])
    R = {"meta": {"version": VERSION, "project": "ENERGY-025",
                  "title": "CSP thermal storage - storage vessel and pressure drop",
                  "generated": time.strftime("%Y-%m-%d %H:%M:%S"), "case_name": case.get("case_name", "Base case")},
         "inputs": case, "si": {k: v for k, v in base["c"].items() if not k.startswith("_")}}
    R["base"] = pack(base)
    log("alternatives and scenarios ...")
    sc = {}
    runs = {"Base": base}
    for name in SCENARIO_DEFS:
        if name == "Base":
            r = base
        else:
            log("  " + name)
            r = run_case(scenario_case(case, name), dynamics=False)
        runs[name] = r
        sc[name] = {"desc": SCENARIO_DEFS[name][0], "status": r["status"]}
        if r["status"] == "OK":
            sc[name].update(summary(r))
            sc[name]["kpi"] = r["kpi"]; sc[name]["warnings"] = r["warnings"]; sc[name]["checks"] = r["checks"]
            sc[name]["capex_rows"] = r["capex"]["rows"]; sc[name]["opex_rows"] = r["opex"]["rows"]
            sc[name]["exergy_rows"] = r["xa"]["rows"]
            sc[name]["series"] = _thin(r["day"]["ser"], 10)
            sc[name]["concept"] = r["day"]["concept"]
            if name != "Base":
                sc[name]["pack"] = None
            if r["day"]["concept"] == "thermocline":
                R["alt_a"] = pack(r)
        else:
            sc[name]["reason"] = r["reason"]
    R["scenarios"] = js(sc)
    log("validation ...")
    R["validation"] = js(vc.run_all(base, case))
    log("control ...")
    R["control"] = js({"loops": cl.loop_register(base["P"], base["dp"]), "alarms": cl.ALARMS,
                       "cause_effect": cl.CAUSE_EFFECT, "effects": cl.EFFECTS, "states": cl.STATES,
                       "sequence": cl.SEQUENCE, "sequence_log": cl.sequence_log(), "scenarios": cl.SCENARIOS,
                       "dyn": {k: dyn_pack(v) for k, v in base["dyn"].items()}})
    if not quick:
        prog = lambda m: log("  " + m)
        log("sensitivity (OAT) ...")
        oat = so.oat(case, progress=prog)
        log("grid ...")
        gr = so.grid(case, progress=prog)
        log("optimisation ...")
        opt = so.optimise(case, progress=prog)
        R["sensitivity"] = js({"oat": oat, "tornado": so.tornado(oat, base["kpi"]["lcos"]), "grid": gr, "opt": opt,
                               "mc": base["mc"]})
    R["meta"]["runtime_s"] = time.time() - t0
    with open(os.path.join(outdir, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=0)
    write_tables(R, outdir)
    log("figures ...")
    from . import reporting_plots as rp
    rp.save_all(R, outdir)
    log("done in %.1f s" % (time.time() - t0))
    return R


def write_tables(R, outdir):
    B = R["base"]
    hdr = ["Stream", "Description", "T (degC)", "P (bar a)", "Elevation (m)", "Phase", "m (kg/s)", "rho (kg/m3)",
           "mu (mPa s)", "cp (J/kg K)", "v (m/s)", "h (kJ/kg)", "s (J/kg K)", "ex (kJ/kg)"]

    def row(s):
        g = lambda v, f=1.0, n=4: None if v is None else round(v * f, n)
        return [s["tag"], s["desc"], round(s["T"] - C2K, 3), round(s["P"] / 1e5, 4), round(s["z"], 2), s["phase"],
                g(s["m"], 1, 6), g(s["rho"], 1, 3), g(s["mu"], 1e3, 4), g(s["cp"], 1, 2), g(s["v"], 1, 3),
                g(s["h"], 1e-3, 3), g(s["s"], 1, 3), g(s["ex"], 1e-3, 3)]
    with open(os.path.join(outdir, "stream_table.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        for s in B["streams"]:
            w.writerow(row(s))
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except Exception:
        return
    wb = Workbook()
    hdr_font = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="1F4E79")

    def sheet(name, header, rows, first=False):
        ws = wb.active if first else wb.create_sheet(name)
        ws.title = name[:31]
        ws.append(header)
        for cl_ in ws[1]:
            cl_.font = hdr_font; cl_.fill = fill; cl_.alignment = Alignment(wrap_text=True, vertical="center")
        for r in rows:
            ws.append([x if not isinstance(x, (list, dict)) else str(x) for x in r])
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(max(len(str(col[0].value)) + 2, 11), 50)
        ws.freeze_panes = "A2"
    sheet("KPIs", ["KPI", "Value"], [[a, b] for a, b in B["kpi"].items()], first=True)
    sheet("Streams", hdr, [row(s) for s in B["streams"]])
    sheet("Daily energy", ["Term", "Direction", "MWh/d"], [[a, "in", b / 3.6e9] for a, b in B["E_in"].items()]
          + [[a, "out", b / 3.6e9] for a, b in B["E_out"].items()])
    sheet("Unit balances", ["Unit", "Name", "In (kW)", "Q (kW)", "W (kW)", "Out (kW)", "Residual (W)", "Relative"],
          [[u["tag"], u["name"], u["in"] / 1e3, u["Q"] / 1e3, u["W"] / 1e3, u["out"] / 1e3, u["res"], u["rel"]] for u in B["units"]])
    sheet("Entropy-Exergy", ["Unit", "Name", "S_gen (MJ/K per day)", "E_D (MWh/d)", "Share"],
          [[u["tag"], u["name"], u["S_gen"] / 1e6, u["E_D"] / 3.6e9, u["share"]] for u in B["exergy"]["rows"]])
    sheet("Hydraulics", ["Segment", "L (m)", "D (m)", "v (m/s)", "Re", "f", "K", "dp friction (kPa)", "T (degC)"],
          [[g["seg"], g["L"], g["D"], g["v"], g["Re"], g["f"], g["K"], g["dp_f"] / 1e3, g["T"] - C2K] for g in B["sizing"]["segments"]])
    sheet("Utilities", ["Consumer", "Energy (MWh/d)", "Installed (kW)"], [[u["name"], u["E_day"] / 3.6e9, u["P_inst"] / 1e3] for u in B["utilities"]["rows"]])
    sheet("CAPEX", ["Item", "Purchased (MINR)", "Install factor", "Installed (MINR)"],
          [[x["item"], x["cost"] / 1e6, x["f_install"], x["installed"] / 1e6] for x in B["capex"]["rows"]]
          + [[k, B["capex"][k] / 1e6, "", ""] for k in ("direct", "ic", "elec", "civil", "eng", "first_fill", "contingency", "total")])
    sheet("OPEX", ["Item", "Type", "MINR/y"], [[x["item"], x["type"], x["cost"] / 1e6] for x in B["opex"]["rows"]])
    sc = R["scenarios"]
    sheet("Scenarios", ["Case", "Description", "Status", "LCOS (INR/kWh_th)", "CAPEX (MINR)", "Thermal eff.", "Exergy eff.",
                        "Tank loss (%/d)", "Salt (t)", "Tank D (m)", "Unmet (MWh/d)", "Warnings"],
          [[n, v["desc"], v["status"], v.get("lcos"), v.get("capex_MINR"), v.get("eta_th"), v.get("eta_ex"), v.get("loss_pct_day"),
            v.get("M_salt_t"), v.get("D_m"), v.get("E_unmet_MWh"), "; ".join(v.get("warnings", []))] for n, v in sc.items()])
    sheet("Loop register", ["Loop", "PV / sensor", "MV / final element", "Controller", "SP / range", "Alarms", "Interlock",
                            "Failure position", "Operator action"], R["control"]["loops"])
    sheet("Alarm register", ["Tag", "Priority", "Limit", "Deadband", "Delay", "Cause", "Consequence", "Action"], R["control"]["alarms"])
    eff = R["control"]["effects"]
    sheet("Cause and effect", ["Cause"] + eff, [[k] + (["X" if e in v else "" for e in eff]) for k, v in R["control"]["cause_effect"].items()])
    sheet("Sequence", ["State", "Actions", "Permissive", "Complete when", "Timeout", "Abort to"], R["control"]["sequence"])
    sheet("Validation", ["ID", "Check", "Reference", "Reference value", "Model", "Deviation", "Criterion", "Status", "Note"],
          [[r["id"], r["check"], r["reference"], r["ref"], r["calc"], r["dev"], r["criterion"], r["status"], r["note"]]
           for r in R["validation"]["rows"]])
    if "sensitivity" in R:
        rows = []
        for lab, s in R["sensitivity"]["oat"].items():
            for p in s["points"]:
                rows.append([lab, p["x"], s["unit"], p["feasible"], p.get("lcos"), p.get("capex_MINR"), p.get("loss_pct_day"),
                             p.get("eta_ex"), p.get("P101_kW"), p.get("E_unmet_MWh"), ", ".join(p.get("violations", [])) or p.get("reason", "")])
        sheet("Sensitivity OAT", ["Parameter", "Value", "Unit", "Solved", "LCOS (INR/kWh)", "CAPEX (MINR)", "Tank loss (%/d)",
                                  "Exergy eff.", "P-101 (kW)", "Unmet (MWh/d)", "Violations / reason"], rows)
        g = R["sensitivity"]["grid"]
        sheet("Window grid", ["T_hot (degC) \\ H_liq (m)"] + g["H_liq"], [[t] + g["lcos"][i] for i, t in enumerate(g["T_hot"])])
    for tag, rows in B["datasheets"].items():
        sheet("DS " + tag, ["Field", "Value"], [list(r) for r in rows])
    wb.save(os.path.join(outdir, "results.xlsx"))
