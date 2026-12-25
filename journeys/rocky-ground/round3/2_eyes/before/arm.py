"""My arms: a calm balance pose, wide when I tip, close when something tall is near."""
import math
import numpy as np

WALK, WIDE, CLOSE = 0.35, 0.70, 0.20   # shoulder sideways, rad
LEAN_ALARM, TIP_ALARM = 10.0, 80.0     # deg, deg/s; 40 to 50 is normal walking, landings reach 60
CALM_S = 1.0                           # calm this long before the arms come back
SLOW = 0.30                            # rad/s for every move that is not a catch
NEAR_IN, NEAR_OUT = 0.60, 0.75         # m, tall thing: close at / open again beyond


def _numbers(value, n):
    """First n values as floats, or None when missing or not finite."""
    try:
        out = [float(v) for v in list(value)[:n]]
    except (TypeError, ValueError):
        return None
    return out if len(out) == n and all(math.isfinite(v) for v in out) else None


def _tall_near(seen, reach):
    me = _numbers(seen.get("me"), 2)
    if me is None:
        return False
    pole = _numbers(seen.get("pole_xy"), 2)
    if pole and str(seen.get("pole_sure")) == "measured" \
            and math.hypot(pole[0] - me[0], pole[1] - me[1]) < reach:
        return True
    kind = seen.get("map_kind")
    if not isinstance(kind, np.ndarray) or kind.ndim != 2:
        return False
    ci, cj = int(round((me[0] + 1.0) / 0.05)), int(round((me[1] + 3.0) / 0.05))
    r = int(math.ceil(reach / 0.05))
    i0, j0 = max(0, ci - r), max(0, cj - r)
    part = kind[i0:max(0, ci + r + 1), j0:max(0, cj + r + 1)]
    ii, jj = np.nonzero(part == 5)
    if ii.size == 0:
        return False
    dx, dy = (ii + i0) * 0.05 - 1.0 - me[0], (jj + j0) * 0.05 - 3.0 - me[1]
    return bool(np.min(np.hypot(dx, dy)) < reach)


def act(bot, seen, mem):
    seen = seen if isinstance(seen, dict) else {}
    my = mem.setdefault("arm", {})
    legs = mem.get("legs")
    mode = str(legs.get("mode", "look")) if isinstance(legs, dict) else "look"

    # Without a clock I count a call as 0.1 s.
    last = my.get("t", 0.0)
    now = _numbers([seen.get("seconds")], 1)
    now = now[0] if now else last + 0.1
    dt = min(max(now - last, 0.0), 0.6)
    my["t"] = now

    near = _tall_near(seen, NEAR_OUT if my.get("near") else NEAR_IN)
    my["near"] = near
    close = near or mode == "arrive"

    lean, tip = _numbers(seen.get("lean"), 2), _numbers(seen.get("tipping"), 2)
    tipping = (lean is not None and math.hypot(*lean) > LEAN_ALARM) or \
              (tip is not None and math.hypot(*tip) > TIP_ALARM)
    # 'recover' also means merely stuck: beside something tall that is no reason to spread.
    alarm = tipping or (mode == "recover" and not close)
    if alarm:
        if not my.get("wide"):
            bot.note("Arms out: catching my balance")
        my["wide"], my["calm"] = True, 0.0
    elif my.get("wide") and lean is not None and tip is not None:
        my["calm"] = my.get("calm", 0.0) + dt      # not feeling anything is not calm
        if my["calm"] >= CALM_S:
            my["wide"] = False

    goal = WIDE if my.get("wide") else CLOSE if close else WALK
    side = my.get("side")
    if side is None or goal == WIDE:
        new = goal                                 # first pose, or a catch: at once
    else:
        new = side + min(max(goal - side, -SLOW * dt), SLOW * dt)
    my["side"] = new

    sent = my.get("sent")
    if sent is None or abs(new - sent) >= 0.02 or (new == goal and new != sent):
        bot.arms(left=[0.2, new, 0, 0.3, 0, 0, 0],
                 right=[0.2, -new, 0, 0.3, 0, 0, 0])
        my["sent"] = new
