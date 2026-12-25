"""Loads every CBB tool in this folder. A tool you already have installed on its own is left alone."""
import os
import nuke

HERE = os.path.dirname(os.path.abspath(__file__))
loaded = {os.path.basename(os.path.normpath(p)).lower() for p in nuke.pluginPath()}
for tool in ("CBB_Crucible", "CBB_LensChroma", "CBB_Mattes", "CBB_Mattes_Supervisor", "CBB_Buddy"):
    if tool.lower() not in loaded and os.path.isdir(os.path.join(HERE, tool)):
        nuke.pluginAddPath("./" + tool)
