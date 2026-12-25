"""My own invented grounds and a walking body with the errors measured in my reports (no physics):
how often would a foot land on a hole, a rock or a loose stone? For comparing two versions of legs only."""
import sys, math, importlib.util, os, time
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('VECLIB_MAXIMUM_THREADS','1')
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
C=.025; NX,NY=int(12/C),int(8/C)          # fine truth grid x -1.5..10.5, y -4..4
GX,GY=np.meshgrid(-1.5+C*np.arange(NX),-4+C*np.arange(NY),indexing='ij')
class World:
    def __init__(s,seed):
        r=np.random.default_rng(seed+5000); s.pole=(r.uniform(6.7,7.1),r.uniform(-.8,.8))
        z=np.zeros((NX,NY))
        for _ in range(12):
            a=r.uniform(0,6.28); k=r.uniform(1,5); z+=r.uniform(0,.005)*np.sin(k*(GX*math.cos(a)+GY*math.sin(a))+r.uniform(0,6.28))
        s.kind=np.zeros((NX,NY),np.int8); put=[]
        def place(rad):
            for _ in range(60):
                x,y=r.uniform(.8,7.9),r.uniform(-2.2,2.2)
                if math.hypot(x,y)<.75+rad or math.hypot(x-s.pole[0],y-s.pole[1])<.55+rad: continue
                if any(math.hypot(x-a,y-b)<rad+c+.03 for a,b,c in put): continue
                put.append((x,y,rad)); return x,y
        def blob(x,y,rad,el):
            a=r.uniform(0,3.14); u=(GX-x)*math.cos(a)+(GY-y)*math.sin(a); v=(-(GX-x)*math.sin(a)+(GY-y)*math.cos(a))/el
            th=np.arctan2(v,u); return np.hypot(u,v)<rad*(1+.12*np.sin(3*th+r.uniform(0,6)))
        for _ in range(r.integers(8,13)):
            rad=r.uniform(.16,.28); p=place(rad)
            if p: b=blob(*p,rad,1); z[b]-=r.uniform(.2,.35); s.kind[b]=1
        for _ in range(r.integers(13,20)):
            rad=r.uniform(.1,.3); p=place(rad)
            if p: b=blob(*p,rad,r.uniform(.65,1)); z[b]+=r.uniform(.06,.16); s.kind[b]=2
        for _ in range(r.integers(9,15)):
            p=place(.04)
            if p: b=np.hypot(GX-p[0],GY-p[1])<.04; z[b]+=.06; s.kind[b]=3
        s.z=z; s.put=put
    def ij(s,x,y): return np.clip(np.rint((np.asarray(x)+1.5)/C).astype(int),0,NX-1),np.clip(np.rint((np.asarray(y)+4)/C).astype(int),0,NY-1)
class Over(RuntimeError): pass
FA,FL=np.meshgrid(np.linspace(-.1,.1,9),np.linspace(-.03,.03,4))
class Bot:
    def __init__(b,w,seed):
        b.w=w; b.r=np.random.default_rng(seed*7+1); b.t=0.; b.p=np.zeros(3); b.v=np.zeros(3); b.q=[]; b.cmd=np.zeros(3)
        b.on=False; b.ph=0.; b.bias=np.zeros(3); b.run=0; b.running=False; b.drift=b.r.normal(0,.012,2); b.hits=[]; b.notes=[]; b.track=[]; b.runm=0; b.last=[0,0]; b.moved=0; b.log=[]
        b.feet=[]
    def now(b):
        sw=0.; yo=0.
        if b.on: sw=(.06 if not b.running else .02)*math.sin(2*math.pi*b.ph); yo=.03*math.cos(2*math.pi*b.ph)
        x,y,h=b.p; return x-sw*math.sin(h),y+sw*math.cos(h),h+yo
    def meas(b):
        x,y,h=b.now(); return x*(1+b.drift[0])+b.r.normal(0,.008),y+b.drift[1]*x+b.r.normal(0,.008),h+b.r.normal(0,.008)
    def where(b): x,y,h=b.meas(); return dict(x=x,y=y,heading=h,seconds=b.t)
    def feel(b):
        f=b.ph%.5; air='none' if not b.on or f<.08 else ('right' if b.ph<.5 else 'left')
        k=1. if b.on else .1
        return dict(lean_ahead_deg=3+b.r.normal(0,1),lean_left_deg=b.r.normal(0,1),falling_ahead_deg_s=k*b.r.normal(0,20),falling_left_deg_s=k*b.r.normal(0,12),turning=b.v[2],foot_in_air=air)
    def look(b):
        me=b.meas(); x,y,h=b.now(); ah=.05*np.arange(65); lf=-1.3+.05*np.arange(53)
        A,L=np.meshgrid(ah,lf,indexing='ij'); c,s=math.cos(h),math.sin(h)
        i,j=b.w.ij(x+c*A-s*L,y+s*A+c*L); z=b.w.z[i,j]; g0=b.w.z[b.w.ij(x,y)] if b.w.kind[b.w.ij(x,y)]==0 else 0
        ch=1.2; d=np.hypot(A,L)+1e-6
        vis=(np.abs(np.arctan2(L,A-.05))<math.radians(38))&(d>.28)
        for f in np.linspace(.1,.98,40):       # anything between eye and cell
            i,j=b.w.ij(x+c*A*f-s*L*f,y+s*A*f+c*L*f); vis&=b.w.z[i,j]<=ch+(z-ch)*f+.012
        z=np.where(vis&(b.r.random(z.shape)>.02),z-g0+b.r.normal(0,1,z.shape)*.0012*(1+d*d)+b.r.normal(0,.006)*A+b.r.normal(0,.006)*L,np.nan)
        lo=z-.004; hi=z+.004
        return dict(ground=z,lowest=lo,highest=hi,ahead=ah,left=lf,picture=None,points=None,me=list(me),seconds=b.t)
    def walk(b,f,l=0,t=0):
        top=2.5 if b.run or b.running else .7
        b.q.append((b.t+.25,np.array([min(max(f,-.4),top),l,t]))); b.log.append((round(b.t,2),f,l,t)); b.on=True
    def steps(b,lift=None,period=None,crouch=None,run=None):
        if run is not None: b.run=run
    def stand(b):
        b.q=[(b.t,np.zeros(3))]; b.running=False; b.run=0
        roll=.12*b.v[0]/.4; h=b.p[2]; b.p[0]+=roll*math.cos(h); b.p[1]+=roll*math.sin(h); b.v[:]=0; b.cmd[:]=0; b.q=[]; b.wait(.3); b.on=False
    def note(b,t): b.notes.append((round(b.t,1),t))
    def arms(b,*a,**k): pass
    hands=waist=foot_height=arms
    def wait(b,s):
        for _ in range(max(1,int(round(s/.02)))): b.step(.02)
    def step(b,dt):
        b.t+=dt
        if b.t>90: raise Over('time')
        while b.q and b.q[0][0]<=b.t: b.cmd=b.q.pop(0)[1]
        if b.run and b.cmd[0]>.8: b.running=True
        if not b.on: return
        goal=b.cmd.copy()
        if b.running:
            goal[0]*=.72; goal[1]=0; goal[2]*=.8
            if b.v[0]<.62 and b.cmd[0]<.8: b.running=False
        else:
            f=goal[0]; goal[0]=.95*f if f>.13 else (f-.1)*.5 if f>-.15 else .55*f+.05
            goal[1]=.6*goal[1]-.13*goal[2]
        acc=np.array([.72 if b.running else 1.,1.,4.])*dt
        b.v+=np.clip(goal-b.v,-acc,acc)
        b.bias+=-b.bias*dt/.6+b.r.normal(0,1,3)*np.array([.03,.035,.09])*math.sqrt(2*dt/.6)
        v=b.v+b.bias; h=b.p[2]+.5*v[2]*dt
        d=np.array([v[0]*math.cos(h)-v[1]*math.sin(h),v[0]*math.sin(h)+v[1]*math.cos(h),v[2]])*dt; b.p+=d; b.moved+=math.hypot(d[0],d[1])
        if b.running: b.runm+=math.hypot(d[0],d[1])
        old=b.ph; b.ph=(b.ph+dt/(1.1 if not b.running else .7))%1
        side=0
        if (old<.5)!=(b.ph<.5): side=1 if b.ph<.5 else -1     # ph<.5: right in air, so left just landed
        if side:
            x,y,h=b.p; o=side*(.145 if not b.running else .11)+b.r.normal(0,.024); a=.04+b.r.normal(0,.03); fh=h+b.r.normal(0,.1)
            fx,fy=x+a*math.cos(h)-o*math.sin(h),y+a*math.sin(h)+o*math.cos(h); b.feet.append((b.t,side,fx,fy,fh))
            i,j=b.w.ij(fx+FA*math.cos(fh)-FL*math.sin(fh),fy+FA*math.sin(fh)+FL*math.cos(fh)); k=b.w.kind[i,j]
            for n,name,thr in((1,'hole',.25),(2,'rock',.12),(3,'loose',.1)):
                if (k==n).mean()>thr: b.hits.append((name,round(b.t,1),round(float(fx),2),round(float(fy),2),bool(b.running),round(float((k==n).mean()),2)))
def one(a):
    path,seed,n,kv=a; w=World(seed); b=Bot(w,seed*10+n); legs=load(path,'legs_x'); [setattr(legs,k,eval(v)) for k,v in kv]; eyes=load(HERE+'/../before/eyes.py','eyes_x'); mem={}; end='?'
    try:
        while True:
            seen=eyes.see(b,mem); x,y,h=b.p; d=math.hypot(w.pole[0]-x,w.pole[1]-y); m=mem.setdefault('_p',{})
            if d<5: m['m']=1
            if 'm' in m: seen['pole_xy']=list(w.pole); seen['pole_sure']='measured'
            else: a=math.atan2(w.pole[1]-y,w.pole[0]-x); seen['pole_xy']=[x+6.6*math.cos(a),y+6.6*math.sin(a)]; seen['pole_sure']='direction'
            b.track.append((b.t,*b.p))
            if legs.act(b,seen,mem)=='done': end=mem['legs']['result']; break
    except Over: end='time'
    d=math.hypot(w.pole[0]-b.p[0],w.pole[1]-b.p[1])
    return dict(seed=seed,end=end,t=b.t,d=d,hits=b.hits,notes=b.notes,run=b.runm/max(b.moved,.1),err=mem['legs'].get('errors'),track=b.track,feet=b.feet,log=b.log)
if __name__=='__main__':
    from multiprocessing import Pool
    path=os.path.abspath(sys.argv[1]); N=int(sys.argv[2]); seeds=range(N)
    t0=time.time(); KV=[tuple(a.split('=')) for a in sys.argv[3:] if '=' in a]; print(KV)
    with Pool(9) as p: R=p.map(one,[(path,s,0,KV) for s in seeds],chunksize=1)
    f=lambda n:sum(any(h[0]==n for h in r['hits']) for r in R)
    T=np.array([r['t'] for r in R]); 
    print(os.path.basename(path),'n',N,'reached',sum(r['end']=='reached' for r in R),'runs with hole',f('hole'),'rock',f('rock'),'loose',f('loose'),'| hole or rock',sum(any(h[0]!='loose' for h in r['hits']) for r in R),'| time median %.1f mean %.1f p90 %.1f'%(np.median(T),T.mean(),np.percentile(T,90)),'run share %.2f'%np.mean([r['run'] for r in R]),'hits while running',sum(h[4] for r in R for h in r['hits']),'err',sum(r['err'] or 0 for r in R),'wall %.0f'%(time.time()-t0))
    if '-v' in sys.argv:
        for r in R:
            bad=[h for h in r['hits'] if h[0]!='loose']
            if bad or r['end']!='reached' or r['t']>32 or r['err']: print(r['seed'],r['end'],round(r['t'],1),round(r['d'],2),bad[:4],[n for n in r['notes'] if 'legs' in n[1]][1:5])
