"""Coding harness for a G1 robot: a few agents, one per part of the body, one coordinator, and referees no agent can talk round."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANDBOX = os.environ.get("G1_SANDBOX", os.path.join(os.path.dirname(ROOT), "virtual-matrix-sandbox"))
