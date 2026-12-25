import numpy as np
def run(bot):
    P = []
    for c in ("head", "eyes"):
        p = np.asarray(bot.camera(c, step=3)['points'] if isinstance(bot.camera(c, step=3), dict) else bot.camera(c, step=3)[1]).reshape(-1, 3)
        P.append(p[np.isfinite(p).all(1)])
    p = np.concatenate(P)
    for x in np.arange(2.8, -.01, -.2):
        row = []
        for y in np.arange(1.6, -1.61, -.2):
            m = p[(abs(p[:,0]-x) < .1) & (abs(p[:,1]-y) < .1), 2]
            row.append("   .  " if len(m) < 2 else "%3d/%-3d" % (m.min()*100, m.max()*100))
        bot.note("%.1f " % x + " ".join(row))
    bot.note("left 1.6 ... right -1.6 (cm lowest/highest)")
    bot.note([[round(v, 2) for v in b] for b in bot.balls()])
