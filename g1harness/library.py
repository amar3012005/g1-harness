"""Skill library.  Every version is kept for ever; 'stable' only points at one of them.  A new version becomes stable with proof, and rollback moves the pointer back."""
import os, json, time, shutil, hashlib
from . import ROOT

SKIP = ("__pycache__", ".DS_Store")


def digest(folder):
    """one fingerprint for all files of a version"""
    h = hashlib.sha256()
    for d, sub, files in os.walk(folder):
        sub[:] = sorted(s for s in sub if s not in SKIP)
        for f in sorted(files):
            if f in SKIP or f.endswith(".pyc"): continue
            p = os.path.join(d, f); h.update(os.path.relpath(p, folder).encode() + b"\0"); h.update(open(p, "rb").read() + b"\0")
    return h.hexdigest()


class Library:
    def __init__(self, root=None): self.root = root or os.path.join(ROOT, "library")

    # -- the book of one skill
    def _file(self, skill): return os.path.join(self.root, skill, "skill.json")
    def names(self): return sorted(n for n in os.listdir(self.root) if os.path.exists(self._file(n))) if os.path.isdir(self.root) else []
    def book(self, skill):
        if not os.path.exists(self._file(skill)): raise KeyError("no skill called %s" % skill)
        return json.load(open(self._file(skill)))
    def _keep(self, skill, b):
        t = self._file(skill) + ".tmp"
        with open(t, "w") as f: json.dump(b, f, indent=1)
        os.replace(t, self._file(skill))
    def _log(self, b, what, **k): b["log"].append(dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), what=what, **k))
    def version(self, skill, v):
        for e in self.book(skill)["versions"]:
            if e["id"] == v: return e
        raise KeyError("%s has no version %s" % (skill, v))
    def path(self, skill, v=None):
        if v and os.sep in v: return v                                   # a folder that is not in the library yet: an agent trying something
        return os.path.join(self.root, skill, "versions", v or self.stable(skill))
    def stable(self, skill): return self.book(skill)["stable"]

    # -- changes
    def create(self, skill, owner, about, protected=False):
        if os.path.exists(self._file(skill)): raise ValueError("%s exists already" % skill)
        os.makedirs(os.path.join(self.root, skill, "versions")); b = dict(name=skill, owner=owner, about=about, protected=protected, stable=None, versions=[], log=[]); self._log(b, "created"); self._keep(skill, b)

    def save(self, skill, folder, note, by, needs=None):
        """store a folder as the next version (a draft).  Nothing is ever overwritten; the same content twice gives the version that exists"""
        b = self.book(skill); d = digest(folder)
        if by != b["owner"] and by not in ("coordinator", "person"): raise PermissionError("%s belongs to %s, not to %s" % (skill, b["owner"], by))
        if b["protected"] and by != "person": raise PermissionError("%s is protected: only a person may change it" % skill)
        for e in b["versions"]:
            if e["sha256"] == d: return e["id"]
        v = "v%03d" % (len(b["versions"]) + 1); to = os.path.join(self.root, skill, "versions", v)
        if os.path.exists(to): raise FileExistsError(to)
        shutil.copytree(folder, to, ignore=shutil.ignore_patterns(*SKIP, "*.pyc"))
        b["versions"].append(dict(id=v, parent=b["stable"], note=note, by=by, status="draft", sha256=d, needs=needs or {}, proof=[], saved=time.strftime("%Y-%m-%d %H:%M:%S"))); self._log(b, "saved", version=v, by=by); self._keep(skill, b); return v

    def prove(self, skill, v, proof):
        """add a test result to a version: dict(kind, passed, right, of, where, against, note)"""
        self.check(skill, v); b = self.book(skill)
        for e in b["versions"]:
            if e["id"] == v: e["proof"].append(dict(proof, sha256=e["sha256"], time=time.strftime("%Y-%m-%d %H:%M:%S")))
        self._log(b, "tested", version=v, passed=bool(proof.get("passed"))); self._keep(skill, b)

    def promote(self, skill, v):
        """make a version stable.  Refused without a passed gate against the version that is stable now"""
        self.check(skill, v); b = self.book(skill); e = self.version(skill, v); now = b["stable"]
        if v == now: return v
        if now and not any(p.get("kind") == "gate" and p.get("passed") and p.get("against") == now for p in e["proof"]): raise PermissionError("%s %s has no passed gate against %s" % (skill, v, now))
        lack = self.missing(skill, v)
        if lack: raise PermissionError("%s %s needs %s" % (skill, v, ", ".join("%s %s (there is %s)" % (n, *x) for n, x in lack.items())))
        self._point(b, v, "promoted"); return v

    def breaks(self, skill, to):
        """stable skills that count on something newer than this version"""
        return [n for n in self.names() if n != skill and self.stable(n) and self.version(n, self.stable(n))["needs"].get(skill, "") > to]

    def rollback(self, skill, to=None, why="", together=False):
        """back to the version that was stable before (or to a named one that was stable once).  together: skills that need the newer one go back too"""
        b = self.book(skill); was = [l["version"] for l in b["log"] if l["what"] in ("promoted", "rolled back")]
        if to is None:
            parent = self.version(skill, b["stable"])["parent"] if b["stable"] else None
            if parent is None: raise ValueError("%s has no earlier stable version" % skill)
            to = parent
        elif to not in was: raise PermissionError("%s %s was never stable" % (skill, to))
        self.check(skill, to); left = b["stable"]; hurt = self.breaks(skill, to)
        if hurt and not together: raise PermissionError("%s need(s) %s newer than %s; roll them back too (--together)" % (", ".join(hurt), skill, to))
        plan = {}
        for n in hurt:                                                   # find a landing place for all of them before anything moves
            e = self.version(n, self.stable(n))
            while e["needs"].get(skill, "") > to:
                if not e["parent"]: raise PermissionError("%s has no version that works with %s %s" % (n, skill, to))
                e = self.version(n, e["parent"])
            plan[n] = e["id"]
        for n, v in plan.items(): self.rollback(n, v, "%s went back to %s" % (skill, to), True)
        for e in b["versions"]:
            if e["id"] == left and left != to: e["status"] = "rolled back"
        self._point(b, to, "rolled back", left=left, why=why); return to

    def _point(self, b, v, what, **k):
        for e in b["versions"]:
            if e["id"] == v: e["status"] = "stable"
            elif e["status"] == "stable": e["status"] = "earlier"
        b["stable"] = v; self._log(b, what, version=v, **k); self._keep(b["name"], b)

    def check(self, skill, v=None):
        """has anybody changed a stored version?"""
        for e in self.book(skill)["versions"]:
            if v in (None, e["id"]) and digest(self.path(skill, e["id"])) != e["sha256"]: raise ValueError("%s %s was changed after it was saved" % (skill, e["id"]))
        return True

    def missing(self, skill, v, have=None):
        """what this version needs and the stable set does not offer: {skill: (needed, there)}"""
        have = have or {}; out = {}
        for n, least in self.version(skill, v)["needs"].items():
            there = have.get(n) or (self.stable(n) if n in self.names() else None)
            if there is None or there < least: out[n] = (least, there)
        return out
