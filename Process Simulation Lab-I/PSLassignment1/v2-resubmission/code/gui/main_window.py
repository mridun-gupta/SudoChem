"""CPS-22 NRTL-SRK High-Pressure Separator - main window (PySide6).

Pages: Dashboard, Inputs and model, Phase equilibrium, Streams and balances, Equipment, Utilities and cost,
Sensitivity, Model benchmark, Verification, Data and sources, Log and export.
The window collects inputs, calls hpsep.process.run_case() and shows results. It holds no equations.

Layout rules (built in from the start, checked by verification/gui_layout_check.py):
  * every page is a scroll area; small windows scroll instead of squeezing widgets,
  * no fixed pixel heights or widths around text; sizes come from font metrics,
  * cards and input groups reflow (4/3/2/1 columns); plot | table pairs stack when narrow,
  * tables size columns from their content, wrap long text and scroll sideways only if they must,
  * figures are re-fitted to their canvas on every resize (gui/figure_fit.py),
  * the window opens at a size that fits the screen it is on."""
import copy
import datetime
import json
import os
import subprocess
import sys
import traceback

from PySide6.QtCore import Qt, QSize, QTimer, QThread, Signal, QObject
from PySide6.QtGui import QAction, QFont, QKeySequence, QGuiApplication
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel,
                               QListWidget, QListWidgetItem, QStackedWidget, QDoubleSpinBox, QComboBox, QPushButton,
                               QFrame, QFileDialog, QMessageBox, QPlainTextEdit, QToolBar, QStatusBar, QTabWidget,
                               QTreeWidget, QTreeWidgetItem, QSizePolicy, QStyle, QHeaderView)
import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from hpsep.process import run_case, load_case, summary, components  # noqa: E402
from hpsep.equilibrium import MODELS  # noqa: E402
from hpsep import figures as F  # noqa: E402
from hpsep import sensitivity as SENS  # noqa: E402
from hpsep.report_data import jsonable, stream_rows, write_xlsx  # noqa: E402
from gui import GUI_VERSION  # noqa: E402
from gui.figure_fit import fit_figure  # noqa: E402
from gui.widgets import (fmt, Text, ElidedLabel, Banner, Section, StatCard, ResponsiveGrid, flow_row, scroll_page,  # noqa: E402
                         page, AdaptiveSplitter, DataTable, AutoHeightTable, wrap_label, WrapDelegate, fit_combo)

APP = "CPS-22 NRTL–SRK HP Separator"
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
        fig.set_dpi(100)   # screen dpi; a local matplotlibrc may set figure.dpi=200, which doubles every text on screen
        self.fig = fig; fig._fit_ref_h = fig.get_size_inches()[1]
        self.canvas = FitCanvas(fig)
        self.bar = PlotBar(self.canvas, self, self._status); self.bar.setIconSize(QSize(18, 18))
        self.lay.addWidget(self.bar); self.lay.addWidget(self.canvas, 1)
        if self.isVisible():
            self.canvas.refit()

    def draw(self, fn, *a, **k):
        try:
            self.show_figure(fn(*a, **k))
        except Exception as e:
            self.show_figure(message_figure("Plot not available", str(e)))


# --------------------------------------------------------------------------------------------- inputs
# (group, section, key, label, suffix, decimals, step, low, high)
FIELDS = [
    ("Feed", "feed", "F", "Feed flow, F", " kmol/h", 2, 10.0, 1.0, 5000.0),
    ("Feed", "feed", "z0", "Methanol, z(MeOH)", " mol/mol", 4, 0.001, 0.0, 0.2),
    ("Feed", "feed", "z1", "Ethanol, z(EtOH)", " mol/mol", 4, 0.01, 0.0, 0.95),
    ("Feed", "feed", "T", "Feed temperature, T₀", " °C", 2, 1.0, 5.0, 90.0),
    ("Feed", "feed", "P", "Pump suction pressure, P₀", " bar(a)", 3, 0.1, 0.5, 5.0),
    ("Flash drum V-101", "flash", "P", "Drum pressure, P", " bar(a)", 3, 0.5, 1.0, 40.0),
    ("Flash drum V-101", "flash", "recovery", "Ethanol to vapour (recovery spec)", " mol/mol", 4, 0.01, 0.01, 0.995),
    ("Flash drum V-101", "flash", "T", "Drum temperature (T spec)", " °C", 3, 0.5, 40.0, 240.0),
    ("Heat exchangers", "heater", "P_steam", "MP steam pressure", " bar(a)", 2, 1.0, 2.0, 40.0),
    ("Heat exchangers", "heater", "U_preheat", "U, E-101 preheat zone", " W/(m²·K)", 0, 50.0, 100.0, 3000.0),
    ("Heat exchangers", "heater", "U_boil", "U, E-101 boiling zone", " W/(m²·K)", 0, 50.0, 100.0, 3000.0),
    ("Heat exchangers", "condenser", "U", "U, E-102 condenser", " W/(m²·K)", 0, 50.0, 100.0, 3000.0),
    ("Heat exchangers", "condenser", "T_cw_in", "Cooling water supply", " °C", 1, 1.0, 5.0, 45.0),
    ("Heat exchangers", "condenser", "T_cw_out", "Cooling water return", " °C", 1, 1.0, 10.0, 60.0),
    ("Separator and pump", "separator", "K_SB", "Souders–Brown factor, K", " m/s", 3, 0.005, 0.02, 0.2),
    ("Separator and pump", "separator", "t_hold", "Liquid hold-up time", " min", 1, 0.5, 0.5, 30.0),
    ("Separator and pump", "separator", "t_surge", "Surge time", " min", 1, 0.5, 0.0, 30.0),
    ("Separator and pump", "pump", "eta", "Pump efficiency, ηₚ", "", 3, 0.01, 0.1, 1.0),
    ("Economics", "economics", "steam_price", "Steam price", " INR/t", 0, 100.0, 0.0, 20000.0),
    ("Economics", "economics", "cw_price", "Cooling-water price", " INR/m³", 2, 0.5, 0.0, 100.0),
    ("Economics", "economics", "elec_price", "Electricity price", " INR/kWh", 2, 0.5, 0.0, 50.0),
    ("Economics", "economics", "hours", "Operating hours", " h/y", 0, 100.0, 100.0, 8760.0),
    ("Economics", "economics", "CEPCI_now", "CEPCI (current)", "", 1, 10.0, 300.0, 2000.0),
    ("Economics", "economics", "USD_INR", "Exchange rate", " INR/USD", 2, 1.0, 1.0, 500.0),
]
SPECS = [("recovery", "Ethanol recovery to vapour (find T)"), ("T", "Fixed drum temperature")]
PAGE_NAMES = ["Dashboard", "Inputs and model", "Phase equilibrium", "Streams and balances", "Equipment",
              "Utilities and cost", "Sensitivity", "Model benchmark", "Verification", "Data and sources", "Log and export"]


SHORT_MODEL = {"RAOULT": "M1 Raoult", "MRAOULT": "M2 NRTL + ideal gas", "GPHI_V": "M3 NRTL + SRK vapour",
               "GPHI_FULL": "M4 NRTL-SRK full", "SRK_EOS": "M5 SRK both phases"}


def short_reason(reason):
    """One-line form of a solver message for narrow table cells (the full text is in the Log page)."""
    import re as _re
    m = _re.search(r"recovery runs from ([0-9.]+) to ([0-9.]+)", reason or "")
    if "unreachable" in (reason or "") and m:
        return "unreachable (%s–%s)" % (m.group(1), m.group(2))
    return reason if len(reason or "") <= 60 else reason.split(":")[0]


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
        super().__init__(); self.setWindowTitle("%s %s - hybrid γ–φ high-pressure flash" % (APP, GUI_VERSION))
        with open(DB_PATH, encoding="utf-8") as f:
            self.db = json.load(f)
        self.case = copy.deepcopy(case) if case else load_case()
        self.saved = json.load(open(RESULTS, encoding="utf-8")) if os.path.exists(RESULTS) else {}
        self.sens = dict(self.saved.get("sensitivity", {}))
        self.R = None; self.widgets = {}; self.figs = {}; self._thread = None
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
        for fn in (self._p_dash, self._p_inputs, self._p_eq, self._p_bal, self._p_equip, self._p_cost, self._p_sens,
                   self._p_models, self._p_ver, self._p_data, self._p_log):
            self.stack.addWidget(scroll_page(fn()))
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex); self.nav.setCurrentRow(0)
        body.addWidget(self.stack, 1); root.addLayout(body, 1)
        self.setCentralWidget(central); self.setMinimumSize(900, 540)
        self.load_case_to_form(self.case); self.run(); self.show_saved_studies(); self.show_verification()

    # ------------------------------------------------------------------ chrome
    def status(self, text):
        self.status_label.setText(text)

    def log(self, msg):
        self.logbox.appendPlainText("[%s] %s" % (datetime.datetime.now().strftime("%H:%M:%S"), msg))

    def _header(self):
        h = QFrame(); h.setObjectName("Header"); lay = QHBoxLayout(h); lay.setContentsMargins(20, 10, 20, 10); lay.setSpacing(16)
        v = QVBoxLayout(); v.setSpacing(2)
        t = QLabel(APP); t.setObjectName("HeaderTitle")
        self.sub = ElidedLabel("NRTL liquid + SRK vapour (γ–φ) · methanol / ethanol / water · SI units internally")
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
        foot = QLabel("GUI %s · hpsep 1.0.0" % GUI_VERSION); foot.setObjectName("SidebarFoot")
        v.addWidget(self.nav, 1); v.addWidget(foot)
        fm = self.nav.fontMetrics()
        wid = max(fm.horizontalAdvance(self.nav.item(i).text()) for i in range(self.nav.count())) + 14 * 2 + 4 + 22
        self._side_full = max(wid, foot.sizeHint().width() + 4)
        self._side_compact = fm.horizontalAdvance("11") + 14 * 2 + 4 + 22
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

    # ------------------------------------------------------------------ pages
    def _p_dash(self):
        w, lay = page("Dashboard", "Key results of the current case. Change inputs on page 2 and press Run (F5).")
        self.msg = Banner("", "info"); lay.addWidget(self.msg)
        spec = [("T", "Drum temperature", "°C"), ("beta", "Vapour fraction, β", "–"), ("y", "Ethanol in vapour, y", "mol/mol"),
                ("x", "Ethanol in liquid, x", "mol/mol"), ("rec", "Ethanol to vapour", "–"), ("Q1", "E-101 steam heater duty", "kW"),
                ("Q2", "E-102 condenser duty", "kW"), ("steam", "MP steam", "t/h"), ("D", "V-101 diameter × height", "m"),
                ("A1", "E-101 area", "m²"), ("capex", "CAPEX (total module)", "M INR"), ("tac", "Total annual cost", "M INR/y")]
        self.cards = {}; grid = ResponsiveGrid(min_col_width=190, max_cols=4)
        for k, l, u in spec:
            c = StatCard(l, u); self.cards[k] = c; grid.addWidget(c)
        lay.addWidget(grid)
        pg = ResponsiveGrid(min_col_width=600, max_cols=2)
        pg.addWidget(self._plot("dash_pfd", 380)); pg.addWidget(self._plot("dash_txy", 380))
        pol = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding); pol.setHeightForWidth(True); pg.setSizePolicy(pol)
        lay.addWidget(pg, 1)
        return w

    def _p_inputs(self):
        w, lay = page("Inputs and model", "Every input with its unit. Water closes the feed composition. "
                                          "Statuses and sources of each value are on page 10.")
        top = Section("Model and specification")
        form = QFormLayout(); form.setLabelAlignment(Qt.AlignLeft); form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        self.model_cb = QComboBox()
        for k, v in MODELS.items():
            self.model_cb.addItem(v, k)
        fit_combo(self.model_cb)
        self.spec_cb = QComboBox()
        for k, v in SPECS:
            self.spec_cb.addItem(v, k)
        fit_combo(self.spec_cb); self.spec_cb.currentIndexChanged.connect(self._update_enabled)
        form.addRow(wrap_label("Property formulation"), self.model_cb)
        form.addRow(wrap_label("Drum specification"), self.spec_cb)
        top.body.addLayout(form)
        self.water_lbl = wrap_label("", "Hint"); top.body.addWidget(self.water_lbl)
        lay.addWidget(top)
        grid = ResponsiveGrid(min_col_width=380, max_cols=2)
        groups = {}
        for g, sec, key, label, suf, dec, step, lo, hi in FIELDS:
            if g not in groups:
                groups[g] = Section(g); f = QFormLayout(); f.setRowWrapPolicy(QFormLayout.WrapLongRows)
                f.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow); groups[g].body.addLayout(f); groups[g]._form = f
                grid.addWidget(groups[g])
            sp = QDoubleSpinBox(); sp.setDecimals(dec); sp.setSingleStep(step); sp.setRange(lo, hi); sp.setSuffix(suf)
            sp.setKeyboardTracking(False); sp.setMinimumWidth(sp.sizeHint().width())
            if key in ("z0", "z1"):
                sp.valueChanged.connect(self._update_water)
            self.widgets[(sec, key)] = sp
            groups[g]._form.addRow(wrap_label(label), sp)
        lay.addWidget(grid)
        run = QPushButton("Run case  (F5)"); run.setObjectName("Run"); run.clicked.connect(self.run)
        rs = QPushButton("Reset to default"); rs.setObjectName("Secondary"); rs.clicked.connect(self.reset)
        lay.addWidget(flow_row(run, rs))
        self.input_msg = Banner("", "info"); lay.addWidget(self.input_msg)
        lay.addStretch(1)
        return w

    def _p_eq(self):
        w, lay = page("Phase equilibrium", "Ethanol–water phase diagram at the drum pressure, the factors that make up each K value, "
                                           "and the convergence of the flash.")
        tabs = QTabWidget()
        t1 = QWidget(); l1 = QVBoxLayout(t1); l1.addWidget(self._plot("txy", 380)); tabs.addTab(t1, "T–x–y diagram")
        t2 = QWidget(); l2 = QVBoxLayout(t2)
        self.k_table = AutoHeightTable([("Component", "text"), ("Pˢᵃᵗ (kPa)", "num"), ("γ", "num"), ("φⱽ", "num"),
                                        ("φˢᵃᵗ", "num"), ("Poynting", "num"), ("K", "num"), ("x", "num"), ("y", "num")])
        l2.addWidget(self._plot("kf", 320)); l2.addWidget(self.k_table); tabs.addTab(t2, "K-value factors")
        t3 = QWidget(); l3 = QVBoxLayout(t3)
        self.conv_table = AutoHeightTable([("Solve", "wide"), ("Method", "text"), ("Iterations", "num"), ("Residual", "num"),
                                           ("Tolerance", "num"), ("Status", "status")])
        l3.addWidget(self._plot("res", 300)); l3.addWidget(self.conv_table); tabs.addTab(t3, "Convergence")
        lay.addWidget(tabs, 1)
        return w

    def _p_bal(self):
        w, lay = page("Streams and balances", "Stream table (S1–S6; phase L = liquid, V = vapour), balance closure and duties. Enthalpy reference: ideal gas at 298.15 K.")
        s1 = Section("Stream table")
        self.stream_table = AutoHeightTable([("Stream (phase)", "text"), ("T °C", "num"), ("P bar", "num"),
                                             ("F kmol/h", "num"), ("ṁ kg/h", "num"), ("MeOH", "num"), ("EtOH", "num"),
                                             ("H₂O", "num"), ("h kJ/mol", "num")])
        s1.body.addWidget(self.stream_table); lay.addWidget(s1)
        s2 = Section("Balance closure", "Relative closure = (in − out)/in. The energy closure is bookkeeping (duties come from the balance); "
                                        "the independent energy check is in Verification (CoolProp, thermo).")
        self.bal_table = AutoHeightTable([("Check", "wide"), ("Value", "num"), ("Status", "status")])
        s2.body.addWidget(self.bal_table); lay.addWidget(s2)
        lay.addStretch(1)
        return w

    def _p_equip(self):
        w, lay = page("Equipment", "V-101 vertical separator, E-101 MP-steam heater (zone integration of the heating curve), "
                                   "E-102 condenser and P-101 feed pump.")
        tabs = QTabWidget(); self.eq_tables = {}
        for key, title, fig in (("V101", "V-101 separator", "sep"), ("E101", "E-101 heater", "heat"),
                                ("E102", "E-102 condenser", "cond"), ("P101", "P-101 pump", None)):
            t = QWidget(); l = QVBoxLayout(t)
            tab = AutoHeightTable([("Item", "wide"), ("Value", "num"), ("Unit", "short")]); self.eq_tables[key] = tab
            if fig:
                l.addWidget(AdaptiveSplitter(self._plot(fig, 340), tab, breakpoint=1100, stretch=(3, 2)))
            else:
                l.addWidget(tab)
            l.addStretch(1); tabs.addTab(t, title)
        lay.addWidget(tabs, 1)
        return w

    def _p_cost(self):
        w, lay = page("Utilities and cost", "Utility consumption and a screening (Class 5) cost estimate: Turton bare-module method, "
                                            "CEPCI escalation, capital recovery factor. Prices are ASSUMED (page 10).")
        s1 = Section("Utilities")
        self.util_table = AutoHeightTable([("Utility", "text"), ("Duty / load", "num"), ("Condition", "text"), ("Consumption", "text")])
        s1.body.addWidget(self.util_table); lay.addWidget(s1)
        s2 = Section("CAPEX and OPEX")
        self.cost_table = AutoHeightTable([("Item", "text"), ("Size", "text"), ("Cp⁰ 2001 (USD)", "num"), ("F_P", "num"),
                                           ("F_BM", "num"), ("C_BM now (M INR)", "num")])
        s2.body.addWidget(self.cost_table); lay.addWidget(s2)
        s3 = Section("Annual cost")
        self.opex_table = AutoHeightTable([("Annual item", "text"), ("M INR/y", "num")])
        s3.body.addWidget(self.opex_table); lay.addWidget(s3)
        lay.addWidget(self._plot("cost", 320))
        return w

    def _p_sens(self):
        w, lay = page("Sensitivity", "One-factor studies around the current case. Shaded: red = no two-phase solution, "
                                     "amber = a design limit is violated. Saved results load at start; Run study recomputes. "
                                     "Table: Q₁ = E-101 duty, D = V-101 diameter, TAC = total annual cost (M INR/y).")
        self.sens_cb = QComboBox()
        for k, v in SENS.STUDIES.items():
            self.sens_cb.addItem(v["title"], k)
        self.sens_cb.addItem("Total annual cost tornado (ASSUMED inputs)", "tornado")
        fit_combo(self.sens_cb); self.sens_cb.currentIndexChanged.connect(self.show_sens)
        b1 = QPushButton("Run study"); b1.clicked.connect(self.run_sens)
        b2 = QPushButton("Run all studies (about 2 min)"); b2.setObjectName("Secondary"); b2.clicked.connect(self.run_all_sens_bg)
        lay.addWidget(flow_row(self.sens_cb, b1, b2))
        self.sens_msg = Banner("", "info"); lay.addWidget(self.sens_msg)
        self.sens_table = DataTable([("x", "num"), ("OK", "short"), ("T °C", "num"), ("β", "num"), ("y EtOH", "num"),
                                     ("Rec.", "num"), ("Q₁ kW", "num"), ("D m", "num"), ("TAC", "num"),
                                     ("Reason", "wide")], min_rows=6)
        lay.addWidget(AdaptiveSplitter(self._plot("sens", 360), self.sens_table, breakpoint=1250, stretch=(3, 2)), 1)
        return w

    def _p_models(self):
        w, lay = page("Model benchmark", "The statement asks to benchmark alternative property formulations. Left: what each model "
                                         "predicts for the same drum. Right: the temperature each model would design for.")
        self.model_table = AutoHeightTable([("Model", "wide"), ("β at same T", "num"), ("y EtOH at same T", "num"),
                                            ("T for 80 % (°C)", "num"), ("Q E-101 (kW)", "num"), ("Note", "wide")])
        lay.addWidget(self._plot("models", 340))
        s1 = Section("Same drum, five models")
        s1.body.addWidget(self.model_table); lay.addWidget(s1)
        self.val_model_table = AutoHeightTable([("Model", "wide"), ("AARD P (%)", "num"), ("bias P (%)", "num"),
                                                ("AAD y", "num"), ("bias y", "num"), ("y within U95", "num")])
        s = Section("Against measured VLE (Cristino et al. 2013, 363–424 K, up to 0.99 MPa)")
        s.body.addWidget(self.val_model_table); lay.addWidget(s)
        lay.addStretch(1)
        return w

    def _p_ver(self):
        w, lay = page("Verification", "Hand calculation (6 s.f.) against software, validation against measured VLE and reference "
                                      "equations of state, and the unit tests.")
        tabs = QTabWidget()
        t1 = QWidget(); l1 = QVBoxLayout(t1)
        self.hand_msg = Banner("", "info"); l1.addWidget(self.hand_msg)
        self.hand_table = DataTable([("No.", "num"), ("Quantity", "text"), ("Unit", "short"), ("Hand (6 s.f.)", "num"),
                                     ("Software", "num"), ("Rel. dev.", "num"), ("Status", "status")], min_rows=8)
        b = QPushButton("Re-run hand calculation and comparison"); b.clicked.connect(self.run_manual)
        l1.addWidget(flow_row(b)); l1.addWidget(self.hand_table, 1); tabs.addTab(t1, "Hand vs software")
        t2 = QWidget(); l2 = QVBoxLayout(t2)
        l2.addWidget(self._plot("pxy", 420)); l2.addWidget(self._plot("parity", 300)); tabs.addTab(t2, "Measured VLE")
        t3 = QWidget(); l3 = QVBoxLayout(t3)
        self.val_table = DataTable([("Set", "short"), ("Check", "wide"), ("Engine", "num"), ("Reference", "num"),
                                    ("Deviation", "num"), ("Status", "status")], min_rows=8)
        l3.addWidget(self.val_table, 1); tabs.addTab(t3, "Reference EOS and code checks")
        t4 = QWidget(); l4 = QVBoxLayout(t4)
        bt = QPushButton("Run unit tests (pytest)"); bt.clicked.connect(self.run_tests)
        self.test_out = QPlainTextEdit(); self.test_out.setReadOnly(True); self.test_out.setMinimumHeight(240)
        l4.addWidget(flow_row(bt)); l4.addWidget(self.test_out, 1); tabs.addTab(t4, "Unit tests")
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
        tabs = QTabWidget(); a = QWidget(); la = QVBoxLayout(a); la.addWidget(self.tree, 1); tabs.addTab(a, "Property database")
        b = QWidget(); lb = QVBoxLayout(b); lb.addWidget(self.case_table, 1); tabs.addTab(b, "Design basis (inputs)")
        lay.addWidget(tabs, 1)
        return w

    def _p_log(self):
        w, lay = page("Log and export", "Messages from every run. Export writes results.json, stream_table.csv and results.xlsx "
                                        "(or all figures) to a folder you choose.")
        b1 = QPushButton("Export results"); b1.clicked.connect(self.export_results)
        b2 = QPushButton("Export figures"); b2.setObjectName("Secondary"); b2.clicked.connect(self.export_figures)
        lay.addWidget(flow_row(b1, b2)); self.logbox.setMinimumHeight(300); lay.addWidget(self.logbox, 1)
        return w

    # ------------------------------------------------------------------ data tree
    def _fill_tree(self):
        self.tree.clear()

        def add(parent, key, val):
            if isinstance(val, dict):
                it = QTreeWidgetItem(parent, [str(key), str(val.get("source", ""))[:400] if "source" in val else ""])
                for k, v in val.items():
                    if k != "source":
                        add(it, k, v)
                if "source" in val:
                    QTreeWidgetItem(it, ["source", str(val["source"])])
            else:
                txt = json.dumps(val) if isinstance(val, list) else str(val)
                QTreeWidgetItem(parent, [str(key), txt])
        for k, v in self.db.items():
            add(self.tree, k, v)
        self.tree.setColumnWidth(0, 220)

    # ------------------------------------------------------------------ case <-> form
    def load_case_to_form(self, c):
        for (sec, key), sp in self.widgets.items():
            sp.blockSignals(True)
            if key in ("z0", "z1"):
                sp.setValue(c["feed"]["z"]["value"][int(key[1])])
            else:
                sp.setValue(c[sec][key]["value"])
            sp.blockSignals(False)
        self.model_cb.setCurrentIndex(max(0, self.model_cb.findData(c["flash"]["model"]["value"])))
        self.spec_cb.setCurrentIndex(max(0, self.spec_cb.findData(c["flash"]["spec"]["value"])))
        self._update_water(); self._update_enabled()
        rows = []
        for sec, d in c.items():
            if isinstance(d, dict):
                for k, v in d.items():
                    if isinstance(v, dict) and "value" in v:
                        rows.append([Text(sec), Text(k), Text(json.dumps(v["value"]) if isinstance(v["value"], list) else str(v["value"])),
                                     Text(v.get("unit", "")), Text(v.get("status", "")), Text(v.get("note", ""))])
        self.case_table.fill(rows)

    def _update_water(self):
        z0 = self.widgets[("feed", "z0")].value(); z1 = self.widgets[("feed", "z1")].value()
        zw = 1.0 - z0 - z1
        self.water_lbl.setText("Water closes the feed: z(H₂O) = %.4f mol/mol%s" % (zw, "  (negative: reduce methanol or ethanol)" if zw < 0 else ""))

    def _update_enabled(self):
        rec = self.spec_cb.currentData() == "recovery"
        self.widgets[("flash", "recovery")].setEnabled(rec); self.widgets[("flash", "T")].setEnabled(not rec)

    def form_to_case(self):
        c = copy.deepcopy(self.case)
        for (sec, key), sp in self.widgets.items():
            if key in ("z0", "z1"):
                continue
            c[sec][key]["value"] = sp.value()
        z0 = self.widgets[("feed", "z0")].value(); z1 = self.widgets[("feed", "z1")].value()
        c["feed"]["z"]["value"] = [z0, z1, 1.0 - z0 - z1]
        c["flash"]["model"]["value"] = self.model_cb.currentData(); c["flash"]["spec"]["value"] = self.spec_cb.currentData()
        return c

    def _set_badge(self, text, colour):
        self.badge.setText(text); self.badge.setStyleSheet("background:%s;" % colour)

    # ------------------------------------------------------------------ run
    def run(self):
        c = self.form_to_case()
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            R = jsonable(run_case(c))
        except Exception as e:
            QApplication.restoreOverrideCursor()
            self._set_badge("NO SOLUTION", "#B71C1C")
            msg = "The case could not be solved: %s. No result is shown for it (nothing is substituted)." % e
            self.msg.set(msg, "error"); self.input_msg.set(msg, "error"); self.log("Run failed: %s" % e); self.status("Run failed.")
            return
        QApplication.restoreOverrideCursor()
        self.case = c; self.R = R
        self._set_badge("CONVERGED" if not R["warnings"] else "WARNINGS", "#2E7D32" if not R["warnings"] else "#B45F06")
        text = "Converged. Ethanol recovery %.4f at %.3f °C, %.2f bar (%s)." % (R["recoveries"]["ethanol_to_vapour"],
                                                                                 R["flash"]["T"] - 273.15, R["flash"]["P"] / 1e5, R["model_name"])
        if R["warnings"]:
            text += "  Warnings: " + "; ".join(R["warnings"])
        self.msg.set(text, "warn" if R["warnings"] else "good"); self.input_msg.set(text, "warn" if R["warnings"] else "good")
        self.log(text); self.status("Run complete.")
        self.show_results()

    def reset(self):
        self.case = load_case(); self.load_case_to_form(self.case); self.run()

    def show_results(self):
        R = self.R; s = summary(R); u = R["units"]
        cards = {"T": s["T_flash_C"], "beta": s["beta"], "y": s["y_EtOH"], "x": s["x_EtOH"], "rec": s["rec_EtOH"],
                 "Q1": s["Q_E101_kW"], "Q2": s["Q_E102_kW"], "steam": s["steam_t_h"], "A1": s["A_E101_m2"],
                 "capex": s["capex_MINR"], "tac": s["TAC_MINR_y"]}
        dec = {"T": 2, "beta": 4, "y": 4, "x": 4, "rec": 4, "Q1": 1, "Q2": 1, "steam": 3, "A1": 1, "capex": 2, "tac": 2}
        for k, v in cards.items():
            self.cards[k].set(v, dec[k])
        self.cards["D"].v.setText("%.1f × %.1f" % (u["V101"]["D"], u["V101"]["H"]))
        txy = self.saved.get("txy")
        self.figs["dash_pfd"].draw(F.fig_pfd, R)
        if txy and abs(txy["P"] - R["flash"]["P"]) < 1:
            txy = dict(txy); txy["op"] = {"T": R["flash"]["T"], "x": R["flash"]["x"][1] / (R["flash"]["x"][1] + R["flash"]["x"][2]),
                                          "y": R["flash"]["y"][1] / (R["flash"]["y"][1] + R["flash"]["y"][2])}
            self.figs["dash_txy"].draw(F.fig_txy, txy); self.figs["txy"].draw(F.fig_txy, txy)
        else:
            self.figs["dash_txy"].draw(F.fig_k_factors, R["flash"], R["components"])
            self.figs["txy"].show_figure(message_figure("T–x–y diagram", "Saved diagram is for %.1f bar; run main.py --headless to redraw it."
                                                        % (txy["P"] / 1e5 if txy else 10)))
        fl = R["flash"]; d = fl["detail"]
        self.figs["kf"].draw(F.fig_k_factors, fl, R["components"])
        self.k_table.fill([[Text(n), d["psat"][i] / 1e3, d["gamma"][i], d["phi_v"][i], d["phi_sat"][i], d["poynting"][i], fl["K"][i],
                            fl["x"][i], fl["y"][i]] for i, n in enumerate(R["components"])])
        self.figs["res"].draw(F.fig_residuals, R["convergence"])
        self.conv_table.fill([[Text(c["solve"]), Text(c["method"]), c["iterations"], c["residual"], c["tolerance"],
                               "PASS" if c["converged"] else "FAIL"] for c in R["convergence"]])
        self.stream_table.fill([[Text("%s (%s)" % (r["stream"], r["phase"])), r["T_C"], r["P_bar"], r["F_kmol_h"], r["m_kg_h"],
                                 r["z_methanol"], r["z_ethanol"], r["z_water"], r["h_J_mol"] / 1e3] for r in stream_rows(R)])
        b = R["balances"]
        rows = [[Text("Component closure, %s" % n), b["component_closure"][i], "PASS" if abs(b["component_closure"][i]) < 1e-9 else "FAIL"]
                for i, n in enumerate(R["components"])]
        rows += [[Text("Total molar closure"), b["total_molar_closure"], "PASS" if abs(b["total_molar_closure"]) < 1e-9 else "FAIL"],
                 [Text("Mass closure"), b["mass_closure"], "PASS" if abs(b["mass_closure"]) < 1e-9 else "FAIL"],
                 [Text("Energy closure P-101 + E-101 + V-101 (bookkeeping)"), b["energy_closure_flash_train"], "PASS" if abs(b["energy_closure_flash_train"]) < 1e-9 else "FAIL"],
                 [Text("Energy closure incl. E-102 (bookkeeping)"), b["energy_closure_overall"], "PASS" if abs(b["energy_closure_overall"]) < 1e-9 else "FAIL"],
                 [Text("Fugacity equality max |ln(K x / y)|"), b["fugacity_residual"], "PASS" if b["fugacity_residual"] < 1e-9 else "FAIL"],
                 [Text("Rachford–Rice residual"), b["rr_residual"], "PASS" if abs(b["rr_residual"]) < 1e-12 else "FAIL"],
                 [Text("E-101 duty: heating curve vs direct (relative)"), b["Q_E101_curve_dev"], "PASS" if abs(b["Q_E101_curve_dev"]) < 1e-9 else "FAIL"]]
        self.bal_table.fill(rows)
        v = u["V101"]
        self.eq_tables["V101"].fill([[Text("Vapour load"), v["Qv"], Text("m³/s")], [Text("Vapour density"), v["rhoV"], Text("kg/m³")],
                                     [Text("Liquid density"), v["rhoL"], Text("kg/m³")], [Text("Souders–Brown K"), v["K_SB"], Text("m/s")],
                                     [Text("Maximum velocity"), v["u_max"], Text("m/s")], [Text("Required diameter"), v["D_req"], Text("m")],
                                     [Text("Chosen diameter"), v["D"], Text("m")], [Text("Height (T/T)"), v["H"], Text("m")],
                                     [Text("L/D"), v["LD"], Text("–")], [Text("Liquid hold-up"), v["hold_up_m3"], Text("m³")],
                                     [Text("Design pressure"), v["P_design_MPa_g"] * 10, Text("bar(g)")],
                                     [Text("Shell thickness incl. CA"), v["t_mm"], Text("mm")], [Text("Shell mass (approx.)"), v["mass_kg"], Text("kg")],
                                     [Text("Fraction of flooding"), v["flood_actual"], Text("–")]])
        e = u["E101"]
        self.eq_tables["E101"].fill([[Text("Duty"), e["Q"] / 1e3, Text("kW")], [Text("Steam temperature"), e["Ts"] - 273.15, Text("°C")],
                                     [Text("Process in / out"), Text("%.2f / %.2f" % (e["T_in"] - 273.15, e["T_out"] - 273.15)), Text("°C")],
                                     [Text("Approach at hot end"), e["approach"], Text("K")], [Text("Area (zone integration)"), e["A"], Text("m²")],
                                     [Text("Preheat / boiling area"), Text("%.1f / %.1f" % (e["A_preheat"], e["A_boil"])), Text("m²")],
                                     [Text("Area by end LMTD and U_boil"), e["A_LMTD_Uboil"], Text("m²")],
                                     [Text("Steam flow"), e["m_steam"] * 3.6, Text("t/h")]])
        c = u["E102"]
        self.eq_tables["E102"].fill([[Text("Duty"), c["Q"] / 1e3, Text("kW")], [Text("Condensing range"), Text("%.2f → %.2f" % (c["T_in"] - 273.15, c["T_out"] - 273.15)), Text("°C")],
                                     [Text("Cooling water"), c["m_cw"], Text("kg/s")], [Text("U"), c["U"], Text("W/(m²·K)")],
                                     [Text("Area (integrated)"), c["A"], Text("m²")], [Text("Minimum approach"), c["dT_min"], Text("K")]])
        p = u["P101"]
        self.eq_tables["P101"].fill([[Text("Flow"), p["Q_m3_h"], Text("m³/h")], [Text("Differential pressure"), p["dP_bar"], Text("bar")],
                                     [Text("Head"), p["head_m"], Text("m")], [Text("Shaft power"), p["W_shaft"] / 1e3, Text("kW")],
                                     [Text("Electric power"), p["W_elec"] / 1e3, Text("kW")], [Text("NPSH available"), p["NPSHa_m"], Text("m")]])
        self.figs["sep"].draw(F.fig_separator, u); self.figs["heat"].draw(F.fig_heating_curve, R); self.figs["cond"].draw(F.fig_condenser_curve, u)
        ut = R["utilities"]
        self.util_table.fill([[Text("MP steam (E-101)"), ut["Q_E101_kW"], Text("%.1f bar(a), %.1f °C" % (ut["steam_P_bar"], ut["steam_T_C"])),
                               Text("%.3f t/h" % (ut["steam_kg_s"] * 3.6))],
                              [Text("Cooling water (E-102)"), ut["Q_E102_kW"], Text("%.0f → %.0f °C" % (ut["cw_T_in_C"], ut["cw_T_out_C"])),
                               Text("%.1f m³/h" % ut["cw_m3_h"])],
                              [Text("Electricity (P-101)"), ut["elec_kW"], Text("motor"), Text("%.1f MWh/y" % ut["elec_MWh_y"])]])
        ec = R["economics"]
        size = {"V-101": "%.2f m³" % u["V101"]["volume"], "E-101": "%.1f m²" % u["E101"]["A"], "E-102": "%.1f m²" % u["E102"]["A"],
                "P-101": "%.2f kW" % (u["P101"]["W_shaft"] / 1e3)}
        self.cost_table.fill([[Text(k), Text(size[k] + ("  (%s)" % it["note"] if it["note"] else "")), it["Cp0_2001_USD"], it["FP"],
                               it["FBM"], it["CBM_now_INR"] / 1e6] for k, it in ec["items"].items()])
        self.opex_table.fill([[Text("Total-module CAPEX (one-off, M INR)"), ec["capex_total_INR"] / 1e6],
                              [Text("Annualised CAPEX (CRF %.4f)" % ec["crf"]), ec["capex_annual_INR_y"] / 1e6],
                              [Text("Steam"), ec["steam_INR_y"] / 1e6], [Text("Cooling water"), ec["cw_INR_y"] / 1e6],
                              [Text("Electricity"), ec["elec_INR_y"] / 1e6], [Text("Total annual cost"), ec["TAC_INR_y"] / 1e6],
                              [Text("Specific cost (INR per t ethanol processed)"), ec["specific_INR_per_t_EtOH"]]])
        self.figs["cost"].draw(F.fig_cost, ec)

    # ------------------------------------------------------------------ sensitivity
    def show_saved_studies(self):
        self.show_sens(); self.show_models()

    def run_all_sens(self):
        """Used by the layout audit: shows every saved study once (no recomputation)."""
        for i in range(self.sens_cb.count()):
            self.sens_cb.setCurrentIndex(i)
        self.sens_cb.setCurrentIndex(0)

    def show_sens(self):
        key = self.sens_cb.currentData()
        S = self.sens.get(key)
        if not S:
            self.sens_msg.set("No saved result for this study yet: press Run study.", "info")
            self.sens_table.fill([]); self.figs["sens"].show_figure(message_figure("No result yet", "Press Run study."))
            return
        if key == "tornado":
            self.figs["sens"].draw(F.fig_tornado, S)
            self.sens_table.fill([[r["low"], Text("yes"), None, None, None, None, None, None, r["TAC_low"],
                                   Text("%s: low %g → %.2f, high %g → %.2f M INR/y" % (r["label"], r["low"], r["TAC_low"], r["high"], r["TAC_high"]))]
                                  for r in S["rows"]])
            self.sens_msg.set("Base total annual cost %.2f M INR/y. Bars: change over each ASSUMED input's range." % S["TAC_base"], "info")
            return
        draw = {"T_flash": (F.fig_sens_T, ()), "P_flash": (F.fig_sens_P, ()),
                "z_EtOH": (F.fig_sens_generic, (["T_flash_C", "spec_cost_INR_t"], ["flash T (°C)", "INR per t ethanol"], "feed ethanol mole fraction (–)")),
                "recovery": (F.fig_sens_generic, (["T_flash_C", "Q_E101_kW"], ["flash T (°C)", "E-101 duty (kW)"], "ethanol recovery (–)")),
                "b_scale": (F.fig_sens_generic, (["T_flash_C", "y_EtOH"], ["flash T (°C)", "y(EtOH) (–)"], "NRTL b multiplier (–)")),
                "F": (F.fig_sens_generic, (["D_V101_m", "spec_cost_INR_t"], ["V-101 diameter (m)", "INR per t ethanol"], "feed flow (kmol/h)"))}
        fn, extra = draw[key]
        self.figs["sens"].draw(fn, S, *extra)
        rows = []
        for p in S["points"]:
            if p["feasible"]:
                rows.append([p["x"], Text("yes" if p["constraint_ok"] else "limit"), p["T_flash_C"], p["beta"], p["y_EtOH"], p["rec_EtOH"],
                             p["Q_E101_kW"], p["D_V101_m"], p["TAC_MINR_y"], Text(p["reason"])])
            else:
                rows.append([p["x"], Text("no"), None, None, None, None, None, None, None, Text(p["reason"])])
        self.sens_table.fill(rows)
        nf = sum(not p["feasible"] for p in S["points"]); nc = sum(p["feasible"] and not p["constraint_ok"] for p in S["points"])
        self.sens_msg.set("%s: %d points, %d without a two-phase solution, %d violating a design limit." % (S["title"], len(S["points"]), nf, nc),
                          "warn" if nf or nc else "good")

    def _start(self, fn, done, label):
        if self._thread is not None:
            self.status("A calculation is already running."); return
        self._thread = QThread(self); self._worker = Worker(fn); self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.progress.connect(self.status)
        self._worker.done.connect(lambda r: (done(r), self._end(label + " finished.")))
        self._worker.failed.connect(lambda m: (self.log(m), self._end(label + " failed: see Log.")))
        self.status(label + " running..."); self._thread.start()

    def _end(self, msg):
        self.status(msg); self.log(msg)
        if self._thread is not None:
            self._thread.quit(); self._thread.wait(); self._thread = None

    def run_sens(self):
        key = self.sens_cb.currentData(); base = self.form_to_case()

        def fn(progress):
            if key == "tornado":
                return key, jsonable(SENS.tornado(base))
            return key, jsonable(SENS.run_study(key, base, lambda k, n: progress("study point %d of %d" % (k, n))))

        def done(r):
            self.sens[r[0]] = r[1]; self.show_sens()
        self._start(fn, done, "Sensitivity study")

    def run_all_sens_bg(self):
        base = self.form_to_case()

        def fn(progress):
            return jsonable(SENS.all_studies(base, lambda k, n: progress("study point %d of %d" % (k, n))))

        def done(r):
            self.sens.update(r); self.show_sens(); self.show_models()
        self._start(fn, done, "All sensitivity studies")

    def show_models(self):
        M = self.sens.get("model")
        if M:
            self.figs["models"].draw(F.fig_model_bench, M)
            rows = []
            for p in M["points"]:
                ft = p.get("fixedT", {})
                rows.append([Text(SHORT_MODEL.get(p.get("x"), p["name"])), ft.get("beta"), ft.get("y_EtOH"), p.get("T_flash_C") if p["feasible"] else None,
                             p.get("Q_E101_kW") if p["feasible"] else None, Text(short_reason(p["reason"]) if not p["feasible"] else ft.get("state", ""))])
            self.model_table.fill(rows)
        V1 = self.saved.get("validation", {}).get("V1_cristino")
        if V1:
            self.val_model_table.fill([[Text(SHORT_MODEL.get(k, m["name"])), m["AARD_P_pct"], m["bias_P_pct"], m["AAD_y"], m["bias_y"], m["frac_y_within_U"]]
                                       for k, m in V1["models"].items()])

    # ------------------------------------------------------------------ verification
    def show_verification(self):
        hv = self.saved.get("hand_vs_software")
        p = os.path.join(ROOT, "verification", "verification_report.csv")
        rows = []
        if os.path.exists(p):
            import csv
            for r in csv.DictReader(open(p, encoding="utf-8")):
                rows.append([int(r["No."]), Text(r["Quantity"]), Text(r["Unit"]), float(r["Hand (6 s.f.)"]), float(r["Software"]),
                             float(r["Relative deviation"]), r["Status"]])
        elif hv:
            rows = [[k + 1, Text(r["name"]), Text(r["unit"]), r["hand"], r["software"], r["rel_dev"], r["status"]] for k, r in enumerate(hv)]
        self.hand_table.fill(rows)
        if rows:
            n = sum(r[6] == "PASS" for r in rows)
            self.hand_msg.set("%d of %d quantities agree within 1e-4 (relative)." % (n, len(rows)), "good" if n == len(rows) else "error")
        V = self.saved.get("validation")
        if V:
            self.figs["pxy"].draw(F.fig_pxy_validation, V["V1_cristino"], self.saved["pxy"])
            self.figs["parity"].draw(F.fig_parity, V["V1_cristino"])
            vr = []
            for key in ("V2_psat", "V3_thermo", "V4_energy", "V5_density"):
                for r in V[key].get("rows", []) + V[key].get("flash_rows", []):
                    name = r.get("check") or "%s Psat at %.0f K" % (r.get("component"), r.get("T"))
                    eng = r.get("engine", r.get("Psat_model")); ref = r.get("reference", r.get("Psat_ref"))
                    dev = r.get("dev_pct", r.get("rel_dev"))
                    st = r.get("status") or ("PASS" if (abs(dev) <= (1.0 if key == "V2_psat" else 0.02 if "beta" in name or name[:2] in ("x ", "y ") else 1e-6)) else "COMPARE")
                    vr.append([Text(key[:2]), Text(name), eng, ref, dev, st])
            self.val_table.fill(vr)

    def run_manual(self):
        out = []
        for script in ("verification/manual_calculation.py", "verification/manual_vs_software.py"):
            r = subprocess.run([sys.executable, os.path.join(ROOT, script)], capture_output=True, text=True, cwd=ROOT)
            out.append(r.stdout + r.stderr)
        self.log("\n".join(out)); self.show_verification()

    def run_tests(self):
        self.test_out.setPlainText("running...")
        QApplication.processEvents()
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", os.path.join(ROOT, "tests")], capture_output=True, text=True, cwd=ROOT)
        self.test_out.setPlainText(r.stdout + r.stderr)

    # ------------------------------------------------------------------ files
    def open_case(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open case", ROOT, "Case (*.json)")
        if p:
            self.case = json.load(open(p, encoding="utf-8")); self.load_case_to_form(self.case); self.run()

    def save_case(self):
        p, _ = QFileDialog.getSaveFileName(self, "Save case", os.path.join(ROOT, "my_case.json"), "Case (*.json)")
        if p:
            json.dump(self.form_to_case(), open(p, "w", encoding="utf-8"), indent=1); self.log("case saved to %s" % p)

    def export_results(self, folder=None):
        folder = folder or QFileDialog.getExistingDirectory(self, "Export results to folder", ROOT)
        if not folder or self.R is None:
            return
        R = dict(self.R)
        for k in ("txy", "pxy", "validation"):
            R[k] = self.saved.get(k)
        R["sensitivity"] = self.sens; R["hand_vs_software"] = self.saved.get("hand_vs_software")
        json.dump(R, open(os.path.join(folder, "results.json"), "w", encoding="utf-8"), indent=1)
        import csv
        rows = stream_rows(R)
        with open(os.path.join(folder, "stream_table.csv"), "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
        try:
            write_xlsx(R, os.path.join(folder, "results.xlsx"))
        except Exception as e:
            self.log("xlsx not written: %s" % e)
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
        QMessageBox.about(self, "About", "<b>%s</b> %s<br>CPS-22 NRTL–SRK high-pressure separation.<br>"
                                         "Hybrid γ–φ flash (NRTL liquid, SRK vapour, φ<sup>sat</sup> and Poynting), "
                                         "separator, heater, condenser and pump design, utilities, Class 5 cost.<br>"
                                         "Preliminary engineering design, not for construction." % (APP, GUI_VERSION))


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
