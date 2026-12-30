"""The memory as two tools for agents, also for agents that agents call: recall and remember.
python -m brain.server          (started by Claude Code, see config(); speaks MCP over stdin and stdout)
An agent can only write beliefs.  What was measured is written by the harness."""
import json, os, sys
from . import ROOT, Brain, KINDS, tell
S = dict(type="string")
TOOLS = [
    dict(name="recall", description="What I and the other parts of my body remember: what happened, what we learned, and which skill it was done with. `measured` comes from the referee, `believed` is what one of us thinks.", inputSchema=dict(type="object", required=["about"], properties=dict(about=S | dict(description="the situation or task, in plain words"), who=S | dict(description="only this part's memories, for example fingers"), how_many=dict(type="integer", minimum=1, maximum=20)))),
    dict(name="remember", description="Keep something for later rounds and for the other parts of my body.", inputSchema=dict(type="object", required=["who", "task", "text"], properties=dict(who=S | dict(description="which part I am: coordinator, eyes, arms, fingers, legs ..."), task=S | dict(description="the task or situation it belongs to"), text=S | dict(description="what happened or what I learned, with numbers if I have them"), kind=S | dict(enum=list(KINDS)), skill=S | dict(description="the skill it is about"), worked=dict(type="boolean"), corrects=S | dict(description="id of a memory of ours that turned out wrong, for example b00012"))))]


def config():
    """what Claude Code needs to start this"""
    return json.dumps(dict(mcpServers=dict(brain=dict(command=sys.executable, args=["-B", "-m", "brain.server"], env=dict(PYTHONPATH=ROOT) | {k: os.environ[k] for k in ("G1_BRAIN_BOOK", "G1_BRAIN_STORE", "G1_ICARUS") if k in os.environ}))))


NAMES = ["mcp__brain__recall", "mcp__brain__remember"]


def use(b, name, a):
    if name == "recall": return tell(b.recall(a["about"], int(a.get("how_many", 5)), a.get("who")))
    if name == "remember": return "Kept as %s." % b.remember(a["who"], a["task"], a["text"], a.get("kind", "lesson"), a.get("skill"), worked=a.get("worked"), corrects=a.get("corrects"))
    raise ValueError("there is no tool " + name)


def main():
    b = Brain(os.environ.get("G1_BRAIN_BOOK"), os.environ.get("G1_BRAIN_STORE"))
    for l in sys.stdin:
        try: m = json.loads(l)
        except ValueError: continue
        if "id" not in m: continue
        k, p = m.get("method"), m.get("params") or {}; r = None
        if k == "initialize": r = dict(protocolVersion=p.get("protocolVersion", "2024-11-05"), capabilities=dict(tools={}), serverInfo=dict(name="brain", version="1"))
        elif k == "tools/list": r = dict(tools=TOOLS)
        elif k == "ping": r = {}
        elif k == "tools/call":
            try: r = dict(content=[dict(type="text", text=use(b, p.get("name"), p.get("arguments") or {}))])
            except (KeyError, ValueError, PermissionError, TypeError) as x: r = dict(isError=True, content=[dict(type="text", text="Not done: %s" % (x.args[0] if x.args else x))])
        print(json.dumps(dict(jsonrpc="2.0", id=m["id"]) | (dict(result=r) if r is not None else dict(error=dict(code=-32601, message="unknown method")))), flush=True)
    b.close()


if __name__ == "__main__": main()
