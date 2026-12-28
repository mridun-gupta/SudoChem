"""P25: CoolProp coverage check for the ENERGY-025 media (run, do not assume). Writes a log to 06_tests/logs/."""
import datetime as dt, sys, importlib.metadata as md
from pathlib import Path
import CoolProp
from CoolProp.CoolProp import PropsSI, get_global_param_string
ROOT = Path(__file__).resolve().parents[2]
out = []
def p(*a): out.append(" ".join(str(x) for x in a))
p("CoolProp", CoolProp.__version__, "| Python", sys.version.split()[0], "|", dt.datetime.now().isoformat(timespec="seconds"))
inc = get_global_param_string("incompressible_list_pure").split(",")
p("INCOMP pure fluids:", len(inc), "| T66 listed:", "T66" in inc)
for nm in ("Quartzite", "Concrete", "Sand", "Basalt", "Granite", "SolarSalt", "HITEC"):
    p("  %-10s listed in incompressible_list_pure: %s" % (nm, nm in inc))
# T66 range and values
for k in ("Tmin", "Tmax"):
    try: p("T66", k, "= %.2f K" % PropsSI(k, "T", 400, "P", 101325, "INCOMP::T66"))
    except Exception as e: p("T66", k, "ERROR", str(e)[:120])
for T_C, q in ((160, "D"), (300, "C"), (60, "V"), (160, "V"), (300, "L")):
    try: p("T66 %s(%d °C, 1 atm) = %.6g" % (q, T_C, PropsSI(q, "T", T_C + 273.15, "P", 101325, "INCOMP::T66")))
    except Exception as e: p("T66", q, T_C, "ERROR", str(e)[:120])
try: p("T66 p_sat(300 °C) = %.6g Pa" % PropsSI("P", "T", 573.15, "Q", 0, "INCOMP::T66"))
except Exception as e: p("T66 p_sat(300 °C) ERROR:", str(e)[:150])
for nm in ("INCOMP::Quartzite", "INCOMP::Concrete"):
    try: p(nm, "rho(400 K) =", PropsSI("D", "T", 400, "P", 101325, nm))
    except Exception as e: p(nm, "-> ERROR (not available):", str(e).splitlines()[0][:110])
for fl in ("HEOS::Water", "IF97::Water", "HEOS::Nitrogen", "Air"):
    try: p("%-15s rho(T=423.15 K, p=23.2 bar) = %.6g kg/m3" % (fl, PropsSI("D", "T", 423.15, "P", 23.2e5, fl)))
    except Exception as e: p(fl, "ERROR", str(e)[:120])
p("Licences (installed package metadata):")
for pkg in ("numpy", "scipy", "pandas", "matplotlib", "CoolProp"):
    try:
        m = md.metadata(pkg); lic = m.get("License-Expression") or m.get("License") or ""
        cls = [c for c in (m.get_all("Classifier") or []) if c.startswith("License")]
        p("  %-10s %-8s %s %s" % (pkg, md.version(pkg), lic.splitlines()[0][:60] if lic else "-", "; ".join(cls)[:90]))
    except Exception as e: p("  ", pkg, "not installed:", e)
log = ROOT / "06_tests" / "logs" / ("P25_coolprop_coverage_%s.log" % dt.datetime.now().strftime("%Y%m%d_%H%M%S"))
log.write_text("\n".join(out) + "\n"); print("\n".join(out)); print("log:", log.relative_to(ROOT))
