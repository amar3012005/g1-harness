"""Where can my hand be, for each way of gripping?  Measured by working out the arm for a grid of places in front of me, standing upright.   python -m homes.reachmap"""
import json, os, numpy as np
from . import robot as R, serve as S
from .griplab import orient
if __name__ == "__main__":
    w = R.Robot("table-apple-9", limit_s=30); b = S.Hands(w); out = []
    for name, (pitch, roll) in dict(side=(0, 0), slanted=(45, 90), above=(80, 90)).items():
        for turn in (0, 25):      # fingers turned inwards
            c, s = np.cos(np.radians(-turn)), np.sin(np.radians(-turn)); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ orient(pitch, roll); f, p = M[:, 0], -M[:, 1]
            for up in (.80, .90, 1.00, 1.10):
                for a in np.arange(.22, .60, .06):
                    for l in np.arange(-.10, .42, .08): r = b.can_reach("left", a, l, up, f, p); out.append(dict(way=name, turn_in=turn, up=up, ahead=round(float(a), 2), left=round(float(l), 2), ok=r["reaches"], room=r["smallest_joint_room"], miss_mm=r["miss_mm"]))
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "out", "reach.json"), "w"))
    for name in ("side", "slanted", "above"):
        for turn in (0, 25):
            for up in (.80, .90, 1.00, 1.10):
                X = [o for o in out if o["way"] == name and o["turn_in"] == turn and o["up"] == up]; g = sorted((o for o in X if o["ok"]), key=lambda o: -o["room"]); print(name, "in", turn, "up", up, "| reaches %d of %d | most room:" % (len(g), len(X)), [(o["ahead"], o["left"], o["room"]) for o in g[:4]])
