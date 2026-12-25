"""walk along the course; keep a memory of what stands up from the floor and stay in the middle of the free lane"""
import math, numpy as np, see
FOLD_L,FOLD_R=[.5,.05,0,-1.,0,0,0],[.5,-.05,0,-1.,0,0,0]
class Memo:
    def __init__(s): s.o=np.zeros((0,3)); s.red=[]
    def look(s,bot):
        w=bot.where(); P,C=see.grid(bot,step=4)
        m=(P[:,0]>.5)&(P[:,0]<4.5)&(abs(P[:,1])<3)&(P[:,2]>.10+.015*P[:,0])&(P[:,2]<1.5)
        c,n=math.cos(w['heading']),math.sin(w['heading'])
        W=lambda Q:np.c_[w['x']+c*Q[:,0]-n*Q[:,1], w['y']+n*Q[:,0]+c*Q[:,1], Q[:,2]]
        s.o=s.o[(s.o[:,0]<w['x']+.8)&(s.o[:,0]>w['x']-.8)] if len(s.o) else s.o   # what I see now replaces what I remembered there
        s.o=np.r_[s.o,W(P[m])]
        k=np.round(s.o/[.05,.02,.1]).astype(int); _,i=np.unique(k,axis=0,return_index=True); s.o=s.o[i]
        r=(C[:,0]>150)&(C[:,1]<70)&(C[:,2]<70)&(P[:,0]<5)
        if r.sum()>5: s.red=W(P[r])
        return w
    def free(s,x0,x1,y,lo=-1.6,hi=4.6):
        """free interval around/nearest y between x0 and x1"""
        q=s.o[(s.o[:,0]>x0)&(s.o[:,0]<x1)][:,1]; e=np.sort(np.r_[lo,q[(q>lo)&(q<hi)],hi])
        g=[(a,b) for a,b in zip(e,e[1:]) if b-a>.28]
        return min(g,key=lambda t:max(0,t[0]+.2-y,y-t[1]+.2)) if g else None
def go(bot,memo,x_end,lane=None,v=.4,limit=60):
    """walk to x_end"""
    t0=bot.where()['seconds']; k=0; last=None; stuck=0
    while True:
        w=memo.look(bot) if k%3==0 else bot.where(); k+=1
        if w['x']>x_end: why="there";break
        if w['seconds']-t0>limit: why="time";break
        if len(memo.red) and w['x']>np.median(memo.red[:,0])+.35: why="over the red line";break
        f=memo.free(w['x']-.25,w['x']+1.6,w['y'] if lane is None else lane)
        n=memo.free(w['x']-.25,w['x']+.5,w['y'])
        if f is None: why="no free lane";break
        g=(f[0]+f[1])/2 if f[1]-f[0]<.9 else min(max(w['y'] if lane is None else lane,f[0]+.4),f[1]-.4)
        if n and n[1]-n[0]<.9: g=(n[0]+n[1])/2
        e=g-w['y']; b=bot.feel()
        if abs(b['lean_ahead_deg'])>14 or abs(b['lean_left_deg'])>12: why="leaning";break
        side=max(-.3,min(.3,1.8*e)); turn=max(-.5,min(.5,-1.8*w['heading']))
        near=memo.free(w['x']+.1,w['x']+.8,w['y'])
        fits=near and near[0]+.13<w['y']<near[1]-.13
        fwd=v*max(.35,1-3*abs(e)) if fits else 0.
        c,n_=math.cos(w['heading']),math.sin(w['heading'])
        bot.walk(fwd*c+side*n_,side*c-fwd*n_,turn)
        if k%30==0: bot.note("x %.2f y %.2f h %.2f lane %.2f..%.2f fwd %.2f side %.2f lean %s"%(w['x'],w['y'],w['heading'],*f,fwd,side,b['lean_left_deg']))
        bot.wait(.15)
    bot.stand(); bot.wait(.6); bot.note("ended: %s %s"%(why,bot.where())); return why

def tell(bot,m,dx=.3):
    x=bot.where()['x']; bot.note("floor view, left to right 3 .. -3, height in dm")
    P,C=see.grid(bot); w=bot.where(); c,n=math.cos(w['heading']),math.sin(w['heading'])
    X=w['x']+c*P[:,0]-n*P[:,1]; Y=w['y']+n*P[:,0]+c*P[:,1]
    for a in np.arange(x+1.2,x+5,dx):
        r=""
        for y in np.arange(4.6,-1.7,-.1):
            q=(abs(X-a)<dx/2)&(abs(Y-y)<.05); r+=("%x"%min(15,max(0,int(round(10*(P[q,2].max()-.012*(a-x))))))) if q.any() else " "
        bot.note("%5.1f |%s|"%(a,r))
