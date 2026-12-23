"""The failure report: the same few questions for every step and every owner."""
import json
from .events import Usual, as_dict
from dataclasses import dataclass, field, asdict

EXPECT = {        # what I count on in each step, in words the sensors can confirm
    "pick up": ("hand", "both fingers and the thumb feel the part, my thumb is bent around it, and the load stays while I lift"),
    "carry": ("hand", "the load stays the same on all fingers from my chest to the rack"),
    "walk": ("legs", "I stop within 5 cm of my place, my body upright"),
    "set down": ("hand", "my hand comes down upright, feels the shelf, opens without moving, and goes away without touching the part"),
    "find": ("eyes", "I see the part and know its place within 1 cm")}


@dataclass
class Report:
    task: str
    step: str
    worked: bool
    outcome: str                     # what the outside judge said, or what I noticed; never how the judge knows
    expected: str = ""
    sensed: list = field(default_factory=list)      # the sentences up to the end, oldest first
    diverged: str | None = None      # the first sentence that did not fit what I expected
    diverged_at: float | None = None
    owner: str = "coordinator"       # who looks at it first
    crosses: str | None = None       # the step belongs to another owner than the first fault
    now: str = ""
    events: list = field(default_factory=list)      # the same as facts, for the harness
    where: dict = field(default_factory=dict)
    skill_versions: dict = field(default_factory=dict)
    cause: str | None = None         # filled in by the owner once it is proven
    changed: str | None = None

    def text(self):
        L = ["%s, step '%s': %s" % (self.task, self.step, self.outcome), "Expected: %s" % self.expected]
        L += ["First thing that did not fit, at %.1f s: %s" % (self.diverged_at, self.diverged)] if self.diverged else ([] if self.worked else ["No sensor said anything that does not also happen in good runs. Either the fault is one I cannot feel yet, or nobody watches for it: look at the pictures, then add the missing sentence to events.py."])
        L += ["Everything I noticed:"] + ["  " + str(s) for s in self.sensed[-14:]] + ["State at the end: " + self.now]
        if self.crosses: L.append("Careful: the step is the %s's, but the first fault is the %s's." % (self.crosses, self.owner))
        return "\n".join(L + (["Cause: " + self.cause] if self.cause else []))

    def json(self): return json.dumps(asdict(self))


def make(task, step, worked, outcome, events, now="", usual=None, **k):
    """who is asked first: the owner of the FIRST thing that went wrong, not of the step in which it showed"""
    mine, expected = EXPECT.get(step, ("coordinator", "")); usual = usual or Usual(); first = next((e for e in events if usual.strange(as_dict(e))), None); r = Report(task, step, worked, outcome, expected, [str(e) + ("" if not e.bad or usual.strange(as_dict(e)) else "   (also happens in good runs)") for e in events], now=now, events=[as_dict(e) for e in events], **k); r.owner = mine
    if first and not worked: r.diverged, r.diverged_at, r.owner = first.text, first.t, first.owner; r.crosses = mine if first.owner != mine else None
    return r
