"""Gets the CBB tools from their own pages on GitHub, and keeps them up to date. No Nuke in here.

Nothing is changed while Nuke runs. What was fetched waits in _new, and is put in place the next time Nuke starts, before the tools load."""
import hashlib
import http.client
import io
import json
import os
import re
import shutil
import ssl
import time
import urllib.error
import urllib.request
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OWNER = "MultiplyIsNotGain"
LIST = "https://raw.githubusercontent.com/%s/CBB_Tools/main/CBB_Tools/tools.json" % OWNER
API = "https://api.github.com/repos/%s/%s/releases/latest"
PAGE = "https://github.com/%s/%s/releases/latest"
NAME = re.compile(r"CBB_\w+\Z")                        # nothing else can be asked for


class Stopped(Exception):
    pass


# ---- what is here

def _read(path, otherwise):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return otherwise


def _write(path, what):
    with open(path + ".part", "w", encoding="utf-8") as f:
        json.dump(what, f)
    os.replace(path + ".part", path)


def installed(home=HERE):
    """{tool: {"tag", "folders", "files": {path: [size, crc]}}}"""
    return _read(home + "/installed.json", {})


def waiting(home=HERE):
    """{tool: tag} of what is fetched and goes in place when Nuke starts next."""
    out = {}
    for t in os.listdir(home + "/_new") if os.path.isdir(home + "/_new") else []:
        r = _read("%s/_new/%s/record.json" % (home, t), None)
        if r:
            out[t] = r["tag"]
    return out


def tools(home=HERE):
    return [t for t in _read(home + "/tools.json", []) if NAME.match(t.get("name", ""))]


# ---- asking GitHub

def _open(url, start=None, end=None, wait=30):
    """https only, also where it is sent on to."""
    class Only(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, new):
            if url.startswith("https:") and not new.lower().startswith("https:"):
                raise urllib.error.URLError("sent to an address that isn't secure")
            return super().redirect_request(req, fp, code, msg, headers, new)
    safe = ssl.create_default_context()
    try:                                               # Nuke's own list of who to trust, for Mac and Linux
        import certifi
        safe.load_verify_locations(certifi.where())
    except (ImportError, OSError, ssl.SSLError):
        pass
    ask = urllib.request.Request(url, headers={"User-Agent": "CBB-Tools", **({"Range": "bytes=%d-%d" % (start, end)} if start is not None else {})})
    try:
        return urllib.request.build_opener(Only, urllib.request.HTTPSHandler(context=safe)).open(ask, timeout=wait)
    except urllib.error.HTTPError as error:
        raise RuntimeError("GitHub is being asked too often from your network. Try again in an hour" if error.code in (403, 429) else "GitHub answered with error %d" % error.code)
    except (OSError, ValueError, http.client.HTTPException):
        raise RuntimeError("couldn't reach GitHub")


def newest_list(home=HERE):
    """The list of tools as it is now, so new ones show up. The one that came with this if that fails."""
    try:
        with _open(LIST, wait=10) as r:
            got = [t for t in json.loads(_all(r).decode("utf-8")) if NAME.match(t["name"])]
        if got:
            _write(home + "/tools.json", got)
    except (RuntimeError, OSError, ValueError, KeyError, TypeError):
        pass
    return tools(home)


def latest(tool):
    """{"tag", "url", "size", "sha"} of the newest release."""
    if not NAME.match(tool):
        raise RuntimeError("that isn't a CBB tool")
    with _open(API % (OWNER, tool)) as r:
        d = json.loads(_all(r).decode("utf-8"))
    for a in d.get("assets", []):
        if a["name"] == tool + ".zip":
            return dict(tag=d["tag_name"], url=a["browser_download_url"], size=a["size"], sha=(a.get("digest") or "").replace("sha256:", ""))
    raise RuntimeError("its download isn't there")


# ---- fetching

class Far(io.RawIOBase):
    """A zip on GitHub that is read a piece at a time, so only the files that changed need fetching."""
    PIECE = 1 << 20

    def __init__(self, url, size, heard):
        self.url, self.size, self.heard, self.at, self.start, self.held = url, size, heard, 0, 0, b""

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, to, whence=0):
        self.at = to + (0, self.at, self.size)[whence]
        return self.at

    def read(self, n=-1):
        n = self.size - self.at if n is None or n < 0 else min(n, self.size - self.at)
        out = []
        while n > 0:
            i = self.at - self.start
            if not 0 <= i < len(self.held):
                self.start, end = self.at, min(self.size, self.at + max(self.PIECE, min(n, 8 * self.PIECE))) - 1
                with _open(self.url, self.start, end) as r:
                    if r.status != 206:
                        raise RuntimeError("GitHub didn't send the part that was asked for")
                    self.held, i = _all(r, end - self.start + 1), 0
                self.heard(len(self.held))
            some = self.held[i:i + n]
            out.append(some)
            self.at += len(some)
            n -= len(some)
        return b"".join(out)


def _all(r, n=None):
    try:
        got = r.read(n)
    except (OSError, http.client.HTTPException):
        got = None
    if got is None or (n is not None and len(got) != n):
        raise RuntimeError("the connection dropped")
    return got


def _crc(path):
    c = 0
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 22)
            if not b:
                return c
            c = zlib.crc32(b, c)


def _safe(name):
    """A path that stays inside its own CBB folder."""
    parts = name.split("/")
    return bool(NAME.match(parts[0])) and len(parts) > 1 and not any(p in ("", ".", "..") or ":" in p or "\\" in p for p in parts)


def fetch(tool, new, tell=lambda done, of: None, stop=lambda: False, home=HERE):
    """Gets a release ready in _new. Files that are here already and haven't changed aren't fetched again."""
    here, room = "%s/_new/%s" % (home, tool), None
    shutil.rmtree(here, ignore_errors=True)
    os.makedirs(here)
    try:
        old, heard = installed(home).get(tool, {}), [0]
        have = old.get("files", {})

        def hear(n):
            heard[0] += n
            tell(heard[0], total)
            if stop():
                raise Stopped()
        total = new["size"]
        if have:                                       # an update: see what is different
            z = zipfile.ZipFile(Far(new["url"], new["size"], hear))
            same = {i.filename for i in z.infolist() if have.get(i.filename) == [i.file_size, i.CRC] and os.path.isfile(home + "/" + i.filename)}
            total = sum(i.compress_size for i in z.infolist() if i.filename not in same)
            if total > new["size"] * 0.6:              # nearly all of it: quicker in one go
                have, z = {}, None
            else:
                total += heard[0]
        if not have:
            total, heard[0], same = new["size"], 0, set()
            if shutil.disk_usage(home).free < new["size"] * 2.4:
                raise RuntimeError("it needs about %.1f GB of free space on this disk" % (new["size"] * 2.4 / 1e9))
            sha = hashlib.sha256()
            with _open(new["url"]) as r, open(here + "/all.zip", "wb") as f:
                left = new["size"]
                while left:
                    b = _all(r, min(left, 1 << 20))
                    f.write(b)
                    sha.update(b)
                    left -= len(b)
                    hear(len(b))
            if new["sha"] and sha.hexdigest() != new["sha"]:
                raise RuntimeError("what arrived wasn't the file GitHub lists, so it was thrown away")
            z = zipfile.ZipFile(here + "/all.zip")
        files = {}
        with z:
            for i in z.infolist():
                if i.is_dir():
                    continue
                if not _safe(i.filename):
                    raise RuntimeError("its download has a file in an unexpected place")
                files[i.filename] = [i.file_size, i.CRC]
                if i.filename in same:
                    continue
                to = here + "/" + i.filename
                os.makedirs(os.path.dirname(to), exist_ok=True)
                with z.open(i) as a, open(to, "wb") as b:              # zipfile checks each one's own sum
                    while True:
                        some = a.read(1 << 22)
                        if not some:
                            break
                        b.write(some)
                        if stop():
                            raise Stopped()
                if i.external_attr >> 16 & 0o777:
                    os.chmod(to, i.external_attr >> 16 & 0o777)
        if os.path.exists(here + "/all.zip"):
            os.remove(here + "/all.zip")
        if not files:
            raise RuntimeError("its download is empty")
        _write(here + "/record.json", dict(tag=new["tag"], folders=sorted({f.split("/")[0] for f in files}), files=files))
        return heard[0]
    except BaseException as error:
        shutil.rmtree(here, ignore_errors=True)
        if isinstance(error, zipfile.BadZipFile):
            raise RuntimeError("the download was damaged")
        if isinstance(error, OSError):
            raise RuntimeError("couldn't save it: %s" % (error.strerror or error))
        raise


# ---- putting it in place, as Nuke starts

def _walk(top):
    for d, dirs, files in os.walk(top):
        dirs[:] = [k for k in dirs if k != "__pycache__"]
        for f in files:
            yield os.path.join(d, f).replace("\\", "/")


def _move(a, b):
    os.makedirs(os.path.dirname(b), exist_ok=True)
    os.replace(a, b)


def settle(home=HERE):
    """Puts what waits in _new in place. What you added or changed yourself is kept. Returns what went in, and what couldn't."""
    home, done, stuck = home.replace("\\", "/"), [], []
    if not waiting(home):
        return done, stuck
    lock = home + "/_lock"
    try:
        if os.path.isdir(lock) and time.time() - os.path.getmtime(lock) > 600:
            os.rmdir(lock)                             # left by a Nuke that was closed halfway
        os.mkdir(lock)                                 # one Nuke at a time
    except OSError:
        return done, sorted(waiting(home))
    try:
        for tool in sorted(waiting(home)):
            try:
                _swap(home, tool)
                done.append(tool)
            except OSError:                            # another Nuke is using it: it stays as it was until the next start
                stuck.append(tool)
        if not waiting(home):
            shutil.rmtree(home + "/_new", ignore_errors=True)
    finally:
        os.rmdir(lock)
    return done, stuck


def _swap(home, tool):
    fresh, aside = "%s/_new/%s" % (home, tool), "%s/_old/%s" % (home, tool)
    record, all_of = _read(fresh + "/record.json", None), installed(home)
    was = all_of.get(tool, {})
    had, moved = was.get("files", {}), []
    shutil.rmtree(aside, ignore_errors=True)
    os.makedirs(aside, exist_ok=True)
    folders = sorted(set(record["folders"]) | set(was.get("folders", [])))
    try:                                               # the old ones step aside first. If one is in use, all go back
        for f in folders:
            if os.path.isdir(home + "/" + f):
                os.rename(home + "/" + f, aside + "/" + f)
                moved.append(f)
    except OSError:
        for f in moved:
            os.rename(aside + "/" + f, home + "/" + f)
        raise
    try:
        kept = "%s/kept/%s_%s" % (home, tool, time.strftime("%Y%m%d_%H%M%S"))
        for f in list(_walk(aside)):
            name = f[len(aside) + 1:]
            now, old = record["files"].get(name), had.get(name)
            if now and not os.path.exists(fresh + "/" + name):
                _move(f, fresh + "/" + name)           # the same in both, or changed by you and not by us
            elif not had:                              # a copy put there by hand: can't tell what is yours, so keep it all
                _move(f, kept + "/" + name)
            elif not old and not now:
                _move(f, fresh + "/" + name)           # yours: a setting, a model you fetched, a log
            elif old and [os.path.getsize(f), _crc(f)] != old:
                _move(f, kept + "/" + name)            # you changed it, and so did we
        missing = [k for k in record["files"] if not os.path.exists(fresh + "/" + k)]
        if missing:
            raise OSError("missing " + missing[0])
        for f in record["folders"]:
            os.rename(fresh + "/" + f, home + "/" + f)
    except OSError:                                    # nothing may be lost: everything old goes back where it was
        for top in (home, fresh):
            for f in folders:
                if os.path.isdir(top + "/" + f):
                    for g in list(_walk(top + "/" + f)):
                        name = g[len(top) + 1:]
                        if (name in had or name not in record["files"]) and not os.path.exists(aside + "/" + name):
                            _move(g, aside + "/" + name)
        for f in folders:
            shutil.rmtree(home + "/" + f, ignore_errors=True)
            if os.path.isdir(aside + "/" + f):
                os.rename(aside + "/" + f, home + "/" + f)
        shutil.rmtree(fresh, ignore_errors=True)
        raise
    all_of[tool] = record
    _write(home + "/installed.json", all_of)
    shutil.rmtree(fresh, ignore_errors=True)
    shutil.rmtree(home + "/_old", ignore_errors=True)
