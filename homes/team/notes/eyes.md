# eyes notes
- Written without running code (no try yet). Check first: pairs() on a real box and a vase; Carry.slip() and lifted() sign and noise while held.
- pairs(d): yaw candidates = 0, +-15, +-30 plus the face turn of the top-face rectangle (rect), kept inside -45..45.
- Track.look(hand) takes one hand or a list; one hand behaves as before.
- Carry: slip uses the 90th percentile of the thing's height relative to the hands; lifted uses the 2nd percentile above the table.
- Unsure: flat is also True for a vertical cylinder; under is biased by hidden low slices; depth centre of a tall thing is a guess.
- Session 3 (no run, read only): box decided from the top 3 cm alone (_is_box: width ratio over yaws >= 1.1 with 2..98 percentiles, hull fill >= .9). Box returns only face yaws inside -45..45 (_face_yaws, refined to 1 deg), box=True, flat=True, under=0, W = widest of top and slices. Not box: yaws 0, +-15, +-30 with z from a 3-row median of widths, W = widest slice within 4 cm of z.
- Thresholds 1.1 and .9 are estimates, not measured. Check on the next real box and vase.
