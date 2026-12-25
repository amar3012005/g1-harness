"""what lies ahead, as numbers"""
import numpy as np
def grid(bot, x1=9., step=2):
    p=[];c=[]
    s=bot.camera("eyes",step); P=np.asarray(s["points"]).reshape(-1,3); C=np.asarray(s["picture"]).reshape(-1,3)
    ok=np.isfinite(P).all(1); return P[ok],C[ok]
def show(bot,x0=.4,x1=9.,dx=.2,w=1.6,dy=.2):
    P,C=grid(bot)
    ys=np.arange(w,-w-.01,-dy)
    bot.note("left: "+" ".join("%4.1f"%y for y in ys))
    for x in np.arange(x0,x1,dx):
        r=[]
        for y in ys:
            m=(abs(P[:,0]-x)<dx/2)&(abs(P[:,1]-y)<dy/2)
            r.append("%4d"%round(100*P[m,2].max()) if m.any() else "   .")
        bot.note("%4.1f: "%x+" ".join(r))
def run(bot):
    bot.note(str(bot.where())); show(bot)
