"""pre_run.py - check every prerequisite of the ENERGY-025 CSP thermal storage program, install what is missing, test, then start it.

Usage (from the project folder; Windows users can double-click run_windows.bat, macOS/Linux: sh run_mac_linux.sh):
    python pre_run.py              check -> install -> self-test -> start the program
    python pre_run.py --check-only report what is present or missing; change nothing
    python pre_run.py --no-venv    install into the current Python instead of a private .venv folder
    python pre_run.py --skip-tests do not run the self-tests before starting
    python pre_run.py --cli        run the default case without a window (servers, no display)
    python pre_run.py --headless   same as --cli (checks, installs, tests, then one command-line run)
What it does:
  1. Python version (3.9 or newer) and pip.
  2. Project folder structure (every required file is present).
  3. A private virtual environment in .venv (default), so nothing on the system is changed.
  4. Every package in requirements.txt: checks the installed version and installs or upgrades only what is missing.
     REQUIRED packages must install; OPTIONAL ones (CoolProp: independent validation reference) may fail without stopping.
  5. Qt can start (on Linux it reports missing system libraries and falls back to --cli).
  6. Self-tests: the pytest suite and the hand-calculation check (6 significant figures).
  7. Starts main.py with the right interpreter.
Everything is written to logs/pre_run_log.txt."""
import json, os, platform, subprocess, sys, time, venv

ROOT = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[1:]
VENV = os.path.join(ROOT, ".venv")
LOG = os.path.join(ROOT, "logs", "pre_run_log.txt")
REQUIRED = ["main.py", "requirements.txt", "cspstore/__init__.py", "cspstore/input_validation.py", "cspstore/property_models.py",
            "cspstore/hydraulics.py", "cspstore/material_balance.py", "cspstore/energy_balance.py", "cspstore/entropy_exergy.py",
            "cspstore/equipment_sizing.py", "cspstore/utilities_model.py", "cspstore/economics.py", "cspstore/control_logic.py",
            "cspstore/sensitivity_optimisation.py", "cspstore/validation_checks.py", "cspstore/reporting_plots.py",
            "cspstore/report_data.py", "cspstore/model.py", "cspstore/thermocline.py", "gui/main_window.py", "gui/widgets.py", "gui/figure_fit.py",
            "gui/style.qss", "data/property_database.json", "data/default_case.json", "tests/test_engine.py",
            "verification/manual_calculation.py", "verification/manual_vs_software.py"]
MIN_PY = (3, 9)
os.makedirs(os.path.dirname(LOG), exist_ok=True)
_log = open(LOG, "a", encoding="utf-8")


def say(msg, kind="  "):
    line = "%s %s" % (kind, msg); print(line, flush=True)
    _log.write(time.strftime("%Y-%m-%d %H:%M:%S ") + line + "\n"); _log.flush()


def head(n, t):
    say("-" * 72, ""); say("[%d/7] %s" % (n, t), "")


def run(cmd, **kw):
    say("$ " + " ".join(cmd), "  ")
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def venv_python():
    return os.path.join(VENV, "Scripts", "python.exe") if os.name == "nt" else os.path.join(VENV, "bin", "python")


def parse_reqs():
    out = []
    for raw in open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8"):
        optional = "optional" in raw.lower() and not raw.strip().startswith("#")
        line = raw.split("#")[0].strip()
        if not line:
            continue
        name, _, ver = line.partition(">=")
        out.append((name.strip(), ver.strip(), optional))
    return out


CHECK = r'''
import importlib.metadata as md, json, sys
res = {}
for name, need in json.loads(sys.argv[1]):
    try:
        v = md.version(name)
        def t(s): return tuple(int(x) for x in ''.join(c if c.isdigit() or c == '.' else ' ' for c in s).split()[0].split('.')[:3])
        res[name] = [v, (not need) or t(v) >= t(need)]
    except md.PackageNotFoundError:
        res[name] = [None, False]
print(json.dumps(res))
'''


def check_packages(py, reqs):
    r = subprocess.run([py, "-c", CHECK, json.dumps([(n, v) for n, v, _ in reqs])], capture_output=True, text=True)
    if r.returncode != 0:
        say("could not query packages: " + r.stderr.strip(), "!!"); return {}
    return json.loads(r.stdout)


def main():
    t0 = time.time(); check_only = "--check-only" in ARGS; cli = "--cli" in ARGS or "--headless" in ARGS
    say("=" * 72, ""); say("ENERGY-025 CSP Thermal Storage - pre-run check (%s)" % time.strftime("%d %b %Y %H:%M"), "")
    say("Project folder: %s" % ROOT, "")
    # 1 python
    head(1, "Python and pip")
    v = sys.version_info
    say("Python %d.%d.%d on %s %s (%s)" % (v.major, v.minor, v.micro, platform.system(), platform.release(), platform.machine()))
    if v[:2] < MIN_PY:
        say("Python %d.%d or newer is required. Install it from https://www.python.org/downloads/ and run this file again." % MIN_PY, "!!")
        return 2
    say("Python version OK", "OK")
    r = run([sys.executable, "-m", "pip", "--version"])
    if r.returncode != 0:
        say("pip missing: trying ensurepip", ".."); run([sys.executable, "-m", "ensurepip", "--upgrade"])
    else:
        say(r.stdout.strip(), "OK")
    # 2 files
    head(2, "Project folder structure")
    missing = [f for f in REQUIRED if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        for f in missing: say("missing: " + f, "!!")
        say("The folder is incomplete. Unzip the whole package again, keeping its folders.", "!!"); return 3
    say("%d required files present" % len(REQUIRED), "OK")
    for d in ("results", "logs"): os.makedirs(os.path.join(ROOT, d), exist_ok=True)
    # 3 environment
    head(3, "Python environment")
    if "--no-venv" in ARGS:
        py = sys.executable; say("Using the current Python (no private environment): %s" % py)
    else:
        py = venv_python()
        if os.path.exists(py):
            say("Private environment found: %s" % VENV, "OK")
        elif check_only:
            say("Private environment .venv not created yet (will be created on a normal run)", ".."); py = sys.executable
        else:
            say("Creating private environment in .venv (one time, about 10 s) ...", "..")
            try:
                venv.EnvBuilder(with_pip=True, clear=False).create(VENV)
            except Exception as e:
                say("Could not create .venv (%s). Falling back to the current Python." % e, "!!"); py = sys.executable
            else:
                say("Created %s" % VENV, "OK")
    # 4 packages
    head(4, "Required packages")
    reqs = parse_reqs(); st = check_packages(py, reqs); need, opt = [], []
    for name, ver_req, optional in reqs:
        ver, ok = st.get(name, [None, False])
        tag = "OK" if ok else (".." if optional else "!!")
        say("%-10s %-9s required >= %-6s installed: %-10s %s" % (name, "(optional)" if optional else "", ver_req or "-", ver or "none",
                                                               "OK" if ok else "MISSING"), tag)
        if not ok:
            (opt if optional else need).append("%s>=%s" % (name, ver_req) if ver_req else name)
    if (need or opt) and check_only:
        say("Missing: %s (run without --check-only to install)" % ", ".join(need + opt), "!!")
    else:
        if need:
            say("Installing required: %s (needs internet; PySide6 is about 100 MB, first time only) ..." % ", ".join(need), "..")
            run([py, "-m", "pip", "install", "--upgrade", "pip"])
            r = run([py, "-m", "pip", "install"] + need)
            if r.returncode != 0:
                say(r.stdout[-1500:] + r.stderr[-1500:], "  ")
                say("Installation failed. Check the internet connection or proxy, then run this file again.", "!!"); return 4
        for pkg in opt:
            say("Installing optional package: %s ..." % pkg, "..")
            r = run([py, "-m", "pip", "install", pkg])
            say("%s %s" % (pkg, "installed" if r.returncode == 0 else "could not be installed; the program runs without it (the CoolProp validation checks are skipped)"),
                "OK" if r.returncode == 0 else "..")
        if need or opt:
            st = check_packages(py, reqs)
            bad = [n for n, _, o in reqs if not o and not st.get(n, [None, False])[1]]
            if bad:
                say("Still missing after install: %s" % ", ".join(bad), "!!"); return 4
            say("All required packages installed", "OK")
    # 5 Qt
    head(5, "Graphical toolkit (Qt)")
    if cli:
        say("Skipped (--cli)")
    else:
        r = run([py, "-c", "from PySide6.QtWidgets import QApplication; import PySide6; print(PySide6.__version__)"])
        if r.returncode == 0:
            say("PySide6 %s imports correctly" % r.stdout.strip(), "OK")
        else:
            say("PySide6 cannot load: %s" % r.stderr.strip()[-400:], "!!")
            if platform.system() == "Linux":
                say("On Linux install the Qt system libraries, e.g.: sudo apt install libxcb-cursor0 libxkbcommon-x11-0 libegl1 libgl1", "..")
            say("Falling back to the command-line run (no window).", ".."); cli = True
    # 6 tests
    head(6, "Self-tests")
    if "--skip-tests" in ARGS or check_only:
        say("Skipped")
    else:
        r = run([py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=ROOT)
        tail = (r.stdout or r.stderr).strip().splitlines()
        say("Unit tests: %s" % (tail[-1] if tail else "?"), "OK" if r.returncode == 0 else "!!")
        if not os.path.exists(os.path.join(ROOT, "results", "results.json")):
            say("results/results.json not found: running the quick full case first (about 30 s) ...", "..")
            run([py, "main.py", "--all", "--quick"], cwd=ROOT)
        run([py, os.path.join("verification", "manual_calculation.py")], cwd=ROOT)
        r2 = run([py, os.path.join("verification", "manual_vs_software.py")], cwd=ROOT)
        lines = r2.stdout.strip().splitlines()
        say("Hand calculation vs software: %s" % (lines[-1] if lines else r2.stderr[-300:]), "OK" if r2.returncode == 0 else "!!")
        if r.returncode != 0 or r2.returncode != 0:
            say("Self-tests failed: see logs/pre_run_log.txt. The program will still start.", "!!")
    # 7 start
    head(7, "Start")
    say("Checks finished in %.1f s" % (time.time() - t0), "OK")
    if check_only:
        say("Check only: nothing started."); return 0
    cmd = [py, os.path.join(ROOT, "main.py")] + (["--headless"] if cli else [])
    say("Starting: %s" % " ".join(cmd), ">>"); _log.close()
    return subprocess.call(cmd, cwd=ROOT)


if __name__ == "__main__":
    sys.exit(main())
