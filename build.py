"""Makes release/CBB_Tools.zip from the latest public release of each tool."""
import io, os, sys, urllib.request, zipfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
with zipfile.ZipFile("release/CBB_Tools.zip", "w", zipfile.ZIP_DEFLATED) as out:
    for name in sorted(os.listdir("CBB_Tools")):
        out.write("CBB_Tools/" + name)
    for tool in ("CBB_Crucible", "CBB_LensChroma", "CBB_Mattes", "CBB_Buddy"):
        if len(sys.argv) > 1:
            data = open("%s/%s.zip" % (sys.argv[1], tool), "rb").read()
        else:
            data = urllib.request.urlopen("https://github.com/MultiplyIsNotGain/%s/releases/latest/download/%s.zip" % (tool, tool)).read()
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            files = [i for i in z.infolist() if not i.is_dir()]
            for i in files:
                out.writestr("CBB_Tools/" + i.filename, z.read(i))
            print(tool, len(files), "files")
print("%.1f MB" % (os.path.getsize("release/CBB_Tools.zip") / 1e6))
