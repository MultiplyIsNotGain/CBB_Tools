"""The installer, against a pretend GitHub on this computer. python tests/test_get.py"""
import hashlib, http.server, io, json, os, shutil, sys, tempfile, threading, zipfile
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "CBB_Tools"))
import cbb_get as g
data, sent, how = {}, [0], {"drop": False, "code": 0}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if how["code"]: return self.send_error(how["code"])
        d = data.get(self.path)
        if d is None: return self.send_error(404)
        r = self.headers.get("Range"); a, b = (int(x) for x in r[6:].split("-")) if r else (0, len(d) - 1); p = d[a:b + 1]
        self.send_response(206 if r else 200); self.send_header("Content-Length", str(len(p))); self.end_headers()
        if how["drop"]: p = p[:len(p) // 2]
        sent[0] += len(p)
        try: self.wfile.write(p)
        except OSError: pass
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); web = "http://127.0.0.1:%d/" % s.server_address[1]
g.API, g.LIST = web + "api/%s/%s", web + "list"
def release(tool, tag, files, sha=None):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items(): z.writestr(k, v)
    b = b.getvalue(); data["/%s/%s" % (tool, tag)] = b
    data["/api/%s/%s" % (g.OWNER, tool)] = json.dumps(dict(tag_name=tag, assets=[dict(name=tool + ".zip", size=len(b), digest="sha256:" + (sha or hashlib.sha256(b).hexdigest()), browser_download_url=web + "%s/%s" % (tool, tag))])).encode()
    return len(b)
home = tempfile.mkdtemp().replace("\\", "/"); T = "CBB_Test"; big = os.urandom(6 << 20)
def put(p, t): os.makedirs(os.path.dirname(home + "/" + p), exist_ok=True); open(home + "/" + p, "w").write(t)
def has(p): return open(home + "/" + p).read() if os.path.isfile(home + "/" + p) else None
def get(): n = g.latest(T); sent[0] = 0; g.fetch(T, n, home=home); return sent[0]
def bad(say, **k):
    how.update(k)
    try: get(); assert 0, say
    except RuntimeError as e: assert say in str(e), str(e); print("  ", k or say, "->", e)
    how.update(drop=False, code=0); assert not g.waiting(home) and not os.path.isdir(home + "/_new/" + T)
v1 = {T + "/a.py": "one", T + "/set.py": "colour=1", T + "/both.py": "b1", T + "/gone.py": "x", T + "/big.bin": big, T + "/sub/c.py": "c", T + "_Extra/e.py": "e"}
whole = release(T, "v1", v1)
bad("dropped", drop=True); bad("too often", code=403); bad("error 500", code=500)
release(T, "v1", v1, sha="0" * 64); bad("wasn't the file")
for name in ("../evil.py", T + "/../../evil.py", "C:/evil.py", "Other/evil.py", T + "/a:b.py"): release(T, "v1", {name: "x"}); bad("unexpected place")
release(T, "v1", v1)
# a first install: nothing changes until settle
assert get() == whole and g.waiting(home) == {T: "v1"} and not os.path.isdir(home + "/" + T); assert g.settle(home) == ([T], []); assert has(T + "/a.py") == "one" and has(T + "_Extra/e.py") == "e" and g.installed(home)[T]["tag"] == "v1" and not os.path.isdir(home + "/_new") and not os.path.isdir(home + "/_old")
# an update: only what changed is fetched. Yours stays
put(T + "/set.py", "colour=MINE"); put(T + "/both.py", "MINE"); put(T + "/models/extra.onnx", "fetched"); put(T + "/__pycache__/a.pyc", "old")
v2 = dict(v1); v2[T + "/a.py"] = "two"; v2[T + "/both.py"] = "b2"; v2[T + "/new.py"] = "n"; del v2[T + "/gone.py"]; release(T, "v2", v2)
n = get(); assert n < 2 << 20, n; assert has(T + "/a.py") == "one"; assert g.settle(home) == ([T], [])
assert [has(T + "/" + x) for x in ("a.py", "set.py", "both.py", "new.py", "gone.py", "models/extra.onnx", "__pycache__/a.pyc", "sub/c.py")] == ["two", "colour=MINE", "b2", "n", None, "fetched", None, "c"]
kept = [f for f in g._walk(home + "/kept")]; assert len(kept) == 1 and open(kept[0]).read() == "MINE"; assert open(home + "/" + T + "/big.bin", "rb").read() == big; print("   update fetched %d of %d bytes" % (n, len(data["/%s/v2" % T])))
# in use by another Nuke: everything stays as it was, and it goes in later
v3 = dict(v2); v3[T + "/a.py"] = "three"; release(T, "v3", v3); get(); hold = open(home + "/" + T + "/sub/c.py"); r = g.settle(home)
if os.name == "nt": assert r == ([], [T]) and has(T + "/a.py") == "two" and has(T + "_Extra/e.py") == "e" and has(T + "/models/extra.onnx") == "fetched" and g.waiting(home) == {T: "v3"}, r
hold.close(); g.settle(home); assert has(T + "/a.py") == "three" and has(T + "/models/extra.onnx") == "fetched" and has(T + "/set.py") == "colour=MINE" and g.installed(home)[T]["tag"] == "v3"
# a file breaks after it was fetched: the old one goes back, with nothing of yours lost
v4 = dict(v3); v4[T + "/a.py"] = "four"; release(T, "v4", v4); get(); os.remove(home + "/_new/" + T + "/" + T + "/a.py"); os.remove(home + "/" + T + "/a.py")
assert g.settle(home) == ([], [T]); assert has(T + "/models/extra.onnx") == "fetched" and has(T + "/set.py") == "colour=MINE" and open(home + "/" + T + "/big.bin", "rb").read() == big and has(T + "/new.py") == "n" and g.installed(home)[T]["tag"] == "v3" and not g.waiting(home)
# stopped by hand, and two Nukes at once
get_n = g.latest(T)
try: g.fetch(T, get_n, stop=lambda: True, home=home); assert 0
except g.Stopped: assert not g.waiting(home)
get(); os.mkdir(home + "/_lock"); assert g.settle(home) == ([], [T]); os.rmdir(home + "/_lock"); assert g.settle(home) == ([T], []) and has(T + "/a.py") == "four"
# a copy put there by hand is kept whole
shutil.rmtree(home); put(T + "/a.py", "older"); get(); g.settle(home); assert has(T + "/a.py") == "four" and [open(f).read() for f in g._walk(home + "/kept")] == ["older"]
# the list: from GitHub, only CBB names, and the old one if it can't be reached
data["/list"] = json.dumps([{"name": "CBB_New"}, {"name": "../x"}, {"name": "Evil"}]).encode(); assert [t["name"] for t in g.newest_list(home)] == ["CBB_New"]; how["code"] = 500; assert [t["name"] for t in g.newest_list(home)] == ["CBB_New"]
shutil.rmtree(home); print("GET OK")
