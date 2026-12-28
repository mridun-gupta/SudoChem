"""Offscreen GUI layout audit for the K12N Otto Cycle Simulator (checks v1.0.0 and v1.1.0 the same way).

python verification/gui_layout_audit.py APP_ROOT OUT_DIR SCALE WxH [WxH ...]
(normally started by verification/gui_layout_check.py, which runs every Windows display-scale case)
Sizes are PHYSICAL screen pixels; the logical window is size/scale (as Windows display scaling does).
For every page and every tab it saves a screenshot and checks:
  squeezed   - a widget is smaller than its minimumSizeHint (text or control clipped)
  overlap    - two visible sibling widgets intersect
  outside    - a child widget extends outside its parent (clipped by the parent)
  elided     - table/tree header or cell text wider than its column (shown with ...)
  combo      - combo-box current text wider than its edit field
  hscroll    - navigation list shows a horizontal scroll bar
  window     - the window's minimum size exceeds the logical screen
  plot-*     - matplotlib text overlapping other text / legend over data / text outside the figure
"""
import json, os, sys
root, out, scale = sys.argv[1], sys.argv[2], float(sys.argv[3])
sizes = [tuple(int(v) for v in s.split("x")) for s in sys.argv[4:]]
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_SCALE_FACTOR"] = str(scale)
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
FONT_DPI = os.environ.get("AUDIT_FONT_DPI")          # emulates Windows "Text size" (fonts only) e.g. 120 = 125 %
if FONT_DPI:
    os.environ["QT_FONT_DPI"] = FONT_DPI
TAG = "@%d%%" % round(scale * 100) + ("_text%d%%" % round(int(FONT_DPI) / 96 * 100) if FONT_DPI else "") + os.environ.get("AUDIT_SUFFIX", "")
root = os.path.abspath(root); out = os.path.abspath(out)
sys.path.insert(0, root); os.chdir(root)
from PySide6.QtCore import QRect, QTimer, Qt
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QAbstractButton, QComboBox, QAbstractSpinBox, QLineEdit,
                               QTableWidget, QTreeWidget, QHeaderView, QScrollBar, QTabWidget, QListWidget, QStackedWidget,
                               QAbstractScrollArea, QScrollArea, QToolBar, QSplitterHandle, QMessageBox, QDialog, QStyle,
                               QStyleOptionComboBox, QMenu, QFrame, QSizeGrip, QRubberBand, QTabBar, QToolButton)
import gui.main_window as gm
app = QApplication(sys.argv)
app.setStyle("Fusion")
if hasattr(gm, "app_font"):
    app.setFont(gm.app_font())
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

QMessageBox.critical = lambda *a, **k: print("CRITICAL:", a[2] if len(a) > 2 else a)
QMessageBox.warning = lambda *a, **k: print("WARNING:", a[2] if len(a) > 2 else a)
import faulthandler; faulthandler.dump_traceback_later(900, exit=True)
os.makedirs(out, exist_ok=True)
win = gm.MainWindow() if not hasattr(gm, "create_window") else gm.create_window()
win.show(); app.processEvents()
if hasattr(win, "run_all_sens"):
    win.run_all_sens(); app.processEvents()

SKIP_TYPES = (QScrollBar, QSplitterHandle, QMenu, QSizeGrip, QRubberBand)


def vis(w):
    return w.isVisible() and w.width() > 0 and w.height() > 0


def name(w):
    t = ""
    for attr in ("text", "title", "windowTitle", "placeholderText"):
        f = getattr(w, attr, None)
        if callable(f):
            try:
                t = f()
            except TypeError:
                t = ""
            if t:
                break
    return "%s%s%s" % (type(w).__name__, ("#" + w.objectName()) if w.objectName() else "", (" '%s'" % str(t)[:50]) if t else "")


def internal(w):
    n = w.objectName()
    return n.startswith("qt_") or isinstance(w, SKIP_TYPES)


def in_viewport_content(w):
    p = w.parentWidget()
    return p is not None and p.objectName() == "qt_scrollarea_viewport"


def check_widgets(top, tag):
    issues = []
    for w in [top] + top.findChildren(QWidget):
        if not vis(w) or internal(w) or w.isWindow() and w is not top:
            continue
        if isinstance(w, FigureCanvasQTAgg):
            continue
        # squeezed below the minimum size hint (clipped text / controls)
        msh = w.minimumSizeHint()
        if isinstance(w, QLabel) and w.wordWrap():
            need_h = w.heightForWidth(w.width())
            if need_h > w.height() + 1:
                issues.append(("squeezed", name(w), "needs h=%d has %d" % (need_h, w.height())))
        elif isinstance(w, (QLabel, QAbstractButton, QAbstractSpinBox, QLineEdit)) and msh.isValid():
            if w.width() + 1 < msh.width() or w.height() + 1 < msh.height():
                issues.append(("squeezed", name(w), "min %dx%d has %dx%d" % (msh.width(), msh.height(), w.width(), w.height())))
        if isinstance(w, QComboBox):
            opt = QStyleOptionComboBox(); w.initStyleOption(opt)
            r = w.style().subControlRect(QStyle.CC_ComboBox, opt, QStyle.SC_ComboBoxEditField, w)
            tw = w.fontMetrics().horizontalAdvance(w.currentText())
            if tw > r.width() + 1:
                issues.append(("combo", name(w), "text %d > field %d" % (tw, r.width())))
        if isinstance(w, (QTableWidget, QTreeWidget)) and w.horizontalScrollBar().isVisible() and w.horizontalScrollBar().maximum() > 0:
            issues.append(("hidden-cols", name(w), "table scrolls sideways by %d px" % w.horizontalScrollBar().maximum()))
        if isinstance(w, QScrollArea) and w.horizontalScrollBar().isVisible() and w.horizontalScrollBar().maximum() > 0:
            issues.append(("page-hscroll", name(w), "page wider than the window by %d px" % w.horizontalScrollBar().maximum()))
        if isinstance(w, QListWidget) and w.horizontalScrollBar().isVisible():
            issues.append(("hscroll", name(w), "horizontal scroll bar visible"))
        # children outside the parent / overlapping siblings
        kids = [c for c in w.children() if isinstance(c, QWidget) and vis(c) and not c.isWindow() and not internal(c)]
        if not in_viewport_content(w) and w.objectName() != "qt_scrollarea_viewport" and not isinstance(w, (QAbstractScrollArea, QTabBar, QToolBar)):
            R = QRect(0, 0, w.width(), w.height())
            for c in kids:
                g = c.geometry()
                if not R.adjusted(-1, -1, 1, 1).contains(g):
                    issues.append(("outside", name(c), "geom %s in %s %dx%d" % (g.getRect(), name(w), w.width(), w.height())))
        if not isinstance(w, (QStackedWidget, QTabBar, QToolBar)):
            for i in range(len(kids)):
                for j in range(i + 1, len(kids)):
                    a, b = kids[i].geometry(), kids[j].geometry()
                    it = a.intersected(b)
                    if it.width() > 2 and it.height() > 2:
                        issues.append(("overlap", name(kids[i]), "with %s (%dx%d)" % (name(kids[j]), it.width(), it.height())))
        # tables / trees: header and cell elision
        if isinstance(w, (QTableWidget, QTreeWidget)):
            hh = w.horizontalHeader() if isinstance(w, QTableWidget) else w.header()
            fm = hh.fontMetrics(); pad = 14
            cols = w.columnCount()
            for j in range(cols):
                txt = (w.horizontalHeaderItem(j).text() if isinstance(w, QTableWidget) and w.horizontalHeaderItem(j)
                       else (w.headerItem().text(j) if isinstance(w, QTreeWidget) else ""))
                if hh.isSectionHidden(j):
                    continue
                tw = max(fm.horizontalAdvance(x) for x in txt.split("\n"))
                if tw + pad > hh.sectionSize(j) + 1:
                    issues.append(("elided", name(w), "header '%s' %d > %d" % (txt, tw + pad, hh.sectionSize(j))))
            if isinstance(w, QTableWidget):
                fmc = w.fontMetrics()
                for i in range(w.rowCount()):
                    for j in range(cols):
                        it = w.item(i, j)
                        if it is None or not it.text():
                            continue
                        lines = it.text().split("\n")
                        need = max(fmc.horizontalAdvance(s) for s in lines) + 20
                        have = w.columnWidth(j)
                        if need > have + 1:
                            # word-wrapped cells are fine if the row is tall enough
                            if w.wordWrap():
                                br = fmc.boundingRect(QRect(0, 0, max(have - 20, 1), 10000), Qt.TextWordWrap, it.text())
                                longest_word = max(fmc.horizontalAdvance(x) for x in it.text().split()) if it.text().split() else 0
                                if br.height() <= w.rowHeight(i) - 4 and longest_word + 20 <= have + 1:
                                    continue
                            issues.append(("elided", name(w), "cell(%d,%d) '%s' needs %d has %d" % (i, j, it.text()[:40], need, have)))
            else:
                fmc = w.fontMetrics()
                def walk(item, depth):
                    for j in range(cols):
                        t = item.text(j)
                        if not t:
                            continue
                        need = fmc.horizontalAdvance(t) + 10 + (w.indentation() * depth if j == 0 else 0)
                        if need > hh.sectionSize(j) + 1 and w.wordWrap():
                            idx = w.indexFromItem(item, j); vr = w.visualRect(idx)
                            avail = hh.sectionSize(j) - 14 - (w.indentation() * depth if j == 0 else 0)
                            br = fmc.boundingRect(QRect(0, 0, max(avail, 1), 100000), Qt.TextWordWrap, t)
                            lw = max([fmc.horizontalAdvance(x) for x in t.split()] or [0])
                            if br.height() <= vr.height() + 1 and lw <= avail + 2:
                                continue
                            if vr.height() == 0:
                                continue
                        if need > hh.sectionSize(j) + 1:
                            issues.append(("elided", name(w), "tree '%s' needs %d has %d" % (t[:40], need, hh.sectionSize(j))))
                    if item.isExpanded():
                        for k in range(item.childCount()):
                            walk(item.child(k), depth + 1)
                for k in range(w.topLevelItemCount()):
                    walk(w.topLevelItem(k), 1)
    return issues


def check_plots(top):
    issues = []
    for c in top.findChildren(FigureCanvasQTAgg):
        if not vis(c):
            continue
        fig = c.figure
        try:
            c.draw()
        except Exception as e:
            issues.append(("plot-error", "canvas", str(e))); continue
        rend = c.get_renderer()
        fb = fig.bbox
        texts = []
        for ax in fig.axes:
            if not ax.get_visible():
                continue
            cand = [ax.xaxis.label, ax.yaxis.label, ax.title] + list(ax.texts)
            abb = ax.get_window_extent(rend)
            def _in(t, axis):
                b = t.get_window_extent(rend); cx = (b.x0 + b.x1) / 2; cy = (b.y0 + b.y1) / 2
                return (abb.x0 - 2 <= cx <= abb.x1 + 2) if axis == "x" else (abb.y0 - 2 <= cy <= abb.y1 + 2)
            if ax.axison:
                cand += [t for t in ax.get_xticklabels() if ax.xaxis.get_visible() and t.get_visible() and t.get_text() and _in(t, "x")]
                cand += [t for t in ax.get_yticklabels() if ax.yaxis.get_visible() and t.get_visible() and t.get_text() and _in(t, "y")]
            leg = ax.get_legend()
            lbb = leg.get_window_extent(rend) if leg is not None and leg.get_visible() else None
            for t in cand:
                if t.get_visible() and t.get_text().strip():
                    texts.append((t, t.get_window_extent(rend)))
            if lbb is not None:
                texts.append((leg, lbb))
                # data under the legend
                inside = tot = 0
                for ln in ax.get_lines():
                    xy = ax.transData.transform(ln.get_xydata()) if len(ln.get_xydata()) else []
                    for x, y in xy:
                        tot += 1
                        if lbb.x0 <= x <= lbb.x1 and lbb.y0 <= y <= lbb.y1:
                            inside += 1
                for p in ax.patches:
                    pb = p.get_window_extent(rend)
                    if pb.width > 1 and pb.height > 1 and pb.overlaps(lbb):
                        inter = (min(pb.x1, lbb.x1) - max(pb.x0, lbb.x0)) * (min(pb.y1, lbb.y1) - max(pb.y0, lbb.y0))
                        if inter > 30:
                            issues.append(("plot-legend", "legend", "legend covers a bar (%d px²)" % inter))
                if inside:
                    issues.append(("plot-legend", "legend", "%d of %d plotted points under the legend" % (inside, tot)))
        fig_texts = [t for t in fig.texts if t.get_visible() and t.get_text().strip()]
        texts += [(t, t.get_window_extent(rend)) for t in fig_texts]
        for t, bb in texts:
            if bb.x0 < fb.x0 - 1 or bb.y0 < fb.y0 - 1 or bb.x1 > fb.x1 + 1 or bb.y1 > fb.y1 + 1:
                issues.append(("plot-outside", "text", "'%s' outside figure" % _txt(t)))
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                (ta, a), (tb, b) = texts[i], texts[j]
                if a.overlaps(b):
                    ov = (min(a.x1, b.x1) - max(a.x0, b.x0)) * (min(a.y1, b.y1) - max(a.y0, b.y0))
                    if ov > 4:
                        issues.append(("plot-overlap", "text", "'%s' overlaps '%s'" % (_txt(ta), _txt(tb))))
    return issues


def _txt(t):
    return t.get_text()[:30] if hasattr(t, "get_text") else type(t).__name__


import time
SETTLE = 0.9 if os.environ.get("AUDIT_SUFFIX") else 0.35   # the shrinking run re-wraps tables: give Qt time under load


def settle(t=None):
    end = time.time() + (SETTLE if t is None else t)
    while time.time() < end:
        app.processEvents(); time.sleep(0.01)


def pages():
    nav = getattr(win, "nav")
    stack = getattr(win, "stack")
    for i in range(stack.count()):
        nav.setCurrentRow(i); settle()
        pg = stack.currentWidget()
        tabs = [t for t in pg.findChildren(QTabWidget)]
        label = nav.item(i).text().strip()
        if not tabs:
            yield i, label, None, pg
        else:
            tw = tabs[0]
            for k in range(tw.count()):
                tw.setCurrentIndex(k); settle()
                yield i, label, tw.tabText(k), pg


report = {"scale": scale, "font_dpi": FONT_DPI, "cases": []}
for (W, H) in sizes:
    lw, lh = int(round(W / scale)), int(round(H / scale))
    win.resize(lw, lh); settle()
    minsz = win.minimumSizeHint()
    base_iss = []
    if win.width() > lw + 1 or win.height() > lh + 1:
        base_iss.append(("window", "MainWindow", "window min %dx%d > screen %dx%d" % (win.width(), win.height(), lw, lh)))
    for i, label, tab, pg in pages():
        iss = list(base_iss) + check_widgets(win, label) + check_plots(win)
        tag = "%dx%d%s_p%02d%s" % (W, H, TAG, i + 1, ("_t" + "".join(ch for ch in tab if ch.isalnum())[:18]) if tab else "")
        png = os.path.join(out, tag + ".png")
        win.grab().save(png)
        # de-duplicate
        seen = []; [seen.append(x) for x in iss if x not in seen]
        report["cases"].append({"screen": "%dx%d" % (W, H), "scale": scale, "logical": "%dx%d" % (lw, lh),
                                "page": label, "tab": tab, "png": os.path.basename(png), "issues": seen})

# dialogs: About box (captured while it is open)
def grab_dialogs():
    for w in app.topLevelWidgets():
        if isinstance(w, (QMessageBox, QDialog)) and w.isVisible():
            app.processEvents()
            iss = check_widgets(w, "about")
            w.grab().save(os.path.join(out, "about%s.png" % TAG))
            report["cases"].append({"screen": "dialog", "scale": scale, "page": "About dialog", "tab": None,
                                    "png": "about%s.png" % TAG, "issues": iss})
            w.done(0)
QTimer.singleShot(300, grab_dialogs)
win.about()
json.dump(report, open(os.path.join(out, "audit%s.json" % TAG), "w"), indent=1)
n = sum(len(c["issues"]) for c in report["cases"])
print("%s: %d cases, %d issues" % (TAG, len(report["cases"]), n))
