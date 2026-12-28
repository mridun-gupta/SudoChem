"""figures.py - every figure is a function returning a matplotlib Figure (Figure API, no pyplot), shared by the GUI
and the report so both always show the same thing. Inputs are sections of results/results.json (plain JSON types)."""
import numpy as np
import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Ellipse

mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "Liberation Serif", "Nimbus Roman", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 12, "axes.labelsize": 13, "axes.titlesize": 13, "legend.fontsize": 11,
    "xtick.labelsize": 11, "ytick.labelsize": 11, "axes.unicode_minus": True, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#E3E6EA", "grid.linewidth": 0.8,
    "axes.edgecolor": "#5A6470", "savefig.dpi": 200, "lines.linewidth": 2.0,
})
NAVY, GREY, HOT, COLD, GREEN, VIOLET, AQUA, YEL, RED = ("#1F4E79", "#666666", "#d9552a", "#257de0", "#2E7D32",
                                                        "#6a4ce2", "#00a3a3", "#e0a100", "#B71C1C")
MODEL_COL = {"RAOULT": "#8c8c8c", "MRAOULT": AQUA, "GPHI_V": YEL, "GPHI_FULL": NAVY, "SRK_EOS": VIOLET}
MODEL_LAB = {"RAOULT": "M1 Raoult", "MRAOULT": "M2 NRTL + ideal gas", "GPHI_V": "M3 NRTL + SRK vapour",
             "GPHI_FULL": "M4 NRTL-SRK full", "SRK_EOS": "M5 SRK both phases"}


def _fig(h=9.0, w=16.0):
    return Figure(figsize=(w / 2.54, h / 2.54), layout="constrained")


def C(T):
    return np.asarray(T, float) - 273.15


def _box(ax, x, y, w, h, text, fc="#E8EEF4", ec=NAVY, fs=10.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")


def _arrow(ax, p, q, col=NAVY, lw=1.6, style="-|>"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=14, color=col, lw=lw))


# ------------------------------------------------------------------------------------------- schematics
def fig_pfd(R):
    """Process flow diagram with stream numbers and the model boundary."""
    s = {d["name"].split()[0]: d for d in R["streams"]}
    f = _fig(10.0); ax = f.add_subplot(); ax.set_xlim(0, 17.6); ax.set_ylim(0, 8.7); ax.axis("off")
    ax.add_patch(Rectangle((3.0, 0.4), 11.6, 7.6, fill=False, ls="--", ec=RED, lw=1.2))
    ax.text(3.15, 7.65, "model boundary", color=RED, fontsize=10)
    _box(ax, 3.4, 3.0, 1.6, 1.2, "P-101\npump")
    _box(ax, 6.4, 3.0, 2.0, 1.2, "E-101\nMP-steam\nheater", fc="#FBE9E2", ec=HOT)
    ax.add_patch(FancyBboxPatch((10.0, 1.6), 1.8, 4.0, boxstyle="round,pad=0.02,rounding_size=0.5", fc="#E8EEF4", ec=NAVY, lw=1.4))
    ax.text(10.9, 4.5, "V-101\nHP flash\ndrum", ha="center", va="center", fontsize=10)
    _box(ax, 12.3, 5.9, 1.9, 1.2, "E-102\ncondenser", fc="#E3F0FC", ec=COLD)
    _arrow(ax, (0.1, 3.6), (3.4, 3.6)); ax.text(0.1, 3.8, "S1 feed", fontsize=10)
    ax.text(0.1, 3.4, "%.0f kmol/h\n%.0f °C, %.1f bar" % (s["S1"]["F"] * 3.6, C(s["S1"]["T"]), s["S1"]["P"] / 1e5),
            fontsize=9, color=GREY, va="top")
    _arrow(ax, (5.0, 3.6), (6.4, 3.6)); ax.text(5.45, 3.8, "S2", fontsize=10)
    _arrow(ax, (8.4, 3.6), (10.0, 3.6)); ax.text(8.9, 3.8, "S3", fontsize=10)
    ax.text(8.55, 3.4, "%.1f °C\n%.1f bar" % (C(s["S3"]["T"]), s["S3"]["P"] / 1e5), fontsize=9, color=GREY, va="top")
    _arrow(ax, (10.9, 5.6), (10.9, 6.5)); _arrow(ax, (10.9, 6.5), (12.3, 6.5))
    ax.text(10.75, 6.05, "S4 vapour", fontsize=10, ha="right", va="center")
    _arrow(ax, (14.2, 6.5), (17.4, 6.5)); ax.text(14.8, 6.7, "S6 condensate", fontsize=10)
    ax.text(14.8, 6.3, "y(EtOH) = %.3f" % s["S6"]["z"][1], fontsize=9, color=GREY, va="top")
    _arrow(ax, (10.9, 1.6), (10.9, 1.0)); _arrow(ax, (10.9, 1.0), (17.4, 1.0)); ax.text(14.8, 1.2, "S5 liquid", fontsize=10)
    ax.text(14.8, 0.8, "x(EtOH) = %.3f" % s["S5"]["z"][1], fontsize=9, color=GREY, va="top")
    _arrow(ax, (7.4, 5.2), (7.4, 4.2), col=HOT); ax.text(7.55, 4.85, "MP steam", fontsize=9.5, color=HOT)
    _arrow(ax, (7.4, 3.0), (7.4, 2.1), col=HOT); ax.text(7.25, 2.2, "condensate", fontsize=9.5, color=HOT, ha="right")
    _arrow(ax, (12.7, 8.3), (12.7, 7.1), col=COLD); _arrow(ax, (13.8, 7.1), (13.8, 8.3), col=COLD)
    ax.text(12.45, 7.55, "CW in", fontsize=9.5, color=COLD, ha="right"); ax.text(14.05, 7.55, "CW out", fontsize=9.5, color=COLD)
    return f


def fig_flowchart_top():
    f = _fig(15.0, 15.0); ax = f.add_subplot(); ax.set_xlim(0, 10); ax.set_ylim(0, 15.5); ax.axis("off")
    steps = ["Inputs: feed, P, spec, model  (validate_inputs)", "Property data + model parameters (property_database.json)",
             "Feed check: subcooled at pump suction (bubble T)", "V-101: T for the recovery spec (Brent on TP flash)",
             "Streams, P-101 work, E-101 and E-102 duties", "Balances: component, mass, energy closure",
             "Design: V-101, E-101 (zone integration), E-102, P-101", "Utilities: MP steam, cooling water, electricity",
             "Economics: Turton bare module, CEPCI, CRF, TAC", "Sensitivity: 6 one-factor studies, M1-M5, tornado",
             "Outputs: results.json, xlsx, csv, figures, report"]
    y = 14.6
    for k, t in enumerate(steps):
        _box(ax, 0.6, y - 0.95, 8.8, 0.95, "%d. %s" % (k + 1, t), fs=10.5, fc="#E8EEF4" if k % 2 == 0 else "#F4F7FA")
        if k < len(steps) - 1:
            _arrow(ax, (5.0, y - 0.95), (5.0, y - 1.35))
        y -= 1.35
    return f


def fig_flowchart_solver():
    f = _fig(17.0, 15.0); ax = f.add_subplot(); ax.set_xlim(0, 12); ax.set_ylim(0, 17.5); ax.axis("off")
    B = [(1.5, 15.8, 9, 1.1, "Given z, T, P and the model: bubble P_b(T) and dew P_d(T)\n(successive substitution on P, tol 1e-12)"),
         (1.5, 13.9, 9, 1.1, "P >= P_b: subcooled liquid (beta = 0)    P <= P_d: superheated vapour (beta = 1)\nelse two-phase: ln K start = interpolation between bubble and dew K"),
         (1.5, 12.0, 9, 1.1, "Rachford-Rice: sum z_i (K_i - 1) / (1 + beta (K_i - 1)) = 0\nNewton with bisection safeguard on [0, 1], |f| < 1e-13"),
         (1.5, 10.1, 9, 1.1, "x_i = z_i / (1 + beta (K_i - 1)),  y_i = K_i x_i  (normalised)"),
         (1.5, 8.2, 9, 1.1, "New K_i = gamma_i Psat_i phi_sat,i Poy_i / (phi_V,i P)\n(NRTL gamma, SRK phi_V, SRK phi_sat, Poynting)"),
         (1.5, 6.3, 9, 1.1, "Every 5th pass: dominant-eigenvalue acceleration\nln K += d lambda / (1 - lambda), only if 0 < lambda < 0.99"),
         (1.5, 4.4, 9, 1.1, "max |delta ln K| < 1e-10 ?"),
         (1.5, 2.5, 9, 1.1, "Converged: beta, x, y, K, iterations, residual history,\nfugacity check max|ln(K x / y)|"),
         (1.5, 0.5, 9, 1.1, "Not converged in 2000 passes: EquilibriumError -> case marked\nINFEASIBLE with the reason (no fallback value)")]
    for k, (x, y, w, h, t) in enumerate(B):
        fc = "#E9F5EA" if k == 7 else ("#FDECEA" if k == 8 else ("#FFF4E5" if k == 6 else "#E8EEF4"))
        _box(ax, x, y, w, h, t, fc=fc, fs=10)
    for y0, y1 in ((15.8, 15.0), (13.9, 13.1), (12.0, 11.2), (10.1, 9.3), (8.2, 7.4), (6.3, 5.5), (4.4, 3.6)):
        _arrow(ax, (6.0, y0), (6.0, y1))
    ax.annotate("", xy=(1.5, 12.55), xytext=(1.5, 4.95), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6, connectionstyle="arc3,rad=-0.35"))
    ax.text(0.15, 8.6, "no", fontsize=10.5, color=NAVY)
    ax.text(6.2, 3.85, "yes", fontsize=10.5, color=NAVY)
    _arrow(ax, (10.5, 4.95), (11.4, 4.95)); _arrow(ax, (11.4, 4.95), (11.4, 1.05)); _arrow(ax, (11.4, 1.05), (10.5, 1.05))
    ax.text(11.5, 3.0, "max\niter", fontsize=9.5, color=RED)
    return f


def fig_separator(U):
    v = U["V101"]
    f = _fig(11.0, 16.0); ax = f.add_subplot(); ax.set_aspect("equal"); ax.axis("off")
    D, H = v["D"], v["H"]
    ax.add_patch(Rectangle((0, 0), D, H, fc="#F4F7FA", ec=NAVY, lw=1.6))
    ax.add_patch(Ellipse((D / 2, H), D, 0.5 * D, fc="#F4F7FA", ec=NAVY, lw=1.6))
    ax.add_patch(Ellipse((D / 2, 0), D, 0.5 * D, fc="#F4F7FA", ec=NAVY, lw=1.6))
    hl = 0.15 + v["H_liq"]
    ax.add_patch(Rectangle((0, 0), D, hl, fc="#CFE3F7", ec="none"))
    ax.plot([0, D], [hl, hl], color=COLD, lw=1.2)
    ax.add_patch(Rectangle((0.05 * D, H - 0.55), 0.9 * D, 0.15, fc="#BBBBBB", ec=GREY, hatch="xxx"))
    ax.text(D * 1.12, H - 0.5, "mesh pad", fontsize=10, va="center")
    ax.text(D * 1.12, hl, "high liquid level (%.2f m)" % hl, fontsize=10, va="center", color=COLD)
    ax.text(D * 1.12, hl / 2, "hold-up %.2f m³\n(%.0f + %.0f min)" % (v["hold_up_m3"], v.get("t_hold_min", 5), v.get("t_surge_min", 2)), fontsize=10, va="center")
    yf = hl + max(0.6, 0.5 * D)
    _arrow(ax, (-0.6, yf), (0.0, yf)); ax.text(-0.65, yf, "feed S3", fontsize=10, ha="right", va="center")
    ax.text(D / 2, H + 0.45 * D, "vapour S4", ha="center", fontsize=10)
    ax.text(D / 2, -0.45 * D, "liquid S5", ha="center", va="top", fontsize=10)
    ax.annotate("", xy=(0, -0.55 * D - 0.25), xytext=(D, -0.55 * D - 0.25), arrowprops=dict(arrowstyle="<->", color=GREY))
    ax.text(D / 2, -0.55 * D - 0.45, "D = %.2f m" % D, ha="center", va="top", fontsize=10.5)
    ax.annotate("", xy=(-0.25, 0), xytext=(-0.25, H), arrowprops=dict(arrowstyle="<->", color=GREY))
    ax.text(-0.3, H * 0.86, "H = %.2f m\n(T/T)" % H, ha="right", va="top", fontsize=10.5)
    ax.set_xlim(-2.4, D + 2.9); ax.set_ylim(-1.5, H + 0.9)
    return f


# ------------------------------------------------------------------------------------------- thermodynamics
def fig_txy(TX):
    """T-x-y of ethanol-water at the flash pressure for the five formulations + operating point."""
    f = _fig(9.5); ax = f.add_subplot()
    for m, d in TX["curves"].items():
        ax.plot(d["x"], C(d["Tb"]), color=MODEL_COL[m], lw=1.8 if m == "GPHI_FULL" else 1.2, label=MODEL_LAB[m])
        ax.plot(d["y"], C(d["Tb"]), color=MODEL_COL[m], lw=1.8 if m == "GPHI_FULL" else 1.2, ls="--")
    op = TX["op"]
    ax.plot([op["x"], op["y"]], [op["T"] - 273.15] * 2, "o-", color=RED, ms=6, lw=1.2, label="V-101 tie line (M4)")
    ax.set_xlabel("ethanol mole fraction, salt-free binary x, y (–)"); ax.set_ylabel("temperature (°C)")
    ax.set_title("Ethanol–water, %.1f bar: bubble (solid), dew (dashed)" % (TX["P"] / 1e5), fontsize=12)
    ax.legend(loc="upper right", fontsize=9.5, ncol=2, framealpha=0.95)
    ax.set_xlim(0, 1)
    return f


def fig_pxy_validation(V1, curves):
    """Measured Pxy (Cristino et al. 2013) vs M2, M3, M4 at four isotherms."""
    f = _fig(12.0); axs = f.subplots(2, 2, sharex=True)
    pts = V1["points"]
    Ts = [363.3, 381.4, 403.5, 423.7]
    for ax, T in zip(axs.flat, Ts):
        P = [p for p in pts if abs(p["T"] - T) < 0.05]
        ax.errorbar([p["x1"] for p in P], [p["P_exp_kPa"] for p in P], fmt="o", color="k", ms=4, label="measured x")
        ax.plot([p["y1_exp"] for p in P], [p["P_exp_kPa"] for p in P], "s", mfc="none", color="k", ms=4, label="measured y")
        c = curves["%.1f" % T]
        for m in ("MRAOULT", "GPHI_V", "GPHI_FULL"):
            ax.plot(c["x"], np.array(c[m]["P"]) / 1e3, color=MODEL_COL[m], lw=1.4, label=MODEL_LAB[m])
            ax.plot(c[m]["y"], np.array(c[m]["P"]) / 1e3, color=MODEL_COL[m], lw=1.0, ls="--")
        ax.set_title("T = %.1f K" % T, fontsize=11.5)
        ax.set_ylabel("P (kPa)")
    for ax in axs[1]:
        ax.set_xlabel("ethanol mole fraction (–)")
    h, l = axs[0, 0].get_legend_handles_labels()
    f.legend(h, l, loc="outside lower center", ncol=3, fontsize=9.5)
    return f


def fig_parity(V1):
    f = _fig(8.5); a1, a2 = f.subplots(1, 2)
    pts = V1["points"]
    pe = np.array([p["P_exp_kPa"] for p in pts]); pc = np.array([p["P_calc_kPa"] for p in pts])
    ye = np.array([p["y1_exp"] for p in pts]); yc = np.array([p["y1_calc"] for p in pts]); uy = np.array([p["Uy1"] for p in pts])
    a1.plot(pe, pc, "o", color=NAVY, ms=4); lim = [0, 1050]; a1.plot(lim, lim, color=GREY, lw=1)
    a1.plot(lim, [0, 1050 * 1.05], color=GREY, lw=0.8, ls=":"); a1.plot(lim, [0, 1050 * 0.95], color=GREY, lw=0.8, ls=":")
    a1.set_xlabel("measured P (kPa)"); a1.set_ylabel("M4 bubble P (kPa)"); a1.set_title("Pressure (±5 % dotted)", fontsize=11.5)
    a2.errorbar(ye, yc, xerr=uy, fmt="o", color=NAVY, ms=4, elinewidth=0.6); a2.plot([0, 1], [0, 1], color=GREY, lw=1)
    a2.set_xlabel("measured y(EtOH) (–)"); a2.set_ylabel("M4 y(EtOH) (–)"); a2.set_title("Vapour composition (bars: U95)", fontsize=11.5)
    return f


def fig_k_factors(FL, names):
    d = FL["detail"]
    f = _fig(8.5); ax = f.add_subplot()
    keys = [("gamma", "γ_i (NRTL)"), ("phi_v", "φ_i^V (SRK)"), ("phi_sat", "φ_i^sat (SRK)"), ("poynting", "Poynting")]
    w = 0.2; xs = np.arange(len(names))
    for k, (key, lab) in enumerate(keys):
        vals = d[key]
        b = ax.bar(xs + (k - 1.5) * w, vals, w, label=lab, color=[NAVY, YEL, AQUA, GREY][k])
        for xx, vv in zip(xs + (k - 1.5) * w, vals):
            ax.text(xx, vv + 0.02, "%.3f" % vv, ha="center", fontsize=8, rotation=90)
    ax.axhline(1.0, color="k", lw=0.8)
    ax.set_xticks(xs, names); ax.set_ylabel("factor in K_i (–)"); ax.set_ylim(0, max(max(d["gamma"]), 1.2) * 1.35)
    ax.legend(ncol=4, fontsize=9.5, loc="upper center")
    return f


def fig_residuals(conv):
    f = _fig(7.5); ax = f.add_subplot()
    h = conv[0]["history"]
    ax.semilogy(range(1, len(h) + 1), h, "o-", color=NAVY, ms=4, label="V-101 TP flash: max |Δ ln K|")
    ax.axhline(1e-10, color=RED, ls="--", lw=1, label="tolerance 1e-10")
    ax.set_xlabel("successive-substitution pass"); ax.set_ylabel("residual (–)"); ax.legend()
    return f


def fig_heating_curve(R):
    hc = R["heating_curve"]; e = R["units"]["E101"]
    f = _fig(8.5); ax = f.add_subplot()
    Q = np.array(hc["Q"]) / 1e3
    ax.plot(Q, C(hc["T"]), color=COLD, label="process side (%d flashes)" % len(hc["T"]))
    ax.plot([0, Q[-1]], [C(e["Ts"])] * 2, color=HOT, label="condensing MP steam %.1f °C" % C(e["Ts"]))
    b = np.array(hc["beta"])
    k = int(np.argmax(b > 1e-9)) if np.any(b > 1e-9) else len(b) - 1
    ax.axvline(Q[k], color=GREY, ls=":", lw=1)
    ax.text(Q[k] * 0.5, C(hc["T"][0]) + 8, "preheat\nU = %.0f" % R["inputs"]["heater"]["U_preheat"]["value"], ha="center", fontsize=9.5)
    ax.text((Q[k] + Q[-1]) / 2, C(hc["T"][0]) + 8, "boiling\nU = %.0f W/(m² K)" % R["inputs"]["heater"]["U_boil"]["value"], ha="center", fontsize=9.5)
    ax.set_xlabel("E-101 duty from inlet (kW)"); ax.set_ylabel("temperature (°C)"); ax.legend(loc="upper left", bbox_to_anchor=(0.01, 0.93))
    return f


def fig_condenser_curve(U):
    c = U["E102"]
    f = _fig(8.0); ax = f.add_subplot()
    Q = np.array(c["curve_Q"]) / 1e3
    ax.plot(Q, C(c["curve_T"]), color=HOT, label="condensing vapour S4 → S6")
    ax.plot(Q, C(c["curve_Tcw"]), color=COLD, label="cooling water (counter-current)")
    ax.set_xlabel("E-102 duty from vapour inlet (kW)"); ax.set_ylabel("temperature (°C)"); ax.legend(loc="center right")
    return f


def fig_cost(E):
    f = _fig(8.0); a1, a2 = f.subplots(1, 2)
    it = E["items"]
    names = list(it.keys()); vals = [it[n]["CBM_now_INR"] / 1e6 for n in names]
    a1.barh(names, vals, color=NAVY)
    for k, v in enumerate(vals):
        a1.text(v, k, " %.1f" % v, va="center", fontsize=9.5)
    a1.set_xlabel("bare-module cost (M INR)"); a1.set_xlim(0, max(vals) * 1.35); a1.invert_yaxis()
    op = [("steam", E["steam_INR_y"]), ("cooling water", E["cw_INR_y"]), ("electricity", E["elec_INR_y"]), ("annualised CAPEX", E["capex_annual_INR_y"])]
    a2.barh([o[0] for o in op], [o[1] / 1e6 for o in op], color=[HOT, COLD, YEL, GREY])
    for k, o in enumerate(op):
        a2.text(o[1] / 1e6, k, " %.1f" % (o[1] / 1e6), va="center", fontsize=9.5)
    a2.set_xlabel("annual cost (M INR/y)"); a2.set_xlim(0, max(o[1] for o in op) / 1e6 * 1.35); a2.invert_yaxis()
    return f


# ------------------------------------------------------------------------------------------- sensitivity
def _feas(pts, key):
    x = [p["x"] for p in pts if p["feasible"]]; y = [p[key] for p in pts if p["feasible"]]
    return np.array(x, float), np.array(y, float)


def _shade(ax, pts):
    xs = [p["x"] for p in pts]
    for k, p in enumerate(pts):
        if not p["feasible"] or not p.get("constraint_ok", True):
            lo = (xs[k - 1] + xs[k]) / 2 if k > 0 else xs[k]
            hi = (xs[k + 1] + xs[k]) / 2 if k < len(xs) - 1 else xs[k]
            ax.axvspan(lo, hi, color="#FDECEA" if not p["feasible"] else "#FFF4E5", lw=0)


def fig_sens_pair(S, k1, l1, k2, l2, xlabel):
    pts = S["points"]
    f = _fig(8.0); a1 = f.add_subplot(); a2 = a1.twinx(); a2.grid(False); a2.spines["right"].set_visible(True)
    _shade(a1, pts)
    x, y = _feas(pts, k1); a1.plot(x, y, "o-", color=NAVY, ms=4, label=l1)
    x, y = _feas(pts, k2); a2.plot(x, y, "s--", color=HOT, ms=4, label=l2)
    a1.set_xlabel(xlabel); a1.set_ylabel(l1, color=NAVY); a2.set_ylabel(l2, color=HOT)
    return f


def fig_sens_T(S):
    pts = S["points"]
    f = _fig(8.5); a1 = f.add_subplot(); a2 = a1.twinx(); a2.grid(False); a2.spines["right"].set_visible(True)
    _shade(a1, pts)
    x, b = _feas(pts, "beta"); _, rec = _feas(pts, "rec_EtOH"); _, y = _feas(pts, "y_EtOH"); _, Q = _feas(pts, "Q_E101_kW")
    a1.plot(x, b, "o-", color=NAVY, ms=4, label="vapour fraction β")
    a1.plot(x, rec, "^-", color=GREEN, ms=4, label="ethanol recovery")
    a1.plot(x, y, "d-", color=VIOLET, ms=4, label="y(EtOH)")
    a2.plot(x, Q, "s--", color=HOT, ms=4, label="E-101 duty")
    a1.set_xlabel("flash temperature at 10 bar (°C)"); a1.set_ylabel("fraction (–)"); a2.set_ylabel("E-101 duty (kW)", color=HOT)
    h1, l1 = a1.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
    a1.legend(h1 + h2, l1 + l2, loc="center left", fontsize=9.5, framealpha=0.95)
    a1.text(0.01, 0.97, "red = single phase", transform=a1.transAxes, fontsize=9, color=RED, va="top")
    return f


def fig_sens_P(S):
    pts = S["points"]
    f = _fig(8.5); a1 = f.add_subplot(); a2 = a1.twinx(); a2.grid(False); a2.spines["right"].set_visible(True)
    _shade(a1, pts)
    x, T = _feas(pts, "T_flash_C"); _, y = _feas(pts, "y_EtOH"); _, tac = _feas(pts, "TAC_MINR_y")
    a1.plot(x, T, "o-", color=NAVY, ms=4, label="flash T for 80 % recovery")
    a2.plot(x, y, "d-", color=VIOLET, ms=4, label="y(EtOH)")
    a1.set_xlabel("flash pressure (bar a)"); a1.set_ylabel("flash temperature (°C)"); a2.set_ylabel("y(EtOH) (–)", color=VIOLET)
    h1, l1 = a1.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
    a1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=9.5, bbox_to_anchor=(0.0, 0.9))
    a1.text(0.01, 0.99, "amber = steam approach < 10 K; red = infeasible", transform=a1.transAxes, fontsize=9, color=RED, va="top")
    return f


def fig_sens_generic(S, keys, labels, xlabel, logx=False):
    pts = S["points"]
    f = _fig(8.0); axs = f.subplots(1, len(keys))
    for ax, k, lab in zip(np.atleast_1d(axs), keys, labels):
        _shade(ax, pts)
        x, y = _feas(pts, k)
        ax.plot(x, y, "o-", color=NAVY, ms=4)
        ax.set_xlabel(xlabel); ax.set_ylabel(lab)
        if logx:
            ax.set_xscale("log")
    return f


def fig_model_bench(M):
    pts = M["points"]
    f = _fig(8.5); a1, a2 = f.subplots(1, 2)
    labs = [MODEL_LAB[p["model"]].split(" ", 1)[0] for p in pts]
    yv = [p["fixedT"].get("y_EtOH", np.nan) for p in pts]; bv = [p["fixedT"].get("beta", np.nan) for p in pts]
    xs = np.arange(len(pts))
    a1.bar(xs - 0.2, bv, 0.4, color=GREY, label="β"); a1.bar(xs + 0.2, yv, 0.4, color=NAVY, label="y(EtOH)")
    a1.set_xticks(xs, labs); a1.set_title("Same drum: %.1f °C, %.0f bar" % (C(M["T_fixed"]), M["P_fixed"] / 1e5), fontsize=11.5)
    a1.legend(fontsize=9.5); a1.set_ylim(0, 1.05)
    Tv = [p["T_flash_C"] if p["feasible"] else np.nan for p in pts]
    a2.bar(xs, Tv, 0.55, color=[MODEL_COL[p["model"]] for p in pts])
    for k, p in enumerate(pts):
        a2.text(k, (Tv[k] if p["feasible"] else 120) + 1, "%.1f" % Tv[k] if p["feasible"] else "no\nsolution", ha="center", fontsize=9)
    a2.set_xticks(xs, labs); a2.set_ylim(100, 185); a2.set_ylabel("T for 80 % recovery (°C)")
    a2.set_title("Design T each model asks for", fontsize=11.5)
    return f


def fig_tornado(TD):
    rows = TD["rows"]; b = TD["TAC_base"]
    f = _fig(9.0); ax = f.add_subplot()
    ys = np.arange(len(rows))[::-1]
    for y, r in zip(ys, rows):
        lo, hi = r["TAC_low"] - b, r["TAC_high"] - b
        ax.barh(y, lo, color=COLD, height=0.6); ax.barh(y, hi, color=HOT, height=0.6)
    ax.set_yticks(ys, ["%s  %g / %g" % (r["label"], r["low"], r["high"]) for r in rows], fontsize=9.5)
    ax.axvline(0, color="k", lw=0.8)
    ax.set_xlabel("change in total annual cost from %.1f M INR/y (M INR/y)" % b)
    return f


def fig_hand_vs_soft(rows):
    f = _fig(8.0); ax = f.add_subplot()
    d = [max(r["rel_dev"], 1e-17) for r in rows]
    ax.semilogy(range(1, len(d) + 1), d, "o", color=NAVY, ms=4)
    ax.axhline(1e-4, color=RED, ls="--", lw=1, label="PASS limit 1e-4")
    ax.set_xlabel("quantity number (Appendix D)"); ax.set_ylabel("relative deviation (–)"); ax.legend(loc="upper left")
    ax.set_ylim(1e-17, 1e-2)
    return f


def fig_psat_validation(V2):
    f = _fig(8.0); ax = f.add_subplot()
    for comp, col in (("methanol", VIOLET), ("ethanol", NAVY), ("water", COLD)):
        r = [x for x in V2["rows"] if x["component"] == comp]
        ax.plot([x["T"] for x in r], [x["dev_pct"] for x in r], "o-", color=col, label=comp)
    ax.axhspan(-1, 1, color="#E9F5EA", lw=0)
    ax.set_xlabel("temperature (K)"); ax.set_ylabel("Psat deviation vs reference EOS (%)"); ax.legend()
    return f
