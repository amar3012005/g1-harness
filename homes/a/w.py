import see
def run(bot):
    see.show(bot,2.1,5.2,.3,3.6,.1)
    see.show(bot,2.1,5.2,.5,-1.,.1) if 0 else None
    P,C=see.grid(bot)
    import numpy as np
    for x in (2.2,3,3.8,4.6):
        r=[]
        for y in np.arange(-1.1,-3.3,-.1):
            m=(abs(P[:,0]-x)<.1)&(abs(P[:,1]-y)<.05)
            r.append("%.1f:%d/%s"%(y,100*P[m,2].max(),C[m].mean(0).astype(int).tolist()) if m.any() else "%.1f:-"%y)
        bot.note(str(x)+" "+" ".join(r))
