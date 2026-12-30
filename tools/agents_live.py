"""Fills the open jobs of a round with Claude Code agents, one after the other, and shows what each thinks and does while it works.
python tools/agents_live.py runs/ROUND [OWNER ...]      hints for a working agent: write them into runs/ROUND/OWNER.hint (it gets them at its next step)
Same model, tools, limits and folder rules as g1harness/runner.py; the harness, the rooms and the gate are not touched."""
import os, sys, json, time, threading, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from g1harness import runner
import brain
from brain import server as brain_tools
ASK = "Read BRIEF.md in this folder and do what it asks. Your work is finished when answer.json is written."
msg = lambda t: json.dumps(dict(type="user", message=dict(role="user", content=[dict(type="text", text=t)]))) + "\n"


def remembered(folder, k=6):
    """what the shared memory holds about this brief"""
    t = open(os.path.join(folder, "BRIEF.md")).read().split("\n# Your answer")[0]
    if brain.HEAD in t: return ""      # the brief brings it along
    b = brain.Brain()
    try: E = b.recall(t[:1500], k)
    finally: b.close()
    return "\n\nWhat we remember about this (the tool recall finds more, remember keeps something for later):\n" + brain.tell(E) if E else ""


def keep(folder):
    """the lessons of a finished round go into the shared memory"""
    b = brain.Brain()
    try: a = runner.answer(folder)
    except ValueError: a = None
    if a is None: b.close(engine=True); return []
    t = next((l.strip("# ").strip() for l in open(os.path.join(folder, "BRIEF.md")) if l.strip()), folder)
    try: return brain.keep_answer(b, os.path.basename(folder), t, a, os.path.relpath(os.path.join(folder, "answer.json"), ROOT))
    finally: b.close(engine=True)


def work(folder, dollars=3, minutes=40, more=(), team=None, lessons=True):
    """lessons: put what it learned into the shared memory (off when the one who asked does that).  team: {name: dict(description, prompt, model, tools)} specialists the agent may call; their words appear under their own names"""
    who = os.path.basename(folder); hint = folder + ".hint"; log = open(folder + ".thinking.log", "a"); raw = open(folder + ".stream.jsonl", "a"); t0 = time.time(); sent = 0; cost = None; over = threading.Event(); part = {}; quiet = [None, 0]      # since when it only waits, how often I nudged it
    def say(k, t, name=who):
        t = " ".join(str(t).split())
        if t: l = "%4.0f s  %s  %-8s %s" % (time.time() - t0, name, k, t[:900]); print(l, flush=True); log.write(l + "\n"); log.flush()
    env = dict(os.environ, G1_PYTHON=os.path.join(ROOT, "tools", "one"))
    p = subprocess.Popen(["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--model", runner.MODEL, "--tools", "Read,Write,Edit,Glob,Grep,Bash,Skill" + (",Agent,SendMessage" if team else ""), *(["--agents", json.dumps(team)] if team else []), "--allowedTools", "Skill", "Edit(./**)", "Bash(%s try:*)" % os.path.join(ROOT, "g1"), *more, *(brain_tools.NAMES if brain.on() else []), "--plugin-dir", os.path.join(ROOT, "body_skills"), "--setting-sources", "", *(["--mcp-config", brain_tools.config()] if brain.on() else []), "--strict-mcp-config", "--max-budget-usd", str(dollars)], cwd=folder, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    p.stdin.write(msg(ASK + (remembered(folder) if brain.on() else ""))); p.stdin.flush()

    def hints():
        nonlocal sent
        while not over.is_set():
            if os.path.exists(hint):
                t = open(hint).read().strip(); os.replace(hint, "%s.%d.sent" % (hint, sent)); sent += 1
                if t: say("HINT", t); p.stdin.write(msg("A hint from the person who watches you: " + t)); p.stdin.flush()
            if team and quiet[0] and time.time() - quiet[0] > 45 and quiet[1] < 6: quiet[0] = None; quiet[1] += 1; say("nudge", "go on"); p.stdin.write(msg("Nothing has happened for 45 s and answer.json is not there yet. Look at what your parts have written and go on.")); p.stdin.flush()
            if time.time() - t0 > minutes * 60: say("time", "over, stopping"); p.terminate(); return
            time.sleep(1)
    threading.Thread(target=hints, daemon=True).start(); bad = None
    for l in p.stdout:
        raw.write(l); raw.flush(); quiet[0] = quiet[0] and time.time()
        try: e = json.loads(l)
        except ValueError: say("said", l); continue
        c = (e.get("message") or {}).get("content") if e.get("type") in ("assistant", "user") else None
        me = part.get(e.get("parent_tool_use_id"), who)
        for b in c if isinstance(c, list) else []:
            if b.get("type") == "tool_use" and b["name"] in ("Agent", "Task"): part[b["id"]] = b["input"].get("subagent_type", "helper"); say("asks", part[b["id"]] + ": " + b["input"].get("prompt", ""), me); continue
            if b.get("type") == "thinking": say("thinks", b.get("thinking", ""), me)
            elif b.get("type") == "text" and e["type"] == "assistant": say("says", b["text"], me)
            elif b.get("type") == "tool_use": i = b["input"]; say("does", b["name"] + " " + str(i.get("command") or i.get("file_path") or i.get("pattern") or "").replace(ROOT, "") + ((" : " + i.get("new_string", i.get("content", ""))[:500]) if b["name"] in ("Edit", "Write") else ""), me)
            elif b.get("type") == "tool_result": r = b.get("content"); r = r if isinstance(r, str) else " ".join(x.get("text", "") for x in r or [] if isinstance(x, dict)); say("sees", r[:420], me)
        if e.get("type") == "result":
            cost = max(cost or 0., e.get("total_cost_usd") or 0.)
            if e.get("is_error"): bad = str(e.get("result") or e.get("subtype"))[:300]
            say("ended", "%s, %.2f $ worth of tokens" % (bad or "ok", e.get("total_cost_usd") or 0))
            if team and not bad and runner.answer(folder) is None: quiet[0] = time.time(); continue      # it waits for its parts: the work is not over
            if not os.path.exists(hint): over.set(); p.stdin.close(); break
    try: p.wait(timeout=60)
    except subprocess.TimeoutExpired: p.terminate(); p.wait(timeout=20)      # never leave an agent running unseen
    json.dump(dict(usd=cost), open(folder + ".cost.json", "w"))      # null: it was stopped before it said what it cost
    if brain.on() and lessons: say("keeps", ", ".join(keep(folder)) or "nothing")      # also when it was stopped, if its answer is there
    return bad


if __name__ == "__main__":
    d = os.path.abspath(sys.argv[1]); J = [j["folder"] for o, j in json.load(open(os.path.join(d, "round.json")))["jobs"].items() if len(sys.argv) < 3 or o in sys.argv[2:]]
    for f in runner.open_jobs(J):
        bad = work(f)
        if bad: sys.exit("stopped: " + bad)
    print("still open:", runner.open_jobs(J) or "nothing. Next: G1_PYTHON=tools/one ./g1 go %s" % os.path.relpath(d, ROOT))
