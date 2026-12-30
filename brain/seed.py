"""Brings what earlier rounds left behind into the shared memory, once each.   python -m brain.seed
Only the agents' own words and the gate's own results; nothing is written anew."""
import glob, json, os
from . import ROOT, Brain, keep_answer


def seed(b):
    have = {e["proof"] for e in b.all()}; n = 0
    f = os.path.join(ROOT, "memory", "experiences.jsonl")
    for l in open(f) if os.path.exists(f) else []:
        e = json.loads(l); p = "memory/experiences.jsonl %s" % e["id"]
        if p in have or e.get("corrects"): continue
        s, v = (e["proof"].split(" ") + [None, None])[:2] if e.get("proof") else (None, None); m = isinstance(e["worked"], bool) and bool(e.get("proof")); n += 1      # with a proof the gate has measured it
        b.remember(e["owner"] or "coordinator", ", ".join("%s %s" % x for x in e["when"].items()) or "any", "I did: %s Result: %s." % (e["did"][:500], e["happened"][:300]) + (" Cause: %s" % e["cause"][:600] if e["cause"] else ""), "happened", s, v, e["worked"], p, harness=m)
    for f in sorted(glob.glob(os.path.join(ROOT, "homes", "*", "answer.json")) + glob.glob(os.path.join(ROOT, "homes", "out", "*", "answer.json"))):
        p = os.path.relpath(f, ROOT); d = os.path.dirname(f); a = json.load(open(f))
        if p in have or not (a.get("lessons") or a.get("lesson")): continue
        t = [l.strip() for l in open(os.path.join(d, "BRIEF.md")) if l.strip()] if os.path.exists(os.path.join(d, "BRIEF.md")) else []; g = next((l for l in t if "goal" in l.lower() or "habit is" in l.lower()), t[0] if t else os.path.basename(d)); n += len(keep_answer(b, "coordinator" if "/team" in f else "hands", g.replace("*", "")[:200], a, p))
    return n


if __name__ == "__main__": b = Brain(); print("%d memories brought in, %d in all" % (seed(b), len(b.all()))); b.close(engine=True)
