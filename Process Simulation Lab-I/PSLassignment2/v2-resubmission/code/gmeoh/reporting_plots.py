"""Figures (statement Section 20 module reporting_plots). Every figure is a function of results.json (plain JSON types) returning a
matplotlib Figure (Figure API, no pyplot), shared by the GUI and the report."""
import os

import numpy as np
import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle, Polygon

mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "Liberation Serif", "Nimbus Roman", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 11, "axes.labelsize": 12, "axes.titlesize": 12, "legend.fontsize": 10,
    "xtick.labelsize": 10.5, "ytick.labelsize": 10.5, "axes.unicode_minus": True, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#E3E6EA", "grid.linewidth": 0.8,
    "axes.edgecolor": "#5A6470", "savefig.dpi": 200, "lines.linewidth": 2.0,
})
NAVY, GREY, HOT, COLD, GREEN, VIOLET, AQUA, YEL, RED = ("#1F4E79", "#666666", "#d9552a", "#257de0", "#2E7D32",
                                                        "#6a4ce2", "#00a3a3", "#e0a100", "#B71C1C")
SERIES = [NAVY, HOT, AQUA, VIOLET, YEL, GREEN, "#8c8c8c"]
SC_COL = {"Base": NAVY, "Alt A": HOT, "Alt B": GREEN, "Turndown 40 %": "#8c8c8c"}


def _fig(h=9.0, w=16.0):
    return Figure(figsize=(w / 2.54, h / 2.54), layout="constrained")


def C(T):
    return np.asarray(T, float) - 273.15


def _box(ax, x, y, w, h, text, fc="#E8EEF4", ec=NAVY, fs=9.0, bold=False, rs=0.08):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=%g" % rs, fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")


def _arrow(ax, p, q, col=NAVY, lw=1.4, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=11, color=col, lw=lw, linestyle=ls))


def _line(ax, pts, col=NAVY, lw=1.4, arrow=True, ls="-"):
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=col, lw=lw, ls=ls, solid_capstyle="round")
    _arrow(ax, pts[-2], pts[-1], col, lw, "-|>" if arrow else "-", ls)


def _st(ax, x, y, tag, col=NAVY):
    ax.text(x, y, tag, fontsize=7.5, color=col, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=col, lw=0.7))


# ------------------------------------------------------------------------------------------ schematics
def fig_pfd(R):
    s = {d["tag"]: d for d in R["base"]["streams"]}
    f = _fig(11.5, 17.0); ax = f.add_subplot(); ax.set_xlim(0, 34); ax.set_ylim(0, 23); ax.axis("off")
    ax.add_patch(Rectangle((0.2, 0.2), 33.6, 22.6, fill=False, ls="--", ec=RED, lw=1.0))
    ax.text(0.5, 0.6, "plant boundary: feed receipt to product, waste and utilities", color=RED, fontsize=7)
    fs = 7.6
    _box(ax, 1.4, 16.8, 3.4, 2.6, "EL-101\nPEM\nelectrolyser", fc="#E9F5EA", ec=GREEN, fs=fs)
    _box(ax, 1.4, 11.3, 3.4, 2.6, "CO2 from\ncapture\nunit", fc="#F2F2F2", ec=GREY, fs=fs)
    _box(ax, 6.4, 17.0, 3.2, 2.2, "K-102\nH2 comp.", fs=fs)
    _box(ax, 6.4, 11.5, 3.2, 2.2, "K-101\n4 stages\n+ E-101", fs=fs)
    _box(ax, 11.0, 14.3, 2.0, 1.8, "M-201", rs=0.4, fs=fs)
    _box(ax, 14.0, 14.0, 3.4, 2.4, "E-201\nfeed-\neffluent", fc="#FBE9E2", ec=HOT, fs=fs)
    _box(ax, 19.0, 12.8, 3.0, 5.2, "R-201\nboiling-\nwater\nreactor", fc="#FFF4E5", ec=YEL, fs=fs)
    _box(ax, 19.0, 19.0, 3.0, 2.0, "D-401\nsteam\ndrum", fc="#FFF4E5", ec=YEL, fs=fs)
    _box(ax, 14.0, 8.6, 3.4, 2.2, "E-202\nCW cooler", fc="#E3F0FC", ec=COLD, fs=fs)
    _box(ax, 19.0, 6.6, 3.0, 4.4, "V-201\nHP\nseparator", rs=0.5, fs=fs)
    _box(ax, 24.5, 13.8, 3.0, 2.2, "K-201\nrecycle", fs=fs)
    _box(ax, 19.0, 1.8, 3.0, 2.8, "V-202\nLP flash", rs=0.4, fs=fs)
    _box(ax, 23.8, 1.8, 3.0, 2.8, "E-301\nfeed/\nbottoms", fc="#FBE9E2", ec=HOT, fs=fs)
    _box(ax, 28.0, 1.8, 2.6, 8.6, "T-301\nmethanol\ncolumn", rs=0.5, fs=fs)
    # feeds
    _line(ax, [(0.3, 18.1), (1.4, 18.1)], GREEN); ax.text(0.4, 19.9, "demin\nwater", fontsize=6.5, color=GREEN)
    _line(ax, [(3.1, 19.4), (3.1, 21.6)], GREEN); ax.text(3.4, 21.0, "O2 (vent / sale)", fontsize=6.5, color=GREEN)
    _line(ax, [(4.8, 18.1), (6.4, 18.1)]); _st(ax, 5.6, 18.7, "S3")
    _line(ax, [(4.8, 12.6), (6.4, 12.6)]); _st(ax, 5.6, 13.2, "S1")
    _line(ax, [(9.6, 18.1), (11.6, 18.1), (11.6, 16.1)]); _st(ax, 10.6, 18.7, "S4")
    _line(ax, [(9.6, 12.6), (12.0, 12.6), (12.0, 14.3)]); _st(ax, 10.8, 13.2, "S2")
    _line(ax, [(13.0, 15.2), (14.0, 15.2)]); _st(ax, 13.5, 15.8, "S6")
    _line(ax, [(17.4, 15.6), (19.0, 15.6)]); _st(ax, 18.2, 16.2, "S7")
    _line(ax, [(20.5, 12.8), (20.5, 12.0), (15.9, 12.0), (15.9, 14.0)], HOT); _st(ax, 18.2, 12.0, "S8", HOT)
    _line(ax, [(14.7, 14.0), (14.7, 10.8)], HOT); _st(ax, 14.0, 12.4, "S9", HOT)
    _line(ax, [(17.4, 9.7), (19.0, 9.7)]); _st(ax, 18.2, 10.3, "S10")
    _line(ax, [(20.5, 11.0), (20.5, 11.6), (26.0, 11.6), (26.0, 13.8)]); _st(ax, 23.3, 11.6, "S11 / S13")
    _line(ax, [(27.0, 16.0), (27.0, 22.0), (12.4, 22.0), (12.4, 16.1)]); _st(ax, 17.5, 22.0, "S5 recycle")
    _line(ax, [(26.0, 11.6), (32.4, 11.6), (32.4, 13.2)], RED); _st(ax, 30.2, 11.6, "S12 purge", RED)
    ax.text(31.0, 13.6, "to thermal\noxidiser", fontsize=6.5, color=RED)
    _line(ax, [(29.3, 10.4), (29.3, 11.1)], RED); ax.text(28.1, 10.75, "S19 vent", fontsize=6.3, color=RED, ha="right", va="center")
    _line(ax, [(30.6, 9.4), (32.6, 9.4), (32.6, 7.2)], GREEN); _st(ax, 32.6, 8.4, "S18", GREEN)
    ax.text(32.6, 5.0, "methanol\nproduct\n%.0f kg/h" % s["S18"]["m_kg_h"], fontsize=6.3, color=GREEN, ha="center")
    _line(ax, [(20.5, 6.6), (20.5, 4.6)]); _st(ax, 21.2, 5.6, "S14")
    _line(ax, [(19.4, 4.6), (19.4, 5.6), (17.2, 5.6)], RED); _st(ax, 18.2, 6.1, "S15", RED)
    ax.text(14.6, 5.2, "off-gas to\noxidiser", fontsize=6.5, color=RED)
    _line(ax, [(22.0, 3.2), (23.8, 3.2)]); _st(ax, 22.9, 3.8, "S16")
    _line(ax, [(26.8, 3.2), (28.0, 3.2)]); _st(ax, 27.4, 3.8, "S17")
    _line(ax, [(29.3, 1.8), (29.3, 1.0), (25.3, 1.0), (25.3, 1.8)], HOT); _st(ax, 27.4, 1.0, "S20", HOT)
    _line(ax, [(23.8, 2.4), (23.0, 2.4), (23.0, 0.9), (17.4, 0.9)], COLD); _st(ax, 20.5, 0.9, "S21", COLD)
    ax.text(15.6, 1.5, "wastewater\n(via E-304)", fontsize=6.5, color=COLD, ha="center")
    _line(ax, [(20.0, 18.0), (20.0, 19.0)], YEL); _line(ax, [(21.0, 19.0), (21.0, 18.0)], YEL)
    _line(ax, [(22.0, 20.0), (24.2, 20.0)], YEL)
    ax.text(22.3, 18.5, "MP steam %.1f bar\nto E-303 reboiler" % (R["base"]["steam"]["P_mp"] / 1e5), fontsize=6.3, color="#8a6100")
    ax.text(1.0, 8.6, "Utilities:", fontsize=7, weight="bold")
    ax.text(1.0, 7.8, "CW 32/40 degC: E-101, E-202, E-302, E-304, EL-101", fontsize=6.5, color=COLD)
    ax.text(1.0, 7.1, "LP steam 3.5 bar: E-303 reboiler (import if short)", fontsize=6.5, color="#8a6100")
    ax.text(1.0, 6.4, "Electricity: EL-101 %.1f MW, compressors + pumps %.2f MW" % (R["base"]["kpi"]["W_ely_MW"], R["base"]["kpi"]["W_proc_kW"] / 1e3), fontsize=6.5, color=GREY)
    ax.text(1.0, 5.7, "BFW to D-401; N2 for purging; instrument air", fontsize=6.5, color=GREY)
    return f


def _valve(ax, x, y, col=NAVY, ctrl=False, s=0.35):
    ax.add_patch(Polygon([[x - s, y - s * 0.7], [x - s, y + s * 0.7], [x + s, y - s * 0.7], [x + s, y + s * 0.7]], closed=True,
                         fc="white" if not ctrl else "#E8EEF4", ec=col, lw=1.0))
    if ctrl:
        ax.plot([x, x], [y, y + 0.7], color=col, lw=0.9); ax.add_patch(Rectangle((x - 0.25, y + 0.7), 0.5, 0.3, fc="white", ec=col, lw=0.9))


def _inst(ax, x, y, col=NAVY, sis=False):
    ax.add_patch(Circle((x, y), 0.55, fc="white", ec=RED if sis else col, lw=1.0))
    if sis:
        ax.add_patch(Rectangle((x - 0.55, y - 0.55), 1.1, 1.1, fill=False, ec=RED, lw=0.8))


def fig_pid(R):
    """P&ID-level sketch of R-201 / D-401 and V-201 with isolation, control and check valves, relief, drains, vents,
    sample points, bypass and the SIS (red squares)."""
    f = _fig(12.0, 17.0); ax = f.add_subplot(); ax.set_xlim(0, 34); ax.set_ylim(0, 24); ax.axis("off")
    fs = 6.2
    # ---- reactor and drum
    ax.add_patch(FancyBboxPatch((5, 5), 4, 11, boxstyle="round,pad=0.02,rounding_size=1.0", fc="#FFF4E5", ec=YEL, lw=1.3))
    for k in range(6):
        ax.plot([5.7 + 0.52 * k] * 2, [6.2, 14.8], color="#c9a23a", lw=0.6)
    ax.text(7, 10.5, "R-201", ha="center", fontsize=8.5, weight="bold", bbox=dict(fc="#FFF4E5", ec="none"))
    ax.add_patch(FancyBboxPatch((4, 19.5), 6, 2.0, boxstyle="round,pad=0.02,rounding_size=0.9", fc="#FFF4E5", ec=YEL, lw=1.3))
    ax.text(7, 20.5, "D-401", ha="center", fontsize=8.5, weight="bold")
    ax.plot([4.6, 4.6, 5.0], [19.5, 13.5, 13.5], color=YEL, lw=1.1)               # downcomer
    ax.plot([9.0, 9.6, 9.6, 9.4], [7.0, 7.0, 19.5, 19.5], color=YEL, lw=1.1)      # riser
    # ---- feed / effluent
    ax.plot([0.4, 5.0], [15.0, 15.0], color=NAVY, lw=1.4); ax.text(0.5, 15.4, "S7 from E-201", fontsize=fs)
    _valve(ax, 2.4, 15.0, col=RED); ax.text(2.4, 14.0, "XV-101 (SIS)", fontsize=fs - 0.4, ha="center", color=RED)
    ax.plot([7.0, 7.0, 17.0, 17.0, 18.0], [5.0, 3.0, 3.0, 10.0, 10.0], color=NAVY, lw=1.4)
    ax.text(12.0, 3.35, "S8 via E-201 / E-202 (not shown)", fontsize=fs, ha="center")
    # ---- relief and depressurising
    ax.plot([8.4, 8.4], [16.0, 17.2], color=RED, lw=1.0); ax.add_patch(Rectangle((8.05, 17.2), 0.7, 0.6, fc="white", ec=RED))
    ax.text(9.0, 17.5, "PSV-201 to flare", fontsize=fs, color=RED, va="center")
    ax.plot([7.0, 7.0], [21.5, 22.4], color=RED, lw=1.0); ax.add_patch(Rectangle((6.65, 22.4), 0.7, 0.6, fc="white", ec=RED))
    ax.text(7.6, 22.7, "PSV-401 to atmosphere", fontsize=fs, color=RED, va="center")
    ax.plot([11.0, 11.0], [3.0, 5.6], color=RED, lw=1.0); _valve(ax, 11.0, 5.0, col=RED, ctrl=True)
    ax.text(11.6, 5.0, "EDV-201 (SIS)\nto flare", fontsize=fs, color=RED, va="center")
    # ---- steam and BFW
    ax.plot([10.0, 15.5], [21.0, 21.0], color=YEL, lw=1.2); _valve(ax, 12.6, 21.0, col=YEL, ctrl=True)
    _inst(ax, 12.6, 23.0); ax.text(12.6, 23.0, "PIC\n401", fontsize=5.4, ha="center", va="center")
    ax.text(13.6, 21.4, "MP steam to header", fontsize=fs, color="#8a6100")
    ax.plot([0.4, 4.0], [20.2, 20.2], color=YEL, lw=1.2); _valve(ax, 1.4, 20.2, col=YEL, ctrl=True)
    ax.text(0.4, 19.4, "BFW", fontsize=fs, color="#8a6100")
    _inst(ax, 1.4, 22.4); ax.text(1.4, 22.4, "LIC\n401", fontsize=5.4, ha="center", va="center")
    ax.plot([2.8, 3.3], [19.85, 20.55], color=NAVY, lw=1.0); ax.text(3.05, 19.3, "NRV", fontsize=5.4, ha="center")
    _inst(ax, 2.6, 17.6, sis=True); ax.text(2.6, 17.6, "LT\n401S", fontsize=5.0, ha="center", va="center")
    ax.plot([3.15, 4.0], [17.9, 19.6], color=RED, lw=0.6, ls=":")
    # ---- reactor instruments and drain
    _inst(ax, 2.6, 11.0); ax.text(2.6, 11.0, "TIC\n201", fontsize=5.4, ha="center", va="center")
    ax.plot([3.15, 5.0], [11.0, 11.0], color=NAVY, lw=0.6, ls=":")
    _inst(ax, 2.6, 8.4, sis=True); ax.text(2.6, 8.4, "TT\n201S", fontsize=5.0, ha="center", va="center")
    ax.plot([3.15, 5.0], [8.4, 8.4], color=RED, lw=0.6, ls=":")
    ax.plot([5.8, 5.8], [5.0, 4.0], color=GREY, lw=0.8); _valve(ax, 5.8, 3.8, col=GREY, s=0.22)
    ax.text(4.9, 3.2, "drain (DBB)", fontsize=fs - 0.4, color=GREY, ha="center")
    # ---- V-201
    ax.add_patch(FancyBboxPatch((18, 6), 3, 8, boxstyle="round,pad=0.02,rounding_size=1.0", fc="#E8EEF4", ec=NAVY, lw=1.3))
    ax.text(19.5, 10.0, "V-201", ha="center", fontsize=8.5, weight="bold")
    ax.plot([19.5, 19.5, 33.6], [14.0, 16.0, 16.0], color=NAVY, lw=1.4); ax.text(30.0, 16.35, "S13 to K-201", fontsize=fs)
    ax.plot([25.0, 25.0, 33.6], [16.0, 18.6, 18.6], color=NAVY, lw=1.2); ax.text(29.6, 18.95, "S12 purge to oxidiser", fontsize=fs)
    _valve(ax, 27.5, 18.6, ctrl=True)
    _inst(ax, 27.5, 20.9); ax.text(27.5, 20.9, "PIC\n201", fontsize=5.4, ha="center", va="center")
    ax.text(28.3, 20.9, "PV = median of PT-201A/B/C (2oo3)", fontsize=fs, va="center")
    ax.plot([20.5, 20.5], [14.0, 14.9], color=RED, lw=1.0); ax.add_patch(Rectangle((20.15, 14.9), 0.7, 0.55, fc="white", ec=RED))
    ax.text(21.1, 15.15, "PSV-202", fontsize=fs, color=RED, va="center")
    ax.plot([18.6, 18.6], [14.0, 14.9], color=GREY, lw=0.8); ax.text(18.4, 15.2, "N2 / vent", fontsize=fs - 0.4, color=GREY, ha="right")
    ax.plot([19.5, 19.5, 33.6], [6.0, 3.6, 3.6], color=NAVY, lw=1.4); ax.text(30.0, 3.95, "S14 crude to V-202", fontsize=fs)
    _valve(ax, 24.0, 3.6, ctrl=True)
    _inst(ax, 24.0, 5.9); ax.text(24.0, 5.9, "LIC\n201", fontsize=5.4, ha="center", va="center")
    ax.plot([22.8, 22.8, 25.2, 25.2], [3.6, 2.3, 2.3, 3.6], color=GREY, lw=0.9, ls="--"); _valve(ax, 24.0, 2.3, col=GREY, s=0.22)
    ax.text(24.0, 1.5, "bypass (locked closed)", fontsize=fs - 0.4, ha="center", color=GREY)
    _valve(ax, 28.5, 3.6, col=RED); ax.text(28.5, 2.5, "XV-201 (SIS, LALL)", fontsize=fs - 0.4, ha="center", color=RED)
    _inst(ax, 15.6, 12.0, sis=True); ax.text(15.6, 12.0, "LT\n201S", fontsize=5.0, ha="center", va="center")
    ax.plot([16.15, 18.0], [12.0, 12.0], color=RED, lw=0.6, ls=":")
    _inst(ax, 15.6, 8.0); ax.text(15.6, 8.0, "AI\n201", fontsize=5.4, ha="center", va="center")
    ax.plot([16.15, 18.0], [8.0, 8.0], color=NAVY, lw=0.6, ls=":"); ax.text(15.6, 6.9, "sample point", fontsize=fs - 0.4, ha="center")
    ax.plot([18.7, 18.7], [6.0, 5.1], color=GREY, lw=0.8); _valve(ax, 18.7, 4.9, col=GREY, s=0.2)
    # ---- maintenance boundary and legend
    ax.add_patch(Rectangle((0.2, 2.4), 14.0, 21.4, fill=False, ec=GREEN, ls="-.", lw=1.0))
    ax.text(0.3, 1.6, "dash-dot: safe maintenance boundary of R-201 / D-401 (spades at XV-101, S8 nozzle, BFW and steam)", fontsize=fs, color=GREEN)
    lg = [("Legend", "k", True), ("circle: DCS instrument (BPCS)", "k", False), ("red square: SIS transmitter / valve", RED, False),
          ("bow-tie: isolation valve; with box: control valve", "k", False), ("NRV check valve; DBB double block and bleed", "k", False),
          ("sketch only, not a construction P&ID", RED, False)]
    for k, (t, col, b) in enumerate(lg):
        ax.text(22.8, 13.2 - 0.8 * k, t, fontsize=6.6 if b else fs, color=col, weight="bold" if b else "normal")
    return f


def _flow(ax, items, x0, y_top, w, h, gap, fs=8.2):
    ys = []
    y = y_top
    for t, kind in items:
        fc, ec = {"io": ("#F2F2F2", GREY), "calc": ("#E8EEF4", NAVY), "dec": ("#FFF4E5", YEL), "end": ("#E9F5EA", GREEN),
                  "fail": ("#FDECEA", RED)}[kind]
        _box(ax, x0, y - h, w, h, t, fc=fc, ec=ec, fs=fs)
        ys.append(y - h)
        y -= h + gap
    for a, b in zip(ys[:-1], ys[1:]):
        _arrow(ax, (x0 + w / 2, a), (x0 + w / 2, b + h))
    return ys


def fig_flow_process():
    f = _fig(15.5, 16.0); ax = f.add_subplot(); ax.set_xlim(0, 20); ax.set_ylim(0, 20); ax.axis("off")
    items = [("Feed receipt: captured CO2 (1.2 bar) and PEM H2 (30 bar); demin water to EL-101", "io"),
             ("Feed conditioning: K-101 (4 stages + intercoolers), K-102; ratio control H2/CO2 = 3", "calc"),
             ("Mix with recycle (M-201); preheat in E-201 to 210 degC", "calc"),
             ("R-201 boiling-water reactor 250 degC: CO2 + 3H2 = CH3OH + H2O; RWGS; heat -> MP steam", "calc"),
             ("Cool: E-201 then E-202 (CW) to 40 degC; V-201 separates crude methanol", "calc"),
             ("Recycle gas -> K-201 -> M-201; purge 1 % -> thermal oxidiser (inerts N2, CO)", "dec"),
             ("Crude let-down to 1.5 bar (V-202): dissolved gases -> oxidiser", "calc"),
             ("E-301 feed/bottoms interchanger -> T-301 column (LP-steam reboiler, CW condenser)", "calc"),
             ("Product methanol >= 99.85 wt% (AA) to storage; off-spec -> TK-302", "end"),
             ("Bottoms water -> E-304 -> treatment (or electrolyser make-up in Alt B)", "end")]
    _flow(ax, items, 1.0, 19.6, 18.0, 1.45, 0.45)
    return f


def fig_flow_solver():
    f = _fig(19.0, 16.0); ax = f.add_subplot(); ax.set_xlim(0, 20); ax.set_ylim(0, 24); ax.axis("off")
    items = [("Read default_case.json; validate units, ranges, composition and consistency (input_validation)", "io"),
             ("Fresh feeds on a 1 mol/s CO2 basis; K-101 stages (isentropic + eta), K-102", "calc"),
             ("Tear stream: recycle S5 = 0; Wegstein passes (q in [-20, 0])", "calc"),
             ("Loop map: mix -> R-201 equilibrium (Newton, 2 extents, SRK phi) -> V-201 TP flash (Rachford-Rice + SS)", "calc"),
             ("Residual max|g(x)-x|/sum g < 1e-4 ?  then Powell hybrid to < 1e-10", "dec"),
             ("Converged?  NO -> report INFEASIBLE with reason (no fallback value)", "fail"),
             ("Post-loop: S6 (PH), E-201 hot side (PH flash), V-202 let-down (PH flash)", "calc"),
             ("T-301: bubble/dew (Brent), q, Rmin (tangent pinch), McCabe-Thiele stepping, energy balance", "calc"),
             ("Scale every flow to the product rate; utilities (steam, CW, electrolyser, pumps)", "calc"),
             ("Energy, entropy and exergy balances per unit; closure checks; KPIs", "calc"),
             ("Sizing and datasheets; CAPEX/OPEX; constraints (purity, T, approach, area, L/D)", "calc"),
             ("Sensitivity (OAT x14, P x T grid, Monte Carlo), optimisation, validation, dynamics", "calc"),
             ("Export results.json, xlsx, csv, figures; report and GUI read results.json", "end")]
    _flow(ax, items, 0.8, 23.6, 18.4, 1.35, 0.42)
    ax.annotate("", xy=(0.8, 19.9), xytext=(0.8, 17.6), arrowprops=dict(arrowstyle="-|>", color=YEL, lw=1.2, connectionstyle="arc3,rad=-0.6"))
    ax.text(0.05, 18.7, "not\nconv.", fontsize=7, color="#8a6100")
    return f


def fig_flow_automation(R):
    f = _fig(14.0, 16.0); ax = f.add_subplot(); ax.set_xlim(0, 24); ax.set_ylim(1.5, 22.5); ax.axis("off")
    W, H = 4.2, 1.8
    pos = {"IDLE": (1, 16), "N2_PURGE": (6.5, 16), "PRESSURISE": (12, 16), "HEAT_UP": (17.5, 16),
           "FEED_IN": (17.5, 11), "RAMP_UP": (12, 11), "NORMAL": (6.5, 11), "SHUTDOWN": (1, 11),
           "MAINTENANCE": (1, 20.3), "HOLD": (6.5, 6), "TURNDOWN": (12, 6), "ESD": (17.5, 6)}
    for st, (x, y) in pos.items():
        esd, nor = st == "ESD", st == "NORMAL"
        _box(ax, x, y, W, H, st.replace("_", " "), fc="#FDECEA" if esd else "#E9F5EA" if nor else "#E8EEF4",
             ec=RED if esd else GREEN if nor else NAVY, fs=8.2, bold=True)
    fs = 6.8

    def path(pts, lab, lx, ly, ha="center", col=NAVY):
        _line(ax, pts, col, lw=1.1)
        ax.text(lx, ly, lab, fontsize=fs, ha=ha, va="center", color=col)
    y1 = 16.9
    path([(5.2, y1), (6.5, y1)], "start", 5.85, 18.2)
    path([(10.7, y1), (12, y1)], "O2 < 0.5 %", 11.35, 18.2)
    path([(16.2, y1), (17.5, y1)], "leak test ok", 16.85, 18.2)
    path([(19.6, 16), (19.6, 12.8)], "bed >= 210 degC", 19.9, 14.4, "left")
    y2 = 11.9
    path([(17.5, y2), (16.2, y2)], "stable", 16.85, 10.6)
    path([(12, y2), (10.7, y2)], "at rate", 11.35, 10.6)
    path([(6.5, y2), (5.2, y2)], "stop", 5.85, 10.6)
    path([(3.1, 12.8), (3.1, 16)], "cold, < 2 bar", 3.4, 14.4, "left")
    path([(2.4, 17.8), (2.4, 20.3)], "LOTO", 2.1, 19.05, "right")
    path([(3.8, 20.3), (3.8, 17.8)], "permit closed", 4.1, 19.05, "left")
    path([(10.0, 11), (13.0, 7.8)], "H2 < 70 %", 12.0, 9.8, "left")
    path([(14.6, 7.8), (14.6, 11)], "H2 restored", 14.9, 8.6, "left")
    path([(8.0, 11), (8.0, 7.8)], "feed or comms loss", 7.7, 9.4, "right")
    path([(6.5, 7.4), (3.1, 11)], "stop", 4.2, 8.8, "right")
    path([(8.6, 6), (8.6, 4.4), (22.8, 4.4), (22.8, 11.9), (21.7, 11.9)], "restart (permissives met)", 15.7, 4.0)
    ax.text(12.0, 2.4, "ESD from ANY state on an SIS cause (PAHH, TAHH, LALL, LAHH, gas 40 % LEL, push button); "
            "manual reset only after the cause clears, then IDLE", fontsize=6.6, color=RED, ha="center")
    ax.text(12.0, 22.2, "Each step: permissive -> actions -> transition condition; timeout -> abort state (sequence table)",
            fontsize=7, color=GREY, ha="center")
    return f


# ------------------------------------------------------------------------------------------ process results
def fig_convergence(R):
    cv = R["base"]["convergence"]
    f = _fig(7.5); a1, a2 = f.subplots(1, 2)
    h = np.array(cv["loop"]["history"], float)
    a1.semilogy(np.arange(1, len(h) + 1), np.maximum(h, 1e-17), "o-", color=NAVY, ms=3)
    a1.axhline(1e-10, color=RED, ls="--", lw=1); a1.text(1, 2e-10, "tolerance 1e-10", color=RED, fontsize=9)
    a1.set_xlabel("loop map evaluation"); a1.set_ylabel("relative residual"); a1.set_title("Recycle (Wegstein + Powell)")
    for k, col in (("reactor", HOT), ("separator", AQUA), ("letdown", VIOLET)):
        hh = np.array(cv[k]["history"], float)
        a2.semilogy(np.arange(1, len(hh) + 1), np.maximum(hh, 1e-17), "o-", color=col, ms=3, label=k)
    a2.set_xlabel("iteration"); a2.set_ylabel("residual"); a2.legend(); a2.set_title("Inner solvers (final pass)")
    return f


def fig_equilibrium(R):
    e = R["equilibrium_map"]; si = R["si"]
    f = _fig(8.0); ax = f.add_subplot()
    for k, (P, X) in enumerate(zip(e["P"], e["X"])):
        ax.plot(C(e["T"]), 100 * np.array(X), color=SERIES[k], label="%.0f bar" % (P / 1e5))
    kp = R["base"]["kpi"]
    ax.plot([C(si["loop.T_R"])], [100 * kp["per_pass_CO2"]], "o", color=RED, ms=7, label="design (T_R, approach 10 K)")
    ax.set_xlabel("temperature (°C)"); ax.set_ylabel("equilibrium CO$_2$ conversion (%)")
    ax.legend(ncol=2, loc="upper right"); ax.set_title("Equilibrium per-pass CO$_2$ conversion of the reactor feed S7")
    return f


def fig_tq(R):
    hx = R["base"]["sizing"]["hx"]
    f = _fig(7.8); axs = f.subplots(1, 2)
    for ax, tag, tit in ((axs[0], "E-201", "E-201 feed-effluent"), (axs[1], "E-202", "E-202 loop cooler")):
        d = hx[tag]
        Q = np.array(d["Qcum"]) / 1e3
        ax.plot(Q, C(d["Th"]), color=HOT, label="hot (effluent)")
        ax.plot(Q, C(d["Tc"]), color=COLD, label="cold (%s)" % ("loop gas" if tag == "E-201" else "cooling water"))
        ax.set_xlabel("heat transferred (kW)"); ax.set_ylabel("temperature (°C)")
        ax.set_title("%s: A = %.0f m², ΔT$_{min}$ = %.1f K" % (tit, d["A"], d["dTmin"]), fontsize=10)
        ax.legend(fontsize=8.5)
    return f


def fig_mccabe(R):
    col = R["base"]["column"]; v = R["vle"]
    f = _fig(9.0); a1, a2 = f.subplots(1, 2, width_ratios=[1.3, 1])
    a1.plot(v["x"], v["y"], color=NAVY, label="equilibrium (NRTL γ–φ)")
    a1.plot([0, 1], [0, 1], color=GREY, lw=1)
    xD, xB, xF = col["xD"], col["xB"], col["xF"]
    xs = [p["x"] for p in col["stages"]]; ys = [p["y"] for p in col["stages"]]
    px, py = [xD], [xD]
    for x, y in zip(xs, ys):
        px += [x]; py += [y]
        px += [x]; py += [y]
    sx, sy = [xD], [xD]
    for k, (x, y) in enumerate(zip(xs, ys)):
        sx += [x]; sy += [y]
        if k + 1 < len(ys):
            sx += [x]; sy += [ys[k + 1]]
    a1.plot(sx, sy, color=HOT, lw=1.0, label="stages (%.1f theoretical)" % col["N_th"])
    a1.plot([xD, col["x_int"]], [xD, col["y_int"]], color=GREEN, lw=1.2, label="rectifying line R = %.2f" % col["R"])
    a1.plot([col["x_int"], xB], [col["y_int"], xB], color=VIOLET, lw=1.2, label="stripping line")
    a1.set_xlabel("x methanol (liquid)"); a1.set_ylabel("y methanol (vapour)"); a1.legend(fontsize=8, loc="lower right")
    a1.set_xlim(0, 1); a1.set_ylim(0, 1)
    a2.plot(C([p["T"] for p in col["stages"]]), np.arange(1, len(col["stages"]) + 1), "o-", color=NAVY, ms=3)
    a2.invert_yaxis(); a2.set_xlabel("stage temperature (°C)"); a2.set_ylabel("theoretical stage (1 = top)")
    a2.axhline(col["feed_stage"], color=GREEN, ls="--", lw=1); a2.text(a2.get_xlim()[0] + 0.5, col["feed_stage"] - 0.6, "feed", color=GREEN, fontsize=9)
    return f


def fig_duties(R):
    B = R["base"]
    f = _fig(9.0); a1, a2 = f.subplots(1, 2, width_ratios=[1.2, 1])
    d = sorted(B["duties"], key=lambda r: r[2])
    cols = [COLD if "Cooling" in r[3] else HOT if "steam" in r[3].lower() or "Raises" in r[3] else VIOLET for r in d]
    a1.barh([r[0] for r in d], [r[2] / 1e3 for r in d], color=cols)
    a1.set_xlabel("duty (kW)"); a1.set_title("Heat duties (blue CW, orange steam, violet recovery)", fontsize=9.5)
    p = sorted([r for r in B["power"] if abs(r[2]) > 1e3 and r[0] != "EL-101"], key=lambda r: r[2])
    a2.barh([r[0] for r in p], [r[2] / 1e3 for r in p], color=NAVY)
    a2.set_xlabel("electric power (kW)"); a2.set_title("Power excl. EL-101 (%.1f MW)" % (B["electrolyser"]["W"] / 1e6), fontsize=9.5)
    return f


def fig_exergy(R):
    ex = R["base"]["exergy"]["units"]
    rows = sorted([u for u in ex if u["E_D"] > 0.5e3], key=lambda u: u["E_D"])
    f = _fig(8.5); a1, a2 = f.subplots(1, 2, width_ratios=[1.1, 1])
    a1.barh([u["tag"] for u in rows], [u["E_D"] / 1e3 for u in rows], color=[RED if u["tag"] == "EL-101" else NAVY for u in rows])
    a1.set_xscale("log"); a1.set_xlabel("exergy destruction (kW, log)"); a1.set_title("E$_D$ = T$_0$ S$_{gen}$ by unit", fontsize=10)
    rr = [u for u in rows if u["tag"] != "EL-101"]
    a2.barh([u["tag"] for u in rr], [u["E_D"] / 1e3 for u in rr], color=NAVY)
    a2.set_xlabel("kW"); a2.set_title("Excluding the electrolyser", fontsize=10)
    return f


def fig_scenarios(R):
    sc = R["scenarios"]
    names = [n for n in sc if sc[n]["status"] == "OK"]
    f = _fig(10.0); axs = f.subplots(2, 2)
    spec = [("LCOM", "LCOM (INR/kg)", 1), ("eta_ex", "exergy efficiency (%)", 100), ("proc_kWh_t", "process electricity (kWh/t)", 1),
            ("steam_net", "net steam (t/t, + export)", 1)]
    for ax, (k, lab, m) in zip(axs.flat, spec):
        vals = [sc[n][k] * m for n in names]
        ax.bar(range(len(names)), vals, color=[SC_COL.get(n, GREY) for n in names])
        ax.set_xticks(range(len(names))); ax.set_xticklabels([n.replace("Turndown 40 %", "TD 40 %") for n in names], fontsize=9)
        ax.set_ylabel(lab, fontsize=9.5)
        for i, v in enumerate(vals):
            ax.text(i, v, "%.3g" % v, ha="center", va="bottom" if v >= 0 else "top", fontsize=8)
        if k == "steam_net":
            ax.axhline(0, color=GREY, lw=0.8)
        ax.margins(y=0.18)
    return f


def fig_costs(R):
    B = R["base"]
    f = _fig(8.5); a1, a2 = f.subplots(1, 2)
    lines = [l for l in B["capex"]["lines"] if l[0] != "Total CAPEX"]
    a1.barh([l[0][:34] for l in lines][::-1], [l[1] / 1e6 for l in lines][::-1], color=NAVY)
    a1.set_xscale("log"); a1.set_xlabel("MINR (log)"); a1.set_title("CAPEX\n%.0f MINR" % (B["capex"]["total"] / 1e6), fontsize=9)
    a1.tick_params(axis="y", labelsize=7.5)
    o = B["opex"]
    items = [(n, v) for n, v in o["variable"] + o["fixed"] if v > 0] + [("Annualised capital (CRF)", o["annual_capital"])]
    items = sorted(items, key=lambda t: t[1])
    a2.barh([n[:30] for n, _ in items], [v / 1e6 for _, v in items], color=[HOT if "capital" in n else AQUA for n, _ in items])
    a2.set_xscale("log"); a2.set_xlabel("MINR/y (log)"); a2.set_title("Annual cost\n(LCOM %.1f INR/kg)" % o["LCOM_INR_kg"], fontsize=9)
    a2.tick_params(axis="y", labelsize=7.5)
    return f


# ------------------------------------------------------------------------------------------ sensitivity
def _oat_panel(ax, s, key, lab):
    xs = [p["x"] for p in s["points"] if p["ok"]]; ys = [p[key] * (100 if key.startswith("eta") else 1) for p in s["points"] if p["ok"]]
    ax.plot(xs, ys, "o-", color=NAVY, ms=4)
    bad = [p["x"] for p in s["points"] if p["ok"] and p["viol"]]
    for p in s["points"]:
        if p["ok"] and p["viol"]:
            ax.plot([p["x"]], [p[key] * (100 if key.startswith("eta") else 1)], "s", color=RED, ms=6, mfc="none")
        if not p["ok"]:
            ax.axvline(p["x"], color=RED, ls=":", lw=1)
    ax.axvline(s["base"], color=GREEN, ls="--", lw=1)
    ax.set_xlabel("%s (%s)" % (s["label"], s["unit"]), fontsize=8.5); ax.set_ylabel(lab, fontsize=8.5)
    ax.tick_params(labelsize=8)


def fig_oat(R, which="process"):
    oat = [s for s in R["sensitivity"]["oat"] if (s["kind"] == "process") == (which == "process")]
    n = len(oat); ncol = 3 if which == "process" else 2; nrow = int(np.ceil(n / ncol))
    f = _fig(4.3 * nrow + 1.0); axs = np.atleast_1d(f.subplots(nrow, ncol)).ravel()
    for ax, s in zip(axs, oat):
        _oat_panel(ax, s, "LCOM", "LCOM (INR/kg)")
        if which == "process":
            a2 = ax.twinx(); a2.grid(False)
            xs = [p["x"] for p in s["points"] if p["ok"]]; ys = [100 * p["eta_ex"] for p in s["points"] if p["ok"]]
            a2.plot(xs, ys, "^--", color=HOT, ms=3.5, lw=1.2); a2.set_ylabel("η$_{ex}$ (%)", color=HOT, fontsize=8.5)
            a2.tick_params(labelsize=8, colors=HOT); a2.spines["right"].set_visible(True)
    for ax in axs[n:]:
        ax.axis("off")
    return f


def fig_tornado(R):
    t = R["sensitivity"]["tornado"]
    base = R["base"]["opex"]["LCOM_INR_kg"]
    t = t[::-1]
    f = _fig(10.0); ax = f.add_subplot()
    for i, r in enumerate(t):
        lo, hi = r["lo"], r["hi"]
        ax.barh(i, (lo or base) - base, left=base, color=COLD, height=0.6)
        ax.barh(i, (hi or base) - base, left=base, color=HOT, height=0.6)
    ax.set_yticks(range(len(t))); ax.set_yticklabels(["%s (%g–%g)" % (r["label"], r["lo_x"], r["hi_x"]) for r in t], fontsize=8)
    ax.axvline(base, color=GREY, lw=1); ax.set_xlabel("LCOM (INR/kg); blue = low end, orange = high end of range")
    return f


def fig_grid(R):
    g = R["sensitivity"]["grid"]
    P, T = np.array(g["P"]), np.array(g["T"])
    Z = np.array(g["LCOM"], float); F = np.array(g["feasible"], bool); W = np.array(g["window"], bool)
    f = _fig(9.0); ax = f.add_subplot()
    cs = ax.contourf(P, T, Z, levels=12, cmap="Blues_r")
    f.colorbar(cs, ax=ax, label="LCOM (INR/kg)")
    for i in range(len(T)):
        for j in range(len(P)):
            m = "o" if F[i, j] else "x"
            ax.plot(P[j], T[i], m, color=GREEN if W[i, j] else (NAVY if F[i, j] else RED), ms=7 if W[i, j] else 5, mfc="none" if not W[i, j] else GREEN)
    ax.plot([R["si"]["loop.P"] / 1e5], [C(R["si"]["loop.T_R"])], "*", color=YEL, ms=15, mec="k", label="base case (in window)", zorder=5)
    from matplotlib.lines import Line2D
    hd = [Line2D([], [], marker="*", color=YEL, mec="k", ls="none", ms=11, label="base case"),
          Line2D([], [], marker="o", color=GREEN, ls="none", ms=7, label="recommended window"),
          Line2D([], [], marker="o", color=NAVY, mfc="none", ls="none", ms=6, label="feasible, > 1 % above min."),
          Line2D([], [], marker="x", color=RED, ls="none", ms=6, label="constraint violated")]
    op = R.get("sensitivity", {}).get("opt") or {}
    if op.get("P_opt"):
        ax.plot([op["P_opt"]], [C(R["si"]["loop.T_R"])], "D", color="w", mec="k", ms=7, zorder=6)
        hd.append(Line2D([], [], marker="D", color="w", mec="k", ls="none", ms=6, label="constrained optimum, %.1f bar" % op["P_opt"]))
    dp = (P.max() - P.min()) * 0.04; dt = (T.max() - T.min()) * 0.05
    ax.set_xlim(P.min() - dp, P.max() + dp); ax.set_ylim(T.min() - dt, T.max() + dt)
    ax.set_xlabel("loop pressure (bar a)"); ax.set_ylabel("reactor temperature (°C)")
    f.legend(handles=hd, loc="outside lower center", ncol=3, fontsize=8.5, frameon=False)
    ax.set_title("LCOM over loop pressure and reactor temperature (window: feasible and within 1 % of the feasible minimum)", fontsize=9)
    return f


def fig_mc(R):
    mc = R["sensitivity"]["mc"]
    y = np.array(mc["LCOM"], float)
    f = _fig(8.0); a1, a2 = f.subplots(1, 2, width_ratios=[1.3, 1])
    a1.hist(y, bins=40, color=NAVY, alpha=0.85)
    for p, col in (("10", HOT), ("50", GREEN), ("90", HOT)):
        a1.axvline(mc["pct"][p], color=col, ls="--", lw=1.2); a1.text(mc["pct"][p], a1.get_ylim()[1] * 0.92, "P" + p, color=col, fontsize=9)
    a1.axvline(R["si"]["economics.price_meoh"], color=RED, lw=1.2); a1.text(R["si"]["economics.price_meoh"], a1.get_ylim()[1] * 0.8, " market", color=RED, fontsize=9)
    a1.set_xlabel("LCOM (INR/kg)"); a1.set_ylabel("count (%d samples)" % mc["n"])
    cr = sorted(mc["corr"].items(), key=lambda t: abs(t[1]))
    import textwrap
    a2.barh(["\n".join(textwrap.wrap(k.split(" (")[0], 20)) for k, _ in cr], [v for _, v in cr], color=[HOT if v > 0 else COLD for _, v in cr])
    a2.set_xlabel("Spearman rank correlation"); a2.tick_params(axis="y", labelsize=7.5)
    return f


def fig_dyn(R, sc):
    d = R["control"]["dyn"][sc]; lg = d["log"]
    t = np.array(lg["t"]) / 60.0
    f = _fig(10.0); axs = f.subplots(2, 2, sharex=True)
    axs[0, 0].plot(t, np.array(lg["P"]) / 1e5, color=NAVY, label="true")
    axs[0, 0].plot(t, np.array(lg["P_meas"]) / 1e5, color=HOT, ls="--", lw=1.2, label="PIC-201 PV")
    for v, l, x, ha in ((82, "PAHH 82", t[-1], "right"), (78, "PAH 78", t[0], "left"), (65, "PAL 65", t[0], "left")):
        axs[0, 0].axhline(v, color=RED, ls=":", lw=0.8); axs[0, 0].text(x, v + 0.4, l, fontsize=7, color=RED, ha=ha)
    axs[0, 0].set_ylabel("loop pressure (bar a)"); axs[0, 0].legend(fontsize=7.5, loc="lower left")
    axs[0, 0].set_ylim(min(55, np.nanmin(np.array(lg["P"]) / 1e5) - 2), 88)
    axs[0, 1].plot(t, C(lg["T"]), color=HOT, label="bed"); axs[0, 1].plot(t, C(lg["Ts"]), color=AQUA, label="steam")
    axs[0, 1].set_ylabel("temperature (°C)"); axs[0, 1].legend(fontsize=7.5)
    axs[1, 0].plot(t, lg["L"], color=VIOLET); axs[1, 0].axhline(30, color=RED, ls=":", lw=0.8); axs[1, 0].axhline(15, color=RED, ls=":", lw=0.8)
    axs[1, 0].set_ylabel("drum level (%)"); axs[1, 0].set_xlabel("time (min)")
    axs[1, 1].plot(t, 100 * np.array(lg["feed"]), color=NAVY, label="feed (%)")
    axs[1, 1].plot(t, 100 * np.array(lg["prod"]) / R["control"]["params"]["prod0"], color=GREEN, label="production (%)")
    a2 = axs[1, 1].twinx(); a2.grid(False); a2.plot(t, lg["w_water"], color=HOT, lw=1.2); a2.set_ylabel("water in product (wt%)", color=HOT, fontsize=8.5)
    a2.axhline(0.10, color=RED, ls=":", lw=0.8); a2.spines["right"].set_visible(True); a2.tick_params(colors=HOT, labelsize=8)
    axs[1, 1].set_ylabel("%"); axs[1, 1].set_xlabel("time (min)"); axs[1, 1].legend(fontsize=7.5, loc="lower left")
    if d["esd_t"]:
        for ax in axs.flat:
            ax.axvline(d["esd_t"] / 60, color=RED, lw=1.0)
    return f


def fig_validation(R):
    rows = [r for r in R["validation"]["rows"] if isinstance(r.get("dev"), (int, float)) and r["dev"] is not None and r["status"] in ("PASS", "FAIL", "COMPARE")]
    f = _fig(max(8.0, 0.36 * len(rows) + 3.0)); ax = f.add_subplot()
    labs = [r["quantity"][:46] for r in rows]; vals = [100 * abs(r["dev"]) for r in rows]
    cols = [GREEN if r["status"] == "PASS" else (RED if r["status"] == "FAIL" else YEL) for r in rows]
    ax.barh(range(len(rows)), np.maximum(vals, 1e-6), color=cols)
    ax.set_xscale("log"); ax.set_yticks(range(len(rows))); ax.set_yticklabels(labs, fontsize=6.2)
    ax.invert_yaxis(); ax.set_xlabel("|deviation| (%), green PASS, amber COMPARE, red FAIL")
    return f


def fig_verification(rows):
    f = _fig(8.0); ax = f.add_subplot()
    d = np.array([max(abs(r["rel_dev"]), 1e-16) for r in rows])
    ax.semilogy(range(1, len(d) + 1), d, "o", color=NAVY, ms=4)
    ax.axhline(1e-4, color=RED, ls="--", lw=1); ax.text(1, 1.4e-4, "PASS limit 1e-4", color=RED, fontsize=9)
    ax.set_xlabel("quantity number (Appendix D)"); ax.set_ylabel("|relative deviation| hand vs software")
    return f


FIGS = {"fig_pfd": fig_pfd, "fig_pid": fig_pid, "fig_flow_process": lambda R: fig_flow_process(),
        "fig_flow_solver": lambda R: fig_flow_solver(), "fig_flow_automation": fig_flow_automation,
        "fig_convergence": fig_convergence, "fig_equilibrium": fig_equilibrium, "fig_tq": fig_tq, "fig_mccabe": fig_mccabe,
        "fig_duties": fig_duties, "fig_exergy": fig_exergy, "fig_scenarios": fig_scenarios, "fig_costs": fig_costs,
        "fig_validation": fig_validation}
SENS_FIGS = {"fig_oat_process": lambda R: fig_oat(R, "process"), "fig_oat_econ": lambda R: fig_oat(R, "price"),
             "fig_tornado": fig_tornado, "fig_grid": fig_grid, "fig_mc": fig_mc}


def save_all(R, outdir):
    for name, fn in FIGS.items():
        fn(R).savefig(os.path.join(outdir, name + ".png"), dpi=200)
    if "sensitivity" in R:
        for name, fn in SENS_FIGS.items():
            fn(R).savefig(os.path.join(outdir, name + ".png"), dpi=200)
    for sc in R["control"]["dyn"]:
        fig_dyn(R, sc).savefig(os.path.join(outdir, "fig_dyn_%s.png" % sc), dpi=200)
