"""The G1 in ground it does not know: a plan for every part of the body made from words (and a video, if there is one), a first try, and learning from what went wrong."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SANDBOX = os.path.realpath(os.environ.get("G1_SANDBOX", os.path.join(ROOT, "..", "virtual-matrix-sandbox")))
for p in (SANDBOX, ROOT):
    if p not in sys.path: sys.path.insert(0, p)
