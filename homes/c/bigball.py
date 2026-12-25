"""A big brown-orange ball on the floor: see it, stand before it, take it between both hands."""
import math, numpy as np
R=.12
def ball(bot,step=2,cam="head"):
    """middle of the ball by fitting a sphere to its visible pixels"""
    c=bot.camera(cam,step=step); p=np.asarray(c["picture"]).astype(float); q=np.asarray(c["points"])
    r,g,b=p[...,0],p[...,1],p[...,2]
    m=(r>50)&(r>1.7*g)&(r>1.7*b)&(q[...,2]>.035)&(q[...,2]<1.6)&np.isfinite(q).all(-1)&(np.abs(q[...,0])<3)
    x=q[m]
    if len(x)<25: return None
    # biggest clump
    s=x[::max(1,len(x)//300)]; n=[(np.linalg.norm(x-k,axis=1)<.14).sum() for k in s]
    k=s[int(np.argmax(n))]; x=x[np.linalg.norm(x-k,axis=1)<.2]
    A=np.c_[2*x,np.ones(len(x))]; y=(x**2).sum(1)
    try:
        f=np.linalg.lstsq(A,y,rcond=None)[0]; rad=math.sqrt(max(0,f[3]+(f[:3]**2).sum()))
    except Exception: rad=0
    if not .09<rad<.16: return [float(v) for v in x.mean(0)]+[-1,len(x)]
    return [float(v) for v in f[:3]]+[rad,len(x)]
def rnd(v): return None if v is None else [round(float(a),3) for a in v]
def approach(bot,turn=0,ahead=.42):
    for k in range(6):
        b=ball(bot); bot.note(("ball",rnd(b)))
        if b is None: return None
        if turn:
            # stand on a circle around the ball, turned by `turn`
            t=math.radians(turn); d=ahead+.25
            bot.step_to(b[0]-d*math.cos(t), b[1]-d*math.sin(t), turn); turn=0; continue
        if abs(b[0]-ahead)<.05 and abs(b[1])<.04: return b
        if b[0]>.8: bot.step_to(b[0]-ahead-.15,b[1],0)
        else: bot.step_to(b[0]-ahead,b[1],0)
    return b
def run(bot):
    b=approach(bot,25); bot.note(rnd(b)); bot.note(bot.where())
