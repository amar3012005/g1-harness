"""Take a thing I pointed at."""
import numpy as np, math
def take(bot, ahead, left, up):
    n=bot.note
    n(("target",ahead,left,up,"where",bot.where()))
    r=lambda a:np.round(np.array(a,float),2).tolist()
    n(("hand",bot.hand("left"),bot.hand("right"),bot.fingers("left"))); n(bot.feel())
    n({k:r(v) for k,v in bot.joints().items()})
    for c in ("eyes","head"):
        P=np.asarray(bot.camera(c)["points"]); n((c,P.shape,r(np.nanmin(P,(0,1))),r(np.nanmax(P,(0,1)))))
    d=math.hypot(ahead,left); w0=bot.where()
    n(("goto returns",bot.go_to(ahead*(1-.55/d),left*(1-.55/d),facing=math.degrees(math.atan2(left,ahead)))))
    w=bot.where(); n(("where",w))
    a=w0["heading"]; 
    X=w0["x"]+ahead*math.cos(a)-left*math.sin(a); Y=w0["y"]+ahead*math.sin(a)+left*math.cos(a)
    b=w["heading"]; dx,dy=X-w["x"],Y-w["y"]
    p=(dx*math.cos(b)+dy*math.sin(b),-dx*math.sin(b)+dy*math.cos(b)); n(("thing now",r(p)))
    for c in ("eyes","head"):
        s=bot.camera(c); P=np.asarray(s["points"]).reshape(-1,3); C=np.asarray(s["picture"]).reshape(-1,3)
        k=np.hypot(P[:,0]-p[0],P[:,1]-p[1])<.25; Q=P[k]
        n((c,len(P),int(k.sum())))
        for z in np.arange(up-.25,up+.25,.02):
            m=np.abs(Q[:,2]-z)<.01
            if m.any(): q=Q[m]; n((round(float(z),2),int(m.sum()),r(np.percentile(q[:,0],[2,50,98])),r(np.percentile(q[:,1],[2,50,98])),np.median(C[k][m],0).round(2).tolist()))
