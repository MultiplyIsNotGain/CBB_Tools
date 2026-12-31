import nuke
import cbb_get

nuke.menu("Nodes").addMenu("CBB", icon="CBB.png").addCommand("Get or update CBB tools", "import cbb_get_panel; cbb_get_panel.show()")
if not cbb_get.installed() and not cbb_get.waiting() and not cbb_get.apart:           # the first time: nothing is here yet
    from PySide6 import QtCore
    QtCore.QTimer.singleShot(1500, lambda: __import__("cbb_get_panel").show())
