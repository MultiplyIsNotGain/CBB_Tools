"""Puts newly fetched CBB tools in place, then loads the ones in this folder. A tool you have installed on its own is left alone."""
import os
import nuke
import cbb_get

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
if nuke.GUI:                                           # not on a render farm, where many start at once
    cbb_get.settled = cbb_get.settle(HERE)

windows = {t["name"] for t in cbb_get.tools(HERE) if t.get("windows")}
apart = {os.path.basename(os.path.normpath(p)).lower() for p in nuke.pluginPath()}
cbb_get.apart = {f for t in cbb_get.tools(HERE) for f in [t["name"]] if f.lower() in apart}        # installed on its own
for tool, record in sorted(cbb_get.installed(HERE).items()):
    if tool in windows and os.name != "nt":
        continue
    for folder in record["folders"]:
        if folder.lower() not in apart and os.path.isdir(HERE + "/" + folder):
            nuke.pluginAddPath("./" + folder)
