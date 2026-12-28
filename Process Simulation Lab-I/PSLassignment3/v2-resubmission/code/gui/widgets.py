"""Layout-safe building blocks for the ENERGY-008 Green Methanol GUI.

Every widget here is designed so that text can never overlap or be cut off:
  * nothing has a fixed pixel height or width that text must fit into (sizes come from font metrics),
  * long text either wraps (word-wrapped labels, wrapped table cells) or is elided with a tooltip,
  * grids reflow to fewer columns when the window is narrow (ResponsiveGrid, FlowLayout),
  * pages sit in scroll areas, so a small window scrolls instead of squeezing widgets together,
  * matplotlib figures are re-fitted to the size of their canvas (see gui/figure_fit.py).
"""
from PySide6.QtCore import Qt, QRect, QSize, QPoint, QTimer, Signal
from PySide6.QtGui import QColor, QFontMetrics, QPainter
from PySide6.QtWidgets import (QWidget, QLabel, QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QLayout, QSizePolicy,
                               QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QSplitter,
                               QStyle, QStyleOptionHeader, QStyledItemDelegate, QStyleOptionViewItem)

# ----------------------------------------------------------------------------------------------- text
_SUB = dict(zip("0123456789aehiklmnoprstuvx+-", "₀₁₂₃₄₅₆₇₈₉ₐₑₕᵢₖₗₘₙₒₚᵣₛₜᵤᵥₓ₊₋"))
_SUP = dict(zip("0123456789-−+γ", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁻⁺ᵞ"))


def pretty(s):
    """Turn the report markup x_{ab} / x^{3} into Unicode sub/superscripts for on-screen text."""
    s = str(s)
    out, i = "", 0
    while i < len(s):
        if s[i] in "_^" and s[i + 1:i + 2] == "{":
            j = s.index("}", i)
            body = s[i + 2:j]; table = _SUB if s[i] == "_" else _SUP
            out += "".join(table[c] for c in body) if all(c in table for c in body) else ("_" if s[i] == "_" else "^") + body
            i = j + 1
        else:
            out += s[i]; i += 1
    return out


def fmt(v):
    """Number formatting for tables and cards (unchanged from v1.0 so displayed values are identical)."""
    if v is None or v == "":
        return "-"
    if isinstance(v, str):
        try:
            v = float(v)
        except ValueError:
            return pretty(v)
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, int):
        return str(v)
    if v != v:
        return "-"
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 1e5: return "{:,.0f}".format(v).replace(",", " ")
    if a >= 100: return "%.3f" % v
    if a >= 1: return "%.5f" % v
    if a >= 1e-3: return "%.6f" % v
    return "%.4e" % v


class Text(str):
    """Marks a table value as text: it is shown as written and never re-formatted as a number."""


# ----------------------------------------------------------------------------------------------- labels
class ElidedLabel(QLabel):
    """Single-line label that elides with '…' when narrow and shows the full text as a tooltip."""
    def __init__(self, text="", parent=None, mode=Qt.ElideRight):
        super().__init__(parent); self._full = ""; self._mode = mode
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred); self.setMinimumWidth(40)
        self.setText(text)

    def setText(self, text):
        self._full = str(text); self.setToolTip(self._full); self._elide()

    def fullText(self):
        return self._full

    def _elide(self):
        super().setText(self.fontMetrics().elidedText(self._full, self._mode, max(self.width(), 10)))

    def resizeEvent(self, e):
        super().resizeEvent(e); self._elide()

    def minimumSizeHint(self):
        return QSize(40, self.fontMetrics().height())

    def sizeHint(self):
        return QSize(self.fontMetrics().horizontalAdvance(self._full) + 4, self.fontMetrics().height())


def wrap_label(text="", object_name=None, selectable=False):
    lab = QLabel(text); lab.setWordWrap(True)
    lab.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
    if object_name:
        lab.setObjectName(object_name)
    if selectable:
        lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return lab


class Banner(QFrame):
    """Coloured message strip (good / warning / error / info). The text wraps; it never clips."""
    KINDS = {"good": "BannerGood", "warn": "BannerWarn", "error": "BannerError", "info": "BannerInfo"}

    def __init__(self, text="", kind="info"):
        super().__init__(); lay = QHBoxLayout(self); lay.setContentsMargins(12, 8, 12, 8); lay.setSpacing(8)
        self.icon = QLabel(); self.icon.setAlignment(Qt.AlignTop); self.icon.setObjectName("BannerIcon")
        self.label = wrap_label(text); self.label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.icon, 0, Qt.AlignTop); lay.addWidget(self.label, 1)
        self.set(text, kind)

    def set(self, text, kind="info"):
        self.setObjectName(self.KINDS.get(kind, "BannerInfo"))
        self.icon.setText({"good": "✔", "warn": "⚠", "error": "✖", "info": "ℹ"}.get(kind, "ℹ"))
        self.label.setText(text); self.setVisible(bool(text))
        for w in (self, self.icon, self.label):
            w.style().unpolish(w); w.style().polish(w)


# ----------------------------------------------------------------------------------------------- containers
class Section(QFrame):
    """White card with a heading inside the frame (replaces QGroupBox, whose title can overlap content
    when fonts are scaled). body is a QVBoxLayout unless a layout is given."""
    def __init__(self, title, subtitle=None, layout=None):
        super().__init__(); self.setObjectName("Section")
        outer = QVBoxLayout(self); outer.setContentsMargins(12, 12, 12, 14); outer.setSpacing(8)
        self.title = QLabel(title); self.title.setObjectName("SectionTitle"); self.title.setWordWrap(True)
        outer.addWidget(self.title)
        if subtitle:
            outer.addWidget(wrap_label(subtitle, "SectionSub"))
        self.body = layout if layout is not None else QVBoxLayout()
        self.body.setContentsMargins(0, 0, 0, 0)
        outer.addLayout(self.body, 1)


class StatCard(QFrame):
    """KPI card: label (wraps), value (elides only if absurdly narrow), unit."""
    def __init__(self, label, unit):
        super().__init__(); self.setObjectName("Card")
        sp = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum); sp.setHeightForWidth(True); self.setSizePolicy(sp)
        lay = QVBoxLayout(self); lay.setContentsMargins(14, 10, 14, 10); lay.setSpacing(2)
        self.l = wrap_label(label, "CardLabel")
        self.v = QLabel("-"); self.v.setObjectName("CardValue")
        self.u = QLabel(unit); self.u.setObjectName("CardUnit")
        lay.addWidget(self.l); lay.addWidget(self.v); lay.addWidget(self.u)

    def set(self, v, d=None):
        try:
            self.v.setText(("%.*f" % (d, v)) if d is not None else fmt(v))
        except (TypeError, ValueError):
            self.v.setText(fmt(v))


class ResponsiveGrid(QWidget):
    """Lays its items out in as many equal columns as fit (each at least min_col_width wide), so cards and
    input groups reflow to 3, 2 or 1 column on narrow windows instead of being squeezed."""
    def __init__(self, min_col_width=240, max_cols=4, spacing=12):
        super().__init__(); self._items = []; self._minw = min_col_width; self._maxc = max_cols; self._cols = 0
        self.grid = QGridLayout(self); self.grid.setContentsMargins(0, 0, 0, 0); self.grid.setSpacing(spacing)
        sp = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum); sp.setHeightForWidth(True); self.setSizePolicy(sp)

    def addWidget(self, w):
        self._items.append(w); self._cols = 0; self._relayout(self.width() or 1200)

    def _ncols(self, width):
        sp = self.grid.horizontalSpacing()
        n = max(1, min(self._maxc, len(self._items) or 1, int((width + sp) // (self._minw + sp))))
        return n

    def _relayout(self, width):
        n = self._ncols(width)
        if n == self._cols:
            return
        self._cols = n
        for w in self._items:
            self.grid.removeWidget(w)
        for c in range(8):
            self.grid.setColumnStretch(c, 0)
        for i, w in enumerate(self._items):
            self.grid.addWidget(w, i // n, i % n)
        for c in range(n):
            self.grid.setColumnStretch(c, 1)
        self.grid.invalidate(); self.updateGeometry()

    def resizeEvent(self, e):
        super().resizeEvent(e); self._relayout(e.size().width())
        need = self.heightForWidth(e.size().width())        # pin the height the current width needs, so the
        if need != self.minimumHeight():                    # parent can never squeeze rows onto each other
            self.setMinimumHeight(need)

    # height for a given width = sum over rows of the tallest item, with the column count for that width
    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        if not self._items:
            return 0
        n = self._ncols(width); sp = self.grid.spacing()
        colw = max(1, int((width - sp * (n - 1)) / n)); h = 0
        for r in range(0, len(self._items), n):
            row_h = 0
            for w in self._items[r:r + n]:
                hh = w.heightForWidth(colw) if w.hasHeightForWidth() else -1
                row_h = max(row_h, hh if hh > 0 else w.sizeHint().height(), w.minimumSizeHint().height(), w.minimumHeight())
            h += row_h + (sp if r else 0)
        return h

    def sizeHint(self):
        w = max(self.width(), self._minw)
        return QSize(w, self.heightForWidth(w))

    def minimumSizeHint(self):
        return QSize(self._minw, self.minimumHeight() or self.heightForWidth(max(self.width(), self._minw)))


class FlowLayout(QLayout):
    """Left-to-right layout that wraps onto a new line when the row is full (button bars, tool rows)."""
    def __init__(self, parent=None, spacing=8):
        super().__init__(parent); self._items = []; self.setSpacing(spacing); self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, i):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientations(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self._do(QRect(0, 0, w, 0), True)

    def setGeometry(self, r):
        super().setGeometry(r); self._do(r, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        s = QSize()
        for it in self._items:
            s = s.expandedTo(it.minimumSize())
        m = self.contentsMargins()
        return s + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _do(self, rect, test):
        m = self.contentsMargins(); r = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x, y, line_h, sp = r.x(), r.y(), 0, self.spacing()
        for it in self._items:
            if it.widget() is not None and it.widget().isHidden():
                continue
            hint = it.sizeHint()
            if it.widget() is not None and it.widget().property("flowFill"):
                hint = QSize(max(hint.width(), min(r.width(), 420)), hint.height())
            nx = x + hint.width() + sp
            if nx - sp > r.right() + 1 and line_h > 0:
                x = r.x(); y = y + line_h + sp; nx = x + hint.width() + sp; line_h = 0
            if not test:
                it.setGeometry(QRect(QPoint(x, y), QSize(min(hint.width(), r.width()), hint.height())))
            x = nx; line_h = max(line_h, hint.height())
        return y + line_h - rect.y() + m.bottom()


def flow_row(*widgets, spacing=8):
    host = QWidget(); fl = FlowLayout(host, spacing)
    for w in widgets:
        fl.addWidget(w)
    host.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
    return host


def scroll_page(content):
    """Wrap a page in a vertical scroll area (horizontal scrolling only if the page truly cannot shrink)."""
    s = QScrollArea(); s.setWidgetResizable(True); s.setFrameShape(QFrame.NoFrame); s.setWidget(content)
    s.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded); s.setObjectName("PageScroll")
    return s


def page(title, sub):
    """Page scaffold: title and wrapping subtitle; returns (content widget, layout)."""
    w = QWidget(); w.setObjectName("Page"); lay = QVBoxLayout(w); lay.setContentsMargins(20, 18, 20, 18); lay.setSpacing(12)
    a = QLabel(title); a.setObjectName("PageTitle"); a.setWordWrap(True)
    lay.addWidget(a); lay.addWidget(wrap_label(sub, "PageSub"))
    return w, lay


def splitter(orientation, *widgets, stretch=None, sizes=None):
    s = QSplitter(orientation); s.setChildrenCollapsible(False); s.setHandleWidth(10)
    for w in widgets:
        s.addWidget(w)
    for i, k in enumerate(stretch or []):
        s.setStretchFactor(i, k)
    if sizes:
        s.setSizes(sizes)
    return s


class AdaptiveSplitter(QSplitter):
    """Side by side when the page is wide, stacked when it is narrow (e.g. plot | table)."""
    def __init__(self, *widgets, breakpoint=1050, stretch=(3, 2)):
        super().__init__(Qt.Horizontal); self.setChildrenCollapsible(False); self.setHandleWidth(10)
        self._bp = breakpoint; self._stretch = stretch
        for w in widgets:
            self.addWidget(w)
        for i, k in enumerate(stretch):
            self.setStretchFactor(i, k)

    def _need(self):
        return sum(max(self.widget(i).minimumSizeHint().width(), self.widget(i).minimumWidth()) for i in range(self.count())) \
            + self.handleWidth() * (self.count() - 1) + 8

    def resizeEvent(self, e):
        want = Qt.Horizontal if e.size().width() >= max(self._bp, self._need()) else Qt.Vertical
        if want != self.orientation():
            self.setOrientation(want)
            tot = e.size().width() if want == Qt.Horizontal else e.size().height()
            s = sum(self._stretch); self.setSizes([int(tot * k / s) for k in self._stretch])
        super().resizeEvent(e)


# ----------------------------------------------------------------------------------------------- tables
STATUS_COLOURS = {"PASS": "#E3F2E4", "FAIL": "#FBE0E0", "COMPARE": "#FFF1DC", "NOT IMPLEMENTED": "#FFF1DC"}
STATUS_TEXT = {"PASS": "#1B5E20", "FAIL": "#A00000", "COMPARE": "#8A4B00", "NOT IMPLEMENTED": "#8A4B00"}


class TableWrapDelegate(QStyledItemDelegate):
    """Wraps cell text to the column width and reports the wrapped height, so resizeRowsToContents() makes
    each row exactly tall enough (no '...' and no clipped second line)."""
    PAD_W, PAD_H = 16, 10

    def __init__(self, view):
        super().__init__(view); self.view = view

    def sizeHint(self, option, index):
        opt = QStyleOptionViewItem(option); self.initStyleOption(opt, index)
        fm = QFontMetrics(opt.font); w = max(self.view.columnWidth(index.column()) - self.PAD_W - 6, 20)
        r = fm.boundingRect(QRect(0, 0, w, 100000), int(Qt.TextWordWrap), opt.text or "")
        return QSize(fm.horizontalAdvance(opt.text or "") + self.PAD_W, max(r.height(), fm.height()) + self.PAD_H)

    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option); self.initStyleOption(opt, index)
        opt.features |= QStyleOptionViewItem.WrapText; opt.textElideMode = Qt.ElideNone
        opt.rect = opt.rect.adjusted(4, 0, -4, 0)
        st = opt.widget.style() if opt.widget else None
        if st is not None:
            # background first over the full cell, then the text inside the padded rect
            full = QStyleOptionViewItem(opt); full.rect = option.rect; full.text = ""
            st.drawControl(QStyle.CE_ItemViewItem, full, painter, opt.widget)
            opt.backgroundBrush = Qt.NoBrush; opt.state &= ~QStyle.State_Selected
            st.drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)
        else:
            super().paint(painter, opt, index)


class DataTable(QTableWidget):
    """Read-only table that sizes its columns from the content, wraps long text columns, never clips a
    header, and scrolls horizontally rather than squeezing columns.

    columns: list of (header, kind) with kind in
        'text'   - left aligned, may wrap; shares the free width
        'wide'   - like text but gets twice the share (notes, descriptions)
        'num'    - right aligned, sized to content
        'short'  - centred, sized to content (units, criteria)
        'status' - centred, bold, coloured PASS/FAIL/COMPARE
    """
    TEXT_MIN = 110

    def __init__(self, columns, min_rows=3):
        super().__init__(0, len(columns))
        self.kinds = [k for _, k in columns]
        self.setHorizontalHeaderLabels([h for h, _ in columns])
        self.setAlternatingRowColors(True); self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers); self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setWordWrap(True); self.setTextElideMode(Qt.ElideNone); self.setItemDelegate(TableWrapDelegate(self))
        self.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel); self.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        hh = self.horizontalHeader(); hh.setSectionResizeMode(QHeaderView.Interactive); hh.setStretchLastSection(False)
        hh.setDefaultAlignment(Qt.AlignCenter); hh.setHighlightSections(False)
        hh.sectionResized.connect(self._on_user_resize)
        self._min_rows = min_rows; self._fitting = False; self._user_sized = set()
        self._fit_timer = QTimer(self); self._fit_timer.setSingleShot(True); self._fit_timer.timeout.connect(self.fit)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    # -- data
    def fill(self, rows, color_col=None):
        self.setUpdatesEnabled(False)
        self.setRowCount(0); self.setRowCount(len(rows))
        for i, r in enumerate(rows):
            for j, v in enumerate(r):
                kind = self.kinds[j] if j < len(self.kinds) else "text"
                txt = pretty(v) if isinstance(v, Text) or (kind in ("text", "wide") and isinstance(v, str)) else fmt(v)
                it = QTableWidgetItem(txt); it.setToolTip(txt if len(txt) > 12 else "")
                if kind == "num":
                    it.setTextAlignment(Qt.AlignVCenter | Qt.AlignRight)
                elif kind in ("short", "status"):
                    it.setTextAlignment(Qt.AlignCenter)
                else:
                    it.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if (color_col is not None and j == color_col) or kind == "status":
                    c = STATUS_COLOURS.get(str(v))
                    if c:
                        it.setBackground(QColor(c)); it.setForeground(QColor(STATUS_TEXT[str(v)]))
                        f = it.font(); f.setBold(True); it.setFont(f)
                self.setItem(i, j, it)
        self.setUpdatesEnabled(True)
        self._user_sized.clear(); self.fit(); self.updateGeometry()

    # -- geometry
    def _content_width(self, j):
        fm = self.fontMetrics(); w = 0
        for i in range(self.rowCount()):
            it = self.item(i, j)
            if it is not None and it.text():
                f = it.font(); m = QFontMetrics(f) if f != self.font() else fm
                w = max(w, max(m.horizontalAdvance(s) for s in it.text().split("\n")))
        return w + 22

    def _header_width(self, j):
        it = self.horizontalHeaderItem(j); txt = it.text() if it else ""
        fm = self.horizontalHeader().fontMetrics()
        return max(fm.horizontalAdvance(x) for x in txt.split("\n")) + 26

    def _longest_word(self, j):
        fm = self.fontMetrics(); w = 0
        for i in range(self.rowCount()):
            it = self.item(i, j)
            if it is not None:
                for word in it.text().split():
                    w = max(w, fm.horizontalAdvance(word))
        return w + 26

    def _on_user_resize(self, j, old, new):
        if not self._fitting:
            self._user_sized.add(j); self._fit_timer.start(60)

    def fit(self):
        """Fixed-size columns get their content width; text columns share what is left (at least
        TEXT_MIN and their longest word); if that does not fit the table scrolls sideways."""
        if self._fitting:
            return
        self._fitting = True
        try:
            avail = self.viewport().width() or self.width()
            n = self.columnCount(); widths = [0] * n; flex = []
            for j in range(n):
                base = max(self._header_width(j) if self.kinds[j] not in ("text", "wide") else 0, 0)
                if j in self._user_sized:
                    widths[j] = max(self.columnWidth(j), self._header_width(j)); continue
                if self.kinds[j] in ("text", "wide"):
                    flex.append(j)
                    widths[j] = max(self._header_width(j), self._longest_word(j), min(self.TEXT_MIN, self._content_width(j)))
                else:
                    widths[j] = max(base, self._content_width(j))
            free = avail - sum(widths)
            if flex and free > 0:
                want = {j: max(self._content_width(j) - widths[j], 0) for j in flex}
                weight = {j: (2 if self.kinds[j] == "wide" else 1) for j in flex}
                # give each text column what it wants (up to its share), then hand out the rest
                remaining = free; open_cols = [j for j in flex if want[j] > 0]
                while remaining > 1 and open_cols:
                    tot_w = sum(weight[j] for j in open_cols); used = 0; nxt = []
                    for j in open_cols:
                        give = min(want[j], remaining * weight[j] / tot_w)
                        widths[j] += give; want[j] -= give; used += give
                        if want[j] > 0.5:
                            nxt.append(j)
                    remaining -= used; open_cols = nxt
                    if used < 0.5:
                        break
                if remaining > 4:                       # everything fits: share the rest evenly (4 px kept for rounding)
                    extra = (remaining - 4) / n
                    widths = [w + extra for w in widths]
            elif not flex and free > 4:
                extra = (free - 4) / max(n, 1)
                widths = [w + extra for w in widths]
            for j, w in enumerate(widths):
                self.setColumnWidth(j, int(w))      # int() rounds down, never past the viewport
            self.resizeRowsToContents()
            hh = self.horizontalHeader()
            hh.setMinimumHeight(0)
            self.updateGeometries()
        finally:
            self._fitting = False

    def min_columns_width(self):
        tot = 0
        for j in range(self.columnCount()):
            if self.kinds[j] in ("text", "wide"):
                tot += max(self._header_width(j), self._longest_word(j), min(self.TEXT_MIN, self._content_width(j)))
            else:
                tot += max(self._header_width(j), self._content_width(j))
        vs = 0 if self.verticalScrollBarPolicy() == Qt.ScrollBarAlwaysOff else self.verticalScrollBar().sizeHint().width()
        return tot + 2 * self.frameWidth() + 8 + vs        # 8 px slack: column widths are rounded to whole pixels at 150-200 %

    def resizeEvent(self, e):
        super().resizeEvent(e); self._fit_timer.start(30)

    def showEvent(self, e):
        super().showEvent(e); self._fit_timer.start(0)

    def minimumSizeHint(self):
        hh = self.horizontalHeader().sizeHint().height()
        rh = self.verticalHeader().defaultSectionSize()
        return QSize(self.min_columns_width() if self.rowCount() else 260, hh + rh * min(self._min_rows, max(self.rowCount(), 1)) + 2 * self.frameWidth() + 4)

    def sizeHint(self):
        hh = self.horizontalHeader().sizeHint().height()
        h = hh + sum(self.rowHeight(i) for i in range(self.rowCount())) + 2 * self.frameWidth() + 4
        return QSize(600, max(h, self.minimumSizeHint().height()))


class AutoHeightTable(DataTable):
    """DataTable that is exactly as tall as its rows (no inner scroll bar); for short tables on scroll pages."""
    def __init__(self, columns):
        super().__init__(columns, min_rows=1)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def fit(self):
        super().fit()
        hs = self.horizontalScrollBar()
        if 0 < hs.maximum() <= 24:                       # rounding at high display scales: widen instead of scrolling
            self.setMinimumWidth(self.minimumWidth() + hs.maximum() + 2); self.updateGeometry()
        extra = hs.sizeHint().height() if hs.isVisible() or hs.maximum() > 0 else 0
        h = self.horizontalHeader().height() + sum(self.rowHeight(i) for i in range(self.rowCount())) + 2 * self.frameWidth() + 2 + extra
        if self.height() != h:
            self.setFixedHeight(h)
            QTimer.singleShot(0, self._relayout)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if e.size().width() != e.oldSize().width():
            self.fit()                       # at once, not after the timer: no stale column widths under load

    def _relayout(self):
        """Re-activate the layouts above this table at once, so a section never shows a stale height
        after the rows re-wrap (seen while the window shrinks)."""
        p = self.parentWidget()
        while p is not None:
            if p.layout() is not None:
                p.layout().invalidate(); p.layout().activate()
            p = p.parentWidget()

    def fill(self, rows, color_col=None):
        super().fill(rows, color_col)
        self.setMinimumWidth(self.min_columns_width()); self.updateGeometry()

    def minimumSizeHint(self):
        return QSize(self.minimumWidth() or 260, self.height())


# ----------------------------------------------------------------------------------------------- trees


class WrapDelegate(QStyledItemDelegate):
    """Item delegate that wraps text to the column width and reports the wrapped height, so tree rows grow
    instead of eliding long sources and notes (QTreeView's own word wrap does not resize rows)."""
    PAD_W, PAD_H = 14, 8

    def __init__(self, view):
        super().__init__(view); self.view = view

    def _text_width(self, index):
        w = self.view.header().sectionSize(index.column()) - self.PAD_W
        if index.column() == 0:
            depth, p = 0, index.parent()
            while p.isValid():
                depth += 1; p = p.parent()
            w -= self.view.indentation() * (depth + (1 if self.view.rootIsDecorated() else 0))
        return max(w, 30)

    def sizeHint(self, option, index):
        opt = QStyleOptionViewItem(option); self.initStyleOption(opt, index)
        fm = QFontMetrics(opt.font)
        r = fm.boundingRect(QRect(0, 0, self._text_width(index), 100000), int(Qt.TextWordWrap | Qt.AlignLeft), opt.text or "")
        return QSize(self._text_width(index), max(r.height(), fm.height()) + self.PAD_H)

    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option); self.initStyleOption(opt, index)
        opt.features |= QStyleOptionViewItem.WrapText; opt.textElideMode = Qt.ElideNone
        opt.displayAlignment = Qt.AlignLeft | Qt.AlignVCenter
        style = opt.widget.style() if opt.widget else None
        if style is not None:
            style.drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)
        else:
            super().paint(painter, opt, index)


def fit_combo(cb, extra=46):
    """Give a combo box a minimum width that shows its longest item in full (QSS padding included)."""
    fm = cb.fontMetrics()
    w = max([fm.horizontalAdvance(cb.itemText(i)) for i in range(cb.count())] or [40]) + extra
    cb.setMinimumWidth(w)
    cb.view().setMinimumWidth(w)
    return cb
