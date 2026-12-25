import numpy as np, math
def blobs(bot,cam="eyes",step=2):
    """red things in my frame"""
    s=bot.camera(cam,step); P=np.asarray(s["points"]); C=np.asarray(s["picture"]).astype(int)
    m=(C[...,0]>110)&(C[...,1]<.35*C[...,0])&(C[...,2]<.35*C[...,0])&np.isfinite(P).all(2)
    Q=P[m]; V=np.argwhere(m)*step; K=C[m]; out=[]
    left=np.ones(len(Q),bool)
    while left.any():
        i=np.argmax(left); g=np.zeros(len(Q),bool); g[i]=True; n=0
        while g.sum()!=n:
            n=g.sum(); lo,hi=Q[g].min(0)-.025,Q[g].max(0)+.025
            g=left&((Q>lo)&(Q<hi)).all(1)
        left&=~g
        if g.sum()>=12: out.append(dict(n=int(g.sum()),mid=[round(float(v),3) for v in (Q[g].min(0)+Q[g].max(0))/2],size=[round(float(v),3) for v in np.ptp(Q[g],axis=0)],px=V[g].mean(0)[::-1].astype(int).tolist(),col=K[g].mean(0).astype(int).tolist()))
    return out
def run(bot):
    bot.note("where %s"%bot.where())
    for y in (0,.7):
        bot.move_joints({"waist_yaw":y},1.2); bot.wait(.4)
        for b in blobs(bot): bot.note("%s %s"%(y,b))
