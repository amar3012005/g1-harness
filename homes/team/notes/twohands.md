# twohands (both.py) notes
- Written without running. Depends on not-yet-written names: body.Pair, tracking.Carry, grips.palm_hand/Feel/PALM.
- Palm geometry used: q points out of the palm, into the thing for a pressing palm; grip centre = contact + PALM*q (inside).
- Press: servo(press=25) for holding, 45 when a lift slips; support uses 8 N gentle.
- Stops: beside 2.5 cm (err > 30 mm aborts), touch = load > 5 N each (retry at -4 cm), lift 3 cm then 15 cm, check slip < .015 m and between().
- Unknown: whether Pair has zero(); whether Pair.servo tol/stop semantics match; reach of the far palm (support) across a wide thing.
