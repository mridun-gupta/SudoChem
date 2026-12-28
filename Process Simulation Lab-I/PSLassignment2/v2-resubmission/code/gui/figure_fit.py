"""Fit a report figure to the on-screen canvas so that no text overlaps (GUI only).

The figures come from gmeoh.reporting_plots, which the report also uses; they are designed for a 16 cm wide page.
On screen the canvas can be much smaller or larger, so before every draw this module
  1. scales every text to the canvas (relative to the report size, never above it),
  2. moves legends that sit inside the axes to a strip above the axes (they can no longer cover data),
     with as many columns as fit,
  3. moves state-point annotations (1, 2, 3, 4) to the first free position around their point,
  4. rotates or shrinks category tick labels that would collide,
  5. re-measures and shrinks the text further if anything still overlaps or leaves the figure.
The figure objects written by export and by the report are never modified, so files are unchanged."""
from matplotlib.text import Text, Annotation

REF_W_IN = 16 / 2.54          # width the library designs for (style.W_IN)
MIN_SCALE = 0.55
OFFSETS = [(6, 5), (6, -15), (-15, 5), (-15, -15), (10, 12), (-20, 12), (10, -20), (-22, -20), (14, 0), (-24, 0)]


def _texts(fig):
    return [t for t in fig.findobj(Text) if t.get_text().strip()]


def _remember(fig):
    for t in fig.findobj(Text):
        if not hasattr(t, "_fit_base"):
            t._fit_base = t.get_fontsize()
    for ax in fig.axes:
        for t in ax.texts:
            if isinstance(t, Annotation) and not hasattr(t, "_fit_off"):
                try:
                    t._fit_off = tuple(t.xyann)
                except Exception:
                    t._fit_off = None


def _set_scale(fig, s):
    for t in fig.findobj(Text):
        b = getattr(t, "_fit_base", None)
        if b:
            t.set_fontsize(max(b * s, 6.5))


def _legend_outside(fig, renderer):
    """Inside-axes legends -> a strip above the axes, columns chosen to fit the axes width."""
    for ax in fig.axes:
        leg = ax.get_legend()
        if leg is None or not leg.get_visible():
            continue
        handles, labels = leg.legend_handles, [t.get_text() for t in leg.get_texts()]
        if not labels:
            continue
        t0 = leg.get_texts()[0]
        fs = t0.get_fontsize(); base = getattr(t0, "_fit_base", fs)
        aw = fig.bbox.width * ax.get_position().width * 0.98 if fig.axes else fig.bbox.width
        aw = max(aw, fig.bbox.width * 0.75 / max(1, len([a for a in fig.axes if a.get_visible()])))
        n = len(labels)
        y0 = 1.01                                   # above the axes title, if there is one
        if ax.title.get_visible() and ax.title.get_text().strip():
            tb = ax.title.get_window_extent(renderer); abb = ax.get_window_extent(renderer)
            if abb.height > 0:
                y0 = max(y0, (tb.y1 - abb.y0) / abb.height + 0.01)
        order = [n] + sorted([c for c in range(n - 1, 0, -1) if n % c == 0], reverse=True) + \
            [c for c in range(n - 1, 0, -1) if n % c != 0]
        for ncol in order:
            new = ax.legend(handles, labels, loc="lower left", bbox_to_anchor=(0.0, y0), ncols=ncol, frameon=False,
                            fontsize=fs, handlelength=1.6, columnspacing=1.2, borderaxespad=0.2)
            if new.get_window_extent(renderer).width <= aw * 1.02 or ncol == 1:
                break
        for t in new.get_texts():
            t._fit_base = base


def _boxes(objs, renderer, pad=1.5):
    out = []
    for o in objs:
        try:
            b = o.get_window_extent(renderer)
        except Exception:
            continue
        if b.width > 0 and b.height > 0:
            out.append(b.expanded(1 + pad / max(b.width, 1), 1 + pad / max(b.height, 1)))
    return out


def _hit(b, boxes):
    return any(b.overlaps(o) for o in boxes)


def _place_annotations(fig, renderer):
    for ax in fig.axes:
        anns = [t for t in ax.texts if isinstance(t, Annotation) and getattr(t, "_fit_off", None) is not None
                and t.get_anncoords() == "offset points"]
        if len(anns) < 2:
            continue
        abox = ax.get_window_extent(renderer)
        fixed = _boxes([ax.xaxis.label, ax.yaxis.label] + list(ax.get_xticklabels()) + list(ax.get_yticklabels()), renderer)
        if ax.get_legend() is not None:
            fixed += _boxes([ax.get_legend()], renderer)
        placed = []
        for a in anns:
            cands = [a._fit_off] + [o for o in OFFSETS if o != a._fit_off]
            best, best_cost = a._fit_off, None
            for off in cands:
                a.xyann = off
                b = a.get_window_extent(renderer)
                cost = 0.0
                for o in placed + fixed:                       # overlap area with other texts
                    if b.overlaps(o):
                        cost += (min(b.x1, o.x1) - max(b.x0, o.x0)) * (min(b.y1, o.y1) - max(b.y0, o.y0))
                out_x = max(0, abox.x0 - b.x0) + max(0, b.x1 - (abox.x1 + 14))
                out_y = max(0, abox.y0 - b.y0) + max(0, b.y1 - abox.y1)
                cost += 50 * (out_x + out_y)
                if best_cost is None or cost < best_cost - 1e-9:
                    best, best_cost = off, cost
                if cost == 0:
                    break
            a.xyann = best
            placed += _boxes([a], renderer)


def _fix_ticklabels(fig, renderer):
    for ax in fig.axes:
        labs = [t for t in ax.get_xticklabels() if t.get_text()]
        boxes = _boxes(labs, renderer, pad=4)
        if any(boxes[i].overlaps(boxes[i + 1]) for i in range(len(boxes) - 1)):
            for t in labs:
                t.set_rotation(25); t.set_ha("right"); t.set_rotation_mode("anchor")


def _overlaps(fig, renderer):
    """Count text-text overlaps and texts outside the figure (same test as the audit tool)."""
    fb = fig.bbox; bad = 0; items = []
    for ax in fig.axes:
        if not ax.get_visible():
            continue
        abb = ax.get_window_extent(renderer)
        cand = [ax.xaxis.label, ax.yaxis.label, ax.title] + list(ax.texts)
        if ax.axison:
            for t in (ax.get_xticklabels() if ax.xaxis.get_visible() else []):
                b = t.get_window_extent(renderer)
                if t.get_text() and abb.x0 - 2 <= (b.x0 + b.x1) / 2 <= abb.x1 + 2:
                    cand.append(t)
            for t in (ax.get_yticklabels() if ax.yaxis.get_visible() else []):
                b = t.get_window_extent(renderer)
                if t.get_text() and abb.y0 - 2 <= (b.y0 + b.y1) / 2 <= abb.y1 + 2:
                    cand.append(t)
        if ax.get_legend() is not None:
            cand.append(ax.get_legend())
        items += [c for c in cand if c.get_visible() and (not hasattr(c, "get_text") or c.get_text().strip())]
    items += [t for t in fig.texts if t.get_visible() and t.get_text().strip()]
    bbs = _boxes(items, renderer, pad=0)
    for b in bbs:
        if b.x0 < fb.x0 - 1 or b.y0 < fb.y0 - 1 or b.x1 > fb.x1 + 1 or b.y1 > fb.y1 + 1:
            bad += 1
    for i in range(len(bbs)):
        for j in range(i + 1, len(bbs)):
            a, b = bbs[i], bbs[j]
            if a.overlaps(b) and (min(a.x1, b.x1) - max(a.x0, b.x0)) * (min(a.y1, b.y1) - max(a.y0, b.y0)) > 4:
                bad += 1
    return bad


def fit_figure(fig):
    """Adapt fig (in place) to its current canvas size (fig.get_size_inches() follows the Qt canvas)."""
    w_in, h_in = fig.get_size_inches()
    if w_in < 0.5 or h_in < 0.5:
        return
    _remember(fig)
    ref_h = getattr(fig, "_fit_ref_h", 9.5 / 2.54)
    s = min(1.0, w_in / REF_W_IN, (h_in / ref_h) ** 0.75)
    s = max(MIN_SCALE, s)
    canvas = fig.canvas
    for attempt in range(6):
        _set_scale(fig, s)
        for ax in fig.axes:
            for t in ax.get_xticklabels():
                t.set_rotation(0); t.set_ha("center")
        canvas.draw()                                   # lays out (constrained layout) and creates the renderer
        r = canvas.get_renderer()
        _legend_outside(fig, r)                         # columns re-chosen for the current width every time
        canvas.draw(); r = canvas.get_renderer()
        _fix_ticklabels(fig, r)
        _place_annotations(fig, r)
        canvas.draw(); r = canvas.get_renderer()
        if _overlaps(fig, r) == 0 or s <= MIN_SCALE + 1e-9:
            break
        s = max(MIN_SCALE, s * 0.88)
    fig._fit_scale = s
