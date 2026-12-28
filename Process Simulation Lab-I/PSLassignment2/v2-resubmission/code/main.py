"""ENERGY-008 Green Methanol: utility integration and energy KPIs - entry point.

    python main.py                       start the desktop program (PySide6)
    python main.py --headless            solve the default case without a window, print the headline results
    python main.py --headless --case F   solve any case file (same format as data/default_case.json)
    python main.py --all [--out DIR]     full run: base case, alternatives, validation, dynamics, sensitivity, Monte Carlo,
                                         results.json, stream_table.csv, results.xlsx and all figures (about 8-10 min)
    python main.py --all --quick         as --all without the sensitivity study (about 30 s)
Works the same on Windows, Linux and macOS (pure Python + NumPy/SciPy/Matplotlib)."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def _arg(args, key, default=None):
    return args[args.index(key) + 1] if key in args and args.index(key) + 1 < len(args) else default


def headless(args):
    from gmeoh.input_validation import load_case, InputError
    from gmeoh.model import run_case
    path = _arg(args, "--case")
    case = load_case(path) if path else load_case()
    print("ENERGY-008 green methanol - solving %s ..." % (path or "the default case"))
    try:
        r = run_case(case, dynamics=False)
    except InputError as e:
        print("  CASE REJECTED: %s" % e)
        return 2
    if r["status"] != "OK":
        print("  INFEASIBLE: %s" % r["reason"])
        return 1
    k, o, S = r["kpi"], r["opex"], r["eb"]["streams"]
    print("  methanol product            = %10.3f t/d (%.4f wt%% methanol)" % (k["production_t_d"], 100 * k["purity_wt"]))
    print("  CO2 / H2 use                = %10.5f / %.5f t/t" % (k["CO2_t_t"], k["H2_t_t"]))
    print("  per-pass / overall CO2 conv = %10.5f / %.5f" % (k["per_pass_CO2"], k["carbon_eff"]))
    print("  recycle ratio               = %10.4f" % k["recycle_ratio"])
    print("  reactor duty to steam       = %10.2f kW" % (-r["eb"]["Q_R"] / 1e3))
    print("  electricity total / process = %10.4f MWh/t / %.2f kWh/t" % (k["el_total_MWh_t"], k["el_process_kWh_t"]))
    print("  net steam                   = %10.4f t/t (import %.4f t/t)" % (k["steam_net_t_t"], k["steam_import_t_t"]))
    print("  PtM LHV / exergy efficiency = %10.5f / %.5f" % (k["eta_PtM_LHV"], k["eta_ex"]))
    print("  CAPEX / LCOM                = %.1f M INR / %.3f INR/kg (%.0f USD/t)" % (r["capex"]["total"] / 1e6, o["LCOM_INR_kg"], o["LCOM_USD_t"]))
    print("  mass / energy closure       = %.1e %% / %.1e" % (r["plant"]["eps_p"], r["plant"]["E_rel"]))
    for n, cv in r["mb"]["convergence"].items():
        print("  %-27s = %s, converged %s, %d iterations, residual %.1e" % (n, cv["method"], cv["converged"], cv["iterations"], cv["residual"]))
    for w in r["warnings"]:
        print("  warning:", w)
    out = _arg(args, "--out", os.path.join(ROOT, "results"))
    os.makedirs(out, exist_ok=True)
    from gmeoh.report_data import js
    with open(os.path.join(out, "headless_case.json"), "w", encoding="utf-8") as fh:
        json.dump(js({"kpi": k, "lcom": o["LCOM_INR_kg"], "warnings": r["warnings"]}), fh, indent=1)
    print("  written: %s" % os.path.join(out, "headless_case.json"))
    return 0


def full(args):
    from gmeoh.report_data import write_all
    write_all(_arg(args, "--out", os.path.join(ROOT, "results")), quick="--quick" in args)
    return 0


def main():
    args = sys.argv[1:]
    if "--all" in args:
        return full(args)
    if "--headless" in args or "--cli" in args:
        return headless(args)
    try:
        from gui.main_window import run_gui
    except Exception as e:
        print("The window cannot start (%s). Running the command-line version instead." % e)
        return headless(args)
    return run_gui()


if __name__ == "__main__":
    sys.exit(main())
