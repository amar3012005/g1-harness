"""How an agent gets a job.  A job is a folder: BRIEF.md goes in, answer.json comes out.  Who fills it does not matter to the harness.
desk: the brief waits for whoever works through it (an agent of the open session, a person).   claude: one closed command line agent per job, several at once."""
import os, json, shutil, subprocess
from . import ROOT
import brain
from brain import server as brain_tools
from concurrent.futures import ThreadPoolExecutor

MODEL = "claude-opus-5-6"


def job(folder, brief, needs, files=None):
    """needs: {field: type} the answer must have"""
    os.makedirs(folder, exist_ok=True); open(os.path.join(folder, "BRIEF.md"), "w").write(brief.rstrip() + "\n\n# Your answer\n\nWrite `answer.json` in this folder: one JSON object with exactly these fields.\n\n" + "\n".join("- `%s` (%s)" % (k, v[0]) + (": " + v[1] if v[1] else "") for k, v in needs.items()) + "\n")
    json.dump({k: v[0] for k, v in needs.items()}, open(os.path.join(folder, "needs.json"), "w"))
    for name, src in (files or {}).items():
        to = os.path.join(folder, name)
        if os.path.exists(to): continue
        (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, to)
    return folder


def answer(folder):
    """the answer, or None while it is open.  A wrong one raises, saying what is missing"""
    f = os.path.join(folder, "answer.json")
    if not os.path.exists(f): return None
    try: a = json.load(open(f))
    except ValueError as x: raise ValueError("%s is not JSON: %s" % (f, x))
    T = {"text": str, "list": list, "yes or no": bool, "object": dict}
    for k, t in json.load(open(os.path.join(folder, "needs.json"))).items():
        if k not in a or not isinstance(a[k], T[t]): raise ValueError("%s: '%s' must be there and be a %s" % (f, k, t))
    return a


def open_jobs(folders): return [f for f in folders if answer(f) is None]


def _claude(folder, dollars):
    r = subprocess.run(["claude", "-p", "Read BRIEF.md in this folder and do what it asks. Your work is finished when answer.json is written.", "--model", MODEL, "--tools", "Read,Write,Edit,Glob,Grep,Bash", "--allowedTools", "Edit(./**)", "Bash(%s try:*)" % os.path.join(ROOT, "g1"), *(brain_tools.NAMES if brain.on() else []), "--setting-sources", "", *(["--mcp-config", brain_tools.config()] if brain.on() else []), "--strict-mcp-config", "--output-format", "json", "--max-budget-usd", str(dollars)], cwd=folder, capture_output=True, text=True, timeout=1800, stdin=subprocess.DEVNULL)
    open(os.path.join(folder, "agent.log"), "w").write(r.stdout + r.stderr)
    try: d = json.loads(r.stdout[r.stdout.index("{"):])
    except ValueError: raise RuntimeError("the agent in %s did not start: %s" % (folder, (r.stderr or r.stdout)[-300:]))
    if d.get("is_error"): raise RuntimeError(str(d.get("result"))[:300])


def run(folders, how="desk", together=4, dollars=3):
    """start whatever is still open; returns what is open afterwards"""
    todo = open_jobs(folders)
    if how == "claude" and todo:
        with ThreadPoolExecutor(together) as P: list(P.map(lambda f: _claude(f, dollars), todo))
        todo = open_jobs(folders)
    return todo
