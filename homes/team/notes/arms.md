# arms notes (skill/body.py)

- path(): `_flow` sends 50 rows a second through b.bot.joint_rows (chunks of <= 100), Hermite per joint, zero slope at
  reversals and at ends; sets b.cmd and b.f at the end. One `_flow`, one Arm.path, one Pair.path.
  Arm.path(qs, fing, secs, settle=0) and Pair.path(qs, fing, secs, settle=0) as in INTERFACES.md. Untested (no code run).
- Press signs checked: tau = J^T(P*palm) gives force +palm at the hand (push toward the thing), offset = tau/STIFF.
  load = palm . lstsq(J^T, actuator torque - base) is positive when the thing pushes back along -palm. Consistent.
- Pair.servo: corr is frozen per arm when gain=0, while the waist is still moving (a < 1), or when the hand is over 25 mm
  and not shrinking for 3 ticks after the ramp. IK uses the measured waist except while the waist is moving.
- CONTACT_F .045, CONTACT_Q -.010 (fist), as in INTERFACES.md.
- Open: _jacs uses the grip center, the press acts at the palm surface 4.6 cm behind it. Small lever-arm error, mostly wrist.
- Open: the press covers the arm joints only; the waist also takes part of the palm force.
