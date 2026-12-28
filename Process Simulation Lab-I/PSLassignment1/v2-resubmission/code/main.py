"""CPS-22 NRTL-SRK High-Pressure Separator - entry point.

    python main.py                       start the desktop program (PySide6)
    python main.py --headless            solve the default case without a window, print the headline results
    python main.py --headless --case F   solve any case file (same format as data/default_case.json)
    python main.py --all [--out DIR]     full run: base case, validation, sensitivity, hand-vs-software,
                                         results.json, stream_table.csv, results.xlsx and all figures (about 2-3 min)
Works the same on Windows, Linux and macOS (pure Python + NumPy/SciPy/Matplotlib; no compiled code of its own)."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def _arg(args, key, default=None):
    return args[args.index(key) + 1] if key in args and args.index(key) + 1 < len(args) else default


def headless(args):
    from hpsep.process import run_case, load_case, summary, InputError
    from hpsep.equilibrium import EquilibriumError
    path = _arg(args, "--case")
    case = load_case(path) if path else load_case()
    print("CPS-22 NRTL-SRK high-pressure separator - solving %s ..." % (path or "the default case"))
    try:
        r = run_case(case)
    except (InputError, EquilibriumError, ValueError) as e:
        print("  CASE REJECTED: %s" % e)
        return 2
    s = summary(r)
    print("  model                      = %s" % r["model_name"])
    print("  flash T, P                 = %10.3f C, %.3f bar(a)" % (s["T_flash_C"], r["flash"]["P"] / 1e5))
    print("  vapour fraction beta       = %10.5f" % s["beta"])
    print("  ethanol y / x              = %10.5f / %.5f" % (s["y_EtOH"], s["x_EtOH"]))
    print("  ethanol recovery to vapour = %10.5f" % s["rec_EtOH"])
    print("  E-101 heater duty          = %10.2f kW (steam %.3f t/h)" % (s["Q_E101_kW"], s["steam_t_h"]))
    print("  E-102 condenser duty       = %10.2f kW" % s["Q_E102_kW"])
    print("  P-101 electric power       = %10.3f kW" % s["W_pump_kW"])
    print("  V-101 D x H                = %10.2f m x %.2f m" % (s["D_V101_m"], s["H_V101_m"]))
    print("  CAPEX / OPEX / TAC         = %.2f M INR / %.2f M INR/y / %.2f M INR/y" % (s["capex_MINR"], s["opex_MINR_y"], s["TAC_MINR_y"]))
    b = r["balances"]
    print("  closure mass / energy      = %.2e / %.2e" % (abs(b["mass_closure"]), abs(b["energy_closure_overall"])))
    print("  fugacity residual          = %.2e" % b["fugacity_residual"])
    for cv in r["convergence"]:
        print("  %-26s = converged %s, %d iterations, residual %.1e" % (cv["solve"][:26], cv["converged"], cv["iterations"], cv["residual"]))
    for w in r["warnings"]:
        print("  warning:", w)
    out = _arg(args, "--out", os.path.join(ROOT, "results"))
    os.makedirs(out, exist_ok=True)
    from hpsep.report_data import jsonable
    with open(os.path.join(out, "headless_case.json"), "w", encoding="utf-8") as fh:
        json.dump(jsonable({"summary": s, "streams": r["streams"], "warnings": r["warnings"]}), fh, indent=1)
    print("  written: %s" % os.path.join(out, "headless_case.json"))
    return 0 if r["status"].startswith("OK") else 1


def full(args):
    from hpsep.report_data import write_all
    write_all(_arg(args, "--out"))
    return 0


def main():
    args = sys.argv[1:]
    if "--all" in args:
        return full(args)
    if "--headless" in args or "--cli" in args:
        return headless(args)
    try:
        from gui.main_window import run_gui
    except Exception as e:  # Qt missing or cannot load: fall back to the command line
        print("The window cannot start (%s). Running the command-line version instead." % e)
        return headless(args)
    return run_gui()


if __name__ == "__main__":
    sys.exit(main())
