"""ENERGY-008 Green Methanol - main window (PySide6).

Pages (statement Section 23 GUI tabs plus dashboard, verification and data): Dashboard, Design basis,
Operating conditions, Streams, Balances, Equipment, Utilities, Economics, Automation, Sensitivity, Verification,
Data and sources, Reports and log. The window collects inputs, calls gmeoh.model.run_case() in a worker thread and
shows the results. It holds no equations: every number comes from the engine, every plot from gmeoh.reporting_plots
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
from gmeoh.input_validation import load_case, InputError  # noqa: E402
from gmeoh.model import run_case, SCENARIO_DEFS, scenario_case  # noqa: E402
from gmeoh import reporting_plots as F  # noqa: E402
from gmeoh.report_data import pack, dyn_pack, js, write_tables, VERSION as ENGINE_VERSION  # noqa: E402
from gmeoh import control_logic as CL  # noqa: E402
from gui import GUI_VERSION  # noqa: E402
from gui.figure_fit import fit_figure  # noqa: E402
from gui.widgets import (fmt, Text, ElidedLabel, Banner, Section, StatCard, ResponsiveGrid, flow_row, scroll_page,  # noqa: E402
                         page, AdaptiveSplitter, DataTable, AutoHeightTable, wrap_label, WrapDelegate, fit_combo)

APP = "ENERGY-008 Green Methanol"
DB_PATH = os.path.join(ROOT, "data", "property_database.json")
RESULTS = os.path.join(ROOT, "results", "results.json")
NAMES = ["H₂", "CO₂", "CO", "H₂O", "CH₃OH", "N₂"]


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
    "plant.capacity": "Methanol capacity", "plant.hours": "Operating hours", "plant.load": "Load (fraction of design)",
    "co2_feed.T": "CO₂ supply temperature", "co2_feed.P": "CO₂ supply pressure", "co2_feed.y_N2": "N₂ in CO₂ feed",
    "h2_feed.T": "H₂ supply temperature", "h2_feed.P": "H₂ supply pressure",
    "electrolyser.sec": "Electrolyser specific energy", "electrolyser.water": "Water per kg H₂",
    "electrolyser.capex": "Electrolyser installed cost", "electrolyser.stack_life": "Stack life",
    "loop.P": "Loop pressure (reactor inlet)", "loop.T_R": "Reactor temperature", "loop.dT_app": "Approach to equilibrium",
    "loop.T_in": "Reactor inlet temperature", "loop.T_sep": "HP separator temperature", "loop.purge": "Purge fraction",
    "loop.H2_CO2": "Fresh H₂/CO₂ ratio", "loop.dP_fehe": "ΔP per side, E-201", "loop.dP_reactor": "ΔP reactor",
    "loop.dP_cooler": "ΔP loop cooler E-202", "loop.GHSV": "Gas hourly space velocity", "loop.rho_cat": "Catalyst bulk density",
    "compressors.eta_s": "Isentropic efficiency", "compressors.eta_motor": "Motor efficiency",
    "compressors.n_CO2": "CO₂ compressor stages", "compressors.T_ic": "Intercooler outlet temperature",
    "compressors.min_flow": "Anti-surge minimum flow",
    "separation.P_lp": "Let-down drum pressure", "separation.P_col": "Column pressure", "separation.w_D": "Product methanol",
    "separation.w_B": "Methanol in bottoms", "separation.R_factor": "Reflux / minimum reflux",
    "separation.eff_tray": "Tray efficiency", "separation.tray_spacing": "Tray spacing", "separation.C_sb": "Souders–Brown factor",
    "separation.flood": "Design fraction of flooding", "separation.dTmin": "Minimum approach (process)",
    "separation.V_min": "Minimum vapour load",
    "steam.dT_drum": "Reactor minus steam temperature", "steam.T_bfw": "Boiler feed water temperature",
    "steam.blowdown": "Drum blowdown", "steam.P_lp": "LP steam pressure", "steam.turbine": "Back-pressure turbine",
    "steam.eta_turb": "Turbine isentropic efficiency", "steam.reboiler_from_effluent": "Side reboiler on effluent",
    "steam.bottoms_to_electrolyser": "Bottoms water to electrolyser",
    "cooling_water.T_in": "Cooling water supply", "cooling_water.T_out": "Cooling water return",
    "pumps.eta_p": "Pump efficiency", "pumps.eta_m": "Pump motor efficiency", "pumps.service_factor": "Motor service factor",
    "heat_transfer.U_fehe": "U, feed-effluent E-201", "heat_transfer.U_cooler": "U, loop cooler E-202",
    "heat_transfer.U_ic": "U, intercoolers", "heat_transfer.U_cond": "U, condenser E-302", "heat_transfer.U_reb": "U, reboiler E-303",
    "heat_transfer.U_liq": "U, interchanger E-301", "heat_transfer.U_reactor": "U, reactor bed to water",
    "economics.cepci": "CEPCI (current)", "economics.usd_inr": "Exchange rate", "economics.location": "Location factor (India)",
    "economics.price_el": "Electricity price", "economics.price_co2": "Captured CO₂ price", "economics.price_water": "Demin water price",
    "economics.price_cw": "Cooling water price", "economics.price_steam": "LP steam price", "economics.price_o2": "O₂ credit",
    "economics.price_ww": "Wastewater treatment", "economics.price_meoh": "Market methanol price",
    "economics.cat_cost": "Catalyst price", "economics.cat_life": "Catalyst life", "economics.operators": "Operators per shift",
    "economics.salary": "Loaded salary", "economics.maint": "Maintenance", "economics.interest": "Discount rate",
    "economics.life": "Plant life", "economics.f_install": "Installation factor", "economics.f_piping": "Piping factor",
    "economics.f_ic": "Instrumentation and control factor", "economics.f_elec": "Electrical factor",
    "economics.f_civil": "Civil and structural factor", "economics.f_eng": "Engineering factor",
    "economics.f_cont": "Contingency factor", "economics.f_elec_ely": "Electrolyser engineering + contingency",
}
UNIT = {"degC": " °C", "bar(a)": " bar(a)", "bar": " bar", "-": "", "m2": " m²", "W/(m2 K)": " W/(m²·K)", "m3": " m³",
        "kg/m3": " kg/m³", "INR/m3": " INR/m³", "1/h": " 1/h", "1/y": " 1/y"}
SWITCHES = ("steam.turbine", "steam.reboiler_from_effluent", "steam.bottoms_to_electrolyser")
BASIS_SECS = [("Plant", ("plant",)), ("CO₂ and H₂ supply", ("co2_feed", "h2_feed")), ("PEM electrolyser", ("electrolyser",)),
              ("Cooling water", ("cooling_water",))]
OPER_SECS = [("Synthesis loop", ("loop",)), ("Compressors", ("compressors",)), ("Separation and column", ("separation",)),
             ("Steam system", ("steam",)), ("Pumps", ("pumps",)), ("Heat-transfer coefficients (ASSUMED)", ("heat_transfer",))]
ECON_SECS = [("Prices (ASSUMED)", ("economics",))]
PAGE_NAMES = ["Dashboard", "Design basis", "Operating conditions", "Streams", "Balances", "Equipment", "Utilities",
              "Economics", "Automation", "Sensitivity", "Verification", "Data and sources", "Reports and log"]
SENS_VIEWS = [("oat_process", "One-at-a-time: process variables"), ("oat_price", "One-at-a-time: prices and CAPEX"),
              ("tornado", "Tornado of LCOM"), ("grid", "Loop pressure × reactor temperature window"),
              ("mc", "Monte Carlo (multivariable)"), ("opt", "Constrained pressure optimisation")]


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


class MainWindow(QMainWindow):
    PAGE_NAMES = PAGE_NAMES

    def __init__(self, case=None):
        super().__init__(); self.setWindowTitle("%s %s - utility integration and energy KPIs" % (APP, GUI_VERSION))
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
                   "(about 10 s)." % self.saved.get("meta", {}).get("generated", ""))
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
        self.sub = ElidedLabel("CO₂ + renewable H₂ → methanol · utility integration, exergy and automation · SI units internally")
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
        foot = QLabel("GUI %s · gmeoh %s" % (GUI_VERSION, ENGINE_VERSION)); foot.setObjectName("SidebarFoot")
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
        grid = ResponsiveGrid(min_col_width=min_col, max_cols=2)
        for title, sections in secs:
            box = Section(title); f = QFormLayout(); f.setRowWrapPolicy(QFormLayout.WrapLongRows)
            f.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow); box.body.addLayout(f)
            for sec in sections:
                for key, d in self.case[sec].items():
                    if not isinstance(d, dict) or not isinstance(d.get("value"), (int, float)):
                        continue
                    name = "%s.%s" % (sec, key)
                    if name in SWITCHES:
                        w = QComboBox(); w.addItem("No", 0); w.addItem("Yes", 1); fit_combo(w)
                    else:
                        lo, hi = d.get("range") or (0.0, 1e9)
                        w = QDoubleSpinBox(); w.setDecimals(decimals(lo, hi, d["value"])); w.setRange(lo, hi)
                        w.setSingleStep(max((hi - lo) / 20.0, 10 ** -w.decimals())); w.setSuffix(UNIT.get(d["unit"], " " + d["unit"]))
                        w.setKeyboardTracking(False); w.setMinimumWidth(w.sizeHint().width())
                    w.setToolTip("%s [%s] %s" % (d.get("status", ""), d.get("unit", ""), d.get("note", "")))
                    self.widgets[(sec, key)] = w
                    f.addRow(wrap_label(LABELS.get(name, key)), w)
            grid.addWidget(box)
        return grid

    # ------------------------------------------------------------------ pages
    def _p_dash(self):
        w, lay = page("Dashboard", "Energy and mass KPIs of the current case (statement Section 21). Change inputs on pages 2, 3 "
                                   "and 8 and press Run (F5). t/t = per tonne of methanol.")
        self.msg = Banner("", "info"); lay.addWidget(self.msg)
        spec = [("prod", "Methanol product", "t/d"), ("purity", "Purity", "wt%"), ("co2", "CO₂ consumed", "t/t"),
                ("h2", "H₂ consumed", "t/t"), ("conv", "Per-pass / overall CO₂ conversion", "–"),
                ("el", "Electricity, total", "MWh/t"), ("proc", "Electricity, process (no electrolyser)", "kWh/t"),
                ("steam", "Net MP/LP steam (− = import)", "t/t"), ("cw", "Cooling water circulated", "m³/t"),
                ("ptm", "Power-to-methanol efficiency (LHV)", "–"), ("ex", "Exergy efficiency", "–"),
                ("ed", "Exergy destruction", "MW"), ("capex", "CAPEX (Class 5)", "M INR"),
                ("lcom", "Levelised cost of methanol", "INR/kg"), ("clos", "Mass / energy closure", "relative")]
        self.cards = {}; grid = ResponsiveGrid(min_col_width=190, max_cols=5)
        for k, l, u in spec:
            c = StatCard(l, u); self.cards[k] = c; grid.addWidget(c)
        lay.addWidget(grid)
        pg = ResponsiveGrid(min_col_width=600, max_cols=2)
        pg.addWidget(self._diagram("dash_pfd", 380)); pg.addWidget(self._plot("dash_ex", 380))
        pol = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding); pol.setHeightForWidth(True); pg.setSizePolicy(pol)
        lay.addWidget(pg, 1)
        return w

    def _p_basis(self):
        w, lay = page("Design basis", "Plant capacity, feeds and electrolyser. Every input shows its unit; hover for its status "
                                      "(GIVEN, SOURCED, CHOSEN, ASSUMED) and note. Scenario presets apply the statement's base case "
                                      "and alternatives.")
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
        w, lay = page("Operating conditions", "Loop, compression, separation and steam-system settings, the base case against "
                                              "the alternatives, the reactor equilibrium and the convergence of every solve.")
        tabs = QTabWidget()
        run = QPushButton("Run case  (F5)"); run.setObjectName("Run"); run.clicked.connect(lambda: self.run())
        self._tab(tabs, "Inputs", self._form_groups(OPER_SECS), flow_row(run))
        self.scen_table = AutoHeightTable([("Case", "wide"), ("LCOM\nINR/kg", "num"), ("η_ex", "num"), ("η\nPtM", "num"),
                                           ("Total\nMWh/t", "num"), ("Process\nkWh/t", "num"), ("Net steam\nt/t", "num"),
                                           ("Per-\npass", "num"), ("CAPEX\nM INR", "num")])
        self._tab(tabs, "Base vs alternatives", self.scen_table, self._plot("scen", 380))
        self.rx_table = AutoHeightTable([("Quantity", "wide"), ("Value", "num"), ("Unit", "short")])
        self._tab(tabs, "Reactor equilibrium", AdaptiveSplitter(self._plot("eq", 360), self.rx_table, breakpoint=1150, stretch=(3, 2)))
        self.conv_table = AutoHeightTable([("Solve", "wide"), ("Method", "text"), ("Iterations", "num"), ("Residual", "num"),
                                           ("Status", "status")])
        self._tab(tabs, "Convergence", self.conv_table, self._plot("conv", 320))
        lay.addWidget(tabs, 1)
        return w

    def _p_streams(self):
        w, lay = page("Streams", "Process flow diagram and the stream table (S1–S21). Phase V = vapour, L = liquid, VL = two-phase. "
                                 "Enthalpy reference: elements at 298.15 K (NASA-7).")
        tabs = QTabWidget()
        self._tab(tabs, "Process flow diagram", self._diagram("pfd", 460))
        self.stream_table = DataTable([("Stream", "short"), ("Description", "wide"), ("T\n°C", "num"), ("P\nbar(a)", "num"),
                                       ("Phase", "short"), ("F\nkmol/h", "num"), ("ṁ\nkg/h", "num")], min_rows=10)
        self._tab(tabs, "Stream conditions", self.stream_table)
        self.comp_table = DataTable([("Stream", "short")] + [("y " + n, "num") for n in NAMES], min_rows=10)
        self._tab(tabs, "Stream compositions (mole fractions)", self.comp_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_bal(self):
        w, lay = page("Balances", "Mass, element, energy, entropy and exergy balances with closure, and the design constraints. "
                                  "Relative closure = (in − out)/in.")
        tabs = QTabWidget()
        self.mass_table = AutoHeightTable([("Check", "wide"), ("In", "num"), ("Out", "num"), ("Relative closure", "num"), ("Status", "status")])
        self._tab(tabs, "Mass and elements", self.mass_table)
        self.unit_table = DataTable([("Unit", "short"), ("Name", "wide"), ("Q kW", "num"), ("W kW", "num"),
                                     ("Closure W", "num"), ("Relative", "num"), ("Status", "status")], min_rows=10)
        self._tab(tabs, "Energy by unit", self.unit_table)
        self.ex_table = DataTable([("Unit", "short"), ("Name", "wide"), ("S_gen kW/K", "num"), ("E_D kW", "num"),
                                   ("E_D check kW", "num"), ("Share", "num")], min_rows=10)
        self._tab(tabs, "Entropy and exergy", AdaptiveSplitter(self._plot("ex", 360), self.ex_table, breakpoint=1250, stretch=(3, 2)))
        self.chk_table = AutoHeightTable([("Constraint", "text"), ("Value", "wide"), ("Status", "status")])
        self._tab(tabs, "Constraints", self.chk_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_equip(self):
        w, lay = page("Equipment", "Screening sizes: heat exchangers (zone integration of the T–Q curves), the boiling-water reactor, "
                                   "vessels, column, machines, and the equipment datasheets.")
        tabs = QTabWidget()
        self.hx_table = AutoHeightTable([("Exchanger", "short"), ("Duty\nkW", "num"), ("Area\nm²", "num"), ("Min. approach\nK", "num")])
        self._tab(tabs, "Heat exchangers", AdaptiveSplitter(self._plot("tq", 360), self.hx_table, breakpoint=1150, stretch=(3, 2)))
        self.rxs_table = AutoHeightTable([("Item", "wide"), ("Value", "num"), ("Unit", "short")])
        self._tab(tabs, "Reactor R-201", self.rxs_table)
        self.ves_table = AutoHeightTable([("Item", "wide"), ("Value", "num"), ("Unit", "short")])
        self._tab(tabs, "Vessels and column", AdaptiveSplitter(self._plot("mccabe", 360), self.ves_table, breakpoint=1150, stretch=(3, 2)))
        self.mach_table = AutoHeightTable([("Machine", "short"), ("Service", "wide"), ("Shaft kW", "num"), ("Electric kW", "num"),
                                           ("Note", "wide")])
        self._tab(tabs, "Machines", self.mach_table)
        self.ds_cb = QComboBox(); self.ds_cb.currentIndexChanged.connect(self.show_datasheet)
        self.ds_table = AutoHeightTable([("Item", "text"), ("Value", "wide")])
        self._tab(tabs, "Datasheets", flow_row(wrap_label("Equipment"), self.ds_cb), self.ds_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_util(self):
        w, lay = page("Utilities", "Electricity, steam, cooling water, demineralised water, oxygen and wastewater for the current case, "
                                   "and the heat duties by utility.")
        s1 = Section("Utility summary")
        self.util_table = AutoHeightTable([("Utility", "text"), ("Load", "num"), ("Unit", "short"), ("Per tonne methanol", "num"),
                                           ("Unit /t", "short"), ("Condition", "wide")])
        s1.body.addWidget(self.util_table); lay.addWidget(s1)
        s2 = Section("Steam system (boiling-water reactor raises MP steam; reboiler uses LP steam)")
        self.steam_table = AutoHeightTable([("Item", "wide"), ("Value", "num"), ("Unit", "short")])
        s2.body.addWidget(self.steam_table); lay.addWidget(s2)
        lay.addWidget(self._plot("duties", 360))
        return w

    def _p_econ(self):
        w, lay = page("Economics", "Class 5 screening estimate: CAPEX = Σ C_eq·F_install + piping + I&C + electrical + civil + engineering "
                                   "+ contingency (+ electrolyser system); OPEX = variable + fixed − by-product credits; LCOM with a capital "
                                   "recovery factor. Every price is ASSUMED.")
        tabs = QTabWidget()
        self.capex_table = AutoHeightTable([("CAPEX line", "wide"), ("M INR", "num")])
        self.eq_cost_table = DataTable([("Tag", "short"), ("Description", "wide"), ("Size", "num"), ("Unit", "short"),
                                        ("F_P", "num"), ("F_M", "num"), ("C_eq M INR", "num"), ("Note", "wide")], min_rows=8)
        self._tab(tabs, "CAPEX", self.capex_table, self.eq_cost_table)
        self.opex_table = AutoHeightTable([("Annual item", "wide"), ("M INR/y", "num")])
        self._tab(tabs, "OPEX and LCOM", self._plot("costs", 380), self.opex_table, stretch_last=False)
        run = QPushButton("Run case  (F5)"); run.setObjectName("Run"); run.clicked.connect(lambda: self.run())
        self._tab(tabs, "Price inputs", self._form_groups(ECON_SECS, 420), flow_row(run))
        lay.addWidget(tabs, 1)
        return w

    def _p_auto(self):
        w, lay = page("Automation", "P&ID-level control, loop and alarm registers, cause-and-effect matrix, state sequence with "
                                    "permissives, and dynamic simulations of utility loss, sensor and actuator failure, comms loss "
                                    "and off-spec. No SIL is claimed: SIS functions are listed for a later LOPA/SIL study.")
        tabs = QTabWidget()
        self._tab(tabs, "P&&ID sketch", self._diagram("pid", 460))
        self.seq_table = DataTable([("State", "short"), ("Actions", "wide"), ("Permissive", "wide"), ("Exit", "wide"),
                                    ("Timeout", "short"), ("On timeout / abort", "short")], min_rows=8)
        self.seq_log = DataTable([("t (min)", "num"), ("From", "short"), ("To", "short"), ("Why", "wide")], min_rows=6)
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
        self.dyn_table = DataTable([("t (min)", "num"), ("Tag", "short"), ("Event", "wide")], min_rows=6)
        self._tab(tabs, "Dynamic simulation", flow_row(wrap_label("Scenario"), self.dyn_cb), self.dyn_msg,
                  self._plot("dyn", 420), self.dyn_table)
        lay.addWidget(tabs, 1)
        return w

    def _p_sens(self):
        w, lay = page("Sensitivity", "Fourteen one-at-a-time studies, the LCOM tornado, the loop pressure × reactor temperature window "
                                     "(recommended operating window), a 4000-sample Monte Carlo and a constrained optimisation of the "
                                     "loop pressure. Saved results load at start; Run full study recomputes (about 7 min).")
        self.sens_cb = QComboBox()
        for k, v in SENS_VIEWS:
            self.sens_cb.addItem(v, k)
        fit_combo(self.sens_cb); self.sens_cb.currentIndexChanged.connect(self.show_sens)
        b2 = QPushButton("Run full study (about 7 min)"); b2.setObjectName("Secondary"); b2.clicked.connect(self.run_full_bg)
        lay.addWidget(flow_row(self.sens_cb, b2))
        self.sens_msg = Banner("", "info"); lay.addWidget(self.sens_msg)
        self.sens_table = DataTable([("Study", "text"), ("x", "num"), ("Feasible", "short"), ("LCOM", "num"), ("η_ex", "num"),
                                     ("MWh/t", "num"), ("Net steam t/t", "num"), ("Violations / note", "wide")], min_rows=8)
        lay.addWidget(self._plot("sens", 460))
        lay.addWidget(self.sens_table, 1)
        return w

    def _p_ver(self):
        w, lay = page("Verification", "Hand calculation (6 s.f., independent script) against the software, validation against "
                                      "reference equations of state and literature, and the unit tests.")
        tabs = QTabWidget()
        self.hand_msg = Banner("", "info")
        self.hand_table = DataTable([("No.", "num"), ("Quantity", "text"), ("Unit", "short"), ("Hand (6 s.f.)", "num"),
                                     ("Software", "num"), ("Rel. dev.", "num"), ("Status", "status")], min_rows=8)
        b = QPushButton("Re-run hand calculation and comparison"); b.clicked.connect(self.run_manual)
        self._tab(tabs, "Hand vs software", self.hand_msg, flow_row(b), self.hand_table)
        self.val_msg = Banner("", "info")
        self.val_table = DataTable([("ID", "short"), ("Check", "wide"), ("Reference", "num"), ("Model", "num"),
                                    ("Deviation", "num"), ("Criterion", "text"), ("Status", "status"), ("Source", "wide")], min_rows=8)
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
                                         "to a folder you choose. The engineering report and the deck are built from results/results.json "
                                         "by report/build_report.py. Messages from every run are listed below.")
        b1 = QPushButton("Export results"); b1.clicked.connect(lambda: self.export_results())
        b2 = QPushButton("Export figures"); b2.setObjectName("Secondary"); b2.clicked.connect(lambda: self.export_figures())
        lay.addWidget(flow_row(b1, b2))
        self.files_table = AutoHeightTable([("Output file", "text"), ("What it is", "wide")])
        lay.addWidget(self.files_table)
        self.logbox.setMinimumHeight(260); lay.addWidget(self.logbox, 1)
        return w

    # ------------------------------------------------------------------ data tree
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
    def _solve(self, c, progress=None):
        r = run_case(c, dynamics=True)
        if r["status"] != "OK":
            return {"status": r["status"], "reason": r["reason"]}
        r["case_name"] = c.get("case_name", "")
        R = dict(self.saved) if self.saved else {"meta": {}, "scenarios": {}, "validation": {"rows": []}}
        R = copy.copy(R)
        R["base"] = pack(r); R["inputs"] = c
        R["si"] = js({k: v for k, v in r["c"].items() if not k.startswith("_")})
        ctl = dict(R.get("control", {}))
        ctl.update(js({"loops": r["loop_register"], "alarms": CL.ALARMS, "cause_effect": CL.CAUSE_EFFECT, "effects": CL.EFFECTS,
                       "sequence": CL.SEQUENCE, "sequence_log": r["sequence_log"], "scenarios": CL.SCENARIOS,
                       "dyn": {k: dyn_pack(v) for k, v in r["dyn"].items()},
                       "params": {k: v for k, v in r["dyn"]["h2_dip"]["params"].items()}}))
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
        text = ("Converged in %.1f s. %.2f t/d methanol, LCOM %.2f INR/kg, exergy efficiency %.4f."
                % (R["base"].get("runtime_s") or 0, k["production_t_d"], R["base"]["opex"]["LCOM_INR_kg"], k["eta_ex"]))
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
        R = self.R; B = R["base"]; k = B["kpi"]; S = {s["tag"]: s for s in B["streams"]}
        o = B["opex"]; pl = B["plant"]
        vals = {"prod": (k["production_t_d"], 2), "purity": (100 * k["purity_wt"], 3), "co2": (k["CO2_t_t"], 4),
                "h2": (k["H2_t_t"], 4), "el": (k["el_total_MWh_t"], 3), "proc": (k["el_process_kWh_t"], 1),
                "steam": (k["steam_net_t_t"], 3), "cw": (k["cw_m3_t"], 1), "ptm": (k["eta_PtM_LHV"], 4), "ex": (k["eta_ex"], 4),
                "ed": (k["E_D_total_MW"], 2), "capex": (B["capex"]["total"] / 1e6, 0), "lcom": (o["LCOM_INR_kg"], 2)}
        for key, (v, d) in vals.items():
            self.cards[key].set(v, d)
        self.cards["conv"].v.setText("%.3f / %.3f" % (k["per_pass_CO2"], k["carbon_eff"]))
        self.cards["clos"].v.setText("%.0e / %.0e" % (abs(pl["eps_p"]) or 1e-16, abs(pl["E_rel"]) or 1e-16))
        self.figs["dash_pfd"].draw(F.fig_pfd, R); self.figs["dash_ex"].draw(F.fig_exergy, R)
        # operating conditions
        rows = []
        for name, sc in (R.get("scenarios") or {}).items():
            if sc.get("status") == "OK":
                rows.append([Text(sc["desc"]), sc["LCOM"], sc["eta_ex"], sc["eta_PtM"], sc["el_MWh_t"], sc["proc_kWh_t"],
                             sc["steam_net"], sc["per_pass"], sc["capex_MINR"]])
            else:
                rows.append([Text("%s: %s" % (sc.get("desc", name), sc.get("reason"))), None, None, None, None, None, None, None, None])
        rows.append([Text("Current case (%s)" % self.case_label), o["LCOM_INR_kg"], k["eta_ex"], k["eta_PtM_LHV"], k["el_total_MWh_t"],
                     k["el_process_kWh_t"], k["steam_net_t_t"], k["per_pass_CO2"], B["capex"]["total"] / 1e6])
        self.scen_table.fill(rows)
        if R.get("scenarios"):
            self.figs["scen"].draw(F.fig_scenarios, R)
        else:
            self.figs["scen"].show_figure(message_figure("No saved scenarios", "Run main.py --all to compute the alternatives."))
        rx = B["reactor"]; sc = B["scale"]
        self.rx_table.fill([[Text("Equilibrium temperature T_R + ΔT_app"), rx["T_eq"] - 273.15, Text("°C")],
                            [Text("Reactor outlet pressure"), rx["P"] / 1e5, Text("bar(a)")],
                            [Text("ln K₁ (CO₂ + 3H₂ ⇌ CH₃OH + H₂O)"), rx["lnK"][0], Text("–")],
                            [Text("ln K₂ (CO₂ + H₂ ⇌ CO + H₂O)"), rx["lnK"][1], Text("–")],
                            [Text("Extent ξ₁"), rx["xi"][0] * sc, Text("mol/s")], [Text("Extent ξ₂"), rx["xi"][1] * sc, Text("mol/s")],
                            [Text("Per-pass CO₂ conversion"), k["per_pass_CO2"], Text("–")],
                            [Text("Recycle ratio"), k["recycle_ratio"], Text("mol/mol")],
                            [Text("Methanol at outlet"), S["S8"]["z"][4], Text("mol/mol")]])
        if R.get("equilibrium_map"):
            self.figs["eq"].draw(F.fig_equilibrium, R)
        cv = B["convergence"]
        self.conv_table.fill([[Text(n), Text(v["method"]), v["iterations"], v["residual"], "PASS" if v["converged"] else "FAIL"]
                              for n, v in cv.items()])
        self.figs["conv"].draw(F.fig_convergence, R)
        # streams
        self.figs["pfd"].draw(F.fig_pfd, R)
        self.stream_table.fill([[Text(s["tag"]), Text(s["desc"]), s["T"] - 273.15, s["P"] / 1e5, Text(s["phase"]), s["N_kmol_h"],
                                 s["m_kg_h"]] for s in B["streams"]])
        self.comp_table.fill([[Text(s["tag"])] + list(s["z"]) for s in B["streams"]])
        # balances
        mrows = [[Text("Total mass"), pl["m_in"], pl["m_out"], pl["eps_p"], "PASS" if abs(pl["eps_p"]) < 1e-6 else "FAIL"]]
        for el, d in pl["elements"].items():
            mrows.append([Text("Element %s (mol/s)" % el), d["in"], d["out"], d["rel"], "PASS" if abs(d["rel"]) < 1e-6 else "FAIL"])
        mrows.append([Text("Overall energy: H_in + Q + W vs H_out (W)"), pl["H_in"] + pl["Q_ext"] + pl["W"], pl["H_out"], pl["E_rel"],
                      "PASS" if abs(pl["E_rel"]) < 1e-6 else "FAIL"])
        self.mass_table.fill(mrows)
        self.unit_table.fill([[Text(u["tag"]), Text(u["name"]), u["Q_sum"] / 1e3 if u.get("Q_sum") else 0.0, u["W"] / 1e3,
                               u["closure_W"], u["closure_rel"], "PASS" if abs(u["closure_rel"]) < 1e-6 else "FAIL"] for u in B["units"]])
        ex = B["exergy"]["units"]
        self.ex_table.fill([[Text(u["tag"]), Text(u["name"]), u["S_gen"] / 1e3, u["E_D"] / 1e3, u["E_D_x"] / 1e3, u["share"]] for u in ex])
        self.figs["ex"].draw(F.fig_exergy, R)
        self.chk_table.fill([[Text(n), Text(v["text"]), "PASS" if v["ok"] else "FAIL"] for n, v in B["checks"].items()])
        # equipment
        hx = B["sizing"]["hx"]
        self.hx_table.fill([[Text(n), d["Q"] / 1e3, d["A"], d["dTmin"]] for n, d in hx.items()])
        self.figs["tq"].draw(F.fig_tq, R)
        r = B["sizing"]["reactor"]
        self.rxs_table.fill([[Text("Feed at STP"), r["Q_stp"], Text("Nm³/h")], [Text("Catalyst volume"), r["V_cat"], Text("m³")],
                             [Text("Catalyst mass"), r["m_cat"] / 1e3, Text("t")], [Text("Tubes (d × L)"), r["n_tubes"], Text("40 mm × 7 m")],
                             [Text("Heat-transfer area installed"), r["A_ht"], Text("m²")], [Text("Area required"), r["A_req"], Text("m²")],
                             [Text("Area margin"), 100 * r["area_margin"], Text("%")], [Text("Shell diameter"), r["D_shell"], Text("m")],
                             [Text("Superficial velocity"), r["u_sup"], Text("m/s")], [Text("Ergun pressure drop"), r["dP_ergun"] / 1e5, Text("bar")],
                             [Text("Shell thickness"), r["t_shell"] * 1e3, Text("mm")], [Text("Shell design pressure (steam)"), r["P_shell_des"] / 1e5, Text("bar")]])
        col = B["column"]; t3 = B["sizing"]["T-301"]; v1 = B["sizing"]["V-201"]; v2 = B["sizing"]["V-202"]
        self.ves_table.fill([[Text("T-301 theoretical stages / trays"), Text("%.1f / %d" % (col["N_th"], col["N_trays"])), Text("–")],
                             [Text("T-301 feed tray (from top)"), col["feed_tray"], Text("–")],
                             [Text("Reflux ratio (R / R_min)"), Text("%.3f / %.3f" % (col["R"], col["Rmin"])), Text("–")],
                             [Text("T-301 diameter × height"), Text("%.1f × %.1f" % (t3["D"], t3["H"])), Text("m")],
                             [Text("Condenser / reboiler duty"), Text("%.0f / %.0f" % (col["Qc"] * sc / 1e3, col["Qr"] * sc / 1e3)), Text("kW")],
                             [Text("V-201 diameter × height (L/D)"), Text("%.1f × %.1f (%.1f)" % (v1["D"], v1["H"], v1["L_D"])), Text("m")],
                             [Text("V-201 wall thickness"), v1["t_wall"] * 1e3, Text("mm")],
                             [Text("V-202 diameter × height"), Text("%.1f × %.1f" % (v2["D"], v2["H"])), Text("m")]])
        if R.get("vle"):
            self.figs["mccabe"].draw(F.fig_mccabe, R)
        cp = B["sizing"]["compressors"]
        mrows = [[Text(t), Text({"K-101": "CO₂ compressor, %d stages" % len(d.get("stages", [])), "K-102": "H₂ compressor",
                                 "K-201": "Recycle compressor"}[t]), d["W_shaft"] / 1e3, d["W_el"] / 1e3,
                  Text("ratio %.2f, discharge %.0f °C" % (d["ratio"], d["T_out"] - 273.15))] for t, d in cp.items()]
        for p in B["pumps"]:
            mrows.append([Text(p["tag"]), Text(p["service"]), p["P_shaft"] / 1e3, p["P_el"] / 1e3, Text("head %.0f m" % p["H"])])
        el = B["sizing"]["electrolyser"]
        mrows.append([Text("EL-101"), Text("PEM electrolyser, %d modules" % el["n_modules"]), None, el["P_MW"] * 1e3,
                      Text("%.0f kg/h H₂, %.1f m³/h water" % (el["H2_kg_h"], el["water_m3_h"]))])
        self.mach_table.fill(mrows)
        self.ds_cb.blockSignals(True); cur = self.ds_cb.currentText(); self.ds_cb.clear()
        for n in B.get("datasheets", {}):
            self.ds_cb.addItem(n)
        fit_combo(self.ds_cb); self.ds_cb.setCurrentIndex(max(0, self.ds_cb.findText(cur))); self.ds_cb.blockSignals(False)
        self.show_datasheet()
        # utilities
        st = B["steam"]; cw = B["cw"]; tpd = k["production_t_d"]; tph = tpd / 24.0
        self.util_table.fill([
            [Text("Electricity, electrolyser"), k["W_ely_MW"], Text("MW"), k["el_ely_MWh_t"], Text("MWh/t"), Text("PEM, %g kWh/kg H₂" % self.case["electrolyser"]["sec"]["value"])],
            [Text("Electricity, process"), k["W_proc_kW"], Text("kW"), k["el_process_kWh_t"], Text("kWh/t"), Text("compressors, pumps")],
            [Text("MP steam raised (R-201)"), st["m_mp"] * 3.6, Text("t/h"), k["steam_gen_t_t"], Text("t/t"), Text("%.1f bar(a), %.0f °C" % (st["P_mp"] / 1e5, st["T_mp"] - 273.15))],
            [Text("LP steam to reboiler"), st["m_lp"] * 3.6, Text("t/h"), k["steam_use_t_t"], Text("t/t"), Text("%.1f bar(a)" % (st["P_lp"] / 1e5))],
            [Text("LP steam import / export"), (st["m_import"] - st["m_export"]) * 3.6, Text("t/h"), k["steam_import_t_t"] - k["steam_export_t_t"], Text("t/t"), Text("+ = import")],
            [Text("Cooling water"), cw["V_total_m3h"], Text("m³/h"), k["cw_m3_t"], Text("m³/t"), Text("%.0f → %.0f °C" % (self.case["cooling_water"]["T_in"]["value"], self.case["cooling_water"]["T_out"]["value"]))],
            [Text("Demineralised water"), k["water_t_t"] * tph, Text("t/h"), k["water_t_t"], Text("t/t"), Text("electrolyser make-up")],
            [Text("Oxygen by-product"), k["o2_t_t"] * tph, Text("t/h"), k["o2_t_t"], Text("t/t"), Text("vented unless sold")],
            [Text("Wastewater (column bottoms)"), k["wastewater_t_t"] * tph, Text("t/h"), k["wastewater_t_t"], Text("t/t"), Text("to treatment")],
            [Text("Purge gas"), k["purge_t_t"] * tph, Text("t/h"), k["purge_t_t"], Text("t/t"), Text("thermal oxidiser")],
            [Text("Direct CO₂ emission"), k["co2_emit_t_t"] * tph, Text("t/h"), k["co2_emit_t_t"], Text("t/t"), Text("purge + vent, after oxidiser")]])
        self.steam_table.fill([[Text("Drum temperature / pressure"), Text("%.1f °C / %.2f bar(a)" % (st["T_mp"] - 273.15, st["P_mp"] / 1e5)), Text("–")],
                               [Text("Steam raised"), st["m_mp"] * 3.6, Text("t/h")], [Text("Blowdown"), st["m_bd"] * 3.6, Text("t/h")],
                               [Text("Boiler feed water"), st["m_bfw"] * 3.6, Text("t/h")],
                               [Text("Reboiler duty on steam"), st["Q_reb_steam"] / 1e3, Text("kW")],
                               [Text("Side reboiler (effluent)"), st["Q_side"] / 1e3, Text("kW")],
                               [Text("Turbine power"), st["W_turb"] / 1e3, Text("kW")],
                               [Text("LP import / export"), Text("%.3f / %.3f" % (st["m_import"] * 3.6, st["m_export"] * 3.6)), Text("t/h")]])
        self.figs["duties"].draw(F.fig_duties, R)
        # economics
        cap = B["capex"]
        self.capex_table.fill([[Text(n), v / 1e6] for n, v in cap["lines"]])
        self.eq_cost_table.fill([[Text(x["tag"]), Text(x["desc"]), x["size"], Text(x["unit"]), x["FP"], x["FM"], x["C_INR"] / 1e6,
                                  Text(x["note"])] for x in cap["rows"]])
        orow = [[Text("Variable: %s" % n), v / 1e6] for n, v in o["variable"]] + [[Text("Fixed: %s" % n), v / 1e6] for n, v in o["fixed"]]
        orow += [[Text("Credit: %s" % n), -v / 1e6] for n, v in o["credits"]]
        orow += [[Text("Total OPEX"), o["total"] / 1e6], [Text("Annualised capital (CRF %.5f)" % o["CRF"]), o["annual_capital"] / 1e6],
                 [Text("LCOM (INR/kg)"), o["LCOM_INR_kg"]], [Text("LCOM (USD/t)"), o["LCOM_USD_t"]],
                 [Text("Break-even electricity price (INR/kWh)"), o["breakeven_el_INR_kWh"]]]
        self.opex_table.fill(orow)
        self.figs["costs"].draw(F.fig_costs, R)
        # automation
        C = R["control"]
        self.figs["pid"].draw(F.fig_pid, R); self.figs["seqfig"].draw(F.fig_flow_automation, R)
        self.seq_table.fill([[Text(x) for x in s] for s in C["sequence"]])
        self.seq_log.fill([[e[0], Text(e[1]), Text(e[2]), Text(e[3])] for e in C["sequence_log"]])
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
        self.dyn_table.fill([[a[0] / 60.0, Text(a[1]), Text(a[2])] for a in d["alarms"]])
        txt = ("Loop pressure %.1f–%.1f bar(a), bed maximum %.1f °C, drum level minimum %.1f %%, production lost %.2f t, off-spec %.0f kg. %s"
               % (d["P_min"] / 1e5, d["P_max"] / 1e5, d["T_max"] - 273.15, d["L_min"], d["lost_production_t"], d["offspec_kg"],
                  ("ESD trip at %.1f min." % (d["esd_t"] / 60.0)) if d["esd"] else "No trip."))
        self.dyn_msg.set(txt, "warn" if d["esd"] else "good")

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
        if key in ("oat_process", "oat_price"):
            kind = "process" if key == "oat_process" else "price"
            self.figs["sens"].draw(F.fig_oat, R, kind)
            for s in S["oat"]:
                if (s["kind"] == "price") != (kind == "price"):
                    continue
                for p in s["points"]:
                    rows.append([Text(s["label"]), p["x"], Text("yes" if p["ok"] and not p["viol"] else ("limit" if p["ok"] else "no")),
                                 p.get("LCOM"), p.get("eta_ex"), p.get("el_MWh_t"), p.get("steam_net"),
                                 Text(", ".join(p["viol"]) if p["ok"] else p.get("reason", ""))])
            nlim = sum(1 for r in rows if r[2] == "limit"); nno = sum(1 for r in rows if r[2] == "no")
            self.sens_msg.set("%d points; %d violate a design constraint (red squares), %d have no solution." % (len(rows), nlim, nno),
                              "warn" if nlim or nno else "good")
        elif key == "tornado":
            self.figs["sens"].draw(F.fig_tornado, R)
            for t in S["tornado"]:
                rows.append([Text(t["label"]), t["lo_x"], Text("yes"), t["lo"], None, None, None,
                             Text("high end %g → %.2f INR/kg; swing %.2f INR/kg" % (t["hi_x"], t["hi"], t["swing"]))])
            self.sens_msg.set("LCOM swing over each input's studied range, largest first.", "info")
        elif key == "grid":
            self.figs["sens"].draw(F.fig_grid, R)
            g = S["grid"]
            for i, T in enumerate(g["T"]):
                for j, P in enumerate(g["P"]):
                    v = g["violations"].get("%d,%d" % (i, j), [])
                    rows.append([Text("%g °C" % T), P, Text("window" if g["window"][i][j] else ("yes" if g["feasible"][i][j] else "limit")),
                                 g["LCOM"][i][j], g["eta_ex"][i][j], None, g["steam_net"][i][j], Text(", ".join(v))])
            self.sens_msg.set("Recommended window: feasible points with LCOM within 1 %% of the feasible minimum (%.2f INR/kg)." % g["best"], "info")
        elif key == "mc":
            self.figs["sens"].draw(F.fig_mc, R)
            mc = S["mc"]
            for n, v in sorted(mc["corr"].items(), key=lambda t: -abs(t[1])):
                rng = mc["ranges"].get(n) if isinstance(mc.get("ranges"), dict) else None
                rows.append([Text(n), None, Text("–"), None, None, None, None, Text("Spearman ρ = %.3f%s" % (v, ("; range %s" % rng) if rng else ""))])
            self.sens_msg.set("%d samples: P10 / P50 / P90 = %.1f / %.1f / %.1f INR/kg; probability below the market price %.3f."
                              % (mc["n"], mc["pct"]["10"], mc["pct"]["50"], mc["pct"]["90"], mc["p_below_market"]), "info")
        elif key == "opt":
            op = S["opt"]
            self.figs["sens"].draw(F.fig_grid, R)
            for h in op["history"]:
                rows.append([Text("Brent evaluation"), h["P"], Text("yes" if h["feasible"] else "limit"), h["LCOM"], None, None, None,
                             Text(", ".join(h["viol"]))])
            self.sens_msg.set("Constrained optimum %.2f bar(a), LCOM %.3f INR/kg; active constraint: %s. %s."
                              % (op["P_opt"], op["LCOM_opt"], ", ".join(op.get("active_constraints", [])) or "none",
                                 op.get("unconstrained_note", "")), "info")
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
            from gmeoh.report_data import write_all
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
            self.val_table.fill([[Text(r["id"]), Text(r["quantity"]), r.get("ref"), r.get("model"),
                                  r.get("dev") if isinstance(r.get("dev"), (int, float)) else None, Text(r.get("criterion", "")),
                                  r["status"], Text(r.get("source", ""))] for r in V["rows"]])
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
        QMessageBox.about(self, "About", "<b>%s</b> GUI %s, engine gmeoh %s<br>ENERGY-008 green methanol synthesis: utility "
                                         "integration and energy KPIs.<br>CO₂ + PEM H₂, boiling-water reactor loop at chemical "
                                         "equilibrium (SRK), let-down, distillation, steam system, mass/energy/entropy/exergy "
                                         "balances, control and alarm registers, sequence and dynamics, Class 5 economics.<br>"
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
