"""Open the GUI without a display, solve the default case and save one screenshot per page (and per tab) to
docs/screenshots/. The sensitivity, validation and dynamics pages show the saved full study (results/results.json)."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from PySide6.QtWidgets import QApplication, QTabWidget  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
app = QApplication(sys.argv)
from gui.main_window import MainWindow, app_font  # noqa: E402
app.setFont(app_font())
w = MainWindow(); w.resize(1600, 1000); w.show(); QTest.qWait(800)
out = os.path.join(ROOT, "docs", "screenshots"); os.makedirs(out, exist_ok=True)
n = 0
for i in range(w.stack.count()):
    w.nav.setCurrentRow(i); QTest.qWait(700)
    tabs = w.stack.currentWidget().findChildren(QTabWidget)
    if tabs:
        for k in range(tabs[0].count()):
            tabs[0].setCurrentIndex(k); QTest.qWait(700)
            w.grab().save(os.path.join(out, "page%02d_tab%d.png" % (i + 1, k + 1))); n += 1
        tabs[0].setCurrentIndex(0)
    else:
        w.grab().save(os.path.join(out, "page%02d.png" % (i + 1))); n += 1
print("saved", n, "screenshots to", out)
