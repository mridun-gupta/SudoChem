"""ENERGY-025 P20 — off-engine renderer for reporting_plots plot data.

GNU Octave 8.4 in the P20 workspace cannot draw figures (ft_text_renderer: invalid bounding box), so
reporting_plots writes every figure as plotdata/<figId>.csv (header row + SI units row) and marks the
figure NOT RUN. This script draws those files with matplotlib into the sibling figures/ folder.
It reads only the CSV values (no recalculation); display units are converted for readability
(K -> degC, Pa -> kPa, W -> kW, J -> MWh, s -> h) and stated on the axes.

Usage:  python3 tools/render_plotdata.py <run or sensitivity folder> [more folders ...]
Writes: <folder>/figures/<figId>[_<output>].png and <folder>/figures/render_log.csv
Palette: validated reference categorical palette (dataviz skill), blue sequential ramp, status red for
infeasible markers (always with a legend label, never colour alone).
"""
import csv, math, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

S = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948']
SEQ = 'Blues'; BAD = '#d03b3b'; INK = '#0b0b0b'; INK2 = '#52514e'; GRID = '#e4e3df'; SURF = '#fcfcfb'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': SURF, 'axes.facecolor': SURF,
                     'lines.linewidth': 2.0, 'savefig.dpi': 150, 'legend.frameon': False})
CONV = {'K': (lambda v: v - 273.15, 'degC'), 'Pa': (lambda v: v / 1e3, 'kPa'), 'W': (lambda v: v / 1e3, 'kW'),
        'J': (lambda v: v / 3.6e9, 'MWh'), 'J/cycle': (lambda v: v / 3.6e9, 'MWh/cycle'), 's': (lambda v: v / 3600, 'h'),
        'INR': (lambda v: v / 1e7, 'INR crore'), 'INR/yr': (lambda v: v / 1e5, 'INR lakh/yr'), 'm3': (lambda v: v, 'm3')}


def read(path):
    with open(path, newline='') as f:
        r = list(csv.reader(f))
    return r[0], r[1], r[2:]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def col(rows, i, unit=None):
    v = [num(r[i]) if i < len(r) else math.nan for r in rows]
    if unit in CONV:
        fn, u = CONV[unit]
        return [fn(x) if x == x else x for x in v], u
    return v, unit


def lab(name, unit):
    return f"{name.replace('_', ' ')} [{unit}]" if unit and unit not in ('-', '1') else name.replace('_', ' ')


def save(fig, out, name, log, kind):
    p = os.path.join(out, name + '.png'); fig.tight_layout(); fig.savefig(p); plt.close(fig)
    log.append([name + '.png', kind, 'RENDERED (matplotlib, off-engine)'])


def cooldown(h, u, rows, out, name, log):
    t, tu = col(rows, 0, u[0]); T, Tu = col(rows, 1, u[1]); Ta, _ = col(rows, 2, u[2])
    if tu == 'h' and max(t) > 24 * 60:
        t = [v / 24 for v in t]; tu = 'd'
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(t, T, color=S[0], label='storage bulk')
    ax.plot(t, Ta, color=INK2, linestyle='--', linewidth=1.2, label='ambient')
    ax.set_xlabel(lab('time since isolation', tu)); ax.set_ylabel(lab('temperature', Tu)); ax.legend()
    ax.set_title('Cool-down with circulation stopped (' + name.split('_')[-1] + ' ambient)', loc='left')
    save(fig, out, name, log, 'line')


def syscurve(path, h, u, rows, out, name, log):
    m, mu = col(rows, 1, u[1]); d, du = col(rows, 2, u[2]); st, _ = col(rows, 3, u[3])
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(m, d, color=S[0], label='system curve (total)')
    ax.plot(m, st, color=S[1], linestyle='--', label='static part')
    pp = path.replace('.csv', '_points.csv')
    if os.path.exists(pp):
        _, pu, pr = read(pp)
        x, _ = col(pr, 1, pu[1]); y, _ = col(pr, 2, pu[2])
        for i, r in enumerate(pr):
            ax.plot(x[i], y[i], 'o', markersize=8, color=S[2 + i % 5], label=r[0])
    ax.set_xlabel(lab('mass flow', mu)); ax.set_ylabel(lab('circuit pressure difference', du)); ax.legend()
    ax.set_title('P-' + name.split('_P')[-1] + ' circuit: system curve and operating points', loc='left')
    save(fig, out, name, log, 'line')


def sankey(h, u, rows, out, name, log):
    """Two-column Sankey: inputs stacked on the left, outputs on the right, bands ∝ energy; labels repelled."""
    fl = [(r[0], r[1], num(r[2]) / 3.6e9) for r in rows]
    ins = [(s, v) for s, t, v in fl if t == 'storage']; outs = sorted([(t, v) for s, t, v in fl if s == 'storage'], key=lambda a: -a[1])
    tot = sum(v for _, v in ins); tout = sum(v for _, v in outs); H = max(tot, tout)
    fig, ax = plt.subplots(figsize=(7.6, 4.4)); ax.axis('off'); ax.grid(False)
    yl = 0.0; yr = 0.0; xl, xr, w = 0.0, 1.0, 0.04; lab_r = []
    # one band per (input, output) share, inputs split proportionally
    for k, (s, vin) in enumerate(ins):
        ax.add_patch(plt.Rectangle((xl - w, yl), w, vin, color=S[k], lw=0))
        ax.text(xl - w - 0.02, yl + vin / 2, f'{s}\n{vin:.3f} MWh', ha='right', va='center', fontsize=8, color=INK)
        yl += vin
    yl = 0.0; cum_in = [0.0]
    for _, v in ins:
        cum_in.append(cum_in[-1] + v)
    for j, (t, vout) in enumerate(outs):
        ax.add_patch(plt.Rectangle((xr, yr), w, vout, color=INK2, lw=0, alpha=0.8))
        for k, (s, vin) in enumerate(ins):
            part = vout * vin / tot
            y0l = yl; y1l = yl + part; y0r = yr + sum(vout * ins[q][1] / tot for q in range(k)); y1r = y0r + part
            xs = [i / 40 for i in range(41)]
            sm = [(3 * a * a - 2 * a * a * a) for a in xs]
            top = [y1l + (y1r - y1l) * a for a in sm]; bot = [y0l + (y0r - y0l) * a for a in sm]
            ax.fill_between([xl + (xr - xl) * a for a in xs], bot, top, color=S[k], alpha=0.35, lw=0)
            yl += part
        lab_r.append([yr + vout / 2, f'{t}: {vout:.3f} MWh'])
        yr += vout
    gap = 0.045 * H; lab_r.sort()
    for i in range(1, len(lab_r)):
        lab_r[i][0] = max(lab_r[i][0], lab_r[i - 1][0] + gap)
    for y, txt in lab_r:
        ax.text(xr + w + 0.02, y, txt, ha='left', va='center', fontsize=8, color=INK)
    ax.set_xlim(-0.75, 2.0); ax.set_ylim(-0.02 * H, max(H, lab_r[-1][0]) * 1.04)
    ax.set_title('Energy flows per cycle (Sankey, band height ∝ energy)', loc='left')
    save(fig, out, name, log, 'sankey')


def grassmann(h, u, rows, out, name, log):
    vals = [(r[0], r[1], num(r[2]) / 3.6e9) for r in rows]
    x = 0; fig, ax = plt.subplots(figsize=(7.6, 3.9)); level = 0.0; ticks = []
    for i, (stg, item, v) in enumerate(vals):
        if stg == 'input':
            ax.bar(i, v, color=S[0], width=0.6, label='exergy input'); level = v
        elif stg == 'output':
            ax.bar(i, v, color=S[2], width=0.6, label='exergy delivered (X_use)')
        else:
            c = S[1] if stg == 'destroyed' else S[3]
            ax.bar(i, -v, bottom=level, color=c, width=0.6, label='destroyed (T0·S_gen)' if stg == 'destroyed' else 'lost with waste streams')
            if v > 0.002:
                ax.text(i, level + 0.05, f'{v:.2f}', ha='center', va='bottom', fontsize=7, color=INK2)
            level -= v
        ticks.append(item.replace('_', ' '))
    ax.set_xticks(range(len(vals))); ax.set_xticklabels(ticks, rotation=35, ha='right')
    hd, lb = ax.get_legend_handles_labels(); seen = {}
    for a, b in zip(hd, lb):
        seen.setdefault(b, a)
    ax.legend(seen.values(), seen.keys()); ax.set_ylabel('exergy per cycle [MWh]')
    ax.set_title('Exergy per cycle (Grassmann waterfall, MWh)', loc='left')
    save(fig, out, name, log, 'waterfall')


def bars(h, u, rows, out, name, log, xi=0, yi=1, title=''):
    y, yu = col(rows, yi, u[yi]); labels = [r[xi] for r in rows]
    fig, ax = plt.subplots(figsize=(6.4, 0.35 * len(rows) + 1.4))
    ax.barh(range(len(rows)), y, color=S[0], height=0.6); ax.set_yticks(range(len(rows))); ax.set_yticklabels(labels)
    ax.invert_yaxis(); ax.set_xlabel(lab(h[yi], yu)); ax.set_title(title or name.replace('_', ' '), loc='left')
    save(fig, out, name, log, 'bar')


def tornado(h, u, rows, out, name, log):
    rows = rows[:14]
    lo = [num(r[1]) for r in rows]; hi = [num(r[2]) for r in rows]; base = num(rows[0][3]) if rows else 0
    fig, ax = plt.subplots(figsize=(7.2, 0.38 * len(rows) + 1.5))
    for i, r in enumerate(rows):
        ax.barh(i, hi[i] - lo[i], left=lo[i], color=S[0], height=0.6)
    ax.axvline(base, color=INK, linewidth=1.2, label=f'base {base:.2f}')
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis()
    ax.set_xlabel('LCOH over the swept range [INR/kWh_th] (Towler LF)'); ax.legend(loc='lower right')
    ax.set_title('One-at-a-time LCOH range, case ' + name.split('_')[-1] + ' (14 widest)', loc='left')
    save(fig, out, name, log, 'tornado')


def oat(h, u, rows, out, name, log):
    if not rows:
        return
    xs = [r[0] for r in rows]; catx = any(num(x) != num(x) for x in xs)
    x = list(range(len(xs))) if catx else col(rows, 0, u[0])[0]; xu = None if catx else col(rows, 0, u[0])[1]
    fi = h.index('feasible'); feas = [num(r[fi]) == 1 for r in rows]
    metrics = [m for m in h[1:fi] if m == 'LCOH_T'] or h[1:2]
    other = [m for m in h[1:fi] if m != 'LCOH_T'][:1]
    for m in metrics + other:
        i = h.index(m); y, yu = col(rows, i, u[i])
        if all(v != v for v in y):
            continue
        fig, ax = plt.subplots(figsize=(6.0, 3.5))
        ax.plot(x, y, color=S[0], label=m.replace('_', ' '))
        fx = [a for a, f in zip(x, feas) if f]; fy = [b for b, f in zip(y, feas) if f]
        ix = [a for a, f in zip(x, feas) if not f]; iy = [b for b, f in zip(y, feas) if not f]
        ax.plot(fx, fy, 'o', color=S[0], markersize=6, label='feasible')
        if ix:
            ax.plot(ix, iy, 'x', color=BAD, markersize=8, markeredgewidth=2, label='violates a constraint')
        if catx:
            ax.set_xticks(x); ax.set_xticklabels(xs)
        ax.set_xlabel(lab(h[0], xu if not catx else u[0])); ax.set_ylabel(lab(m, yu)); ax.legend()
        ax.set_title(name.replace('fig_oat_', '').replace('_', ' '), loc='left')
        save(fig, out, name + ('' if m == metrics[0] else '_' + m), log, 'line')


def contour(h, u, rows, out, name, log):
    fi = h.index('feasible'); xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
    catx = any(num(v) != num(v) for v in xs)
    xl = list(dict.fromkeys(xs)); yl = list(dict.fromkeys(ys))
    for oi in range(2, fi):
        Z = [[math.nan] * len(xl) for _ in yl]; F = [[True] * len(xl) for _ in yl]
        for r in rows:
            j = xl.index(r[0]); i = yl.index(r[1]); z = num(r[oi]); cu = u[oi]
            if cu in CONV:
                z = CONV[cu][0](z)
            Z[i][j] = z; F[i][j] = num(r[fi]) == 1
        if all(z != z for row in Z for z in row):
            continue
        zu = CONV[u[oi]][1] if u[oi] in CONV else u[oi]
        X = list(range(len(xl))) if catx else [CONV[u[0]][0](num(v)) if u[0] in CONV else num(v) for v in xl]
        Y = [CONV[u[1]][0](num(v)) if u[1] in CONV else num(v) for v in yl]
        fig, ax = plt.subplots(figsize=(6.4, 4.4)); ax.grid(False)
        cs = ax.contourf(X, Y, Z, levels=12, cmap=SEQ); cb = fig.colorbar(cs, ax=ax); cb.set_label(lab(h[oi], zu))
        c2 = ax.contour(X, Y, Z, levels=6, colors=INK2, linewidths=0.6); ax.clabel(c2, fontsize=7, fmt='%.3g')
        bx = [X[j] for i in range(len(yl)) for j in range(len(xl)) if not F[i][j]]
        by = [Y[i] for i in range(len(yl)) for j in range(len(xl)) if not F[i][j]]
        if bx:
            ax.plot(bx, by, 'x', color=BAD, markersize=5, label='violates a constraint'); ax.legend(loc='upper right')
        if catx:
            ax.set_xticks(X); ax.set_xticklabels(xl)
        ax.set_xlabel(lab(h[0], (CONV[u[0]][1] if u[0] in CONV else u[0]))); ax.set_ylabel(lab(h[1], (CONV[u[1]][1] if u[1] in CONV else u[1])))
        ax.set_title(name.replace('fig_', '').replace('_', ' ') + ' — ' + h[oi].replace('_', ' '), loc='left')
        save(fig, out, name + '_' + h[oi], log, 'contour')


def hist(h, u, rows, out, name, log):
    y = [num(r[1]) for r in rows if num(r[1]) == num(r[1])]
    fig, ax = plt.subplots(figsize=(6.0, 3.5))
    ax.hist(y, bins=40, color=S[0], edgecolor=SURF, linewidth=0.5)
    ys = sorted(y); n = len(ys)
    for p, ls in ((5, ':'), (50, '-'), (95, ':')):
        k = (n - 1) * p / 100; lo = int(math.floor(k)); v = ys[lo] + (k - lo) * (ys[min(lo + 1, n - 1)] - ys[lo])
        ax.axvline(v, color=INK, linestyle=ls, linewidth=1.1, label=f'P{p} {v:.2f}')
    ax.set_xlabel('LCOH [INR/kWh_th]'); ax.set_ylabel('samples'); ax.legend()
    ax.set_title(f'M-1 Latin hypercube LCOH, case {name.split("_")[-1]} (N = {n})', loc='left')
    save(fig, out, name, log, 'histogram')


def prcc(h, u, rows, out, name, log):
    r2 = sorted(rows, key=lambda r: -abs(num(r[1])) if num(r[1]) == num(r[1]) else 0)
    v = [num(r[1]) for r in r2]
    fig, ax = plt.subplots(figsize=(6.4, 0.3 * len(r2) + 1.4))
    ax.barh(range(len(r2)), v, color=[S[0] if a >= 0 else S[1] for a in v], height=0.6)
    ax.set_yticks(range(len(r2))); ax.set_yticklabels([r[0] for r in r2]); ax.invert_yaxis(); ax.axvline(0, color=INK2, linewidth=0.8)
    ax.set_xlim(-1, 1); ax.set_xlabel('PRCC with LCOH (blue: raises LCOH, orange: lowers it)')
    ax.set_title('M-1 partial rank correlation, case ' + name.split('_')[-1], loc='left')
    save(fig, out, name, log, 'bar')


def opthist(h, u, rows, out, name, log):
    x = [int(num(r[0])) for r in rows]; y = [num(r[1]) for r in rows]; ok = [r[2] == 'OK' for r in rows]
    fig, ax = plt.subplots(figsize=(6.4, 3.5))
    ax.plot([a for a, o in zip(x, ok) if o], [b for b, o in zip(y, ok) if o], 'o', color=S[0], markersize=3, label='feasible')
    ax.plot([a for a, o in zip(x, ok) if not o], [b for b, o in zip(y, ok) if not o], 'x', color=BAD, markersize=4, label='rejected (infeasible)')
    best, bx, by = math.inf, [], []
    for a, b, o in zip(x, y, ok):
        if o and b < best:
            best = b
        bx.append(a); by.append(best if best < math.inf else math.nan)
    ax.plot(bx, by, color=INK, linewidth=1.4, label='best feasible so far')
    ax.set_xlabel('evaluation'); ax.set_ylabel('LCOH [INR/kWh_th]'); ax.legend()
    ax.set_title('Optimiser history (block-coordinate grid + compass), case ' + name.split('_')[-1], loc='left')
    save(fig, out, name, log, 'scatter')


def main(folders):
    for d in folders:
        pdir = os.path.join(d, 'plotdata'); out = os.path.join(d, 'figures'); os.makedirs(out, exist_ok=True); log = []
        if not os.path.isdir(pdir):
            continue
        for fn in sorted(os.listdir(pdir)):
            if not fn.endswith('.csv') or fn.endswith('_points.csv'):
                continue
            name = fn[:-4]; path = os.path.join(pdir, fn)
            try:
                h, u, rows = read(path)
                if name.startswith('fig_cooldown'):
                    cooldown(h, u, rows, out, name, log)
                elif name.startswith('fig_syscurve'):
                    syscurve(path, h, u, rows, out, name, log)
                elif name.startswith('fig_sankey'):
                    sankey(h, u, rows, out, name, log)
                elif name.startswith('fig_grassmann'):
                    grassmann(h, u, rows, out, name, log)
                elif name.startswith('fig_heatloss'):
                    bars(h, u, rows, out, name, log, 0, 1, 'Heat loss per vessel surface (mean ambient)')
                elif name.startswith('fig_tornado'):
                    tornado(h, u, rows, out, name, log)
                elif name.startswith('fig_oat2d') or name.startswith('fig_contour'):
                    contour(h, u, rows, out, name, log)
                elif name.startswith('fig_oat'):
                    oat(h, u, rows, out, name, log)
                elif name.startswith('fig_m1_lcoh'):
                    hist(h, u, rows, out, name, log)
                elif name.startswith('fig_prcc'):
                    prcc(h, u, rows, out, name, log)
                elif name.startswith('fig_opt_history'):
                    opthist(h, u, rows, out, name, log)
                else:
                    log.append([fn, '-', 'NOT APPLICABLE (no renderer)'])
            except Exception as e:  # report, never hide
                log.append([fn, '-', 'FAIL: %s' % e]); plt.close('all')
        with open(os.path.join(out, 'render_log.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['file', 'kind', 'status']); w.writerows(log)
        print(d, ':', sum(1 for r in log if r[2].startswith('RENDERED')), 'rendered,', sum(1 for r in log if r[2].startswith('FAIL')), 'failed')


if __name__ == '__main__':
    main(sys.argv[1:])
