"""ENERGY-025 CSP thermal storage: storage vessel and pressure drop - entry point.

    python main.py                       start the desktop program (PySide6)
    python main.py --headless            solve the default case without a window, print the headline results
    python main.py --headless --case F   solve any case file (same format as data/default_case.json)
    python main.py --all [--out DIR]     full run: base case, alternatives, validation, dynamics, sensitivity, Monte Carlo,
                                         results.json, stream_table.csv, results.xlsx and all figures (a few minutes)
    python main.py --all --quick         as --all without the sensitivity study (about 30-40 s)
Works the same on Windows, Linux and macOS (pure Python + NumPy/SciPy/Matplotlib)."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def _arg(args, key, default=None):
    return args[args.index(key) + 1] if key in args and args.index(key) + 1 < len(args) else default


def headless(args):
    from cspstore.input_validation import load_case, InputError
    from cspstore.model import run_case
    path = _arg(args, "--case")
    try:
        case = load_case(path) if path else load_case()
    except (InputError, OSError, ValueError) as e:
        print("  CASE REJECTED: %s" % e)
        return 2
    print("ENERGY-025 CSP thermal storage - solving %s ..." % (path or "the default case"))
    r = run_case(case, dynamics=False)
    if r["status"] != "OK":
        print("  INFEASIBLE: %s" % r["reason"])
        return 1
    k, sz = r["kpi"], r["sz"]
    print("  usable storage               = %10.1f MWh_th (%.0f t salt usable, %.0f t total)" % (k["E_use_MWh"], k["M_use_t"], k["M_salt_t"]))
    for w, tk in sz["tanks"].items():
        print("  %-11s tank             = D %.2f m, shell %.2f m, bottom course %.1f mm, %.0f kPa bearing"
              % (w, tk["D"], tk["H_shell"], tk["t_shell_max"], tk["p_bearing"] / 1e3))
    print("  receiver / steam generator   = %10.2f / %.2f MWh/d (unmet %.2f, curtailed %.1f)"
          % (k["E_rec_MWh"], k["E_sgs_MWh"], k["E_unmet_MWh"], k["E_curt_MWh"]))
    print("  tank / line losses           = %10.3f / %.3f MWh/d (%.3f %% of capacity per day)"
          % (k["loss_tanks_MWh"], k["loss_pipes_MWh"], k["loss_pct_day"]))
    print("  P-101 / P-201 electric       = %10.1f / %.1f kW (heads %.1f / %.1f m)" % (k["P101_kW"], k["P201_kW"], k["H101_m"], k["H201_m"]))
    print("  PV-102 pressure drop         = %10.2f bar (%.0f kW dissipated)" % (k["dp_pv_bar"], k["W_pv_kW"]))
    print("  thermal / exergy efficiency  = %10.5f / %.5f" % (k["eta_th"], k["eta_ex"]))
    print("  parasitic electricity        = %10.3f kWh per MWh_th delivered" % k["parasitic_kWh_per_MWh"])
    print("  CAPEX / OPEX / LCOS          = %.1f M INR / %.2f M INR/y / %.4f INR/kWh_th" % (k["capex_MINR"], k["opex_MINR"], k["lcos"]))
    print("  closures mass / energy / ex  = %.1e / %.1e / %.1e" % (k["closure_mass"], k["closure_energy"], k["closure_exergy"]))
    cv = r["day"]["conv"]
    print("  design-day cycle             = %s, converged %s, %d iterations, residual %.1e" % (cv["method"], cv["converged"], cv["iterations"], cv["residual"]))
    for w in r["warnings"]:
        print("  warning:", w)
    out = _arg(args, "--out", os.path.join(ROOT, "results"))
    os.makedirs(out, exist_ok=True)
    from cspstore.report_data import js
    with open(os.path.join(out, "headless_case.json"), "w", encoding="utf-8") as fh:
        json.dump(js({"kpi": k, "warnings": r["warnings"]}), fh, indent=1)
    print("  written: %s" % os.path.join(out, "headless_case.json"))
    return 0


def full(args):
    from cspstore.report_data import write_all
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
