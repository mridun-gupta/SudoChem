"""ENERGY-025 CSP Thermal Storage - main window (PySide6).

Pages (statement Section 23 GUI tabs plus dashboard, verification and data): Dashboard, Design basis,
Operating conditions, Streams, Balances, Equipment, Utilities, Economics, Automation, Sensitivity, Verification,
Data and sources, Reports and log. The window collects inputs, calls cspstore.model.run_case() in a worker thread and
shows the results. It holds no equations: every number comes from the engine, every plot from cspstore.reporting_plots
(the same functions that draw the report figures).

Layout rules (checked by verification/gui_layout_check.py):
  * every page is a scroll area; small windows scroll instead of squeezing widgets,
  * no fixed pixel heights or widths around text; sizes come from font metrics,
  * cards and input groups reflow (4/3/2/1 columns); plot | table pairs stack when narrow,
  * tables size columns from their content, wrap long text and scroll sideways only if they must,
  * figures are re-fitted to their canvas on every resize (gui/figure_fit.py),
  * the window opens at a size that fits the screen it is on."""
import copy
import csv
import datetime
import json
import os
import subprocess
import sys
import traceback

from PySide6.QtCore import Qt, QSize, QTimer, QThread, Signal, QObject
from PySide6.QtGui import QAction, QFont, QKeySequence, QGuiApplication, QImage, QPixmap, QPainter
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel,
                               QListWidget, QListWidgetItem, QStackedWidget, QDoubleSpinBox, QComboBox, QPushButton,
                               QFrame, QFileDialog, QMessageBox, QPlainTextEdit, QToolBar, QStatusBar, QTabWidget,
                               QTreeWidget, QTreeWidgetItem, QSizePolicy, QStyle, QHeaderView, QDialog, QScrollArea)
import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from cspstore.input_validation import load_case, InputError  # noqa: E402
from cspstore.model import run_case, SCENARIO_DEFS, scenario_case  # noqa: E402
from cspstore import reporting_plots as F  # noqa: E402
from cspstore.report_data import pack, dyn_pack, js, write_tables, VERSION as ENGINE_VERSION  # noqa: E402
from cspstore import control_logic as CL  # noqa: E402
from gui import GUI_VERSION  # noqa: E402
from gui.figure_fit import fit_figure  # noqa: E402
from gui.widgets import (fmt, Text, ElidedLabel, Banner, Section, StatCard, ResponsiveGrid, flow_row, scroll_page,  # noqa: E402
                         page, AdaptiveSplitter, DataTable, AutoHeightTable, wrap_label, WrapDelegate, fit_combo)

APP = "ENERGY-025 CSP Thermal Storage"
DB_PATH = os.path.join(ROOT, "data", "property_database.json")
RESULTS = os.path.join(ROOT, "results", "results.json")


def message_figure(title, text):
    f = Figure(figsize=(16 / 2.54, 8 / 2.54), layout="constrained"); ax = f.add_subplot(); ax.axis("off")
    ax.text(0.5, 0.6, title, ha="center", fontsize=13, weight="bold"); ax.text(0.5, 0.4, text[:120], ha="center", fontsize=10, wrap=True)
    return f


# --------------------------------------------------------------------------------------------- plots
class FitCanvas(FigureCanvasQTAgg):
    def __init__(self, fig):
        super().__init__(fig)
        self.setMinimumSize(340, 250); self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._t = QTimer(self); self._t.setSingleShot(True); self._t.timeout.connect(self.refit)

    def resizeEvent(self, e):
        super().resizeEvent(e); self._t.start(40)

    def showEvent(self, e):
        super().showEvent(e); self._t.start(0)

    def refit(self):
        if not self.isVisible():
            return
        try:
            fit_figure(self.figure)
        except Exception:
            pass
        self.draw_idle()


class PlotBar(NavigationToolbar2QT):
    def __init__(self, canvas, parent, status=None):
        super().__init__(canvas, parent, coordinates=False); self._status_cb = status

    def set_message(self, s):
        if self._status_cb is not None and s:
            self._status_cb(s.replace("\n", "  "))


class PlotPanel(QFrame):
    def __init__(self, min_h=320, status=None):
        super().__init__(); self.setObjectName("PlotFrame")
        self.lay = QVBoxLayout(self); self.lay.setContentsMargins(6, 4, 6, 6); self.lay.setSpacing(2)
        self.canvas = None; self.bar = None; self.fig = None; self._status = status
        self.setMinimumHeight(min_h); self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def show_figure(self, fig):
        for w in (self.bar, self.canvas):
            if w is not None:
                self.lay.removeWidget(w); w.hide(); w.deleteLater()
        fig.set_dpi(100); fig._original_dpi = 100      # Qt multiplies _original_dpi by the display scale (200 dpi style -> 2x text)
        self.fig = fig; fig._fit_ref_h = fig.get_size_inches()[1]
        self.canvas = FitCanvas(fig)
        # never squeeze a figure far below its designed height (multi-panel figures need their rows)
        self.canvas.setMinimumHeight(max(250, int(0.8 * fig.get_size_inches()[1] * 100)))
        self.bar = PlotBar(self.canvas, self, self._status); self.bar.setIconSize(QSize(18, 18))
        self.lay.addWidget(self.bar); self.lay.addWidget(self.canvas, 1)
        if self.isVisible():
            self.canvas.refit()

    def draw(self, fn, *a, **k):
        try:
            self.show_figure(fn(*a, **k))
        except Exception as e:
            self.show_figure(message_figure("Plot not available", str(e)))


class ScaledImage(QWidget):
    """Paints a pixmap scaled uniformly (aspect ratio kept), top-aligned and centred horizontally; its height follows
    its width (heightForWidth), so the picture never floats in empty space."""
    def __init__(self):
        super().__init__(); self.pix = None
        pol = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred); pol.setHeightForWidth(True); self.setSizePolicy(pol)
        self.setMinimumSize(200, 120)

    def set_pixmap(self, pix):
        self.pix = pix; self.updateGeometry(); self.update()

    def _ratio(self):
        return self.pix.height() / max(self.pix.width(), 1) if self.pix is not None else 0.5

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return max(120, int(w * self._ratio()))

    def paintEvent(self, e):
        if self.pix is None or self.pix.isNull():
            return
        p = QPainter(self); p.setRenderHint(QPainter.SmoothPixmapTransform)
        s = min(self.width() / self.pix.width(), self.height() / self.pix.height())
        w, h = self.pix.width() * s, self.pix.height() * s
        p.drawPixmap(int((self.width() - w) / 2), 0, int(w), int(h), self.pix)
        p.end()

    def sizeHint(self):
        return QSize(700, int(700 * self._ratio()))


def render_pixmap(fig, dpi=160):
    """Draw a matplotlib figure at its own (report) size with Agg and return a QPixmap."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    fig.set_dpi(dpi); c = FigureCanvasAgg(fig); c.draw()
    w, h = c.get_width_height(); buf = bytes(c.buffer_rgba())
    img = QImage(buf, w, h, 4 * w, QImage.Format_RGBA8888).copy()
    return QPixmap.fromImage(img)


class DiagramPanel(QFrame):
    """Fixed-geometry diagrams (PFD, P&ID, state sequence). They are drawn once at their report size, where
    verification/figure_text_check.py checks that no text overlaps, and the picture is scaled uniformly to the
    panel, so no label can move onto another. 'Open full size' shows it at 100 % in its own scrollable window."""
    def __init__(self, min_h=320, status=None):
        super().__init__(); self.setObjectName("PlotFrame"); self.fig = None; self.pix = None
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 4, 6, 6); lay.setSpacing(4)
        self.view = ScaledImage(); self.view.setToolTip("Diagram drawn at report size; use Open full size to read small labels.")
        b = QPushButton("Open full size"); b.setObjectName("Secondary"); b.clicked.connect(self.open_full)
        lay.addWidget(flow_row(b)); lay.addWidget(self.view, 1)
        self.setMinimumHeight(min_h); self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def show_figure(self, fig):
        self.fig = fig; self.pix = render_pixmap(fig); self.view.set_pixmap(self.pix)

    def draw(self, fn, *a, **k):
        try:
            self.show_figure(fn(*a, **k))
        except Exception as e:
            self.show_figure(message_figure("Diagram not available", str(e)))

    def open_full(self):
        if self.pix is None:
            return
        dlg = QDialog(self); dlg.setWindowTitle("Diagram, full size"); l = QVBoxLayout(dlg)
        sa = QScrollArea(); lab = QLabel(); pm = QPixmap(self.pix); pm.setDevicePixelRatio(1.6); lab.setPixmap(pm)
        sa.setWidget(lab); l.addWidget(sa)
        scr = QGuiApplication.primaryScreen().availableGeometry()
        dlg.resize(min(scr.width() - 60, int(self.pix.width() / 1.6) + 40), min(scr.height() - 80, int(self.pix.height() / 1.6) + 40))
        dlg.show()




# --------------------------------------------------------------------------------------------- inputs
LABELS = {
    "plant.Q_sgs": "Steam-generator duty (discharge)", "plant.t_storage": "Storage hours at full duty",
    "plant.SM": "Solar multiple", "plant.load": "Steam-generator load (fraction)", "plant.cycles": "Full cycles per year",
    "site.T_amb": "Ambient temperature (design day)", "site.wind": "Wind speed", "site.dT_sky": "Sky depression (radiation)",
    "site.t_sunrise": "Sunrise", "site.t_sunset": "Sunset", "site.rec_min": "Receiver minimum flux fraction",
    "site.t_on": "Steam generator start", "site.t_run": "Steam generator hours per day", "site.cloudy": "Passing clouds (0/1)",
    "salt.type": "Salt (0 solar salt, 1 Hitec XL)", "salt.T_hot": "Hot-tank temperature", "salt.T_cold": "Cold-tank temperature",
    "salt.T_heat_set": "Heater set point (tank hold)", "salt.makeup": "Salt make-up per year (fraction)",
    "tanks.concept": "Concept (0 two-tank, 1 thermocline)", "tanks.H_liq": "Maximum salt height", "tanks.h_heel": "Heel height",
    "tanks.freeboard": "Freeboard", "tanks.margin": "Volume margin", "tanks.course": "Shell course height",
    "tanks.E_joint": "Weld joint efficiency", "tanks.life": "Design life (corrosion)", "tanks.t_ins_hot": "Hot-tank wall insulation",
    "tanks.t_ins_cold": "Cold-tank wall insulation", "tanks.t_roof_hot": "Hot-tank roof insulation",
    "tanks.t_roof_cold": "Cold-tank roof insulation", "tanks.dT_ullage": "Salt minus ullage gas temperature",
    "tanks.t_ifb": "Insulating firebrick layer", "tanks.t_foam": "Foam-glass layer", "tanks.t_conc": "Concrete slab",
    "tanks.h_duct": "Foundation air-duct coefficient", "tanks.dT_duct": "Cooling-air temperature rise",
    "tanks.T_conc_max": "Maximum concrete temperature", "tanks.bearing": "Allowable soil bearing",
    "hydraulics.H_tower": "Receiver elevation (tower)", "hydraulics.L_riser": "Riser horizontal run", "hydraulics.L_down": "Downcomer horizontal run",
    "hydraulics.L_hot": "Hot line to steam generator", "hydraulics.L_ret": "Return line", "hydraulics.z_sgs": "Steam-generator elevation",
    "hydraulics.v_design": "Pipe design velocity", "hydraulics.eps": "Pipe roughness", "hydraulics.P_rec_out": "Receiver outlet pressure",
    "hydraulics.dP_cv": "Control-valve allowance", "hydraulics.dP_sgs": "Steam-generator salt-side ΔP",
    "hydraulics.n_paths": "Receiver flow paths", "hydraulics.n_panels": "Panels per path", "hydraulics.n_tubes": "Tubes per panel",
    "hydraulics.d_tube": "Tube outside diameter", "hydraulics.w_tube": "Tube wall", "hydraulics.L_panel": "Panel height",
    "hydraulics.t_ins_pipe": "Pipe insulation", "hydraulics.dT_abs": "Absorber minus salt temperature",
    "pumps.eta_p": "Pump efficiency", "pumps.eta_m": "Motor efficiency", "pumps.sf": "Motor service factor",
    "pumps.n_run": "Running pumps per service", "pumps.npshr": "NPSH required", "pumps.min_flow": "Minimum flow fraction",
    "economics.price_el": "Electricity price", "economics.price_heat": "Value of stored heat", "economics.interest": "Discount rate",
    "economics.life": "Plant life", "economics.maint": "Maintenance (fraction of CAPEX)", "economics.insurance": "Insurance",
    "economics.fte": "Operators (full-time equivalent)", "economics.salary": "Loaded salary", "economics.f_install": "Pump installation factor",
    "economics.f_ic": "Instrumentation factor", "economics.f_elec": "Electrical factor", "economics.f_civil": "Civil factor",
    "economics.f_eng": "Engineering factor", "economics.f_cont": "Contingency", "economics.price_fuel": "First-fill fuel price",
    "economics.grid_co2": "Grid CO₂ factor", "economics.P_aux": "Auxiliary load", "economics.waste_price": "Waste salt disposal",
}
UNIT = {"degC": " °C", "bar(a)": " bar(a)", "bar": " bar", "-": "", "m2": " m²", "W/(m2 K)": " W/(m²·K)", "m3": " m³",
        "kg/m3": " kg/m³", "1/y": " 1/y", "um": " µm"}
SWITCHES = ("site.cloudy", "salt.type", "tanks.concept")
SWITCH_TEXT = {"salt.type": ("Solar salt", "Hitec XL"), "tanks.concept": ("Two-tank", "Thermocline"), "site.cloudy": ("No", "Yes")}
BASIS_SECS = [("Plant duty and dispatch", ("plant",)), ("Site and design day", ("site",)), ("Salt", ("salt",))]
OPER_SECS = [("Tanks and foundations", ("tanks",)), ("Hydraulics and receiver", ("hydraulics",)), ("Pumps", ("pumps",))]
ECON_SECS = [("Prices and factors (ASSUMED)", ("economics",))]
PAGE_NAMES = ["Dashboard", "Design basis", "Operating conditions", "Streams", "Balances", "Equipment", "Utilities",
              "Economics", "Automation", "Sensitivity", "Verification", "Data and sources", "Reports and log"]
SENS_VIEWS = [("oat_economic", "One-at-a-time: design and process (8)"), ("oat_site", "One-at-a-time: site, prices, operation (8)"),
              ("tornado", "Tornado of LCOS"), ("grid", "Hot temperature × salt height window"),
              ("mc", "Monte Carlo (multivariable)"), ("opt", "Constrained optimisation (velocity, insulation, height)")]
DYN_TEXT = {"heater_fail": "multi-day"}


def decimals(lo, hi, val):
    if isinstance(val, int) and not isinstance(val, bool) and float(lo).is_integer() and float(hi).is_integer() and hi - lo <= 20:
        return 0
    m = max(abs(lo), abs(hi))
    if m >= 10000: return 0
    if m >= 100: return 1
    if m >= 10: return 2
    if m >= 1: return 3
    return 4


def std_icon(widget, name):
    return widget.style().standardIcon(getattr(QStyle.StandardPixmap, name))


class Worker(QObject):
    done = Signal(object); failed = Signal(str); progress = Signal(str)

    def __init__(self, fn):
        super().__init__(); self.fn = fn

    def run(self):
        try:
            self.done.emit(self.fn(self.progress.emit))
        except Exception as e:
            self.failed.emit("%s\n%s" % (e, traceback.format_exc()))


def _g6(v):
    """Compact 6-significant-figure text for validation values (large closure sums otherwise widen the table)."""
    if isinstance(v, (int, float)) and abs(v) >= 1e6:
        return Text("%.6g" % v)
    return v


class MainWindow(QMainWindow):
    PAGE_NAMES = PAGE_NAMES

    def __init__(self, case=None):
        super().__init__(); self.setWindowTitle("%s %s - storage vessel and pressure drop" % (APP, GUI_VERSION))
        with open(DB_PATH, encoding="utf-8") as f:
            self.db = json.load(f)
        self.case = copy.deepcopy(case) if case else load_case()
        self.saved = json.load(open(RESULTS, encoding="utf-8")) if os.path.exists(RESULTS) else {}
        self.R = None; self.widgets = {}; self.figs = {}; self._thread = None; self.case_label = "Base"
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.qss"), encoding="utf-8") as f:
            self.setStyleSheet(f.read())
        self.status_label = ElidedLabel("Ready."); sb = QStatusBar(); sb.addWidget(self.status_label, 1); self.setStatusBar(sb)
        self._toolbar()
        central = QWidget(); central.setObjectName("Central")
        root = QVBoxLayout(central); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)
        root.addWidget(self._header())
        body = QHBoxLayout(); body.setSpacing(0); body.setContentsMargins(0, 0, 0, 0)
        body.addWidget(self._sidebar())
        self.stack = QStackedWidget()
        self.logbox = QPlainTextEdit(); self.logbox.setReadOnly(True)
        for fn in (self._p_dash, self._p_basis, self._p_oper, self._p_streams, self._p_bal, self._p_equip, self._p_util,
                   self._p_econ, self._p_auto, self._p_sens, self._p_ver, self._p_data, self._p_log):
            self.stack.addWidget(scroll_page(fn()))
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex); self.nav.setCurrentRow(0)
        body.addWidget(self.stack, 1); root.addLayout(body, 1)
        self.setCentralWidget(central); self.setMinimumSize(900, 540)
        self.load_case_to_form(self.case)
        if self.saved.get("base"):
            self.R = self.saved
            self._set_badge("SAVED RESULTS", "#1F4E79")
            msg = ("Showing the saved full run (results/results.json, %s). Change inputs and press Run (F5) to recompute "
                   "(about 2 s)." % self.saved.get("meta", {}).get("generated", ""))
            self.msg.set(msg, "info"); self.basis_msg.set(msg, "info"); self.log(msg)
            self.show_results()
        else:
            self.run(blocking=True)
        self.show_sens(); self.show_verification(); self.show_dyn()

    # ------------------------------------------------------------------ chrome
    def status(self, text):
        self.status_label.setText(text)

    def log(self, msg):
        self.logbox.appendPlainText("[%s] %s" % (datetime.datetime.now().strftime("%H:%M:%S"), msg))

    def _header(self):
        h = QFrame(); h.setObjectName("Header"); lay = QHBoxLayout(h); lay.setContentsMargins(20, 10, 20, 10); lay.setSpacing(16)
        v = QVBoxLayout(); v.setSpacing(2)
        t = QLabel(APP); t.setObjectName("HeaderTitle")
        self.sub = ElidedLabel("Two-tank molten-salt storage of a solar tower · tanks, pressure drop, exergy and automation · SI units internally")
        self.sub.setObjectName("HeaderSub"); v.addWidget(t); v.addWidget(self.sub); lay.addLayout(v, 1)
        self.badge = QLabel("NOT RUN"); self.badge.setObjectName("Badge"); self.badge.setStyleSheet("background:#6B7280;")
        self.badge.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed); self.badge.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.badge, 0, Qt.AlignVCenter)
        return h

    def _sidebar(self):
        box = QWidget(); v = QVBoxLayout(box); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(0)
        self.nav = QListWidget(); self.nav.setObjectName("Sidebar")
        self.nav.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff); self.nav.setFrameShape(QFrame.NoFrame)
        for i, nm in enumerate(PAGE_NAMES):
            it = QListWidgetItem("%d   %s" % (i + 1, nm)); it.setToolTip(nm); self.nav.addItem(it)
        foot = QLabel("GUI %s · cspstore %s" % (GUI_VERSION, ENGINE_VERSION)); foot.setObjectName("SidebarFoot")
        v.addWidget(self.nav, 1); v.addWidget(foot)
        fm = self.nav.fontMetrics()
        wid = max(fm.horizontalAdvance(self.nav.item(i).text()) for i in range(self.nav.count())) + 14 * 2 + 4 + 22
        self._side_full = max(wid, foot.sizeHint().width() + 4)
        self._side_compact = fm.horizontalAdvance("13") + 14 * 2 + 4 + 22
        self.side_box = box; self.side_foot = foot; self._compact = None; self._set_compact(False)
        for i in range(min(10, len(PAGE_NAMES))):
            a = QAction(self); a.setShortcut(QKeySequence("Ctrl+%d" % ((i + 1) % 10)))
            a.triggered.connect(lambda _=False, k=i: self.nav.setCurrentRow(k)); self.addAction(a)
        return box

    def _toolbar(self):
        tb = QToolBar("Main"); tb.setObjectName("MainToolBar"); tb.setMovable(False); tb.setIconSize(QSize(18, 18))
        tb.setToolButtonStyle(Qt.ToolButtonTextBesideIcon); self.addToolBar(tb); self.tb = tb
        for txt, key, icon, fn in (("Run", "F5", "SP_MediaPlay", self.run), ("Reset", "Ctrl+R", "SP_BrowserReload", self.reset),
                                   ("Open case", "Ctrl+O", "SP_DialogOpenButton", self.open_case),
                                   ("Save case", "Ctrl+S", "SP_DialogSaveButton", self.save_case),
                                   ("Export results", "Ctrl+E", "SP_ArrowDown", self.export_results),
                                   ("Export figures", "Ctrl+G", "SP_FileDialogContentsView", self.export_figures),
                                   ("About", "F1", "SP_MessageBoxInformation", self.about)):
            a = QAction(std_icon(self, icon), txt, self); a.setShortcut(QKeySequence(key)); a.setToolTip("%s  (%s)" % (txt, key))
            a.triggered.connect(lambda _=False, f=fn: f()); tb.addAction(a)

    def _set_compact(self, on):
        if on == self._compact:
            return
        self._compact = on
        for i, nm in enumerate(PAGE_NAMES):
            self.nav.item(i).setText(("%d" % (i + 1)) if on else ("%d   %s" % (i + 1, nm)))
            self.nav.item(i).setTextAlignment(Qt.AlignCenter if on else Qt.AlignLeft | Qt.AlignVCenter)
        self.side_foot.setVisible(not on)
        self.side_box.setFixedWidth(self._side_compact if on else self._side_full)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        w = e.size().width()
        want = Qt.ToolButtonTextBesideIcon if w >= 1000 else Qt.ToolButtonIconOnly
        if self.tb.toolButtonStyle() != want:
            self.tb.setToolButtonStyle(want)
        self._set_compact(w < 1200)

    def fit_to_screen(self):
        scr = self.screen() or QGuiApplication.primaryScreen()
        if scr is None:
            self.resize(1400, 880); return
        g = scr.availableGeometry()
        self.resize(max(min(1440, int(g.width() * 0.94)), min(900, g.width())), max(min(900, int(g.height() * 0.92)), min(540, g.height())))
        self.move(g.x() + (g.width() - self.width()) // 2, g.y() + max(0, (g.height() - self.height()) // 2))

    def _plot(self, key, min_h=340):
        p = PlotPanel(min_h, self.status); self.figs[key] = p; return p

    def _diagram(self, key, min_h=340):
        p = DiagramPanel(min_h, self.status); self.figs[key] = p; return p

    def _tab(self, tabs, title, *widgets, stretch_last=True):
        t = QWidget(); l = QVBoxLayout(t)
        for k, w in enumerate(widgets):
            l.addWidget(w, 1 if (stretch_last and k == len(widgets) - 1) else 0)
        tabs.addTab(t, title)
        return l

    def _form_groups(self, secs, min_col=380):
        grid = ResponsiveGrid(min_col_width=min_col, max_cols=2); boxes = []
        for title, sections in secs:
            box = Section(title); f = QFormLayout(); f.setRowWrapPolicy(QFormLayout.WrapLongRows)
            f.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow); box.body.addLayout(f)
            for sec in sections:
                for key, d in self.case[sec].items():
                    if not isinstance(d, dict) or not isinstance(d.get("value"), (int, float)):
                        continue
                    name = "%s.%s" % (sec, key)
                    if name in SWITCHES:
                        w = QComboBox(); a0, a1 = SWITCH_TEXT.get(name, ("No", "Yes")); w.addItem(a0, 0); w.addItem(a1, 1); fit_combo(w)
                    else:
                        lo, hi = d.get("range") or (0.0, 1e9)
                        w = QDoubleSpinBox(); w.setDecimals(decimals(lo, hi, d["value"])); w.setRange(lo, hi)
                        w.setSingleStep(max((hi - lo) / 20.0, 10 ** -w.decimals())); w.setSuffix(UNIT.get(d["unit"], " " + d["unit"]))
                        w.setKeyboardTracking(False); w.setMinimumWidth(w.sizeHint().width())
                    w.setToolTip("%s [%s] %s" % (d.get("status", ""), d.get("unit", ""), d.get("note", "")))
                    self.widgets[(sec, key)] = w
                    f.addRow(wrap_label(LABELS.get(name, key)), w)
            boxes.append(box)
        # a column is never narrower than the widest group needs, so two columns are used only when both fit
        grid._minw = max([min_col] + [b.minimumSizeHint().width() for b in boxes])
        for box in boxes:
            grid.addWidget(box)
        return grid

    # ------------------------------------------------------------------ pages
    # ------------------------------------------------------------------ pages
    def _p_dash(self):
        w, lay = page("Dashboard", "Storage, hydraulic and economic KPIs of the current case (statement Section 21). Change inputs on "
                                   "pages 2, 3 and 8 and press Run (F5). Per day = the converged (cyclic) design day.")
        self.msg = Banner("", "info"); lay.addWidget(self.msg)
        spec = [("cap", "Usable storage", "MWh_th"), ("salt", "Salt inventory (total)", "t"), ("D", "Tank diameter × shell height", "m"),
                ("sgs", "Delivered to steam generator", "MWh/d"), ("unmet", "Unmet / curtailed", "MWh/d"),
                ("loss", "Tank heat loss", "% of capacity per day"), ("eta", "Thermal efficiency", "–"), ("ex", "Exergy efficiency", "–"),
                ("p101", "P-101 cold pumps (electric)", "kW"), ("pv", "PV-102 drag-valve ΔP", "bar"),
                ("par", "Parasitic electricity", "kWh/MWh_th"), ("capex", "CAPEX (Class 5)", "M INR"),
                ("spec", "Specific CAPEX", "INR/kWh_th"), ("lcos", "Levelised cost of storage", "INR/kWh_th"),
                ("clos", "Mass / energy closure", "relative")]
        self.cards = {}; grid = ResponsiveGrid(min_col_width=190, max_cols=5)
        for k, l, u in spec:
            c = StatCard(l, u); self.cards[k] = c; grid.addWidget(c)
        lay.addWidget(grid)
        pg = ResponsiveGrid(min_col_width=600, max_cols=2)
        pg.addWidget(self._diagram("dash_pfd", 380)); pg.addWidget(self._plot("dash_lv", 380))
        pol = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding); pol.setHeightForWidth(True); pg.setSizePolicy(pol)
        lay.addWidget(pg, 1)
        return w

    def _p_basis(self):
        w, lay = page("Design basis", "Duty, design day and salt. Every input shows its unit; hover for its status "
                                      "(GIVEN, SOURCED, CHOSEN, ASSUMED) and note. Scenario presets apply the base case, the two "
                                      "alternatives, the turndown case and the disturbance case.")
        top = Section("Case")
        self.scen_cb = QComboBox()
        for k, (desc, _) in SCENARIO_DEFS.items():
            self.scen_cb.addItem(desc, k)
        fit_combo(self.scen_cb)
        b0 = QPushButton("Apply preset"); b0.setObjectName("Secondary"); b0.clicked.connect(self.apply_preset)
        top.body.addWidget(flow_row(wrap_label("Scenario preset"), self.scen_cb, b0))
        lay.addWidget(top)
        lay.addWidget(self._form_groups(BASIS_SECS))
        run = QPushButton("Run case  (F5)"); run.setObjectName("Run"); run.clicked.connect(lambda: self.run())
        rs = QPushButton("Reset to default"); rs.setObjectName("Secondary"); rs.clicked.connect(self.reset)
        lay.addWidget(flow_row(run, rs))
        self.basis_msg = Banner("", "info"); lay.addWidget(self.basis_msg)
        lay.addStretch(1)
        return w

    def _p_oper(self):
        w, lay = page("Operating conditions", "Tank, hydraulic and pump settings, the design-day operating window (levels, power, "
                                              "temperatures), the base case against the alternatives and the convergence of every solve.")
        tabs = QTabWidget()
        run = QPushButton("Run case  (F5)"); run.setObjectName("Run"); run.clicked.connect(lambda: self.run())
        self._tab(tabs, "Inputs", self._form_groups(OPER_SECS), flow_row(run))
        self._tab(tabs, "Design day", self._plot("day_lv", 360), self._plot("day_pw", 340), self._plot("day_T", 320), stretch_last=False)
        self.scen_table = AutoHeightTable([("Case", "wide"), ("LCOS\nINR/kWh", "num"), ("CAPEX\nM INR", "num"),
                                           ("η_ex", "num"), ("Loss\n%/d", "num"), ("Salt\nt", "num"), ("Tank D\nm", "num"),
                                           ("Unmet\nMWh/d", "num"), ("Status", "status")])
        self._tab(tabs, "Base vs alternatives", self.scen_table, self._plot("scen", 400), self._plot("daycmp", 340), stretch_last=False)
        self._tab(tabs, "Alt A thermocline", self._plot("tc", 380))
        self.conv_table = AutoHeightTable([("Solve", "wide"), ("Method", "text"), ("Iterations", "num"), ("Residual", "num"),
                                           ("Status", "status")])
        self._tab(tabs, "Convergence", self.conv_table, self._plot("conv", 320))
        lay.addWidget(tabs, 1)
        return w

    def _p_streams(self):
        w, lay = page("Streams", "Process flow diagram and the stream table (S1–S15) at the design point: peak charge with full "
                                 "discharge. h includes flow work (P − P_atm)/ρ and the potential energy g·z; reference 298.15 K.")
        tabs = QTabWidget()
        self._tab(tabs, "Process flow diagram", self._diagram("pfd", 460))
        self.stream_table = DataTable([("Stream", "short"), ("Description", "wide"), ("T\n°C", "num"), ("P\nbar(a)", "num"),
                                       ("z\nm", "num"), ("Phase", "short"), ("ṁ\nkg/s", "num"), ("v\nm/s", "num")], min_rows=10)
        self._tab(tabs, "Stream conditions", self.stream_table)
        self.prop_table = DataTable([("Stream", "short"), ("ρ\nkg/m³", "num"), ("μ\nmPa·s", "num"), ("c_p\nJ/(kg·K)", "num"),
                                     ("h\nkJ/kg", "num"), ("s\nJ/(kg·K)", "num"), ("ex\nkJ/kg", "num")], min_rows=10)
        self._tab(tabs, "Stream properties", self.prop_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_bal(self):
        w, lay = page("Balances", "Daily mass, energy, entropy and exergy balances of the storage system with closure, unit energy "
                                  "balances at the design point, and the design constraints. Relative closure = (in − out)/in.")
        tabs = QTabWidget()
        self.mass_table = AutoHeightTable([("Balance", "wide"), ("In", "num"), ("Out", "num"), ("Relative closure", "num"), ("Status", "status")])
        self.energy_table = AutoHeightTable([("Daily energy term", "wide"), ("Direction", "short"), ("MWh/d", "num")])
        self._tab(tabs, "Mass and energy (daily)", self.mass_table, self._plot("energy", 340), self.energy_table, stretch_last=False)
        self.unit_table = DataTable([("Unit", "short"), ("Name", "wide"), ("In kW", "num"), ("Q kW", "num"), ("W kW", "num"),
                                     ("Out kW", "num"), ("Relative", "num"), ("Status", "status")], min_rows=9)
        self._tab(tabs, "Energy by unit (design point)", self.unit_table)
        self.ex_table = DataTable([("Unit", "short"), ("Name", "wide"), ("S_gen MJ/K·d", "num"), ("E_D MWh/d", "num"),
                                   ("Share", "num")], min_rows=9)
        self._tab(tabs, "Entropy and exergy", AdaptiveSplitter(self._plot("ex", 380), self.ex_table, breakpoint=1250, stretch=(3, 2)))
        self.chk_table = AutoHeightTable([("Constraint", "text"), ("Value", "wide"), ("Status", "status")])
        self._tab(tabs, "Constraints", self.chk_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_equip(self):
        w, lay = page("Equipment", "Storage tanks (API 650 one-foot screening, heat loss, foundation), pressure drop and pumps "
                                   "(Darcy–Weisbach, Colebrook), PV-102 drag valve, heaters and tracing, and the datasheets.")
        tabs = QTabWidget()
        self.tank_table = AutoHeightTable([("Item", "wide"), ("Hot / thermocline", "num"), ("Cold", "num"), ("Unit", "short")])
        self._tab(tabs, "Tanks", self.tank_table, AdaptiveSplitter(self._plot("shell", 340), self._plot("tloss", 340),
                                                                   breakpoint=1150, stretch=(1, 1)), stretch_last=False)
        self.seg_table = DataTable([("Segment", "short"), ("L m", "num"), ("D mm", "num"), ("v m/s", "num"), ("Re", "num"),
                                    ("f", "num"), ("ΣK", "num"), ("ΔP kPa", "num"), ("T °C", "num")], min_rows=8)
        self._tab(tabs, "Pressure drop", self._plot("hgl", 360), self._plot("seg", 320), self.seg_table, stretch_last=False)
        self.pump_table = AutoHeightTable([("Item", "wide"), ("P-101", "num"), ("P-201", "num"), ("Unit", "short")])
        self._tab(tabs, "Pumps and valve", self._plot("syscurve", 340), self.pump_table, stretch_last=False)
        self.ds_cb = QComboBox(); self.ds_cb.currentIndexChanged.connect(self.show_datasheet)
        self.ds_table = AutoHeightTable([("Item", "text"), ("Value", "wide")])
        self._tab(tabs, "Datasheets", flow_row(wrap_label("Equipment"), self.ds_cb), self.ds_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_util(self):
        w, lay = page("Utilities", "Electricity by consumer, first-fill melting, hydrotest water, wastes with the Indian rules that "
                                   "apply, and the indirect CO₂ of the parasitic electricity.")
        s1 = Section("Electricity")
        self.util_table = AutoHeightTable([("Consumer", "wide"), ("Energy MWh/d", "num"), ("Installed kW", "num")])
        s1.body.addWidget(self.util_table); lay.addWidget(s1)
        s2 = Section("Commissioning, waste and emissions")
        self.waste_table = AutoHeightTable([("Item", "wide"), ("Quantity", "num"), ("Unit", "short"), ("Route / regulation", "wide")])
        s2.body.addWidget(self.waste_table); lay.addWidget(s2)
        s3 = Section("Improvement options (exergy analysis)")
        self.impr_table = AutoHeightTable([("Option", "wide"), ("Effect", "text"), ("Saving M INR/y", "num"), ("CAPEX M INR", "num"),
                                           ("Payback y", "num")])
        s3.body.addWidget(self.impr_table); lay.addWidget(s3)
        lay.addStretch(1)
        return w

    def _p_econ(self):
        w, lay = page("Economics", "Class 5 screening estimate (INR 2026, India): salt, tanks, foundations, pumps, piping, heaters and "
                                   "valve, plus I&C, electrical, civil, engineering, first fill and contingency. LCOS = (CRF·CAPEX + OPEX) / "
                                   "heat cycled. Every unit rate is ASSUMED.")
        tabs = QTabWidget()
        self.capex_table = AutoHeightTable([("CAPEX item", "wide"), ("Purchased\nM INR", "num"), ("Install\nfactor", "num"),
                                            ("Installed\nM INR", "num")])
        self._tab(tabs, "CAPEX", self.capex_table)
        self.opex_table = AutoHeightTable([("Annual item", "wide"), ("Type", "short"), ("M INR/y", "num")])
        self._tab(tabs, "OPEX and LCOS", self._plot("costs", 380), self.opex_table, stretch_last=False)
        run = QPushButton("Run case  (F5)"); run.setObjectName("Run"); run.clicked.connect(lambda: self.run())
        self._tab(tabs, "Price inputs", self._form_groups(ECON_SECS, 420), flow_row(run))
        lay.addWidget(tabs, 1)
        return w

    def _p_auto(self):
        w, lay = page("Automation", "P&ID-level control, loop and alarm registers, cause-and-effect matrix, state sequence with "
                                    "permissives and aborts, and dynamic simulations of a cloud, pump trip, transmitter failure, "
                                    "steam-generator trip, power loss, heater failure and comms loss. No SIL is claimed.")
        tabs = QTabWidget()
        self._tab(tabs, "P&&ID sketch", self._diagram("pid", 460))
        self.seq_table = DataTable([("State", "short"), ("Actions", "wide"), ("Permissive", "wide"), ("Complete when", "wide"),
                                    ("Timeout", "short"), ("Abort to", "short")], min_rows=8)
        self.seq_log = DataTable([("From", "short"), ("To", "short"), ("Permissive", "wide"), ("Timeout", "short"), ("Abort", "short")], min_rows=6)
        self._tab(tabs, "State sequence", self._diagram("seqfig", 420), self.seq_table, self.seq_log)
        self.loop_table = DataTable([("Tag", "short"), ("Measurement", "wide"), ("Final element", "wide"), ("Mode and\nset point", "text"),
                                     ("Alarms and\ninterlock", "wide"), ("Failure and\noperator action", "wide")], min_rows=10)
        self._tab(tabs, "Loop register", self.loop_table)
        self.alarm_table = DataTable([("Tag", "short"), ("Priority", "short"), ("Limit, dead-\nband, delay", "text"),
                                      ("Cause", "wide"), ("Consequence", "wide"), ("Action", "wide")], min_rows=10)
        self._tab(tabs, "Alarm register", self.alarm_table)
        self.ce_table = DataTable([("Cause", "wide")], min_rows=6)
        self._tab(tabs, "Cause and effect", self.ce_table)
        self.dyn_cb = QComboBox()
        for k, d in CL.SCENARIOS:
            self.dyn_cb.addItem(d, k)
        fit_combo(self.dyn_cb); self.dyn_cb.currentIndexChanged.connect(self.show_dyn)
        self.dyn_msg = Banner("", "info")
        self.dyn_table = DataTable([("Time (s; h for heater failure)", "num"), ("Event", "wide")], min_rows=5)
        self._tab(tabs, "Dynamic simulation", flow_row(wrap_label("Scenario"), self.dyn_cb), self.dyn_msg,
                  self._plot("dyn", 440), self.dyn_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_sens(self):
        w, lay = page("Sensitivity", "Sixteen one-at-a-time studies, the LCOS tornado, the hot temperature × salt height window, a "
                                     "4000-sample Monte Carlo on the cost inputs and constrained optimisation of pipe velocity, insulation "
                                     "and salt height. Saved results load at start; Run full study recomputes (a few minutes).")
        self.sens_cb = QComboBox()
        for k, v in SENS_VIEWS:
            self.sens_cb.addItem(v, k)
        fit_combo(self.sens_cb); self.sens_cb.currentIndexChanged.connect(self.show_sens)
        b2 = QPushButton("Run full study (a few minutes)"); b2.setObjectName("Secondary"); b2.clicked.connect(self.run_full_bg)
        lay.addWidget(flow_row(self.sens_cb, b2))
        self.sens_msg = Banner("", "info"); lay.addWidget(self.sens_msg)
        self.sens_table = DataTable([("Study", "text"), ("x", "num"), ("Feasible", "short"), ("LCOS", "num"), ("CAPEX M INR", "num"),
                                     ("Loss %/d", "num"), ("η_ex", "num"), ("Violations / note", "wide")], min_rows=8)
        lay.addWidget(self._plot("sens", 480))
        lay.addWidget(self.sens_table, 1)
        return w

    def _p_ver(self):  # noqa
        w, lay = page("Verification", "Hand calculation (6 s.f., independent script) against the software, validation against "
                                      "reference property data, correlations and published plants, and the unit tests.")
        tabs = QTabWidget()
        self.hand_msg = Banner("", "info")
        self.hand_table = DataTable([("No.", "num"), ("Quantity", "text"), ("Unit", "short"), ("Hand (6 s.f.)", "num"),
                                     ("Software", "num"), ("Rel. dev.", "num"), ("Status", "status")], min_rows=8)
        b = QPushButton("Re-run hand calculation and comparison"); b.clicked.connect(self.run_manual)
        self._tab(tabs, "Hand vs software", self.hand_msg, flow_row(b), self.hand_table)
        self.val_msg = Banner("", "info")
        self.val_table = DataTable([("Check", "wide"), ("Reference", "num"), ("Model", "num"),
                                    ("Deviation", "num"), ("Criterion", "text"), ("Status", "status"), ("Source / note", "wide")], min_rows=8)
        self._tab(tabs, "Validation", self.val_msg, self._plot("val", 900), self.val_table)
        bt = QPushButton("Run unit tests (pytest)"); bt.clicked.connect(self.run_tests)
        self.test_out = QPlainTextEdit(); self.test_out.setReadOnly(True); self.test_out.setMinimumHeight(240)
        self._tab(tabs, "Unit tests", flow_row(bt), self.test_out)
        lay.addWidget(tabs, 1)
        return w

    def _p_data(self):
        w, lay = page("Data and sources", "Property database (value, unit, range, source, status) and the design basis. "
                                          "Select a row to see it in full.")
        self.tree = QTreeWidget(); self.tree.setColumnCount(2); self.tree.setHeaderLabels(["Item", "Value / source"])
        self.tree.setWordWrap(True); self.tree.setItemDelegate(WrapDelegate(self.tree)); self.tree.setUniformRowHeights(False)
        self.tree.header().setSectionResizeMode(0, QHeaderView.Interactive); self.tree.header().setStretchLastSection(True)
        self.tree.setMinimumHeight(360)
        self._fill_tree()
        self.case_table = DataTable([("Section", "short"), ("Input", "text"), ("Value", "text"), ("Unit", "short"),
                                     ("Status", "short"), ("Note", "wide")], min_rows=8)
        tabs = QTabWidget()
        self._tab(tabs, "Property database", self.tree)
        self._tab(tabs, "Design basis (inputs)", self.case_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_log(self):
        w, lay = page("Reports and log", "Export writes results.json, stream_table.csv and results.xlsx (or every figure as PNG and SVG) "
                                         "to a folder you choose. The engineering report is built from results/results.json by "
                                         "report/build_report.py. Messages from every run are listed below.")
        b1 = QPushButton("Export results"); b1.clicked.connect(lambda: self.export_results())
        b2 = QPushButton("Export figures"); b2.setObjectName("Secondary"); b2.clicked.connect(lambda: self.export_figures())
        lay.addWidget(flow_row(b1, b2))
        self.files_table = AutoHeightTable([("Output file", "text"), ("What it is", "wide")])
        lay.addWidget(self.files_table)
        self.logbox.setMinimumHeight(260); lay.addWidget(self.logbox, 1)
        return w

    def _fill_tree(self):
        self.tree.clear()

        def add(parent, key, val, depth=0):
            if isinstance(val, dict):
                it = QTreeWidgetItem(parent, [str(key), str(val.get("source", ""))[:400] if "source" in val else ""])
                for k, v in val.items():
                    if k != "source":
                        add(it, k, v, depth + 1)
                if "source" in val:
                    QTreeWidgetItem(it, ["source", str(val["source"])])
            else:
                txt = json.dumps(val) if isinstance(val, list) else str(val)
                QTreeWidgetItem(parent, [str(key), txt if len(txt) < 600 else txt[:597] + "..."])
        for k, v in self.db.items():
            add(self.tree, k, v)
        self.tree.setColumnWidth(0, 220)

    # ------------------------------------------------------------------ case <-> form
    def load_case_to_form(self, c):
        for (sec, key), wd in self.widgets.items():
            wd.blockSignals(True)
            v = c[sec][key]["value"]
            if isinstance(wd, QComboBox):
                wd.setCurrentIndex(max(0, wd.findData(int(v))))
            else:
                wd.setValue(v)
            wd.blockSignals(False)
        rows = []
        for sec, d in c.items():
            if isinstance(d, dict):
                for k, v in d.items():
                    if isinstance(v, dict) and "value" in v:
                        rows.append([Text(sec), Text(LABELS.get("%s.%s" % (sec, k), k)), Text(str(v["value"])),
                                     Text(v.get("unit", "")), Text(v.get("status", "")), Text(v.get("note", ""))])
        self.case_table.fill(rows)

    def form_to_case(self):
        c = copy.deepcopy(self.case)
        for (sec, key), wd in self.widgets.items():
            old = c[sec][key]["value"]
            v = wd.currentData() if isinstance(wd, QComboBox) else wd.value()
            c[sec][key]["value"] = int(round(v)) if isinstance(old, int) and not isinstance(old, bool) else float(v)
        return c

    def apply_preset(self):
        name = self.scen_cb.currentData()
        self.case = scenario_case(load_case(), name); self.case_label = name
        self.load_case_to_form(self.case); self.run()

    def _set_badge(self, text, colour):
        self.badge.setText(text); self.badge.setStyleSheet("background:%s;" % colour)

    # ------------------------------------------------------------------ run
    # ------------------------------------------------------------------ run
    def _solve(self, c, progress=None):
        r = run_case(c, dynamics=True)
        if r["status"] != "OK":
            return {"status": r["status"], "reason": r["reason"]}
        R = dict(self.saved) if self.saved else {"meta": {}, "scenarios": {}, "validation": {"rows": []}}
        R = copy.copy(R)
        R["base"] = pack(r); R["inputs"] = c
        R["si"] = js({k: v for k, v in r["c"].items() if not k.startswith("_")})
        if r["day"]["concept"] == "thermocline":
            R["alt_a"] = R["base"]
        ctl = dict(R.get("control", {}))
        ctl.update(js({"loops": CL.loop_register(r["P"], r["dp"]), "alarms": CL.ALARMS, "cause_effect": CL.CAUSE_EFFECT,
                       "effects": CL.EFFECTS, "states": CL.STATES, "sequence": CL.SEQUENCE, "sequence_log": CL.sequence_log(),
                       "scenarios": CL.SCENARIOS, "dyn": {k: dyn_pack(v) for k, v in r["dyn"].items()}}))
        R["control"] = ctl
        R["status"] = "OK"
        return R

    def run(self, blocking=False):
        c = self.form_to_case()
        if blocking:
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                R = self._solve(c)
            except InputError as e:
                R = {"status": "INFEASIBLE", "reason": "input rejected: %s" % e}
            QApplication.restoreOverrideCursor()
            self._after_run(c, R)
            return

        def fn(progress):
            try:
                return self._solve(c, progress)
            except InputError as e:
                return {"status": "INFEASIBLE", "reason": "input rejected: %s" % e}
        self._start(fn, lambda R: self._after_run(c, R), "Case solve")
        self._set_badge("RUNNING", "#6B7280")

    def _after_run(self, c, R):
        if R.get("status") != "OK":
            self._set_badge("NO SOLUTION", "#B71C1C")
            msg = "The case could not be solved: %s. No result is shown for it (nothing is substituted)." % R.get("reason")
            self.msg.set(msg, "error"); self.basis_msg.set(msg, "error"); self.log("Run failed: %s" % R.get("reason")); self.status("Run failed.")
            return
        self.case = c; self.R = R
        W = R["base"]["warnings"]
        self._set_badge("CONVERGED" if not W else "WARNINGS", "#2E7D32" if not W else "#B45F06")
        k = R["base"]["kpi"]
        text = ("Converged in %.1f s. %.0f MWh_th usable, LCOS %.4f INR/kWh_th, tank loss %.3f %%/d, exergy efficiency %.4f."
                % (R["base"].get("runtime_s") or 0, k["E_use_MWh"], k["lcos"], k["loss_pct_day"], k["eta_ex"]))
        if W:
            text += "  Warnings: " + "; ".join(W)
        self.msg.set(text, "warn" if W else "good"); self.basis_msg.set(text, "warn" if W else "good")
        self.log(text); self.status("Run complete.")
        self.show_results(); self.show_dyn()

    def reset(self):
        self.case = load_case(); self.case_label = "Base"; self.load_case_to_form(self.case)
        if self.saved.get("base"):
            self.R = self.saved; self.show_results(); self.show_dyn(); self._set_badge("SAVED RESULTS", "#1F4E79")
            self.msg.set("Reset to the default case (saved results shown).", "info")
        else:
            self.run()

    # ------------------------------------------------------------------ display
    def show_results(self):
        R = self.R; B = R["base"]; k = B["kpi"]; sz = B["sizing"]; T = sz["tanks"]
        tk0 = list(T.values())[0]
        vals = {"cap": (k["E_use_MWh"], 1), "salt": (k["M_salt_t"], 0), "sgs": (k["E_sgs_MWh"], 1), "loss": (k["loss_pct_day"], 3),
                "eta": (k["eta_th"], 4), "ex": (k["eta_ex"], 4), "p101": (k["P101_kW"], 0), "pv": (k["dp_pv_bar"], 2),
                "par": (k["parasitic_kWh_per_MWh"], 2), "capex": (k["capex_MINR"], 0), "spec": (k["capex_spec_INR_kWh"], 0),
                "lcos": (k["lcos"], 4)}
        for key, (v, d) in vals.items():
            self.cards[key].set(v, d)
        self.cards["D"].v.setText("%.2f × %.1f" % (tk0["D"], tk0["H_shell"]))
        self.cards["unmet"].v.setText("%.1f / %.1f" % (k["E_unmet_MWh"], k["E_curt_MWh"]))
        self.cards["clos"].v.setText("%.0e / %.0e" % (abs(k["closure_mass"]) or 1e-16, abs(k["closure_energy"]) or 1e-16))
        self.figs["dash_pfd"].draw(F.fig_pfd, R); self.figs["dash_lv"].draw(F.fig_day_levels, R)
        # operating conditions
        self.figs["day_lv"].draw(F.fig_day_levels, R); self.figs["day_pw"].draw(F.fig_day_power, R)
        self.figs["day_T"].draw(F.fig_day_temps, R)
        rows = []
        for name, sc in (R.get("scenarios") or {}).items():
            if sc.get("status") == "OK":
                rows.append([Text(sc["desc"]), sc["lcos"], sc["capex_MINR"], sc["eta_ex"], sc["loss_pct_day"],
                             sc["M_salt_t"], sc["D_m"], sc["E_unmet_MWh"], "PASS" if not sc["warnings"] else "WARN"])
            else:
                rows.append([Text("%s: %s" % (sc.get("desc", name), sc.get("reason"))), None, None, None, None, None, None, None, "FAIL"])
        rows.append([Text("Current case (%s)" % self.case_label), k["lcos"], k["capex_MINR"], k["eta_ex"], k["loss_pct_day"],
                     k["M_salt_t"], tk0["D"], k["E_unmet_MWh"], "PASS" if not B["warnings"] else "WARN"])
        self.scen_table.fill(rows)
        if R.get("scenarios"):
            self.figs["scen"].draw(F.fig_scenarios, R); self.figs["daycmp"].draw(F.fig_day_compare, R)
        else:
            for key in ("scen", "daycmp"):
                self.figs[key].show_figure(message_figure("No saved scenarios", "Run main.py --all to compute the alternatives."))
        if R.get("alt_a"):
            self.figs["tc"].draw(F.fig_thermocline, R)
        else:
            self.figs["tc"].show_figure(message_figure("Alt A not solved", "Run main.py --all or apply the Alt A preset."))
        cv = [("Design-day cyclic state", B["conv"]), ("Receiver flow at design point", B["dp"]["conv_rec"]),
              ("Discharge flow at design point", B["dp"]["conv_dis"])]
        self.conv_table.fill([[Text(n), Text(v["method"]), v["iterations"], v["residual"], "PASS" if v["converged"] else "FAIL"]
                              for n, v in cv])
        self.figs["conv"].draw(F.fig_convergence, R)
        # streams
        self.figs["pfd"].draw(F.fig_pfd, R)
        st = B["streams"]
        self.stream_table.fill([[Text(s["tag"]), Text(s["desc"]), s["T"] - 273.15, s["P"] / 1e5, s["z"], Text(s["phase"]), s["m"],
                                 s["v"]] for s in st])
        self.prop_table.fill([[Text(s["tag"]), s["rho"], None if s["mu"] is None else 1e3 * s["mu"], s["cp"],
                               None if s["h"] is None else s["h"] / 1e3, s["s"], None if s["ex"] is None else s["ex"] / 1e3] for s in st])
        # balances
        cl = B["closure"]
        mrows = [[Text("Salt mass, %s (t/d)" % m["name"]), m["in"] / 1e3, m["out"] / 1e3, m["closure"],
                  "PASS" if abs(m["closure"]) < 1e-6 else "FAIL"] for m in B["mass_rows"]]
        Ein = sum(B["E_in"].values()); Eout = sum(B["E_out"].values())
        mrows.append([Text("Energy, system boundary incl. tank storage change (MWh/d)"), Ein / 3.6e9, (Eout + 0.0) / 3.6e9, cl["energy"],
                      "PASS" if abs(cl["energy"]) < 1e-6 else "FAIL"])
        ex = B["exergy"]
        mrows.append([Text("Exergy: in = products + destruction + storage change (MWh/d)"), ex["Ex_in"] / 3.6e9,
                      (ex["Ex_prod"] + ex["E_D_total"]) / 3.6e9, ex["closure"], "PASS" if abs(ex["closure"]) < 1e-6 else "FAIL"])
        self.mass_table.fill(mrows)
        self.figs["energy"].draw(F.fig_energy, R)
        self.energy_table.fill([[Text(a), Text("in"), b / 3.6e9] for a, b in B["E_in"].items()]
                               + [[Text(a), Text("out"), b / 3.6e9] for a, b in B["E_out"].items()])
        self.unit_table.fill([[Text(u["tag"]), Text(u["name"]), u["in"] / 1e3, u["Q"] / 1e3, u["W"] / 1e3, u["out"] / 1e3, u["rel"],
                               "PASS" if abs(u["rel"]) < 1e-6 else "FAIL"] for u in B["units"]])
        self.ex_table.fill([[Text(u["tag"]), Text(u["name"]), u["S_gen"] / 1e6, u["E_D"] / 3.6e9, u["share"]] for u in ex["rows"]])
        self.figs["ex"].draw(F.fig_exergy, R)
        self.chk_table.fill([[Text(n), Text(v["text"]), "PASS" if v["ok"] else "FAIL"] for n, v in B["checks"].items()])
        # equipment
        names = list(T.keys())
        h = T[names[0]]; c_ = T[names[1]] if len(names) > 1 else None

        def two(label, key, f=1.0, unit="", nd=None):
            a = h.get(key); b = c_.get(key) if c_ else None
            return [Text(label), None if a is None else a * f, None if b is None else b * f, Text(unit)]
        self.tank_table.fill([two("Inside diameter", "D", 1, "m"), two("Shell height", "H_shell", 1, "m"),
                              two("Bottom course (selected)", "t_shell_max", 1, "mm"), two("Bottom plate", "t_bottom", 1, "mm"),
                              two("Dome roof plate", "t_roof", 1, "mm"), two("Steel mass", "m_steel", 1e-3, "t"),
                              two("Maximum salt mass", "M_max", 1e-3, "t"), two("Bearing pressure", "p_bearing", 1e-3, "kPa"),
                              two("Hoop stress, corroded bottom course", "hoop_stress_bottom", 1e-6, "MPa"),
                              two("Allowable design stress", "S_d", 1e-6, "MPa"), two("Thermal growth of diameter", "dD_thermal", 1e3, "mm"),
                              two("Mean heat loss", "Q_loss_mean", 1e-3, "kW"),
                              [Text("Concrete maximum temperature"), h["T_conc"] - 273.15, (c_["T_conc"] - 273.15) if c_ else None, Text("°C")],
                              two("Level minimum (design day)", "L_min", 1, "m"), two("Level maximum (design day)", "L_max", 1, "m")])
        self.figs["shell"].draw(F.fig_shell, R); self.figs["tloss"].draw(F.fig_tank_loss, R)
        self.figs["hgl"].draw(F.fig_hgl, R); self.figs["seg"].draw(F.fig_segments, R)
        self.seg_table.fill([[Text(g["seg"].replace("_", " ")), g["L"], 1e3 * g["D"], g["v"], g["Re"], g["f"], g["K"], g["dp_f"] / 1e3,
                              g["T"] - 273.15] for g in sz["segments"]])
        P1, P2 = sz["pumps"]["P-101"], sz["pumps"]["P-201"]
        prow = lambda lab, key, f, u: [Text(lab), P1[key] * f, P2[key] * f, Text(u)]
        pv = sz["PV-102"]
        self.pump_table.fill([prow("Flow, total", "m_total", 1, "kg/s"), prow("Flow per running pump", "Q_each_m3h", 1, "m³/h"),
                              prow("Head at design level", "H", 1, "m"), prow("Head at heel level", "H_heel", 1, "m"),
                              prow("Discharge pressure", "P_dis", 1e-5, "bar(a)"), prow("Shaft power (all running)", "P_shaft", 1e-3, "kW"),
                              prow("Electric power", "P_el", 1e-3, "kW"), prow("Motor rating each", "motor_each", 1e-3, "kW"),
                              prow("NPSHa at heel", "NPSHa_heel", 1, "m"), prow("NPSH margin", "NPSH_margin", 1, "m"),
                              [Text("PV-102 pressure drop / dissipated power"), pv["dp"] / 1e5, pv["W_dissipated"] / 1e3, Text("bar / kW")],
                              [Text("Receiver ΔP / tube velocity max"), sz["receiver"]["dp"] / 1e5, sz["receiver"]["v_max"], Text("bar / m/s")]])
        self.figs["syscurve"].draw(F.fig_system_curves, R)
        self.ds_cb.blockSignals(True); cur = self.ds_cb.currentText(); self.ds_cb.clear()
        for n in B.get("datasheets", {}):
            self.ds_cb.addItem(n)
        fit_combo(self.ds_cb); self.ds_cb.setCurrentIndex(max(0, self.ds_cb.findText(cur))); self.ds_cb.blockSignals(False)
        self.show_datasheet()
        # utilities
        U = B["utilities"]
        self.util_table.fill([[Text(u["name"]), u["E_day"] / 3.6e9, u["P_inst"] / 1e3] for u in U["rows"]]
                             + [[Text("Total"), U["E_day"] / 3.6e9, None]])
        wr = [[Text("First fill: salt melted"), U["M_fill"] / 1e3, Text("t"), Text("gas-fired melter, %.0f GWh_th at 80 %% efficiency"
                                                                                      % (U["E_melt"] / 3.6e12))],
              [Text("Hydrotest water"), U["V_hydrotest"], Text("m³"), Text("water fill test of each tank (API 650)")]]
        wr += [[Text(a), b, Text(c2), Text(d)] for a, b, c2, d in U["waste"]]
        self.waste_table.fill(wr)
        im = B["improvements"]
        self.impr_table.fill([[Text("Hydraulic recovery turbine instead of PV-102 (η 0.75)"), Text("%.0f kW recovered" % (im["HRT"]["P_design"] / 1e3)),
                               im["HRT"]["saving_INR_y"] / 1e6, im["HRT"]["capex_INR"] / 1e6, im["HRT"]["payback_y"]],
                              [Text("+100 mm hot-tank wall insulation"), Text("%.1f kW less loss" % (im["insulation"]["dQ_W"] / 1e3)),
                               im["insulation"]["saving_INR_y"] / 1e6, im["insulation"]["capex_INR"] / 1e6, im["insulation"]["payback_y"]]])
        # economics
        cap = B["capex"]
        crow = [[Text(x["item"]), x["cost"] / 1e6, x["f_install"], x["installed"] / 1e6] for x in cap["rows"]]
        for key, lab in (("direct", "Direct installed cost"), ("ic", "Instrumentation and control"), ("elec", "Electrical"),
                         ("civil", "Civil and structural"), ("eng", "Engineering"), ("first_fill", "First-fill melting fuel"),
                         ("contingency", "Contingency"), ("total", "Total CAPEX")):
            crow.append([Text(lab), None, None, cap[key] / 1e6])
        self.capex_table.fill(crow)
        o = B["opex"]
        orow = [[Text(x["item"]), Text(x["type"]), x["cost"] / 1e6] for x in o["rows"]]
        orow += [[Text("Total OPEX"), Text(""), o["total"] / 1e6], [Text("Annualised capital (CRF %.5f)" % o["CRF"]), Text(""), o["annualised_capex"] / 1e6],
                 [Text("Heat cycled (GWh_th/y)"), Text(""), o["E_cycled_kWh"] / 1e6], [Text("LCOS (INR/kWh_th)"), Text(""), o["lcos"]]]
        self.opex_table.fill(orow)
        self.figs["costs"].draw(F.fig_costs, R)
        # automation
        C = R["control"]
        self.figs["pid"].draw(F.fig_pid, R); self.figs["seqfig"].draw(F.fig_flow_automation, R)
        self.seq_table.fill([[Text(x) for x in s] for s in C["sequence"]])
        self.seq_log.fill([[Text(e["from"]), Text(e["to"]), Text(e["permissive"]), Text(e["timeout"]), Text(e["abort"])]
                           for e in C["sequence_log"]["log"]])
        self.loop_table.fill([[Text(l[0]), Text(l[1]), Text(l[2]), Text("%s; SP %s" % (l[3], l[4])),
                               Text("Alarms: %s. Interlock: %s" % (l[5], l[6])), Text("On failure: %s. Operator: %s" % (l[7], l[8]))]
                              for l in C["loops"]])
        self.alarm_table.fill([[Text(a[0]), Text(a[1]), Text("%s; db %s; %s" % (a[2], a[3], a[4])), Text(a[5]), Text(a[6]), Text(a[7])]
                               for a in C["alarms"]])
        eff = C["effects"]
        self.ce_table.setColumnCount(1 + len(eff))
        self.ce_table.kinds = ["wide"] + ["short"] * len(eff)
        self.ce_table.setHorizontalHeaderLabels(["Cause"] + [e.replace(" ", "\n", 1) for e in eff])
        self.ce_table.fill([[Text(cause)] + [Text("X" if e in effs else "") for e in eff] for cause, effs in C["cause_effect"].items()])
        self.update_files()

    def show_datasheet(self):
        if not self.R:
            return
        ds = self.R["base"].get("datasheets", {}).get(self.ds_cb.currentText())
        self.ds_table.fill([[Text(a), Text(b)] for a, b in (ds or [])])

    def show_dyn(self):
        if not self.R or "control" not in self.R:
            return
        sc = self.dyn_cb.currentData(); d = self.R["control"].get("dyn", {}).get(sc)
        if not d:
            self.dyn_msg.set("No result for this scenario: press Run (F5).", "info"); return
        self.figs["dyn"].draw(F.fig_dyn, self.R, sc)
        kp = d["kpi"]
        if sc == "heater_fail":
            self.dyn_table.fill([[a[0] / 3600.0, Text(a[1] + " (h)")] for a in kp["events"]])
            txt = ("Standby bank started by TAL-103 after %.1f h; lowest salt %.1f °C. Without a standby bank TALL-103 after %.1f h and "
                   "%.1f °C after 240 h (crystallisation onset 238 °C). Safe: %s." % (kp["t_TAL_h"], kp["T_min_standby"] - 273.15,
                                                                          kp["t_TALL_h_no_standby"] or 0, kp["T_end_no_standby"] - 273.15,
                                                                          "yes" if kp["safe"] else "NO"))
            self.dyn_msg.set(txt, "good" if kp["safe"] else "error")
            return
        ev = [[a[0], Text(a[1])] for a in kp["events"]]
        self.dyn_table.fill(ev or [[None, Text("No alarm, trip or state change: the control loops held the disturbance.")]])
        txt = ("Receiver outlet %.1f–%.1f °C, tube wall maximum %.1f °C, minimum flow %.0f kg/s, hot level maximum %.2f m, "
               "salt diverted %.0f t. Alarms: %s. Final state %s. %s"
               % (kp["T_ro_min"] - 273.15, kp["T_ro_max"] - 273.15, kp["T_wall_max"] - 273.15, kp["m_min"], kp["L_max"],
                  kp["diverted_t"], ", ".join(kp["alarms"]) or "none", kp["final_state"],
                  "Safe." if kp["safe"] else "UNSAFE: limits exceeded."))
        self.dyn_msg.set(txt, "good" if kp["safe"] else "error")

    # ------------------------------------------------------------------ sensitivity
    def run_all_sens(self):
        """Used by the layout audit: shows every saved view once (no recomputation)."""
        for i in range(self.sens_cb.count()):
            self.sens_cb.setCurrentIndex(i)
        self.sens_cb.setCurrentIndex(0)
        for i in range(self.dyn_cb.count()):
            self.dyn_cb.setCurrentIndex(i)
        self.dyn_cb.setCurrentIndex(0)

    def show_sens(self):
        key = self.sens_cb.currentData()
        S = (self.saved or {}).get("sensitivity")
        if not S:
            self.sens_msg.set("No saved sensitivity study: press Run full study.", "info")
            self.sens_table.fill([]); self.figs["sens"].show_figure(message_figure("No result yet", "Press Run full study."))
            return
        R = self.saved
        rows = []

        def prow(lab, p):
            return [Text(lab), p["x"], Text("yes" if p["feasible"] and not p["violations"] else ("limit" if p["feasible"] else "no")),
                    p.get("lcos"), p.get("capex_MINR"), p.get("loss_pct_day"), p.get("eta_ex"),
                    Text(", ".join(p["violations"]) if p["feasible"] else p.get("reason", ""))]
        if key in ("oat_economic", "oat_site"):
            self.figs["sens"].draw(F.fig_oat, R, "economic" if key == "oat_economic" else "site")
            labs = list(S["oat"].keys())
            labs = labs[:8] if key == "oat_economic" else labs[8:]
            for lab in labs:
                for p in S["oat"][lab]["points"]:
                    rows.append(prow(lab, p))
            nlim = sum(1 for r in rows if r[2] == "limit"); nno = sum(1 for r in rows if r[2] == "no")
            self.sens_msg.set("%d points; %d violate a design constraint (red markers), %d have no solution." % (len(rows), nlim, nno),
                              "warn" if nlim or nno else "good")
        elif key == "tornado":
            self.figs["sens"].draw(F.fig_tornado, R)
            for t in S["tornado"]["rows"]:
                rows.append([Text(t["param"]), t["low_x"], Text("yes"), t["lcos_low"], None, None, None,
                             Text("high end %g %s → %.4f INR/kWh; swing %.4f" % (t["high_x"], t["unit"], t["lcos_high"], t["swing"]))])
            self.sens_msg.set("LCOS swing over each input's studied range, largest first (base %.4f INR/kWh_th)." % S["tornado"]["base"], "info")
        elif key == "grid":
            self.figs["sens"].draw(F.fig_grid, R)
            g = S["grid"]
            for i, Th in enumerate(g["T_hot"]):
                for j, H in enumerate(g["H_liq"]):
                    rows.append([Text("T_hot %g °C" % Th), H, Text("yes" if g["feasible"][i][j] else "limit"), g["lcos"][i][j], None,
                                 None, None, Text(g["why"][i][j])])
            feas = [g["lcos"][i][j] for i in range(len(g["T_hot"])) for j in range(len(g["H_liq"])) if g["feasible"][i][j]]
            self.sens_msg.set("Operating window: %d of %d points meet every constraint; lowest feasible LCOS %.4f INR/kWh_th."
                              % (len(feas), len(g["T_hot"]) * len(g["H_liq"]), min(feas) if feas else float("nan")), "info")
        elif key == "mc":
            self.figs["sens"].draw(F.fig_mc, R)
            mc = S["mc"]
            for n, v in sorted(mc["corr"].items(), key=lambda t: -abs(t[1])):
                rows.append([Text(n), None, Text("–"), None, None, None, None, Text("Spearman ρ = %.3f" % v)])
            self.sens_msg.set("%d samples: P10 / P50 / P90 LCOS = %.3f / %.3f / %.3f INR/kWh_th (%s)."
                              % (mc["n"], mc["p10"], mc["p50"], mc["p90"], mc["method"]), "info")
        elif key == "opt":
            self.figs["sens"].draw(F.fig_opt, R)
            msgs = []
            for k2, lab in (("velocity", "Pipe velocity"), ("insulation", "Hot-tank insulation"), ("H_liq", "Salt height")):
                for p in S["opt"][k2]["points"]:
                    rows.append(prow(lab, p))
                b = S["opt"][k2]["best"]
                if b:
                    msgs.append("%s %g (LCOS %.4f)" % (lab.lower(), b["x"], b["lcos"]))
            self.sens_msg.set("Constrained optima (every constraint met): " + "; ".join(msgs) + ".", "info")
        self.sens_table.fill(rows)

    def _start(self, fn, done, label):
        if self._thread is not None:
            self.status("A calculation is already running."); return
        self._thread = QThread(self); self._worker = Worker(fn); self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.progress.connect(self.status)
        self._worker.done.connect(lambda r: (self._end(label + " finished."), done(r)))
        self._worker.failed.connect(lambda m: (self.log(m), self._end(label + " failed: see Reports and log."),
                                               self._set_badge("ERROR", "#B71C1C")))
        self.status(label + " running..."); self._thread.start()

    def _end(self, msg):
        self.status(msg); self.log(msg)
        if self._thread is not None:
            self._thread.quit(); self._thread.wait(); self._thread = None

    def run_full_bg(self):
        c = self.form_to_case()

        def fn(progress):
            from cspstore.report_data import write_all
            return write_all(os.path.join(ROOT, "results"), c, log=progress)

        def done(R):
            self.saved = json.load(open(RESULTS, encoding="utf-8")); self.R = self.saved
            self.show_results(); self.show_sens(); self.show_dyn(); self.show_verification()
        self._start(fn, done, "Full study")

    # ------------------------------------------------------------------ verification
    def show_verification(self):
        p = os.path.join(ROOT, "verification", "verification_report.csv")
        rows = []
        if os.path.exists(p):
            for r in csv.DictReader(open(p, encoding="utf-8")):
                rows.append([int(r["No."]), Text(r["Quantity"]), Text(r["Unit"]), float(r["Hand (6 s.f.)"]),
                             float(r["Software"]) if r["Software"] else None,
                             float(r["Relative deviation"]) if r["Relative deviation"] else None, r["Status"]])
        self.hand_table.fill(rows)
        if rows:
            n = sum(r[6] == "PASS" for r in rows)
            self.hand_msg.set("%d of %d quantities agree within 1e-4 (relative)." % (n, len(rows)), "good" if n == len(rows) else "error")
        else:
            self.hand_msg.set("No comparison yet: press Re-run hand calculation.", "info")
        V = (self.saved or {}).get("validation")
        if V and V.get("rows"):
            self.figs["val"].draw(F.fig_validation, self.saved)
            self.val_table.fill([[Text("%s  %s" % (r["id"], r["check"])), _g6(r.get("ref")), _g6(r.get("calc")),
                                  Text("%.2g" % r["dev"]) if isinstance(r.get("dev"), (int, float)) else None, Text(r.get("criterion", "")),
                                  r["status"], Text("%s. %s" % (r.get("reference", ""), r.get("note", "")))] for r in V["rows"]])
            cnt = V.get("counts", {})
            self.val_msg.set("Validation: %s. COMPARE = an informative comparison with a stated model-form difference, not a pass/fail test."
                             % ", ".join("%d %s" % (v, k) for k, v in cnt.items()), "good" if not cnt.get("FAIL") else "error")

    def run_manual(self):
        out = []
        for script in ("verification/manual_calculation.py", "verification/manual_vs_software.py"):
            r = subprocess.run([sys.executable, os.path.join(ROOT, script)], capture_output=True, text=True, cwd=ROOT)
            out.append(r.stdout + r.stderr)
        self.log("\n".join(out)); self.show_verification()

    def run_tests(self):
        self.test_out.setPlainText("running (about 30 s)...")
        QApplication.processEvents()
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", os.path.join(ROOT, "tests")],
                           capture_output=True, text=True, cwd=ROOT)
        self.test_out.setPlainText(r.stdout + r.stderr)

    # ------------------------------------------------------------------ files
    def update_files(self):
        desc = {"results.json": "every result of the full run (read by the report builder)", "results.xlsx": "tables for Excel",
                "stream_table.csv": "stream table", "fig_pfd.png": "process flow diagram", "fig_pid.png": "P&ID-level sketch"}
        out = os.path.join(ROOT, "results"); rows = []
        if os.path.isdir(out):
            for f in sorted(os.listdir(out)):
                if f.endswith((".json", ".xlsx", ".csv")) or f in desc:
                    rows.append([Text(f), Text(desc.get(f, "case output"))])
            n = len([f for f in os.listdir(out) if f.startswith("fig_") and f.endswith(".png")])
            rows.append([Text("fig_*.png (%d files)" % n), Text("every figure of the report, 200 dpi")])
        rep = os.path.join(ROOT, "report")
        for f in sorted(os.listdir(rep)) if os.path.isdir(rep) else []:
            if f.endswith((".docx", ".pdf")):
                rows.append([Text("report/" + f), Text("engineering design report")])
        self.files_table.fill(rows)

    def open_case(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open case", ROOT, "Case (*.json)")
        if p:
            self.case = json.load(open(p, encoding="utf-8")); self.case_label = os.path.basename(p)
            self.load_case_to_form(self.case); self.run()

    def save_case(self):
        p, _ = QFileDialog.getSaveFileName(self, "Save case", os.path.join(ROOT, "my_case.json"), "Case (*.json)")
        if p:
            json.dump(self.form_to_case(), open(p, "w", encoding="utf-8"), indent=1); self.log("case saved to %s" % p)

    def export_results(self, folder=None):
        folder = folder or QFileDialog.getExistingDirectory(self, "Export results to folder", ROOT)
        if not folder or self.R is None:
            return
        json.dump(self.R, open(os.path.join(folder, "results.json"), "w", encoding="utf-8"), indent=0)
        try:
            write_tables(self.R, folder)
        except Exception as e:
            self.log("tables not written: %s" % e)
        self.log("results exported to %s" % folder); self.status("Results exported.")

    def export_figures(self, folder=None):
        folder = folder or QFileDialog.getExistingDirectory(self, "Export figures to folder", ROOT)
        if not folder:
            return
        n = 0
        for k, p in self.figs.items():
            if p.fig is not None:
                for ext in ("png", "svg"):
                    p.fig.savefig(os.path.join(folder, "gui_%s.%s" % (k, ext)), dpi=200)
                n += 1
        self.log("%d figures exported to %s" % (n, folder))

    def about(self):
        QMessageBox.about(self, "About", "<b>%s</b> GUI %s, engine cspstore %s<br>ENERGY-025 CSP thermal storage: storage vessel "
                                         "and pressure drop.<br>Direct two-tank molten-salt storage of a solar tower: API 650 tanks, "
                                         "heat loss and foundation, Darcy–Weisbach/Colebrook hydraulics, design-day cyclic simulation, "
                                         "mass/energy/entropy/exergy balances, thermocline alternative, control and alarm registers, "
                                         "sequence and dynamics, Class 5 economics.<br>"
                                         "Preliminary engineering design, not for construction. No SIL or regulatory compliance "
                                         "is claimed." % (APP, GUI_VERSION, ENGINE_VERSION))


def app_font():
    f = QFont()
    if sys.platform.startswith("win"):
        f.setFamilies(["Segoe UI", "Arial"])
    elif sys.platform == "darwin":
        f.setFamilies([".AppleSystemUIFont", "Helvetica Neue", "Arial"])
    else:
        f.setFamilies(["Inter", "Noto Sans", "DejaVu Sans", "Arial"])
    f.setPointSizeF(9.5 if sys.platform.startswith("win") else 10.0)
    return f


def main(argv=None, case=None):
    app = QApplication.instance()
    if app is None:
        QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
        app = QApplication(argv or sys.argv)
    app.setApplicationName(APP); app.setApplicationVersion(GUI_VERSION); app.setStyle("Fusion"); app.setFont(app_font())
    w = MainWindow(case); w.fit_to_screen(); w.show(); return app, w


def run_gui(case=None):
    app, w = main(case=case)
    return app.exec()

