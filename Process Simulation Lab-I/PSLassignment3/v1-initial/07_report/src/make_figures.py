#!/usr/bin/env python3
"""ENERGY-025 report figures (P24 Rev B). Drawings from 04_drawings (Graphviz, Mermaid) and result charts read
directly from engine output CSVs of the P23b runs, the P20 sensitivity run, the P23b M-1 re-run and 06_tests/validation.
Every chart states its source file in figure_sources.csv. Run: python3 07_report/src/make_figures.py"""
import csv, os, subprocess, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.dirname(__file__) + "/../..")
F = os.path.join(ROOT, "07_report", "figures"); os.makedirs(F, exist_ok=True)
DRW = os.path.join(ROOT, "04_drawings"); OUT = os.path.join(ROOT, "05_matlab", "outputs")
RUN = {"A": "20261125_122622_A_379e86d7", "B": "20261125_122808_B_ac4a08d5", "D": "20261125_124447_D_71d347d0"}
SENS = "20261125_054758_sensitivity"
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 170, "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6})
# Categorical palette (fixed order; validated earlier in the session for adjacent-pair CVD separation)
C = {"Base": "#2a6fb0", "Alt-1": "#d07a1c", "Alt-2": "#3f8f52", "ink": "#333333", "muted": "#8a8a8a"}
SRC = []


def save(fig, name, src):
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=170); plt.close(fig); SRC.append((name, src))


# ---------------------------------------------------------------- drawings
for n in ("PFD_Base", "PID_Sketch_Base"):
    subprocess.run(["dot", "-Tpng", "-Gdpi=160", os.path.join(DRW, n + ".dot"), "-o", os.path.join(F, n + ".png")], check=True)
    SRC.append((n + ".png", f"04_drawings/{n}.dot"))
    from PIL import Image                     # rotated copy so the long axis runs along the page height
    Image.open(os.path.join(F, n + ".png")).rotate(90, expand=True).save(os.path.join(F, n + "_rot.png"))
    SRC.append((n + "_rot.png", f"04_drawings/{n}.dot (rotated 90°)"))
pp = os.path.join(ROOT, "07_report", "src", "pp.json")
for n in ("Process_Flowchart", "Solver_Flowchart", "Automation_State_Diagram"):
    subprocess.run(["mmdc", "-p", pp, "-i", os.path.join(DRW, n + ".mmd"), "-o", os.path.join(F, n + ".png"),
                    "-w", "1800", "-b", "white", "-s", "2"], check=True, capture_output=True, cwd="/tmp")
    SRC.append((n + ".png", f"04_drawings/{n}.mmd"))


def units_row_skip(path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows[1:]  # every engine CSV has a units row after the header


# ---------------------------------------------------------------- P-201 system curve (engine plotdata, Case A)
p = os.path.join(OUT, RUN["A"], "plotdata", "fig_syscurve_P201.csv"); r = units_row_skip(p)
pt = units_row_skip(os.path.join(OUT, RUN["A"], "plotdata", "fig_syscurve_P201_points.csv"))
fig, ax = plt.subplots(figsize=(6.3, 3.5))
m = [float(x["mdot"]) for x in r]
ax.plot(m, [float(x["dp_system"]) / 1e3 for x in r], color=C["Base"], lw=2, label="Total system Δp")
ax.plot(m, [float(x["dp_dynamic"]) / 1e3 for x in r], color=C["Alt-1"], lw=1.3, ls="--", label="Dynamic part (friction, fittings, E-201, strainer)")
ax.plot(m, [float(x["dp_static"]) / 1e3 for x in r], color=C["muted"], lw=1.2, ls=":", label="Static (thermosiphon) part")
for x in pt:
    ax.scatter(float(x["mdot"]), float(x["dp"]) / 1e3, color=C["ink"], s=18, zorder=5)
    ax.annotate(x["point"], (float(x["mdot"]), float(x["dp"]) / 1e3), textcoords="offset points", xytext=((-38, 2) if x["point"] == "rated" else (5, -10)), fontsize=7.5, color=C["ink"])
ax.set(xlabel="Storage-side mass flow ṁ (kg/s)", ylabel="Pump differential Δp (kPa)")
ax.legend(frameon=False, fontsize=7.5, loc="upper left")
save(fig, "fig_system_curve.png", f"05_matlab/outputs/{RUN['A']}/plotdata/fig_syscurve_P201*.csv")

# ---------------------------------------------------------------- insulation study (P20 OAT S-04)
fig, ax = plt.subplots(1, 2, figsize=(6.6, 3.0))
for case, lab in (("A", "Base"), ("B", "Alt-1"), ("D", "Alt-2")):
    r = units_row_skip(os.path.join(OUT, SENS, "plotdata", f"fig_oat_S-04_{case}_t_ins.csv"))
    t = [float(x["t_ins"]) * 1e3 for x in r]
    ax[0].plot(t, [100 * float(x["f_loss"]) for x in r], color=C[lab], lw=1.6, label=lab)
    ax[1].plot(t, [float(x["Ts_pp"]) - 273.15 for x in r], color=C[lab], lw=1.6, label=lab)
ax[0].axhline(2.0, color=C["ink"], lw=0.9); ax[0].text(330, 2.25, "CON-10: 2 %/day", fontsize=7)
ax[1].axhline(60.0, color=C["ink"], lw=0.9); ax[1].text(330, 62, "CON-09: 60 °C", fontsize=7)
ax[0].set(xlabel="Insulation thickness (mm)", ylabel="Daily standing loss (% of E_nom)", ylim=(0, 6))
ax[1].set(xlabel="Insulation thickness (mm)", ylabel="Outer surface T, 49 °C calm (°C)")
ax[0].legend(frameon=False, fontsize=7.5)
save(fig, "fig_insulation.png", f"05_matlab/outputs/{SENS}/plotdata/fig_oat_S-04_[ABD]_t_ins.csv")

# ---------------------------------------------------------------- cool-down (engine, Case A)
fig, ax = plt.subplots(figsize=(6.3, 3.0))
for f, lab, ls in (("fig_cooldown_min.csv", "ambient 2 °C", "-"), ("fig_cooldown_mean.csv", "ambient 27 °C", "--")):
    r = units_row_skip(os.path.join(OUT, RUN["A"], "plotdata", f))
    ax.plot([float(x["t"]) / 86400 for x in r], [float(x["T_storage"]) - 273.15 for x in r], color=C["Base"], ls=ls, lw=1.6, label=lab)
ax.set(xlabel="Time after isolation (days)", ylabel="Lumped store temperature (°C)")
ax.legend(frameon=False, fontsize=7.5)
save(fig, "fig_cooldown.png", f"05_matlab/outputs/{RUN['A']}/plotdata/fig_cooldown_*.csv")

# ---------------------------------------------------------------- exergy destruction by source, three cases
lab = {"tank_loss": "Vessel heat loss", "tank_internal": "Internal mixing", "line_loss": "Line heat loss", "friction_pump": "Friction + pumping",
       "drive": "Motor/VFD", "hxd": "E-201 heat transfer", "vent_throttle": "Vent / throttling", "charge_hx": "Charge register", "bed": "Bed / register",
       "internal_hx": "Internal solid–oil transfer"}
data = {}
for case, name in (("A", "Base"), ("B", "Alt-1"), ("D", "Alt-2")):
    rr = units_row_skip(os.path.join(OUT, RUN[case], "tables", "exergy_by_source.csv"))
    data[name] = {x["source"]: float(x["X_destroyed"]) * 1e3 for x in rr if x["source"] not in ("TOTAL (Gouy-Stodola)", "eta_ex_KPI")}
srcs = []
for d in data.values():
    for k in d:
        if k not in srcs: srcs.append(k)
srcs.sort(key=lambda k: -max(d.get(k, 0) for d in data.values()))
fig, ax = plt.subplots(figsize=(6.6, 3.4))
y = np.arange(len(srcs)); h = 0.26
for i, name in enumerate(("Base", "Alt-1", "Alt-2")):
    ax.barh(y + (i - 1) * h, [data[name].get(k, 0) for k in srcs], height=h - 0.03, color=C[name], label=name)
ax.set_yticks(y); ax.set_yticklabels([lab.get(k, k) for k in srcs]); ax.invert_yaxis()
ax.set(xlabel="Exergy destroyed per daily cycle (kWh)"); ax.legend(frameon=False, fontsize=7.5, loc="lower right")
save(fig, "fig_exergy.png", "05_matlab/outputs/<P23b runs A,B,D>/tables/exergy_by_source.csv")

# ---------------------------------------------------------------- Sandia heat-loss validation
r = list(csv.DictReader(open(os.path.join(ROOT, "06_tests", "validation", "p23_sandia_engine.csv"))))
fig, ax = plt.subplots(figsize=(6.3, 3.0))
labels = ["Measured\n(SRC-06)", "Authors'\nprediction"] + [f"Engine\nk ×{float(x['k_multiplier']):.2f}" for x in r]
vals = [20.0, 12.0] + [float(x["Q_total_with_floor_W"]) / 1e3 for x in r]
cols = [C["ink"], C["muted"]] + [C["Base"]] * len(r)
ax.bar(labels, vals, color=cols, width=0.6)
for i, v in enumerate(vals): ax.text(i, v + 0.4, f"{v:.1f}", ha="center", fontsize=7.5)
ax.set(ylabel="Tank heat loss (kW)", ylim=(0, 23))
save(fig, "fig_sandia_validation.png", "06_tests/validation/p23_sandia_engine.csv; SRC-06 (20 kW measured, 12 kW predicted)")

# ---------------------------------------------------------------- loss uncertainty (independent P23 LHS samples)
r = list(csv.DictReader(open(os.path.join(ROOT, "06_tests", "independent", "p23_uq_samples.csv"))))
lm = np.array([float(x["loss_pct_day_model"]) for x in r]); lu = np.array([float(x["loss_pct_day_with_U30"]) for x in r])
fig, ax = plt.subplots(figsize=(6.3, 3.1))
bins = np.linspace(1, 10, 46)
ax.hist(lm, bins=bins, color=C["Base"], alpha=0.85, label="Model only")
ax.hist(lu, bins=bins, color=C["Alt-1"], alpha=0.55, label="× U-30 multiplier (1–3)")
ax.axvspan(4.07, 6.78, color=C["muted"], alpha=0.18, label="Deterministic × Sandia-implied 2.1–3.5")
ax.axvline(2.0, color=C["ink"], lw=1); ax.text(2.08, ax.get_ylim()[1] * 0.92, "DBP-24 limit", fontsize=7)
ax.set(xlabel="Base daily standing loss (% of E_nom per day)", ylabel="Samples (N = 1000)")
ax.legend(frameon=False, fontsize=7.5)
save(fig, "fig_loss_uncertainty.png", "06_tests/independent/p23_uq_samples.csv; 06_tests/validation/p23b_loss_multiplier_variant.log")

# ---------------------------------------------------------------- LCOH: deterministic and M-1 bands
M = {(x["case"], x["KPI"]): x for x in csv.DictReader(open(os.path.join(ROOT, "06_tests", "validation", "p23b_M1_summary.csv")))}
K = {c: {x["kpi"]: float(x["value"]) for x in units_row_skip(os.path.join(OUT, RUN[c], "tables", "kpi.csv"))} for c in RUN}
fig, ax = plt.subplots(figsize=(6.3, 3.1))
for i, (c, name) in enumerate((("A", "Base"), ("B", "Alt-1"), ("D", "Alt-2"))):
    q = M[(c, "LCOH_T")]
    ax.plot([i, i], [float(q["P5"]), float(q["P95"])], color=C[name], lw=9, alpha=0.35, solid_capstyle="butt")
    ax.scatter(i, float(q["P50"]), color=C[name], marker="_", s=420, linewidths=2.2)
    ax.scatter(i - 0.16, K[c]["LCOH_towler"], color=C["ink"], marker="o", s=18)
    ax.scatter(i + 0.16, K[c]["LCOH_LFcal"], color=C["ink"], marker="s", s=18)
ax.set_xticks(range(3)); ax.set_xticklabels(["Base", "Alt-1", "Alt-2"]); ax.set_xlim(-0.6, 2.6)
ax.set(ylabel="LCOH, storage adder (INR/kWh_th)")
ax.scatter([], [], color=C["ink"], marker="o", s=18, label="Deterministic, LF 1.02")
ax.scatter([], [], color=C["ink"], marker="s", s=18, label="Deterministic, LF 0.30")
ax.plot([], [], color=C["muted"], lw=7, alpha=0.5, label="M-1 P5–P95 (bar), P50 (tick)")
ax.legend(frameon=False, fontsize=7.5, loc="upper right")
save(fig, "fig_lcoh.png", "06_tests/validation/p23b_M1_summary.csv; 05_matlab/outputs/<P23b runs>/tables/kpi.csv")

# ---------------------------------------------------------------- tornado, Base LCOH (P20 OAT)
r = [x for x in units_row_skip(os.path.join(OUT, SENS, "tables", "tornado_all.csv")) if x["case"] == "A"]
base = float(r[0]["LCOH_base"])
items = sorted(r, key=lambda x: float(x["LCOH_max"]) - float(x["LCOH_min"]))[-12:]
fig, ax = plt.subplots(figsize=(6.3, 3.6))
for i, x in enumerate(items):
    lo, hi = float(x["LCOH_min"]), float(x["LCOH_max"])
    ax.barh(i, hi - lo, left=lo, color=C["Base"], height=0.6)
    ax.text(hi + 0.08, i, f"{x['param']} [{x['study']}]", va="center", fontsize=7)
ax.axvline(base, color=C["ink"], lw=1)
ax.set_yticks([]); ax.set(xlabel="Base LCOH over the swept range (INR/kWh_th)", xlim=(min(float(x['LCOH_min']) for x in items) - 0.3, 16.5))
save(fig, "fig_tornado_base.png", f"05_matlab/outputs/{SENS}/tables/tornado_all.csv")

with open(os.path.join(F, "figure_sources.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["figure_file", "source"]); w.writerows(SRC)
print("figures:", len(SRC))
