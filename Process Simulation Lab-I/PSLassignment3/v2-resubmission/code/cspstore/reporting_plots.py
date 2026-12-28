"""Figures (statement Section 20 module reporting_plots). Every figure is a function of results.json (plain JSON types)
returning a matplotlib Figure (Figure API, no pyplot), shared by the GUI and the report."""
import os
import textwrap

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
SC_COL = {"Base": NAVY, "Alt A": HOT, "Alt B": GREEN, "Turndown 30 %": "#8c8c8c", "Winter cloudy day": VIOLET}
K0 = 273.15


def _fig(h=9.0, w=16.0):
    return Figure(figsize=(w / 2.54, h / 2.54), layout="constrained")


def C(T):
    return np.asarray(T, float) - K0


def _hours(ser):
    return np.asarray(ser["t"], float) / 3600.0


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


def _tank(ax, x, y, w, h, fill, col, label):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=col, lw=1.6))
    ax.add_patch(Rectangle((x, y), w, h * fill, fc=col, alpha=0.18, ec="none"))
    ax.add_patch(Polygon([(x, y + h), (x + w / 2, y + h + 0.6), (x + w, y + h)], fc="white", ec=col, lw=1.4))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=7.8)


# ------------------------------------------------------------------------------------------ schematics
def fig_pfd(R):
    S = {d["tag"]: d for d in R["base"]["streams"]}
    f = _fig(12.0, 17.0); ax = f.add_subplot(); ax.set_xlim(0, 34); ax.set_ylim(0, 24); ax.axis("off")
    ax.add_patch(Rectangle((0.2, 0.2), 33.6, 23.6, fill=False, ls="--", ec=RED, lw=1.0))
    ax.text(0.5, 23.2, "storage boundary: receiver salt circuit to steam-generator salt side", color=RED, fontsize=7)
    fs = 7.6
    # tower and receiver
    ax.add_patch(Rectangle((15.6, 4.0), 1.2, 14.0, fc="#F2F2F2", ec=GREY, lw=1.0))
    ax.text(16.2, 9.5, "tower\n%.0f m" % R["si"]["hydraulics.H_tower"], rotation=90, ha="center", va="center", fontsize=7, color=GREY)
    _box(ax, 14.6, 18.4, 3.2, 3.2, "R-1\nexternal\nreceiver\n%.0f MW" % (R["base"]["dp"]["Q_rec"] / 1e6), fc="#FFF4E5", ec=YEL, fs=fs)
    _box(ax, 10.4, 18.8, 2.6, 1.6, "V-101\ninlet vessel", fs=6.8)
    _tank(ax, 2.0, 2.0, 5.0, 6.0, 0.35, COLD, "T-101\ncold tank\n%.0f °C" % (R["si"]["salt.T_cold"] - K0))
    _tank(ax, 24.0, 2.0, 5.0, 6.0, 0.6, HOT, "T-201\nhot tank\n%.0f °C" % (R["si"]["salt.T_hot"] - K0))
    _box(ax, 7.8, 9.6, 2.6, 1.6, "P-101\n2+1 pumps", fs=fs)
    _box(ax, 25.0, 9.6, 2.6, 1.6, "P-201\n2+1 pumps", fs=fs)
    _box(ax, 19.4, 3.0, 2.4, 1.4, "PV-102\ndrag valve", fc="#FBE9E2", ec=HOT, fs=6.8)
    _box(ax, 29.8, 13.0, 3.4, 3.4, "E-401\nsteam\ngenerator\n%.0f MW" % (R["base"]["dp"]["Q_sgs"] / 1e6), fc="#E9F5EA", ec=GREEN, fs=fs)
    # charge loop
    _line(ax, [(4.5, 8.0), (4.5, 10.4), (7.8, 10.4)], COLD); _st(ax, 6.0, 11.0, "S1", COLD)
    _line(ax, [(10.4, 10.4), (11.7, 10.4), (11.7, 18.8)], COLD); _st(ax, 12.4, 13.0, "S2", COLD)
    _line(ax, [(13.0, 19.6), (14.6, 19.6)], COLD); _st(ax, 13.8, 20.3, "S3", COLD)
    _line(ax, [(17.8, 20.0), (18.6, 20.0), (18.6, 3.7), (19.4, 3.7)], HOT); _st(ax, 19.3, 19.0, "S4", HOT)
    _st(ax, 18.0, 6.0, "S5", HOT)
    _line(ax, [(21.8, 3.7), (23.0, 3.7), (23.0, 9.0), (26.5, 9.0), (26.5, 8.6)], HOT); _st(ax, 23.6, 8.0, "S6", HOT)
    # discharge loop
    _line(ax, [(27.6, 10.4), (28.4, 10.4)], HOT, arrow=False); _st(ax, 28.0, 7.6, "S7", HOT)
    _line(ax, [(28.4, 10.4), (28.4, 14.7), (29.8, 14.7)], HOT); _st(ax, 28.0, 12.6, "S8", HOT); _st(ax, 29.2, 15.4, "S9", HOT)
    _line(ax, [(31.5, 16.4), (31.5, 22.6), (5.6, 22.6), (5.6, 8.6)], COLD); _st(ax, 31.5, 18.8, "S10", COLD)
    _st(ax, 6.2, 20.0, "S11", COLD)
    # XV-103 diverter
    _line(ax, [(18.6, 15.0), (9.2, 15.0), (3.6, 15.0), (3.6, 8.6)], RED, lw=1.0, ls="--")
    ax.text(9.0, 15.4, "XV-103 divert to T-101 (start-up / off-spec)", fontsize=6.5, color=RED)
    # vents and waste
    _line(ax, [(26.5, 8.6), (26.5, 8.6)], GREY, arrow=False)
    _line(ax, [(25.0, 8.4), (24.0, 11.5)], GREY, lw=0.9); _st(ax, 23.6, 12.0, "S12", GREY)
    _line(ax, [(1.0, 9.6), (2.6, 8.4)], GREY, lw=0.9); _st(ax, 0.9, 10.1, "S13", GREY)
    _line(ax, [(0.6, 3.0), (2.0, 3.0)], GREEN, lw=1.0); _st(ax, 1.0, 3.6, "S14", GREEN)
    _line(ax, [(4.5, 2.0), (4.5, 0.8)], GREY, lw=1.0); _st(ax, 5.3, 1.2, "S15", GREY)
    # data box
    txt = "\n".join("%s  %.1f °C  %.2f bar  %.1f kg/s" % (k, S[k]["T"] - K0, S[k]["P"] / 1e5, S[k]["m"])
                    for k in ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9", "S10"))
    ax.text(8.4, 0.9, txt, fontsize=6.2, family="monospace", va="bottom",
            bbox=dict(boxstyle="round,pad=0.3", fc="#F7F9FB", ec=GREY, lw=0.6))
    return f


def _valve(ax, x, y, col=NAVY, s=0.35, ctrl=False):
    ax.add_patch(Polygon([(x - s, y - s * 0.7), (x - s, y + s * 0.7), (x + s, y - s * 0.7), (x + s, y + s * 0.7)], fc="white", ec=col, lw=1.1))
    if ctrl:
        ax.plot([x, x], [y, y + 0.7], color=col, lw=0.9); ax.add_patch(Circle((x, y + 0.95), 0.25, fc="white", ec=col, lw=0.9))


def _inst(ax, x, y, tag, col=NAVY, sis=False):
    if sis:
        ax.add_patch(Polygon([(x - 0.95, y), (x - 0.5, y + 0.7), (x + 0.5, y + 0.7), (x + 0.95, y), (x + 0.5, y - 0.7),
                              (x - 0.5, y - 0.7)], fc="#FDECEA", ec=RED, lw=1.0))
    else:
        ax.add_patch(Circle((x, y), 0.78, fc="white", ec=col, lw=1.0))
    ax.text(x, y, tag.replace("-", "\n"), ha="center", va="center", fontsize=4.8, color=RED if sis else col)


def fig_pid(R):
    """P&ID-level sketch of the receiver circuit and the hot tank: isolation, control and check valves, drains, vents,
    relief, 2oo3 level and temperature voting, SIS final elements (red)."""
    f = _fig(13.0, 17.0); ax = f.add_subplot(); ax.set_xlim(0, 34); ax.set_ylim(0, 26); ax.axis("off")
    _tank(ax, 2.0, 2.2, 6.0, 6.8, 0.4, COLD, "T-101\nA516-70\nheaters H-101A/B")
    _tank(ax, 24.0, 2.2, 6.0, 6.8, 0.65, HOT, "T-201\nSS347H\nheaters H-201A/B")
    _box(ax, 9.0, 10.5, 2.8, 1.8, "P-101A/B/C\nVFD", fs=7)
    _box(ax, 25.6, 10.5, 2.8, 1.8, "P-201A/B/C", fs=7)
    _box(ax, 14.8, 20.0, 3.6, 3.4, "R-1 receiver\n2 paths x 9 panels", fc="#FFF4E5", ec=YEL, fs=7)
    _box(ax, 10.6, 20.4, 2.4, 1.6, "V-101", fs=7)
    # lines
    ax.plot([5, 5, 9], [9.6, 11.4, 11.4], color=COLD, lw=1.4)
    ax.plot([11.8, 12.6, 12.6, 11.8, 11.8], [11.4, 11.4, 21.2, 21.2, 21.2], color=COLD, lw=1.4)
    ax.plot([13.0, 14.8], [21.2, 21.2], color=COLD, lw=1.4)
    ax.plot([18.4, 19.6, 19.6, 21.0], [21.6, 21.6, 4.6, 4.6], color=HOT, lw=1.4)
    ax.plot([22.0, 23.0, 23.0, 27.0, 27.0], [4.6, 4.6, 10.0, 10.0, 9.6], color=HOT, lw=1.4)
    ax.plot([28.4, 29.6, 29.6, 33.4], [11.4, 11.4, 15.0, 15.0], color=HOT, lw=1.4)
    ax.text(33.3, 15.5, "to E-401", fontsize=6.8, ha="right")
    # valves
    _valve(ax, 12.6, 15.0, COLD); ax.text(13.1, 15.0, "check", fontsize=5.8)
    _valve(ax, 21.5, 4.6, HOT, ctrl=True); ax.text(21.5, 3.2, "PV-102 (PIC-102)", fontsize=6.2, ha="center")
    _valve(ax, 19.6, 14.0, RED, ctrl=True); ax.plot([19.6, 7.0, 7.0], [14.0, 14.0, 9.6], color=RED, lw=1.0, ls="--")
    ax.text(13.6, 14.35, "XV-103 divert (fail to T-101)", fontsize=6.0, color=RED)
    _valve(ax, 16.6, 19.0, RED, ctrl=True); ax.text(16.6, 17.6, "XV-106/107 drains\n(fail open)", fontsize=5.8, color=RED, ha="center")
    _valve(ax, 18.0, 24.4, RED, ctrl=True); ax.text(19.0, 24.9, "XV-105 vent (fail open)", fontsize=5.8, color=RED)
    _valve(ax, 29.6, 13.0, NAVY, ctrl=True); ax.text(30.1, 12.4, "FV-203 min-flow", fontsize=5.8)
    _valve(ax, 27.0, 9.95, NAVY); ax.text(27.4, 9.3, "manual isolation", fontsize=5.6)
    # instruments
    _inst(ax, 21.8, 22.6, "TT-101ABC"); _inst(ax, 23.4, 22.6, "TIC-101")
    _inst(ax, 14.2, 24.4, "TT-102ABC"); _inst(ax, 12.6, 24.4, "TAHH-102S", sis=True)
    _inst(ax, 10.9, 16.4, "FT-101ABC"); _inst(ax, 10.9, 18.3, "FALL-101S", sis=True)
    _inst(ax, 21.0, 19.2, "PT-102"); _inst(ax, 22.6, 19.2, "PALL-102S", sis=True)
    _inst(ax, 31.2, 7.6, "LT-201ABC"); _inst(ax, 33.0, 7.6, "LAHH-201S", sis=True); _inst(ax, 31.2, 5.6, "LIC-201")
    _inst(ax, 31.2, 3.6, "TIC-203")
    _inst(ax, 0.9, 7.6, "LT-101ABC"); _inst(ax, 0.9, 5.6, "LALL-101S", sis=True); _inst(ax, 0.9, 3.6, "TIC-103")
    _inst(ax, 7.8, 13.0, "SIC-101")
    ax.plot([24.0, 30.4], [7.6, 7.6], color=NAVY, lw=0.6, ls=":"); ax.plot([8.0, 0.9], [7.6, 7.6], color=NAVY, lw=0.6, ls=":")
    # relief/vents
    ax.plot([27, 27], [9.6 + 0.6, 9.6 + 0.6], color=GREY)
    ax.text(0.3, 1.25, "Red = SIS (independent sensors, 2oo3 voting, de-energise-to-trip); blue = BPCS", fontsize=6.2, color=RED)
    ax.text(0.3, 0.65, "All salt lines heat traced and insulated, sloped >= 1:100 to drain to the tanks", fontsize=6.2, color=GREY)
    ax.text(0.3, 0.05, "Tank vents: open roof vents with salt-vapour knock-out; no PSV (atmospheric tank, API 2000 venting)",
            fontsize=6.2, color=GREY)
    return f


def _flow(ax, items, x0, y_top, w, h, gap, fs=8.2):
    ys = []
    for i, (txt, kind) in enumerate(items):
        y = y_top - i * (h + gap)
        fc, ec = {"io": ("#E9F5EA", GREEN), "dec": ("#FFF4E5", YEL), "p": ("#E8EEF4", NAVY), "err": ("#FDECEA", RED)}[kind]
        _box(ax, x0, y, w, h, txt, fc=fc, ec=ec, fs=fs)
        ys.append(y)
        if i:
            _arrow(ax, (x0 + w / 2, ys[i - 1]), (x0 + w / 2, y + h))
    return ys


def fig_flow_process():
    f = _fig(10.0, 16.0); ax = f.add_subplot(); ax.set_xlim(0, 32); ax.set_ylim(2.5, 24); ax.axis("off")
    items = [("Sun-up: heliostat field focuses on R-1 (flux > minimum)", "io"),
             ("P-101 lifts cold salt %.0f m; receiver heats it to %.0f °C" % (0, 0), "p"),
             ("Downcomer + PV-102 drag valve\nreturn hot salt to T-201", "p"),
             ("T-201 stores hot salt (level rises, cold level falls)", "p"),
             ("P-201 feeds E-401 steam generator on demand", "p"),
             ("Cooled salt returns to T-101", "io")]
    items[1] = ("P-101 lifts cold salt to the receiver;\nR-1 heats it to the set point", "p")
    ys = _flow(ax, items, 1.0, 20.6, 14.0, 2.4, 1.2, 8.0)
    side = [("Night / cloud: receiver drained,\ntanks held hot by heaters", "dec"),
            ("Storage full: LIC-201 defocuses\nthe field (curtailment)", "dec"),
            ("Storage empty: LALL-201 stops P-201 (unmet demand)", "err"),
            ("Losses: tank walls, roofs, floors\n(cooled foundation), lines", "err")]
    _flow(ax, side, 17.0, 20.6, 14.0, 2.4, 1.2, 8.0)
    return f


def fig_flow_solver():
    f = _fig(14.0, 16.0); ax = f.add_subplot(); ax.set_xlim(0, 32); ax.set_ylim(0, 28); ax.axis("off")
    items = [("Read case + database; unit conversion; range and consistency checks", "io"),
             ("Size tanks (API 650), pipes (velocity), loss tables (Brent surface T)", "p"),
             ("Build hydraulic table: Colebrook (Brent) + receiver panels", "p"),
             ("Design day, dt = 60 s: dispatch, receiver, curtailment, losses", "p"),
             ("Midnight state converged? (Wegstein on M_h, T_h, T_c)", "dec"),
             ("Design point: Wegstein on receiver flow (pump heating)", "p"),
             ("Balances: mass, energy, entropy, exergy closure", "dec"),
             ("Equipment, utilities, CAPEX/OPEX, LCOS, constraints", "io")]
    ys = _flow(ax, items, 1.0, 24.6, 17.0, 2.2, 0.85, 7.8)
    _box(ax, 21.0, ys[4], 9.5, 2.2, "no: status INFEASIBLE\n(reason reported,\nno fallback)", fc="#FDECEA", ec=RED, fs=7.6)
    _arrow(ax, (18.0, ys[4] + 1.1), (21.0, ys[4] + 1.1), RED)
    _box(ax, 21.0, ys[2], 9.5, 2.2, "Alt A thermocline:\nSchumann 1-D, periodic day,\nbisection on D", fc="#FFF4E5", ec=YEL, fs=7.6)
    _arrow(ax, (18.0, ys[3] + 1.1), (21.0, ys[2] + 1.1), YEL, ls="--")
    _box(ax, 21.0, ys[6], 9.5, 2.2, "closure > 1e-6:\nstop and report", fc="#FDECEA", ec=RED, fs=7.6)
    _arrow(ax, (18.0, ys[6] + 1.1), (21.0, ys[6] + 1.1), RED)
    return f


def fig_flow_automation(R):
    f = _fig(13.0, 17.0); ax = f.add_subplot(); ax.set_xlim(0, 34); ax.set_ylim(0, 26); ax.axis("off")
    pos = {"TANK_HOLD": (1.0, 21.0), "LINE_PREHEAT": (9.5, 21.0), "RECEIVER_PREHEAT": (18.0, 21.0), "RECEIVER_FILL": (26.5, 21.0),
           "CHARGE": (26.5, 15.0), "CHARGE_DISCHARGE": (18.0, 15.0), "CLOUD_HOLD": (9.5, 15.0), "RECEIVER_DRAIN": (18.0, 9.0),
           "DISCHARGE": (9.5, 9.0), "TURNDOWN": (1.0, 15.0), "HOLD": (26.5, 9.0), "ESD": (26.5, 3.0),
           "COLD_STANDBY": (1.0, 9.0), "MAINTENANCE": (1.0, 3.0)}
    w, h = 6.6, 2.4
    for st, (x, y) in pos.items():
        fc, ec = ("#FDECEA", RED) if st == "ESD" else (("#FFF4E5", YEL) if st in ("CLOUD_HOLD", "HOLD", "TURNDOWN") else ("#E8EEF4", NAVY))
        _box(ax, x, y, w, h, st.replace("_", " "), fc=fc, ec=ec, fs=7.6)
    path = R["control"]["sequence_log"]["path"]

    def mid(s, side):
        x, y = pos[s]
        return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "t": (x + w / 2, y + h), "b": (x + w / 2, y)}[side]
    edges = [("TANK_HOLD", "LINE_PREHEAT", "r", "l"), ("LINE_PREHEAT", "RECEIVER_PREHEAT", "r", "l"),
             ("RECEIVER_PREHEAT", "RECEIVER_FILL", "r", "l"), ("RECEIVER_FILL", "CHARGE", "b", "t"),
             ("CHARGE", "CHARGE_DISCHARGE", "l", "r"), ("CHARGE_DISCHARGE", "CLOUD_HOLD", "l", "r"), ("CLOUD_HOLD", "RECEIVER_DRAIN", "b", "l"),
             ("CHARGE_DISCHARGE", "RECEIVER_DRAIN", "b", "t"), ("RECEIVER_DRAIN", "DISCHARGE", "l", "r"),
             ("DISCHARGE", "TANK_HOLD", "t", "b"), ("CHARGE", "HOLD", "b", "t"), ("HOLD", "ESD", "b", "t"),
             ("TURNDOWN", "TANK_HOLD", "t", "b"), ("COLD_STANDBY", "MAINTENANCE", "b", "t")]
    for a, b, sa, sb in edges:
        col = RED if b == "ESD" else NAVY
        _arrow(ax, mid(a, sa), mid(b, sb), col)
    ax.text(17.0, 0.6, "Normal daily path: " + " > ".join(p.replace("_", " ").title() for p in path[:6]) + " ...",
            fontsize=6.6, ha="center", color=GREY)
    ax.text(17.0, 1.6, "Any SIS cause (2oo3 wall TAHH, FALL, PALL, LAHH, LALL, power loss, push button) > ESD from every state",
            fontsize=6.8, ha="center", color=RED)
    return f


# ------------------------------------------------------------------------------------------ design day
def fig_day_power(R, key="base"):
    B = R[key]; s = B["series"]; t = _hours(s)
    f = _fig(9.0); ax = f.add_subplot()
    ax.fill_between(t, 0, np.array(s["Q_av"]) / 1e6, color=YEL, alpha=0.25, label="available at receiver")
    ax.plot(t, np.array(s["Q_rec"]) / 1e6, color=HOT, label="absorbed (after curtailment)")
    ax.plot(t, np.array(s["Q_sgs"]) / 1e6, color=GREEN, label="steam generator")
    ax.set_xlabel("time of day (h)"); ax.set_ylabel("thermal power (MW)"); ax.set_xlim(0, 24); ax.set_xticks(range(0, 25, 3))
    ax.legend(loc="upper left", fontsize=8.5)
    return f


def fig_day_levels(R, key="base"):
    B = R[key]; s = B["series"]; t = _hours(s)
    f = _fig(9.0); ax = f.add_subplot()
    ax.plot(t, s["L_h"], color=HOT, label="T-201 hot tank"); ax.plot(t, s["L_c"], color=COLD, label="T-101 cold tank")
    hl, hh = R["si"]["tanks.h_heel"], R["si"]["tanks.H_liq"]
    ax.axhline(hl, color=RED, ls=":", lw=1.0); ax.text(19.0, hl + 0.25, "heel %.1f m" % hl, color=RED, fontsize=8)
    ax.axhline(hh, color=RED, ls=":", lw=1.0); ax.text(0.2, hh - 0.6, "maximum %.1f m" % hh, color=RED, fontsize=8)
    ax2 = ax.twinx(); ax2.grid(False); ax2.spines["right"].set_visible(True)
    ax2.plot(t, 100 * np.array(s["SOC"]), color=GREEN, lw=1.2, ls="--", label="state of charge"); ax2.set_ylabel("state of charge (%)", color=GREEN)
    ax2.set_ylim(-5, 105)
    ax.set_xlabel("time of day (h)"); ax.set_ylabel("salt level (m)"); ax.set_xlim(0, 24); ax.set_xticks(range(0, 25, 3))
    ax.legend(loc="center left", fontsize=8.5)
    return f


def fig_day_temps(R, key="base"):
    B = R[key]; s = B["series"]; t = _hours(s)
    f = _fig(9.0); axs = f.subplots(1, 2)
    axs[0].plot(t, C(s["T_h"]), color=HOT, label="hot tank"); axs[0].set_ylabel("hot tank (°C)")
    axs[1].plot(t, C(s["T_c"]), color=COLD, label="cold tank"); axs[1].set_ylabel("cold tank (°C)")
    for a in axs:
        a.set_xlabel("time of day (h)"); a.set_xlim(0, 24); a.set_xticks(range(0, 25, 6))
        a.ticklabel_format(axis="y", useOffset=False)
    return f


# ------------------------------------------------------------------------------------------ hydraulics
def fig_hgl(R):
    pts = R["base"]["hgl"]
    f = _fig(9.0); ax = f.add_subplot()
    x = [p["x"] for p in pts]; P = [p["P"] / 1e5 for p in pts]
    ax.plot(x, P, "-o", color=NAVY, ms=4, label="pressure")
    offs = {"PV-102 inlet": (-20, 4), "T-101 bottom": (8, -3)}
    xe = max(x); data_lab = {"PV-102 outlet": (xe * 0.89, max(P) * 0.095), "T-201 roof nozzle": (xe * 0.89, max(P) * 0.03)}
    for p in pts:
        o = offs.get(p["point"]); d = data_lab.get(p["point"])
        if d:       # the two end points sit close together: labels to the left, in the empty band above the axis
            ax.annotate(p["point"], (p["x"], p["P"] / 1e5), textcoords="data", xytext=d, fontsize=7.2, ha="right", va="center",
                        arrowprops=dict(arrowstyle="-", color=GREY, lw=0.5))
            continue
        ax.annotate(p["point"], (p["x"], p["P"] / 1e5), textcoords="offset points", xytext=o or (4, 6), fontsize=7.2,
                    ha="right" if o and o[0] < 0 else "left", va="center" if o else "baseline",
                    arrowprops=dict(arrowstyle="-", color=GREY, lw=0.5) if o and o[0] < 0 else None)
    ax2 = ax.twinx(); ax2.grid(False); ax2.spines["right"].set_visible(True)
    ax2.plot(x, [p["z"] for p in pts], color=GREY, ls="--", lw=1.2); ax2.set_ylabel("elevation (m)", color=GREY)
    ax.set_xlabel("distance along the charge circuit (m)"); ax.set_ylabel("pressure (bar a)")
    ax.set_ylim(0, max(P) * 1.18)
    return f


def fig_system_curves(R):
    B = R["base"]; ht = B["hyd_tab"]; dp = B["dp"]
    f = _fig(9.0); axs = f.subplots(1, 2)
    m = np.array(ht["m_c"]); Hg = np.array(ht["Hg_c"])
    for L, ls in ((R["si"]["tanks.h_heel"], "-"), (R["si"]["tanks.H_liq"], "--")):
        axs[0].plot(m, Hg - L, color=COLD, ls=ls, label="system, cold level %.0f m" % L)
    axs[0].plot([dp["m_rec"]], [B["hc"]["H_pump"]], "o", color=RED, label="design point")
    axs[0].set_xlabel("receiver flow (kg/s)"); axs[0].set_ylabel("P-101 head (m)"); axs[0].legend(fontsize=7.5)
    m = np.array(ht["m_d"]); Hg = np.array(ht["Hg_d"])
    for L, ls in ((R["si"]["tanks.h_heel"], "-"), (R["si"]["tanks.H_liq"], "--")):
        axs[1].plot(m, Hg - L, color=HOT, ls=ls, label="system, hot level %.0f m" % L)
    axs[1].plot([dp["m_sgs"]], [B["hd"]["H_pump"]], "o", color=RED, label="design point")
    axs[1].set_xlabel("steam-generator flow (kg/s)"); axs[1].set_ylabel("P-201 head (m)"); axs[1].legend(fontsize=7.5)
    return f


def fig_segments(R):
    seg = R["base"]["sizing"]["segments"]
    f = _fig(8.5); ax = f.add_subplot()
    lab = [s["seg"].replace("_", " ") for s in seg]
    ax.barh(lab, [s["dp_f"] / 1e3 for s in seg], color=[COLD if s["T"] < 700 else HOT for s in seg])
    rc = R["base"]["hc"]["receiver"]["dp"] / 1e3
    ax.barh(["receiver panels"], [rc], color=YEL)
    ax.invert_yaxis(); ax.set_xlabel("frictional pressure drop (kPa)")
    return f


# ------------------------------------------------------------------------------------------ tanks
def fig_tank_loss(R):
    T = R["base"]["sizing"]["tanks"]
    f = _fig(8.5); ax = f.add_subplot()
    parts = [("Q_wall_wet", "wall (wetted)", HOT), ("Q_wall_dry", "wall (ullage)", YEL), ("Q_roof", "roof", AQUA), ("Q_floor", "floor", GREY)]
    names = list(T.keys()); left = np.zeros(len(names))
    for k, lab, col in parts:
        v = np.array([T[n]["loss"][k] / 1e3 for n in names])
        ax.barh(names, v, left=left, color=col, label=lab); left += v
    for i, n in enumerate(names):
        ax.text(left[i] + 2, i, "%.0f kW" % left[i], va="center", fontsize=8.5)
    ax.set_xlabel("heat loss at mean daily state (kW)"); ax.legend(fontsize=8, loc="upper right"); ax.set_xlim(0, left.max() * 1.3)
    return f


def fig_shell(R):
    T = R["base"]["sizing"]["tanks"]
    f = _fig(8.5); ax = f.add_subplot()
    for i, (n, tk) in enumerate(T.items()):
        cs = tk["courses"]
        y = np.cumsum([0] + [c["height"] for c in cs])
        xs, ys = [], []
        for cc, y0, y1 in zip(cs, y[:-1], y[1:]):
            xs += [cc["t"], cc["t"]]; ys += [y0, y1]
        ax.plot(xs, ys, color=[HOT, COLD, VIOLET][i], label="%s tank, D %.1f m" % (n, tk["D"]))
        ax.plot([c["t_design"] for c in cs], [0.5 * (a + b) for a, b in zip(y[:-1], y[1:])], "o", ms=3.5, color=[HOT, COLD, VIOLET][i])
    ax.axvline(45, color=RED, ls=":", lw=1); ax.text(45.3, 1, "45 mm limit", color=RED, fontsize=8, rotation=90)
    ax.set_xlabel("shell thickness (mm): line = selected, dot = design (one-foot method)"); ax.set_ylabel("height above floor (m)")
    ax.legend(fontsize=8)
    return f


# ------------------------------------------------------------------------------------------ balances
def fig_energy(R):
    B = R["base"]
    f = _fig(9.0); axs = f.subplots(1, 2, width_ratios=[1, 1.4])
    ei = {k: v / 3.6e9 for k, v in B["E_in"].items() if abs(v) > 1}
    eo = {k: v / 3.6e9 for k, v in B["E_out"].items() if abs(v) > 1}
    axs[0].bar(["in", "out"], [sum(ei.values()), sum(eo.values())], color=[HOT, GREEN])
    axs[0].set_ylabel("MWh per design day"); axs[0].set_ylim(0, max(sum(ei.values()), sum(eo.values())) * 1.12)
    for i, v in enumerate([sum(ei.values()), sum(eo.values())]):
        axs[0].text(i, v * 1.01, "%.1f" % v, ha="center", fontsize=8.5)
    small = {k: v for k, v in eo.items() if "Steam" not in k}
    small.update({k: v for k, v in ei.items() if "Receiver" not in k})
    ks = list(small.keys())
    axs[1].barh(["\n".join(textwrap.wrap(k, 22)) for k in ks], [small[k] for k in ks],
                color=[GREEN if k in eo else HOT for k in ks])
    axs[1].invert_yaxis(); axs[1].set_xlabel("MWh/d (small terms)"); axs[1].tick_params(axis="y", labelsize=7.4)
    return f


def fig_exergy(R):
    rows = R["base"]["exergy"]["rows"]
    f = _fig(10.0); ax = f.add_subplot()
    rows = sorted(rows, key=lambda r: -r["E_D"])
    ax.barh(["\n".join(textwrap.wrap("%s %s" % (r["tag"], r["name"]), 34))[:80] for r in rows], [r["E_D"] / 3.6e9 for r in rows], color=NAVY)
    for i, r in enumerate(rows):
        ax.text(r["E_D"] / 3.6e9 * 1.01 + 0.2, i, "%.1f %%" % (100 * r["share"]), va="center", fontsize=8)
    ax.invert_yaxis(); ax.set_xlabel("exergy destruction E_D = T0 S_gen (MWh/d)"); ax.tick_params(axis="y", labelsize=7.2)
    ax.set_xlim(0, max(r["E_D"] for r in rows) / 3.6e9 * 1.2)
    return f


def fig_convergence(R):
    B = R["base"]
    f = _fig(8.5); axs = f.subplots(1, 2)
    h = B["conv"].get("history", [])
    axs[0].semilogy(range(1, len(h) + 1), np.maximum(h, 1e-16), "o-", color=NAVY)
    axs[0].set_xlabel("design-day iteration"); axs[0].set_ylabel("midnight-state residual")
    axs[0].axhline(1e-9, color=RED, ls=":", lw=1)
    for k, col in (("conv_rec", HOT), ("conv_dis", GREEN)):
        hh = B["dp"][k]["history"]
        axs[1].semilogy(range(1, len(hh) + 1), np.maximum(hh, 1e-16), "o-", color=col, label=k.replace("conv_", ""))
    axs[1].set_xlabel("design-point iteration"); axs[1].set_ylabel("relative flow change"); axs[1].legend(fontsize=8)
    return f


# ------------------------------------------------------------------------------------------ alternatives and economics
def fig_scenarios(R):
    sc = {k: v for k, v in R["scenarios"].items() if v["status"] == "OK"}
    names = list(sc.keys())
    f = _fig(10.5); axs = f.subplots(2, 2)
    cols = [SC_COL.get(n, GREY) for n in names]
    lab = ["\n".join(textwrap.wrap(n, 10)) for n in names]
    for ax, key, yl in ((axs[0, 0], "lcos", "LCOS (INR/kWh_th)"), (axs[0, 1], "capex_MINR", "CAPEX (M INR)"),
                        (axs[1, 0], "eta_ex", "exergy efficiency"), (axs[1, 1], "loss_pct_day", "tank loss (% of capacity per day)")):
        v = [sc[n][key] for n in names]
        ax.bar(lab, v, color=cols); ax.set_ylabel(yl, fontsize=9.5); ax.tick_params(axis="x", labelsize=7.4)
        if key == "eta_ex":
            ax.set_ylim(min(v) - 0.02, 1.0)
    return f


def fig_costs(R):
    B = R["base"]
    f = _fig(9.0); axs = f.subplots(1, 2, width_ratios=[1.3, 1])
    cap = B["capex"]
    items = [("salt", "salt"), ("tanks", "tanks"), ("pumps", "pumps"), ("piping", "piping")]
    vals = [cap[k] / 1e6 for k, _ in items]
    other = cap["direct"] / 1e6 - sum(vals)
    lab = [l for _, l in items] + ["heaters, valve", "indirects", "contingency"]
    vals += [other, (cap["ic"] + cap["elec"] + cap["civil"] + cap["eng"] + cap["first_fill"]) / 1e6, cap["contingency"] / 1e6]
    axs[0].barh(lab, vals, color=[HOT, NAVY, AQUA, VIOLET, GREY, YEL, RED]); axs[0].invert_yaxis()
    axs[0].set_xlabel("CAPEX (M INR), total %.0f" % (cap["total"] / 1e6))
    op = B["opex"]["rows"]
    axs[1].barh(["\n".join(textwrap.wrap(r["item"], 18)) for r in op], [r["cost"] / 1e6 for r in op],
                color=[GREEN if r["type"] == "fixed" else HOT for r in op])
    axs[1].invert_yaxis(); axs[1].set_xlabel("OPEX (M INR/y)"); axs[1].tick_params(axis="y", labelsize=7.2)
    return f


def fig_thermocline(R):
    A = R.get("alt_a")
    f = _fig(9.5); axs = f.subplots(1, 2)
    if not A:
        axs[0].text(0.5, 0.5, "Alt A not solved", ha="center"); return f
    tc = A["thermocline"]
    z = np.linspace(1, 0, len(tc["Tf"])) * tc["bp"]["H_bed"]      # cell 0 is the top of the bed
    prof = tc["profiles"] or {}
    keys = sorted(prof.keys())
    cm = mpl.colormaps["viridis"]
    sel = keys[::max(1, len(keys) // 6)]
    for i, k in enumerate(sel):
        axs[0].plot(C(prof[k]), z, color=cm(i / max(len(sel) - 1, 1)), lw=1.4, label=k)
    axs[0].set_xlabel("salt temperature (°C)"); axs[0].set_ylabel("height in bed (m)"); axs[0].legend(fontsize=6.5, ncol=2)
    lg = tc["sizing_log"]
    axs[1].plot([r["D"] for r in lg], [100 * r["unmet_frac"] for r in lg], "o", color=HOT)
    axs[1].set_xlabel("thermocline tank diameter (m)"); axs[1].set_ylabel("unmet demand (%)")
    axs[1].axvline(tc["D"], color=NAVY, ls="--", lw=1); axs[1].text(tc["D"], axs[1].get_ylim()[1] * 0.9, " selected %.2f m" % tc["D"], fontsize=8)
    return f


def fig_day_compare(R):
    f = _fig(9.5); axs = f.subplots(1, 2)
    for n, v in R["scenarios"].items():
        if v["status"] != "OK" or v.get("concept") != "two-tank":
            continue
        s = v["series"]; t = _hours(s)
        st = dict(lw=2.6, ls="--") if n == "Base" else dict(lw=1.4)
        axs[0].plot(t, s["L_h"], color=SC_COL.get(n, GREY), label=n, **st)
        axs[1].plot(t, np.array(s["Q_sgs"]) / 1e6, color=SC_COL.get(n, GREY), label=n, **st)
    axs[0].set_ylabel("hot-tank level (m)"); axs[1].set_ylabel("steam-generator duty (MW)")
    for a in axs:
        a.set_xlabel("time of day (h)"); a.set_xlim(0, 24); a.set_xticks(range(0, 25, 6))
    axs[0].legend(fontsize=7)
    return f


# ------------------------------------------------------------------------------------------ sensitivity
def fig_oat(R, which="economic"):
    oat = R["sensitivity"]["oat"]
    if which == "economic":
        keys = list(oat.keys())[:8]
    else:
        keys = list(oat.keys())[8:]
    f = _fig(15.0); axs = f.subplots(2, 4)
    base = R["base"]["kpi"]["lcos"]
    for ax, k in zip(axs.flat, keys):
        d = oat[k]
        ok = [p for p in d["points"] if p["feasible"]]
        x = [p["x"] for p in ok]; y = [p["lcos"] for p in ok]
        ax.plot(x, y, "-", color=NAVY, lw=1.5)
        for p in ok:
            ax.plot(p["x"], p["lcos"], "o", ms=4.5, color=RED if p["violations"] else NAVY)
        ax.axhline(base, color=GREY, ls=":", lw=0.8)
        ax.set_title("\n".join(textwrap.wrap(k, 22)), fontsize=8.5)
        ax.set_xlabel(d["unit"], fontsize=8); ax.tick_params(labelsize=7.5)
    axs[0, 0].set_ylabel("LCOS (INR/kWh)", fontsize=9); axs[1, 0].set_ylabel("LCOS (INR/kWh)", fontsize=9)
    return f


def fig_tornado(R):
    t = R["sensitivity"]["tornado"]
    rows = t["rows"][:12][::-1]
    f = _fig(10.0); ax = f.add_subplot()
    b = t["base"]
    for i, r in enumerate(rows):
        lo, hi = r["lcos_low"] - b, r["lcos_high"] - b
        ax.barh(i, lo, color=COLD); ax.barh(i, hi, color=HOT)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(["%s (%g-%g)" % (r["param"], r["low_x"], r["high_x"]) for r in rows], fontsize=7.8)
    ax.axvline(0, color="k", lw=0.8); ax.set_xlabel("change in LCOS from base %.3f INR/kWh (blue low end, red high end)" % b, fontsize=9)
    return f


def fig_grid(R):
    g = R["sensitivity"]["grid"]
    L = np.array([[np.nan if v is None else v for v in row] for row in g["lcos"]], float)
    F = np.array(g["feasible"], bool)
    f = _fig(10.0); ax = f.add_subplot()
    im = ax.imshow(L, origin="lower", cmap="viridis_r", aspect="auto")
    ax.set_xticks(range(len(g["H_liq"]))); ax.set_xticklabels(g["H_liq"]); ax.set_yticks(range(len(g["T_hot"]))); ax.set_yticklabels(g["T_hot"])
    ax.set_xlabel("maximum salt height (m)"); ax.set_ylabel("hot-tank temperature (°C)")
    for i in range(L.shape[0]):
        for j in range(L.shape[1]):
            txt = "%.3f" % L[i, j] if np.isfinite(L[i, j]) else "n/a"
            ax.text(j, i, txt + ("" if F[i, j] else "\nx"), ha="center", va="center", fontsize=7.4,
                    color="white" if np.isfinite(L[i, j]) and L[i, j] > np.nanmean(L) else "black")
    ax.grid(False)
    f.colorbar(im, ax=ax, label="LCOS (INR/kWh_th); x = a constraint is violated")
    return f


def fig_opt(R):
    o = R["sensitivity"]["opt"]
    f = _fig(8.5); axs = f.subplots(1, 3)
    for ax, k, xl in ((axs[0], "velocity", "pipe design velocity (m/s)"), (axs[1], "insulation", "hot-tank insulation (m)"),
                      (axs[2], "H_liq", "maximum salt height (m)")):
        pts = [p for p in o[k]["points"] if p["feasible"]]
        ax.plot([p["x"] for p in pts], [p["lcos"] for p in pts], "-", color=NAVY, lw=1.4)
        for p in pts:
            ax.plot(p["x"], p["lcos"], "o", ms=3.5, color=RED if p["violations"] else NAVY)
        b = o[k]["best"]
        if b:
            ax.plot(b["x"], b["lcos"], "*", ms=12, color=GREEN)
        ax.set_xlabel(xl, fontsize=8.5); ax.tick_params(labelsize=7.5)
    axs[0].set_ylabel("LCOS (INR/kWh)")
    return f


def fig_mc(R):
    mc = R["sensitivity"]["mc"]
    f = _fig(9.0); a1, a2 = f.subplots(1, 2)
    a1.hist(mc["lcos"], bins=40, color=NAVY, alpha=0.85)
    for q, ls in (("p10", ":"), ("p50", "-"), ("p90", ":")):
        a1.axvline(mc[q], color=RED, ls=ls, lw=1.1)
    a1.set_xlabel("LCOS (INR/kWh_th)"); a1.set_ylabel("count (%d samples)" % mc["n"])
    cr = sorted(mc["corr"].items(), key=lambda t: abs(t[1]))
    a2.barh([k for k, _ in cr], [v for _, v in cr], color=[HOT if v > 0 else COLD for _, v in cr])
    a2.set_xlabel("Spearman rank correlation"); a2.tick_params(axis="y", labelsize=7.5)
    return f


# ------------------------------------------------------------------------------------------ dynamics
def fig_dyn(R, sc):
    d = R["control"]["dyn"][sc]
    if sc == "heater_fail":
        f = _fig(8.5); ax = f.add_subplot()
        for k, col, lab in (("standby", GREEN, "with standby bank (TAL-103 starts H-101B)"), ("no_standby", RED, "no standby bank")):
            s = d["series"][k]
            ax.plot(np.array(s["t"]) / 3600, C(s["T"]), color=col, label=lab)
        Tset = R["si"]["salt.T_heat_set"] - K0
        for v, l in ((Tset - 10, "TAL-103"), (Tset - 20, "TALL-103"), (238, "crystallisation onset 238 °C")):
            ax.axhline(v, color=RED, ls=":", lw=0.8); ax.text(1, v + 0.6, l, fontsize=7.5, color=RED)
        ax.set_xlabel("time after heater failure (h)"); ax.set_ylabel("cold-tank salt (°C)"); ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
        return f
    s = d["series"]; t = np.array(s["t"]) / 60.0; p = d["params"]
    f = _fig(10.5); axs = f.subplots(2, 2, sharex=True)
    axs[0, 0].plot(t, C(s["T_ro"]), color=HOT, label="receiver outlet")
    axs[0, 0].plot(t, C(s["T_meas"]), color=NAVY, ls="--", lw=1.1, label="TIC-101 PV")
    axs[0, 0].axhline(C(p["T_div"]), color=RED, ls=":", lw=0.8); axs[0, 0].text(t[0], C(p["T_div"]) + 1, "TAL / divert", fontsize=7, color=RED)
    axs[0, 0].set_ylabel("salt (°C)"); axs[0, 0].legend(fontsize=7.2, loc="lower right")
    axs[0, 1].plot(t, C(s["T_wall"]), color=VIOLET)
    for v, l, va, dy in ((p["Tw_H"], "TAH-102", "top", -1), (p["Tw_HH"], "TAHH-102S", "bottom", 1)):
        axs[0, 1].axhline(C(v), color=RED, ls=":", lw=0.8); axs[0, 1].text(t[-1], C(v) + dy, l, fontsize=7, color=RED, ha="right", va=va)
    axs[0, 1].set_ylim(top=C(p["Tw_HH"]) + 12)
    axs[0, 1].set_ylabel("tube wall (°C)")
    axs[1, 0].plot(t, s["m"], color=NAVY, label="receiver flow"); axs[1, 0].plot(t, s["m_sp"], color=AQUA, ls="--", lw=1.1, label="FIC-101 SP")
    axs[1, 0].plot(t, s["ms"], color=GREEN, lw=1.2, label="to steam gen.")
    axs[1, 0].set_ylabel("flow (kg/s)"); axs[1, 0].set_xlabel("time (min)"); axs[1, 0].legend(fontsize=7.2)
    axs[1, 1].plot(t, s["L_true"], color=HOT, label="hot level (true)"); axs[1, 1].plot(t, s["L_vote"], color=NAVY, ls="--", lw=1.1, label="2oo3 median")
    axs[1, 1].plot(t, s["L_A"], color=GREY, lw=0.9, label="LT-201A")
    a2 = axs[1, 1].twinx(); a2.grid(False); a2.spines["right"].set_visible(True)
    a2.plot(t, 100 * np.array(s["Q"]) / max(s["Q"][0], 1.0), color=YEL, lw=1.0); a2.set_ylabel("absorbed power (%)", color=YEL, fontsize=8.5)
    a2.tick_params(colors=YEL, labelsize=8)
    axs[1, 1].set_ylabel("level (m)"); axs[1, 1].set_xlabel("time (min)"); axs[1, 1].legend(fontsize=7.2, loc="lower left")
    return f


# ------------------------------------------------------------------------------------------ V&V
def fig_validation(R):
    rows = [r for r in R["validation"]["rows"] if isinstance(r.get("dev"), (int, float)) and r["dev"] is not None]
    f = _fig(max(8.0, 0.33 * len(rows) + 3.0)); ax = f.add_subplot()
    labs = [textwrap.shorten(r["check"], 50) for r in rows]; vals = [100 * abs(r["dev"]) for r in rows]
    cols = [GREEN if r["status"] == "PASS" else (RED if r["status"] == "FAIL" else YEL) for r in rows]
    ax.barh(range(len(rows)), np.maximum(vals, 1e-6), color=cols)
    ax.set_xscale("log"); ax.set_yticks(range(len(rows))); ax.set_yticklabels(labs, fontsize=6.0)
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
        "fig_day_power": fig_day_power, "fig_day_levels": fig_day_levels, "fig_day_temps": fig_day_temps,
        "fig_hgl": fig_hgl, "fig_system_curves": fig_system_curves, "fig_segments": fig_segments,
        "fig_tank_loss": fig_tank_loss, "fig_shell": fig_shell, "fig_energy": fig_energy, "fig_exergy": fig_exergy,
        "fig_convergence": fig_convergence, "fig_scenarios": fig_scenarios, "fig_costs": fig_costs,
        "fig_thermocline": fig_thermocline, "fig_day_compare": fig_day_compare, "fig_validation": fig_validation}
SENS_FIGS = {"fig_oat_economic": lambda R: fig_oat(R, "economic"), "fig_oat_site": lambda R: fig_oat(R, "site"),
             "fig_tornado": fig_tornado, "fig_grid": fig_grid, "fig_opt": fig_opt, "fig_mc": fig_mc}


def save_all(R, outdir):
    for name, fn in FIGS.items():
        fn(R).savefig(os.path.join(outdir, name + ".png"), dpi=200)
    if "sensitivity" in R:
        for name, fn in SENS_FIGS.items():
            fn(R).savefig(os.path.join(outdir, name + ".png"), dpi=200)
    for sc in R["control"]["dyn"]:
        fig_dyn(R, sc).savefig(os.path.join(outdir, "fig_dyn_%s.png" % sc), dpi=200)
