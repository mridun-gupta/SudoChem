"""Write every result file from the engine: results.json, stream_table.csv, results.xlsx, fig_*.png.
python -m hpsep.report_data [outdir]      (main.py --headless calls write_all)"""
import csv
import json
import os
import sys
import time

import numpy as np

from .process import run_case, load_case, components, summary
from .equilibrium import Thermo, MODELS
from . import sensitivity, validation, figures

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return [jsonable(v) for v in o.tolist()]
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, float) and (np.isnan(o) or np.isinf(o)):
        return None
    return o


def txy_curves(P, n=41):
    c = components()
    out = {"P": P, "curves": {}}
    xs = np.linspace(0.0005, 0.9995, n)
    for m in MODELS:
        th = Thermo(c, m)
        X, Y, T = [], [], []
        for x1 in xs:
            try:
                Tb, y = th.bubble_T(np.array([0.0, x1, 1 - x1]), P)
                X.append(float(x1)); Y.append(float(y[1])); T.append(float(Tb))
            except Exception:
                continue
        out["curves"][m] = {"x": X, "y": Y, "Tb": T}
    return out


def pxy_curves(n=41):
    c = components()
    xs = np.linspace(0.0, 1.0, n)
    out = {}
    for T in (363.3, 381.4, 403.5, 423.7):
        d = {"x": xs.tolist()}
        for m in ("MRAOULT", "GPHI_V", "GPHI_FULL"):
            th = Thermo(c, m); P, Y = [], []
            for x1 in xs:
                Pb, y, _ = th.bubble_P(np.array([0.0, x1, 1 - x1]), T)
                P.append(float(Pb)); Y.append(float(y[1]))
            d[m] = {"P": P, "y": Y}
        out["%.1f" % T] = d
    return out


def stream_rows(R):
    rows = []
    names = R["components"]
    for s in R["streams"]:
        row = {"stream": s["name"], "phase": s["phase"], "T_C": s["T"] - 273.15, "P_bar": s["P"] / 1e5,
               "F_kmol_h": s["F"] * 3.6, "m_kg_h": s["m"] * 3600, "h_J_mol": s["h"], "H_kW": s["H"] / 1e3}
        for i, n in enumerate(names):
            row["z_%s" % n] = s["z"][i]
        for i, n in enumerate(names):
            row["n_%s_kmol_h" % n] = s["n_i"][i] * 3.6
        rows.append(row)
    return rows


def make_figures(R, outdir, fmt=("png",)):
    figs = {
        "fig_pfd": figures.fig_pfd(R),
        "fig_flowchart_top": figures.fig_flowchart_top(),
        "fig_flowchart_solver": figures.fig_flowchart_solver(),
        "fig_txy": figures.fig_txy(R["txy"]),
        "fig_pxy_validation": figures.fig_pxy_validation(R["validation"]["V1_cristino"], R["pxy"]),
        "fig_parity": figures.fig_parity(R["validation"]["V1_cristino"]),
        "fig_psat_validation": figures.fig_psat_validation(R["validation"]["V2_psat"]),
        "fig_k_factors": figures.fig_k_factors(R["flash"], R["components"]),
        "fig_residuals": figures.fig_residuals(R["convergence"]),
        "fig_heating_curve": figures.fig_heating_curve(R),
        "fig_condenser_curve": figures.fig_condenser_curve(R["units"]),
        "fig_separator": figures.fig_separator(R["units"]),
        "fig_cost": figures.fig_cost(R["economics"]),
        "fig_sens_T": figures.fig_sens_T(R["sensitivity"]["T_flash"]),
        "fig_sens_P": figures.fig_sens_P(R["sensitivity"]["P_flash"]),
        "fig_sens_z": figures.fig_sens_generic(R["sensitivity"]["z_EtOH"], ["T_flash_C", "spec_cost_INR_t"],
                                               ["flash T (°C)", "cost (INR per t ethanol)"], "feed ethanol mole fraction (–)"),
        "fig_sens_rec": figures.fig_sens_generic(R["sensitivity"]["recovery"], ["T_flash_C", "Q_E101_kW"],
                                                 ["flash T (°C)", "E-101 duty (kW)"], "ethanol recovery to vapour (–)"),
        "fig_sens_b": figures.fig_sens_generic(R["sensitivity"]["b_scale"], ["T_flash_C", "y_EtOH"],
                                               ["flash T (°C)", "y(EtOH) (–)"], "NRTL b_ij multiplier (–)"),
        "fig_sens_F": figures.fig_sens_generic(R["sensitivity"]["F"], ["D_V101_m", "spec_cost_INR_t"],
                                               ["V-101 diameter (m)", "cost (INR per t ethanol)"], "feed flow (kmol/h)"),
        "fig_model_bench": figures.fig_model_bench(R["sensitivity"]["model"]),
        "fig_tornado": figures.fig_tornado(R["sensitivity"]["tornado"]),
    }
    if R.get("hand_vs_software"):
        figs["fig_hand_vs_soft"] = figures.fig_hand_vs_soft(R["hand_vs_software"])
    paths = {}
    for k, f in figs.items():
        for ext in fmt:
            p = os.path.join(outdir, "%s.%s" % (k, ext))
            f.savefig(p, dpi=200)
            paths[k] = p
    return paths


def write_xlsx(R, path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = Workbook()
    hdr_fill = PatternFill("solid", fgColor="1F4E79"); hdr_font = Font(color="FFFFFF", bold=True)

    def sheet(title, header, rows, first=False):
        ws = wb.active if first else wb.create_sheet()
        ws.title = title
        ws.append(header)
        for c in ws[1]:
            c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(wrap_text=True, vertical="center")
        for r in rows:
            ws.append([("" if v is None else v) for v in r])
        for col in ws.columns:
            w = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(10, w + 2), 60)
        ws.freeze_panes = "A2"
        return ws

    s = summary(R)
    sheet("Summary", ["Quantity", "Value"], [[k, v] for k, v in s.items()] + [["status", R["status"]], ["model", R["model_name"]]], first=True)
    sr = stream_rows(R)
    sheet("Streams", list(sr[0].keys()), [list(r.values()) for r in sr])
    b = R["balances"]
    sheet("Balances", ["Check", "Value"], [[k, (", ".join("%.3e" % x for x in v) if isinstance(v, list) else v)] for k, v in b.items()])
    eq = []
    for tag, d in R["units"].items():
        for k, v in d.items():
            if not isinstance(v, (list, dict)):
                eq.append([tag, k, v])
    sheet("Equipment", ["Unit", "Item", "Value (SI)"], eq)
    sheet("Utilities", ["Item", "Value"], [[k, v] for k, v in R["utilities"].items()])
    e = R["economics"]
    sheet("Economics", ["Item", "Cp0 2001 USD", "FP", "FM", "FBM", "CBM now INR"],
          [[k, v["Cp0_2001_USD"], v["FP"], v["FM"], v["FBM"], v["CBM_now_INR"]] for k, v in e["items"].items()] +
          [[k, v, "", "", "", ""] for k, v in e.items() if not isinstance(v, dict)])
    for k, S in R["sensitivity"].items():
        if k == "tornado":
            sheet("Sens_tornado", ["Input", "low", "high", "TAC low (M INR/y)", "TAC high (M INR/y)"],
                  [[r["label"], r["low"], r["high"], r["TAC_low"], r["TAC_high"]] for r in S["rows"]])
            continue
        keys = ["x", "feasible", "constraint_ok", "reason", "T_flash_C", "beta", "y_EtOH", "x_EtOH", "rec_EtOH", "Q_E101_kW",
                "Q_E102_kW", "W_pump_kW", "D_V101_m", "H_V101_m", "A_E101_m2", "A_E102_m2", "steam_t_h", "capex_MINR",
                "opex_MINR_y", "TAC_MINR_y", "spec_cost_INR_t"]
        sheet(("Sens_" + k)[:31], keys, [[p.get(kk, "") for kk in keys] for p in S["points"]])
    v1 = R["validation"]["V1_cristino"]
    sheet("Val_VLE_models", ["Model", "n", "AARD P %", "bias P %", "max P %", "AAD y", "bias y", "frac y within U"],
          [[m["name"], m["n"], m["AARD_P_pct"], m["bias_P_pct"], m["max_P_pct"], m["AAD_y"], m["bias_y"], m["frac_y_within_U"]] for m in v1["models"].values()])
    sheet("Val_VLE_points", ["T K", "P exp kPa", "x1", "y1 exp", "U y1", "P calc kPa", "y1 calc"],
          [[p["T"], p["P_exp_kPa"], p["x1"], p["y1_exp"], p["Uy1"], p["P_calc_kPa"], p["y1_calc"]] for p in v1["points"]])
    rows = []
    for key in ("V2_psat", "V3_thermo", "V4_energy", "V5_density"):
        V = R["validation"][key]
        for r in V.get("rows", []) + V.get("flash_rows", []):
            rows.append([key, r.get("check", "%s %s K" % (r.get("component", ""), r.get("T", ""))),
                         r.get("engine", r.get("Psat_model")), r.get("reference", r.get("Psat_ref")),
                         r.get("dev_pct", r.get("rel_dev")), r.get("status", V.get("status"))])
    sheet("Val_other", ["Set", "Check", "Engine", "Reference", "Deviation (% or rel.)", "Status"], rows)
    if R.get("hand_vs_software"):
        sheet("Hand_vs_software", ["No.", "Quantity", "Unit", "Hand (6 s.f.)", "Software", "Rel. dev.", "Status"],
              [[k + 1, r["name"], r["unit"], r["hand"], r["software"], r["rel_dev"], r["status"]] for k, r in enumerate(R["hand_vs_software"])])
    wb.save(path)


def write_all(outdir=None, case=None, with_figures=True, log=print):
    outdir = outdir or os.path.join(ROOT, "results")
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    case = case or load_case()
    R = run_case(case)
    log("base case solved in %.1f s" % (time.time() - t0))
    R["txy"] = txy_curves(R["flash"]["P"])
    R["txy"]["op"] = {"T": R["flash"]["T"], "x": R["flash"]["x"][1] / (R["flash"]["x"][1] + R["flash"]["x"][2]),
                      "y": R["flash"]["y"][1] / (R["flash"]["y"][1] + R["flash"]["y"][2])}
    R["pxy"] = pxy_curves()
    R["validation"] = validation.run_all(R["flash"]["T"], R["flash"]["P"], case["feed"]["z"]["value"])
    log("validation done (%.1f s)" % (time.time() - t0))
    R["sensitivity"] = sensitivity.all_studies(case)
    log("sensitivity done (%.1f s)" % (time.time() - t0))
    R["units"]["V101"]["t_hold_min"] = case["separator"]["t_hold"]["value"]; R["units"]["V101"]["t_surge_min"] = case["separator"]["t_surge"]["value"]
    hv = os.path.join(ROOT, "verification", "manual_values.json")
    R["hand_vs_software"] = None
    if os.path.exists(hv):
        try:
            sys.path.insert(0, os.path.join(ROOT, "verification"))
            from manual_vs_software import compare
            R["hand_vs_software"] = compare(R)
        except Exception as e:
            log("hand-vs-software comparison skipped: %s" % e)
    R["summary"] = summary(R)
    R["generated"] = time.strftime("%Y-%m-%d %H:%M:%S")
    R = jsonable(R)
    with open(os.path.join(outdir, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1)
    rows = stream_rows(R)
    with open(os.path.join(outdir, "stream_table.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    write_xlsx(R, os.path.join(outdir, "results.xlsx"))
    if with_figures:
        make_figures(R, outdir)
    log("all results written to %s (%.1f s)" % (outdir, time.time() - t0))
    return R


if __name__ == "__main__":
    write_all(sys.argv[1] if len(sys.argv) > 1 else None)
