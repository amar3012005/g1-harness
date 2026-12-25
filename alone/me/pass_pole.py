import numpy as np
def spread(bot, x0, x1, y0, y1):
    p = np.concatenate([np.asarray(bot.camera(c, step=3)['points']).reshape(-1, 3) for c in ("head", "eyes")])
    p = p[np.isfinite(p).all(1)]
    m = p[(p[:,0]>x0)&(p[:,0]<x1)&(p[:,1]>y0)&(p[:,1]<y1)&(p[:,2]<.5)]
    return (len(m), float(m[:,2].min()), float(m[:,2].max())) if len(m) else (0, 0, 0)
def run(bot):
    bot.move_joints({"waist_yaw": -.9}, 1.2)
    side = spread(bot, -.1, .35, -.75, -.25)
    bot.move_joints({"waist_yaw": 0.}, 1.2)
    bot.note("floor on my right (points, lowest, highest) %s" % (side,))
    if side[0] < 20 or side[1] < -.06 or side[2] > .07:
        bot.note("not flat or not seen, I stay"); return
    bot.note(bot.step_to(0, -.42, 0)); bot.note(bot.feel())
    front = spread(bot, .25, 1.8, -.3, .3)
    bot.note("floor ahead %s" % (front,))
    if front[0] > 50 and front[1] > -.06 and front[2] < .08:
        bot.note(bot.step_to(1.0, 0, 0)); bot.note(bot.where())
