"""Joint by joint, as in the first ball skill: feel every joint, work out where a hand would be, send joint rows."""
import json, numpy as np, mujoco
from teach.rax_pick.env import HANDJ
SIDES = ("left", "right")


def level(w):
    """turns my pelvis frame into my level frame, and how high my pelvis is above the floor"""
    B = w.level(); k = w._fk(w.encoders()); return B, -float(min((B @ k.geom_xpos[g])[2] for g in w.feet)) + .005


def hands(w, q):
    s = w._fk(np.asarray(q, float)); return {n: dict(zip(("center", "fingers", "palm"), (np.round(v, 5).tolist() for v in w.hand(n, s)))) for n in SIDES}


def observe(w):
    q = w.encoders(); B, up = level(w); fq, ft = w.fingers()
    return dict(step=int(w.steps), joints=q.round(5).tolist(), ordered=w.q_cmd.round(5).tolist(), lower=w.lo.round(4).tolist(), upper=w.hi.round(4).tolist(), hands_ordered=np.asarray(w.Q[1][29:31], float).round(3).tolist(), hands=hands(w, q), level_from_pelvis=B.round(6).tolist(), pelvis_up=round(up, 4), finger_joints=fq.round(4).tolist(), finger_torques=ft.round(4).tolist())


def rows(w, R, firm=None, stop_at=None, most=100, each=None):
    """each row one tick of 20 ms: 17 upper-body joints (waist yaw, roll, pitch, left arm 7, right arm 7) + left and right hand -0.2 .. 1, or + 14 finger joints (left: thumb turn, thumb 1, thumb 2, index 1, index 2, middle 1, middle 2; then right)"""
    # stop_at: [left, right] newton felt by the skin of a hand (None: do not care).  As soon as one is reached I freeze in that row
    # only for homes/motion.py: most rows in one call; each(i) is asked after every row: None, 17 angles to add to all coming rows, or False: enough
    R = np.asarray(R, float)
    if R.ndim != 2 or R.shape[1] not in (19, 31) or not 1 <= len(R) <= most or not np.isfinite(R).all(): raise ValueError("1 to 100 rows of 19 or 31 finite numbers")
    if w.walk: raise ValueError("I stand still for joint rows")
    fing = None
    if R.shape[1] == 31: r = np.array([w.m.joint(j).range for j in HANDJ]); fing = np.clip(R[:, 17:], r[:, 0], r[:, 1]); R = np.hstack([R[:, :17], np.tile(w.Q[1][29:31], (len(R), 1))])
    firm = firm if firm is not None else ([20 if R[-1, c] > .5 else 2 for c in (17, 18)] if fing is None else None); w.fing = None if fing is None else w.fing
    w.hands_.clear(); lo, hi = w.lo[12:] + .01, w.hi[12:] - .01; R = np.hstack([np.clip(R[:, :17], lo, hi), np.clip(R[:, 17:], -.2, 1)]); n = len(R)
    for g, c in ((w.ha[:7], 0), (w.ha[7:], 1)) if firm is not None else ():
        k = float(np.clip(firm[c], 1, 20)); w.m.actuator_gainprm[g, 0] = k; w.m.actuator_biasprm[g, 1] = -k
    plain = R
    for i in range(n):
        if fing is not None: w.fing = fing[i]
        # my balance looks ahead 0.2 s: it gets the coming rows, and row i is played now, not 0.2 s later
        for k in range(2, len(w.Q)): r = R[min(i + k - 2, n - 1)]; w.Q[k] = w.Q[k].copy(); w.Q[k][12:31] = r
        r = R[min(i + len(w.Q) - 2, n - 1)]; w.up[:] = w.up_goal[:] = r[:17]; w.h[:] = w.h_goal[:] = r[17:]; w.tick()
        more = each(i) if each else None
        if more is False: R = np.tile(R[i], (n, 1)); stop = True
        elif more is not None: R = plain.copy(); R[:, :17] = np.clip(R[:, :17] + more, lo, hi); stop = False
        else: stop = False
        hit = [s for s, v in zip(SIDES, stop_at or ()) if v is not None and w.skin.sum(s) >= float(v)]
        if hit or stop:
            for k in range(len(w.Q)): w.Q[k] = w.Q[k].copy(); w.Q[k][12:31] = R[i]
            w.up[:] = w.up_goal[:] = R[i][:17]; w.h[:] = w.h_goal[:] = R[i][17:]; return dict(step=int(w.steps), lean_deg=round(float(w.tilt()), 1)) | (dict(felt=hit, stopped_in_row=i) if hit else {})
    return dict(step=int(w.steps), lean_deg=round(float(w.tilt()), 1))


def can_reach(w, side, p, fingers, palm, waist=True):
    """before I move: does my arm get there, how exactly, and how far are its joints from their ends"""
    B, up = level(w); e = w.ik(side, B.T @ (np.asarray(p, float) - [0, 0, up]), B.T @ np.asarray(fingers, float), B.T @ np.asarray(palm, float), bool(waist)); q = e["q"]; a = slice(15, 22) if side == "left" else slice(22, 29); room = np.minimum(q[a] - w.lo[a], w.hi[a] - q[a])
    return dict(reaches=bool(e["pos_err_m"] < .01 and max(e["fingers_err_deg"], e["palm_err_deg"]) < 8), miss_mm=round(1000 * e["pos_err_m"], 1), turned_wrong_deg=round(max(e["fingers_err_deg"], e["palm_err_deg"]), 1), smallest_joint_room=round(float(room.min()), 2), joints=np.round(q, 4).tolist())
