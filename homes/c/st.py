from bigball import *
def run(bot):
    for c in ("eyes","head"):
        k=bot.camera(c,step=60); bot.note([rnd(p) for p in np.asarray(k["points"])[::4,::4].reshape(-1,3)])
    f=bot.feel(); bot.note(f); bot.note(bot.where()); bot.wait(.5); bot.note(bot.feel())
    j=bot.joints(); bot.note({k:v[0] for k,v in j.items() if 'hip' in k or 'knee' in k or 'waist' in k or 'ankle' in k})
