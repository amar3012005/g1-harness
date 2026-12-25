"""python measure.py [folder of eyes.py] : numbers over many invented grounds"""
import sys, math, time, importlib.util, numpy as np, warnings
from pathlib import Path
from world import World, Bot
ROOT=Path(__file__).resolve().parents[1]
def load(p):
    sp=importlib.util.spec_from_file_location('eyes_'+Path(p).name,ROOT/p/'eyes.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def run(E,seed,wk={},bk={},dt=.1,v=.5,stop=.6,on_look=None):
    w=World(seed,**wk); b=Bot(w,seed,**bk); mem={}; out=dict(good=[],share={k:[] for k in range(6)},ms=[],false=[],pole_first=None,ok=[],notgood_run={},spread=[],strip=[])
    X,Y=E._GX,E._GY; seenbad={}; life=[]
    near=np.zeros(X.shape,bool)
    for k,p,r,h in w.things: near|=np.hypot(X-p[0],Y-p[1])<r+.10
    near|=np.hypot(X-w.pole[0],Y-w.pole[1])<.10
    for n in range(400):
        t0=time.perf_counter(); s=E.see(b,mem); out['ms'].append(1e3*(time.perf_counter()-t0)-getattr(b,'cost',0))
        D=math.dist(b.p[:2],w.pole); K=s['map_kind']; me=b.p
        ex,ey=b.err[:2]; d=np.hypot(X-ex-me[0],Y-ey-me[1])
        if ex or ey:
            near=np.zeros(X.shape,bool)
            for k,p,r,h in w.things: near|=np.hypot(X-ex-p[0],Y-ey-p[1])<r+.10
            near|=np.hypot(X-ex-w.pole[0],Y-ey-w.pole[1])<.10
        ahead=(X-me[0]-ex)*math.cos(me[2])+(Y-me[1]-ey)*math.sin(me[2])
        m=(d<2)&(K>0)&~near&(ahead>.3)
        out['good'].append((K[m]==1).mean()); out['false'].append((K[m]>=3).mean()); out['ok'].append(s['map_ok'])
        for q in range(6): out['share'][q].append((K[m]==q).mean())
        side=-(X-me[0]-ex)*math.sin(me[2])+(Y-me[1]-ey)*math.cos(me[2])
        out['strip'].append(((K>=3)&m&(np.abs(side)<.25)&(ahead<1.2)).any())
        F=(K>=3)&~near&(d<2)&(ahead>.3)
        for c in zip(*np.nonzero(F)): seenbad.setdefault(c,b.t)
        for c in [c for c in seenbad if not F[c]]:
            life.append(b.t-seenbad.pop(c))
        if s['pole_sure']=='measured':
            if out['pole_first'] is None: out['pole_first']=D
            px,py=s['pole_xy']; T=(K==5)&(np.hypot(X-px,Y-py)<.5)
            if D<2.8 and T.any(): out['spread'].append(np.hypot(X-px,Y-py)[T].max())
            out['pole_err']=math.dist((px-ex,py-ey),w.pole)
        if D<stop: break
        b.go(dt,v if b.t>=1 else 0,.8*max(-.4,min(.4,math.atan2(w.pole[1]-b.p[1],w.pole[0]-b.p[0])-b.p[2])) if b.t>=1 else 0)
        if on_look: on_look(s,b,w)
    out['life']=life; out['mem']=mem; out['w']=w; out['bot']=b
    return out
def missed(E,seed,wk={},bk={},**kw):
    """each hole / rock when first within 1.0 m ahead and 0.6 m beside me: recognised in its middle?"""
    res=[]; done=set(); X,Y=E._GX,E._GY
    def f(s,b,w):
        c,n=math.cos(b.p[2]),math.sin(b.p[2])
        for q,(k,p,r,h) in enumerate(w.things):
            dx,dy=p[0]-b.p[0],p[1]-b.p[1]; a=c*dx+n*dy; l=-n*dx+c*dy
            if q in done or not (r+.3<a<r+.8 and abs(l)<.8): continue
            done.add(q); K=s['map_kind'][np.hypot(X-p[0]-b.err[0],Y-p[1]-b.err[1])<max(r,.05)]
            if k=='hole':     # middle known as hole, and no good ground inside it
                I=s['map_kind'][np.hypot(X-p[0]-b.err[0],Y-p[1]-b.err[1])<r-.05]; hit=(I==4).any() and (I==1).mean()<.1
            else: hit=(K>=2).mean()>(.99 if r<.06 else .35)  or (k=='stone' and (K>=2).any())
            hard=(K>=3).any() if k!='hole' else hit
            res.append((k,bool(hit),bool(hard),r,h,(K==1).mean()))
    o=run(E,seed,wk,bk,on_look=f,**kw); return res,o
if __name__=='__main__':
    warnings.simplefilter('ignore')
    E=load(sys.argv[1] if len(sys.argv)>1 else 'skill'); N=int(sys.argv[2]) if len(sys.argv)>2 else 8
    for name,wk,bk,kw in (('bare 3cm',dict(holes=0,rocks=0,stones=0),{},{}),('bare 4cm',dict(holes=0,rocks=0,stones=0,bump=.04),dict(sway=5.),{}),
        ('bare 3cm slow look .25s',dict(holes=0,rocks=0,stones=0),{},dict(dt=.25)),('bare, sway not corrected',dict(holes=0,rocks=0,stones=0),dict(left_over=1.),{}),
        ('things 3cm',{},{},{}),('things 4cm sway5 half left',dict(bump=.04),dict(sway=5.,left_over=.5),{})):
        R=[];O=[]
        for sd in range(N): r,o=missed(E,sd,wk,bk,**kw); R+=r;O.append(o)
        cat=lambda k: np.concatenate([o[k] for o in O]) if any(len(o[k]) for o in O) else np.array([np.nan])
        print(f"{name:28s} good {100*cat('good').mean():5.1f}% (worst look {100*cat('good').min():.0f}) kinds2-5 "+' '.join(f"{100*np.mean(np.concatenate([o['share'][q] for o in O])):.2f}" for q in (2,3,4,5))+
          f" | way shut {100*cat('strip').mean():.0f}% | false life med {np.median(cat('life')):.2f} p90 {np.percentile(cat('life'),90):.2f}s n{len(cat('life'))} | pole@{np.mean([o['pole_first'] or 0 for o in O]):.2f} spread {np.nanmax(cat('spread')):.2f} err {np.max([o.get('pole_err',9) for o in O]):.3f} | ok {100*cat('ok').mean():.0f}% errors {sum(len(o['mem']['eyes']['errors']) for o in O)}")
        for k in ('hole','rock','stone'):
            q=[x for x in R if x[0]==k]
            if q: print(f"      {k}: {len(q)} met, missed {sum(not x[1] for x in q)}, without any 3-5 cell {sum(not x[2] for x in q)}", [(round(x[3],2),round(x[4],2),round(x[5],2)) for x in q if not x[1]][:6])
