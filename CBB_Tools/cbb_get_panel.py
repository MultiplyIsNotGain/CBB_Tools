"""The window that gets and updates the CBB tools."""
import os
import threading

from PySide6 import QtCore, QtWidgets

import cbb_get as g

window = None


def show():
    global window
    if window is None:
        top = [w for w in QtWidgets.QApplication.topLevelWidgets() if w.inherits("QMainWindow") and w.isVisible()]
        window = Window(top[0] if top else None)
    window.show()
    window.raise_()
    window.ask()


def size(n):
    return "%.1f GB" % (n / 1e9) if n >= 1e9 else "%d MB" % round(n / 1e6) if n >= 1e6 else "under 1 MB"


class Window(QtWidgets.QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Get or update CBB tools")
        self.rows, self.new, self.why, self.job, self.halt, self.text, self.done, self.of = [], {}, {}, None, False, "", 0, 1
        box = QtWidgets.QVBoxLayout(self)
        self.table = QtWidgets.QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Tool", "What it does", "You have", "Newest", "Size"])
        self.table.verticalHeader().hide()
        self.table.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.setFocusPolicy(QtCore.Qt.NoFocus)
        self.table.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        for i, w in ((0, 150), (2, 150), (3, 70), (4, 80)):
            self.table.setColumnWidth(i, w)
        self.table.itemChanged.connect(lambda _: self.look())
        box.addWidget(self.table)
        self.terms, self.said, self.bar = QtWidgets.QLabel(), QtWidgets.QLabel(), QtWidgets.QProgressBar()
        for w in (self.terms, self.said):
            w.setWordWrap(True)
            w.setOpenExternalLinks(True)
            box.addWidget(w)
        self.bar.setRange(0, 1000)
        self.bar.setTextVisible(False)
        box.addWidget(self.bar)
        line = QtWidgets.QHBoxLayout()
        self.get, self.stop, shut = QtWidgets.QPushButton("Get the ticked tools"), QtWidgets.QPushButton("Cancel"), QtWidgets.QPushButton("Close")
        self.get.clicked.connect(self.start)
        self.stop.clicked.connect(self.cancel)
        shut.clicked.connect(self.hide)
        line.addStretch(1)
        for b in (self.get, self.stop, shut):
            b.setAutoDefault(False)
            line.addWidget(b)
        box.addLayout(line)
        self.resize(820, 400)
        self.clock = QtCore.QTimer(self)
        self.clock.timeout.connect(self.look)
        self.clock.start(200)

    # ---- the work, beside Nuke

    def run(self, work):
        def go():
            try:
                work()
            except Exception as error:
                self.text = "Something went wrong: %s" % error
            self.job = None
            self.fresh = True
        self.halt, self.fresh = False, False
        self.job = threading.Thread(target=go, daemon=True)
        self.job.start()

    def ask(self):
        if self.job:
            return
        self.text = "Asking GitHub for the newest versions."
        self.fill()

        def work():
            self.rows, self.new, self.why = g.newest_list(), {}, {}
            for t in self.rows:
                try:
                    self.new[t["name"]] = g.latest(t["name"])
                except RuntimeError as error:
                    self.why[t["name"]] = str(error)
            self.text = self.summary()
        self.run(work)

    def summary(self):
        if self.why and not self.new:
            return "No versions to show: %s. You can also get each tool from <a style='color:#8ab4f8' href='https://couldbebetter.art'>couldbebetter.art</a>." % sorted(self.why.values())[0]
        ready = g.waiting()
        if ready:
            return "<b>Restart Nuke to finish.</b> Ready to go in place: %s." % ", ".join(sorted(ready))
        if getattr(g, "settled", ([], []))[1]:
            return "Another Nuke was open, so this isn't in place yet: %s. Close every Nuke, then start one." % ", ".join(g.settled[1])
        return "Tick what you want, then press Get the ticked tools." if any(self.state(t)[1] for t in self.rows) else "Everything you have is up to date."

    def state(self, t):
        """(what you have, whether there is something to get, whether it can be ticked)"""
        name, new = t["name"], self.new.get(t["name"])
        have, ready = g.installed().get(name, {}).get("tag"), g.waiting().get(name)
        if t.get("windows") and os.name != "nt":
            return "Windows only", False, False
        if name in getattr(g, "apart", ()):
            return "installed on its own", False, False
        if ready:
            return "%s after a restart" % ready, bool(new and new["tag"] != ready), bool(new and new["tag"] != ready)
        return have or "not yet", bool(new and new["tag"] != have), bool(new and new["tag"] != have)

    def start(self):
        want = [n for n in self.ticked() if n in self.new]
        if not want or self.job:
            return

        def work():
            bad = []
            for i, n in enumerate(want):
                self.done, self.of = 0, 1

                def tell(done, of, n=n, i=i):
                    self.done, self.of = done, max(of, 1)
                    self.text = "%sGetting %s, %s of %s. You can keep working." % ("%d of %d. " % (i + 1, len(want)) if len(want) > 1 else "", n, size(done), size(of))
                tell(0, self.new[n]["size"])
                try:
                    g.fetch(n, self.new[n], tell, lambda: self.halt)
                except g.Stopped:
                    bad.append("Cancelled")
                    break
                except RuntimeError as error:
                    bad.append("%s wasn't fetched: %s" % (n, error))
            self.text = "<br>".join([b + "." for b in bad] + ([self.summary()] if g.waiting() or not bad else []))
        self.run(work)

    def cancel(self):
        self.halt = True

    # ---- what shows

    def ticked(self):
        return [self.table.item(i, 0).text() for i in range(self.table.rowCount()) if self.table.item(i, 0).checkState() == QtCore.Qt.Checked]

    def fill(self):
        self.table.blockSignals(True)
        rows = self.rows or g.tools()
        self.table.setRowCount(len(rows))
        for i, t in enumerate(rows):
            new = self.new.get(t["name"])
            have, get, can = self.state(t)
            first = QtWidgets.QTableWidgetItem(t["name"])
            first.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsUserCheckable if can else QtCore.Qt.ItemIsEnabled)
            first.setCheckState(QtCore.Qt.Checked if get and can else QtCore.Qt.Unchecked)
            for j, item in enumerate([first] + [QtWidgets.QTableWidgetItem(x) for x in (t.get("what", ""), have, new["tag"] if new else "?" if self.why.get(t["name"]) else "", size(new["size"]) if new else "")]):
                item.setToolTip(self.why.get(t["name"], t.get("what", "")))
                self.table.setItem(i, j, item)
        self.table.blockSignals(False)

    def look(self):
        if getattr(self, "fresh", False):
            self.fresh = False
            self.fill()
        busy, want = bool(self.job), self.ticked()
        self.get.setEnabled(not busy and bool(want))
        self.stop.setEnabled(busy and not self.halt)
        self.table.setEnabled(not busy)
        self.bar.setValue(int(1000 * min(1, self.done / self.of)) if busy else 0)
        links = [(t["name"], t["terms"]) for t in (self.rows or g.tools()) if t.get("terms") and t["name"] in want]
        self.terms.setVisible(bool(links))
        self.terms.setText(" ".join("%s brings AI models with their own terms. <a style='color:#8ab4f8' href='%s'>Read them first</a>." % x for x in links))
        if self.said.text() != self.text:
            self.said.setText(self.text)
