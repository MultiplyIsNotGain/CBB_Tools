"""Makes release/CBB_Tools.zip: only the installer. It gets the tools from their own releases, so this only changes when the installer does."""
import os, zipfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("release", exist_ok=True)
with zipfile.ZipFile("release/CBB_Tools.zip", "w", zipfile.ZIP_DEFLATED) as out:
    for name in ("CBB.png", "LICENSE", "README.txt", "cbb_get.py", "cbb_get_panel.py", "init.py", "menu.py", "tools.json"):
        out.write("CBB_Tools/" + name)
print("%.0f KB" % (os.path.getsize("release/CBB_Tools.zip") / 1e3))
