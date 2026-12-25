# Bowling (2026-12-24), learned from the clip 5wIcyIwV3Yk (Mitchell Starc, left arm)
- Run-up 4.5 m at 1.2 m/s, ball at the chin, straight-arm swing down, back and over the top, release, follow-through. Swing calculated (swing.py), not trained.
- Final test, fixed settings, 10 new noise seeds each (exam.txt):
  - accurate (swing starts at step phase .65): 5.8 to 6.8 m/s, 1 fall, stumps hit 3 of 10
  - fast (phase .75): 6.5 to 7.1 m/s, no fall, stumps hit 0 of 10
- Elbow moves at most 3 deg in the last 0.2 s before release (the rule allows 15).
- What mattered: grip .7 with firm fingers; starting the swing always at the same point of the step (hips recoil otherwise); no braking before release; waist back to the balance controller after release.
- Limits: stumps 9 m away instead of 20; ball rises about 30 deg; the robot knows its place on the pitch exactly; the swing tracks a plan, it does not yet correct aim from the last ball.
