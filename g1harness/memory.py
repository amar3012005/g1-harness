"""What the robot lived through: what it saw, did, what happened, and the cause once it is known.  Only added to; a wrong belief is corrected by a newer entry that points at it."""
import os, json, time
from . import ROOT


class Memory:
    def __init__(self, file=None): self.file = file or os.path.join(ROOT, "memory", "experiences.jsonl")

    def all(self): return [json.loads(l) for l in open(self.file) if l.strip()] if os.path.exists(self.file) else []

    def save(self, saw, did, happened, when=None, cause=None, owner=None, worked=None, proof=None, corrects=None):
        """when: the conditions it is about, for example dict(part='filter', step='pick up')"""
        E = self.all()
        if corrects and corrects not in [e["id"] for e in E]: raise KeyError(corrects)
        e = dict(id="e%04d" % (len(E) + 1), time=time.strftime("%Y-%m-%d %H:%M:%S"), when=when or {}, saw=saw, did=did, happened=happened, cause=cause, owner=owner, worked=worked, proof=proof, corrects=corrects)
        os.makedirs(os.path.dirname(self.file), exist_ok=True)
        with open(self.file, "a") as f: f.write(json.dumps(e) + "\n")
        return e["id"]

    def recall(self, k=5, owner=None, **now):
        """the experiences that fit the present best.  One that says otherwise about a condition does not fit; corrected ones never come back"""
        E = self.all(); old = {e["corrects"] for e in E if e.get("corrects")}; best = []
        for i, e in enumerate(E):
            if e["id"] in old or (owner and e["owner"] not in (owner, None)): continue
            same = sum(e["when"].get(c) == v for c, v in now.items() if c in e["when"]); other = sum(e["when"][c] != v for c, v in now.items() if c in e["when"])
            if other or (now and not same): continue
            best.append((same, bool(e["cause"]), i, e))
        return [b[3] for b in sorted(best, key=lambda b: b[:3], reverse=True)[:k]]

    def tell(self, L): return "\n".join("- %s: I saw %s; I did %s; %s.%s" % (", ".join("%s %s" % c for c in e["when"].items()) or "always", e["saw"], e["did"], e["happened"], " Cause: %s." % e["cause"] if e["cause"] else "") for e in L) or "- nothing yet"
