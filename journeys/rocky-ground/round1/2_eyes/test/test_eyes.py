"""Invented world: ray-cast ground with rocks, stones, holes, pole. Not the real one."""
import sys, os, time, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skill"))
import eyes

rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
HOLES = [(1.6, .3, .2), (3.0, -.4, .25), (4.6, .2, .22)]
ROCKS = [(2.2, -.5, .3, .08), (3.6, .7, .25, .25), (5.2, -.4, .3, .12)]
ROUGH = float(sys.argv[2]) if len(sys.argv) > 2 else 0.
TILT = float(sys.argv[3]) if len(sys.argv) > 3 else 0.
F = [(rng.uniform(4,16),rng.uniform(0,6.3),rng.uniform(0,6.3)) for _ in range(12)]
STONES = [[1.3, -.25, .06, .08], [2.6, .35, .05, .07], [4.0, -.1, .07, .1]]
POLE = (6.8, .6)

class Bot:
    def __init__(s): s.p=[0,0,0.]; s.t=0.; s.g0=0.; s.mode=None; s.notes=[]; s.vis=1; s.bottom=True; s.g0=s.h(0,0)
    def h(s,x,y):
        x=np.asarray(x,float); y=np.asarray(y,float)
        z=.015*np.sin(1.7*x)+.012*np.sin(2.3*y+x)+.03*x*.5
        for w,d,q in F: z=z+ROUGH*.4*np.sin(w*(x*np.cos(d)+y*np.sin(d))+q)
        for a,b,r,q in ROCKS: z=np.where(np.hypot(x-a,y-b)<r,z+q,z)
        for a,b,r,q in STONES: z=np.where(np.hypot(x-a,y-b)<r,z+q*np.sqrt(np.clip(1-(np.hypot(x-a,y-b)/r)**2,0,1))**.5,z)
        for a,b,r in HOLES: z=np.where(np.hypot(x-a,y-b)<r,z-.35,z)
        return z-s.g0
    def room(s,a,l):
        c,q=math.cos(s.p[2]),math.sin(s.p[2]); return s.p[0]+c*a-q*l, s.p[1]+q*a+c*l
    def feel(s): return {} if s.mode=="empty" else dict(lean_ahead_deg=2.,lean_left_deg=float("nan"),falling_ahead_deg_s=rng.normal(0,20),falling_left_deg_s=3.,foot_in_air="none")
    def where(s): return dict(x=s.p[0],y=s.p[1],heading=s.p[2],seconds=s.t)
    def note(s,x): s.notes.append((round(s.t,1),x))
    def look(s):
        if s.mode=="empty": return {}
        me=[s.p[0]+rng.normal(0,.007),s.p[1]+rng.normal(0,.007),s.p[2]+rng.normal(0,.004)]
        feet=float(s.h(s.p[0],s.p[1])); s.feet=feet
        ah=np.arange(65)*.05; le=np.arange(53)*.05-1.3
        ss=(np.arange(3)-1)*.016
        A=(ah[:,None]+ss)[:,None,:,None]; L=(le[:,None]+ss)[None,:,None,:]
        A,L=np.broadcast_arrays(A,L); X,Y=s.room(A,L); Z=s.h(X,Y)-feet
        H=1.2; r=np.hypot(A,L)+1e-6; vis=np.ones(Z.shape,bool)
        for f in np.linspace(.03,.985,45):     # line of sight
            xs,ys=s.room(A*f,L*f); vis&=(s.h(xs,ys)-feet) <= H+(Z-H)*f+.004
        vis&=(np.abs(np.arctan2(L,A+1e-6))<1.0)&(r>.28)
        if not s.bottom:
            for a,b,q in HOLES: vis&=~(np.hypot(X-a,Y-b)<q)
        Z=Z+rng.normal(0,1,Z.shape)*.0022*r**2
        Z=np.where(rng.random(Z.shape)<.001,Z+rng.normal(0,.3,Z.shape),Z)
        Z=np.where(vis&(rng.random(Z.shape)>.1*r/3),Z,np.nan)
        import warnings; warnings.simplefilter("ignore")
        f=lambda q:q(Z.transpose(0,1,2,3).reshape(65,53,9),axis=2)
        g,lo,hi=f(np.nanmean),f(np.nanmin),f(np.nanmax)
        g[2:8,6:9]=.7; hi[2:8,6:9]=.75; lo[2:8,6:9]=.6     # my hand
        g[2:6,28:32]=.1; hi[2:6,28:32]=.12                  # swinging foot
        pic=np.zeros((240,320,3),np.uint8)+np.array([125,95,70],np.uint8); pts=np.full((240,320,3),np.nan)
        v=(np.arange(240)-119.5)/156; u=(159.5-np.arange(320))/156
        d=np.where(v>.02,1.2/np.maximum(v,.02),np.nan); V=np.repeat(d[:,None],320,1)
        pts[...,0]=V+.05; pts[...,1]=V*u; pts[...,2]=1.2-V*v[:,None]; pts[V>5]=np.nan
        def paint(x,y,rad,z0,z1):
            dx,dy=x-s.p[0],y-s.p[1]; c,q=math.cos(s.p[2]),math.sin(s.p[2]); a,l=c*dx+q*dy-.05,-q*dx+c*dy
            if a<.15: return
            m=(np.abs(u*a-l)<rad)[None,:]&((1.2-a*v<z1)&(1.2-a*v>z0))[:,None]
            pic[m]=[230,110,20]; D=a-rad
            P=np.stack(np.broadcast_arrays(D+.05,(D*u)[None,:],(1.2-D*v)[:,None]),2)+rng.normal(0,.0022*D*D,(240,320,3))
            pts[m]=P[m] if D<5 else np.nan
        paint(2.5,-.9,.12,0,.15)       # orange stone
        paint(*POLE,.04,0,1.3)
        g,lo,hi=(q+math.radians(TILT)*(math.sin(s.t*6)*ah[:,None]+math.cos(s.t*5)*le[None]) for q in (g,lo,hi))
        k=dict(ground=g,lowest=lo,highest=hi,ahead=ah,left=le,picture=pic,points=pts,me=me,seconds=s.t)
        if s.mode=="nan": k.update(ground=g*np.nan,lowest=g*np.nan,highest=g*np.nan,points=pts*np.nan,picture=pic*0)
        if s.mode=="nokeys": k={"ground":g}
        return k

def cells(x,y,r): return np.hypot(eyes._GX-x,eyes._GY-y)<r
def run(bottom):
    b=Bot(); b.bottom=bottom; mem={}; T=[]; ge=[]; flick=[]; last=None; notok=0; dirs=[]
    path=[(0,0),(1,0),(2.2,-.05),(3.1,.25),(4.1,.35),(5.1,.6),(6.35,.6)]; moved=False; pk={}
    k=0
    while path:
        tx,ty=path[0]; dx,dy=tx-b.p[0],ty-b.p[1]; d=math.hypot(dx,dy)
        if d<.03: path.pop(0); continue
        b.p[2]+=np.clip((math.atan2(dy,dx)-b.p[2]),-.03,.03)
        b.p[0]+=.02*dx/d; b.p[1]+=.02*dy/d; b.t+=.1; k+=1
        b.mode={60:"nan",61:"nan",80:"empty",90:"nokeys"}.get(k)
        if b.p[0]>2.0 and not moved: STONES[1][0]+=.3; STONES[1][1]-=.25; moved=True
        t0=time.perf_counter(); s=None
        look=b.look(); real=b.look; b.look=lambda:look
        t0=time.perf_counter(); s=eyes.see(b,mem); T.append(time.perf_counter()-t0); b.look=real
        assert set(s)=={"seconds","me","map_height","map_kind","ground_here","map_ok","pole_xy","pole_sure","lean","tipping"}
        assert s["map_height"].shape==s["map_kind"].shape==(201,121) and np.isfinite(s["lean"]+s["pole_xy"]+s["me"]+[s["ground_here"]]).all()
        assert not ((s["map_kind"]==1)&np.isnan(s["map_height"])).any()
        ge.append(s["ground_here"]-float(b.h(*b.p[:2]))); notok+=not s["map_ok"]
        if k==60: assert not s["map_ok"]
        if s["pole_sure"] not in pk: pk[s["pole_sure"]]=(round(b.t,1),[round(v,2) for v in s["pole_xy"]])
        a=(np.hypot(eyes._GX-b.p[0]-.6,eyes._GY-b.p[1])<.4)
        if last is not None: flick.append((last[a]!=s["map_kind"][a]).mean())
        last=s["map_kind"]
    K,M=s["map_kind"],s["map_height"]; tr=b.h(eyes._GX,eyes._GY); near=mem["eyes"]["best"]<1.2
    print("bottom seen",bottom,"| ms mean %.1f p95 %.1f max %.1f"%(1e3*np.mean(T),1e3*np.percentile(T,95),1e3*max(T)),"not ok",notok,"/",k)
    print(" ground_here err med %.3f max %.3f"%(np.median(np.abs(ge)),np.max(np.abs(ge))),"height err near med %.4f p90 %.4f"%tuple(np.nanpercentile(np.abs(M-tr)[near],[50,90])))
    print(" kind change per look %.3f"%np.mean(flick),"pole",pk,"end",s["pole_xy"],s["pole_sure"],"truth",POLE)
    show=lambda n,m:print("  %-14s"%n,np.bincount(K[m],minlength=6))
    for h in HOLES: show("hole",cells(*h[:2],h[2]-.04))
    for r in ROCKS: show("rock %.2f"%r[3],cells(*r[:2],r[2]-.08))
    for r in STONES: show("stone",cells(r[0],r[1],r[2]-.01))
    plain=near.copy()
    for q in HOLES+ROCKS+[tuple(z) for z in STONES]+[(*POLE,.05),(2.6,.35,.05)]: plain&=~cells(q[0],q[1],q[2]+.1)
    show("plain near",plain); print("  errors",mem["eyes"]["errors"],"notes",b.notes,"cam",mem["eyes"]["cam"])
    if moved: STONES[1][:2]=[2.6,.35]
run(True); run(False)
b=Bot(); b.mode="nan"; m={}
for _ in range(15): b.t+=.1; s=eyes.see(b,m)
print("all NaN:",s["map_ok"],s["pole_sure"],s["pole_xy"],np.bincount(s["map_kind"].ravel()),m["eyes"]["errors"])
