"""The memory every agent of the robot shares: the coordinator, the parts of the body, the one who picks skills.
A memory says who had it, what the task was, what happened, and which skill belongs to it, so that recalling it gives the name of the skill to use.
Two kinds of truth, never mixed:
  proven      the harness wrote it, and the result comes from the referee
  believed    an agent (or the robot itself) thinks so
memory/brain.jsonl is the book: only added to, readable, goes along with the repository.  ICARUS finds the right page (brain/store, made anew from the book when it is missing).  Without ICARUS the same words are looked up in the book itself, less well.
Used for: brain/server.py (tools for agents), homes/act.py (errands), tools/agents_live.py (rounds)."""
import fcntl, json, os, re, time
from .icarus import Gone, Icarus, stop
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ORG = "g1"
KINDS = ("happened", "lesson", "plan")
SMALL = set("a an and are as at be by for from i in is it me my of on or that the then this to was with you your".split())


def words(t): return [re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in SMALL]


class Brain:
    def __init__(self, book=None, store=None, icarus=True):
        self.book = book or os.environ.get("G1_BRAIN_BOOK") or os.path.join(ROOT, "memory", "brain.jsonl"); self.store = store or os.environ.get("G1_BRAIN_STORE") or os.path.join(ROOT, "brain", "store"); self.want, self.ic, self.why = icarus, None, "" if icarus else "switched off"

    # ------------------------------------------------------------ the book
    def all(self): return [json.loads(l) for l in open(self.book) if l.strip()] if os.path.exists(self.book) else []

    def remember(self, who, task, text, kind="lesson", skill=None, version=None, worked=None, proof=None, corrects=None, harness=False):
        """harness: only code of the harness says so, and only with a proof (where the referee's result is); then it is `proven`.  Returns the id"""
        if kind not in KINDS: raise ValueError("kind is one of " + ", ".join(KINDS))
        if not str(text).strip() or not str(task).strip(): raise ValueError("a memory needs a task and a text")
        if harness and (worked is None or not proof): raise ValueError("proven needs the referee's result and where it is written")
        os.makedirs(os.path.dirname(self.book), exist_ok=True)
        with open(self.book, "a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); E = [json.loads(l) for l in f if l.strip()]; old = {e["id"]: e for e in E}
            if corrects:
                if corrects not in old: raise KeyError("there is no memory %s" % corrects)
                if old[corrects]["truth"] == "proven" and not harness: raise PermissionError("%s was measured; a belief cannot take its place. Write a new memory beside it" % corrects)
            e = dict(id="b%05d" % (len(E) + 1), time=time.strftime("%Y-%m-%d %H:%M:%S"), who=who, kind=kind, task=str(task)[:300], text=str(text)[:1500], skill=skill, version=version, worked=worked, truth="proven" if harness else "believed", proof=proof, corrects=corrects)
            f.write(json.dumps(e, ensure_ascii=False) + "\n"); f.flush()
        try: self._sync()
        except Gone as x: self.ic, self.why = None, str(x)      # it is in the book; ICARUS gets it the next time
        return e["id"]

    # ------------------------------------------------------------ ICARUS
    def _sync(self):
        """give ICARUS every page it does not have yet"""
        if not self.want: return False
        if self.ic is None: self.ic = Icarus(self.store)
        with open(os.path.join(self.store, "ids.json"), "a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); t = f.read(); K = json.loads(t) if t else {}; n = len(K)
            try:
                for e in self.all():
                    if e["id"] in K: continue
                    a = dict(title=e["task"][:80], content=page(e), tags=["g1", e["who"], e["kind"]] + ([e["skill"]] if e["skill"] else []), org=ORG, scope="repo", source_type="text")
                    if e["corrects"] in K: a.update(relationship="update", related_to=K[e["corrects"]])
                    K[e["id"]] = self.ic.call("save_memory", **a)["id"]
            finally:
                if len(K) > n: f.seek(0); f.truncate(); f.write(json.dumps(K)); f.flush()
        return True

    def recall(self, about, k=5, who=None, kind=None):
        """the memories that fit best, corrected ones left out.  who: only this part's"""
        E = {e["id"]: e for e in self.all()}; gone = {e["corrects"] for e in E.values() if e["corrects"]}; ids = None
        try:
            if E and self._sync():
                H = self.ic.call("recall", query=about, org=ORG, topK=min(50, 6 * k + 10), scope="repo"); ids = [m.group(1) for h in (H if isinstance(H, list) else []) if (m := re.search(r"\[(b\d{5})\]", h.get("text", "")))]; self.why = ""
        except Gone as x: self.ic, self.why = None, str(x)
        if ids is None:
            q = set(words(about)); s = {i: len(q & set(words(page(e)))) for i, e in E.items()}; ids = [i for i in sorted(s, key=lambda i: (-s[i], -int(i[1:]))) if s[i]]
        return [E[i] for i in dict.fromkeys(ids) if i in E and i not in gone and (who is None or E[i]["who"] == who) and (kind is None or E[i]["kind"] == kind)][:k]

    def playbook(self, about, names, k=12):
        """skills that were used for something like this: [dict(skill, version, worked, of, memories)], measured successes first.  names: the skills there are now {name: version}; results of other versions do not count for this one"""
        P = {}
        for e in self.recall(about, k):
            S = (e["skill"] or "").split(" + ")                # several skills one after the other are one entry: "go + take"
            if e["worked"] is None or not all(s in names for s in S): continue
            now = " + ".join(names[s] for s in S); p = P.setdefault(e["skill"], dict(skill=e["skill"], version=now, worked=0, of=0, believed=0, older=0, memories=[])); p["memories"].append(e["id"])
            if e["truth"] != "proven": p["believed"] += 1
            elif e["version"] != now: p["older"] += 1
            else: p["of"] += 1; p["worked"] += bool(e["worked"])
        return sorted(P.values(), key=lambda p: (not p["worked"], -(p["worked"] + 1) / (p["of"] + 2), -p["of"]))

    def close(self, engine=False):
        if self.ic: self.ic.close(); self.ic = None
        if engine: stop(self.store)


def on(): return os.environ.get("G1_BRAIN", "1") != "0"      # G1_BRAIN=0: nobody remembers or recalls anything, for fair comparisons and exams


def keep_answer(b, who, task, a, proof=None):
    """what an agent wrote at the end of its round: every lesson one memory, and what it found out.  All of it is belief"""
    L = a.get("lessons") or a.get("lesson") or []; ids = [b.remember(who, task, x, "lesson", proof=proof) for x in ([L] if isinstance(L, str) else L) if str(x).strip()]
    t = " ".join("%s: %s." % (n, str(a[k]).strip().rstrip(".")) for k, n in (("cause", "Cause"), ("changed", "I changed"), ("result", "Result"), ("works", "Works"), ("fails", "Still fails")) if str(a.get(k) or "").strip())
    return ids + ([b.remember(who, task, t, "happened", proof=proof)] if t else [])


HEAD = "# What we remember about this"


def section(about, k=6, b=None):
    """the part of a brief that holds what fits, or nothing.  Both harnesses put it into the brief itself, so that every agent has it, however it is started"""
    if not on(): return ""
    mine = b is None; b = b or Brain()
    try: E = b.recall(about[:1500], k)
    finally: mine and b.close(engine=True)
    return "\n\n%s\nThe tool `recall` finds more, `remember` keeps something for later, if I have them. `Measured` comes from the referee, `believed` is what one of us thinks.\n%s" % (HEAD, tell(E)) if E else ""


def page(e): return "[%s] %s, %s. Task: %s. %s%s" % (e["id"], e["who"], e["kind"], e["task"], e["text"], " Skill: %s %s." % (e["skill"], e["version"] or "") if e["skill"] else "")
def line(e): return "- [%s] %s, %s, %s%s. Task: %s. %s%s" % (e["id"], e["time"][:10], e["who"], "measured" if e["truth"] == "proven" else "believed, not measured", "" if e["worked"] is None else ", worked" if e["worked"] else ", did not work", e["task"], e["text"], " Skill: `%s`%s." % (e["skill"], " " + e["version"] if e["version"] else "") if e["skill"] else "")
def tell(E): return "\n".join(map(line, E)) or "I remember nothing about this."
