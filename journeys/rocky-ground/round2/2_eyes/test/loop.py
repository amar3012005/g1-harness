"""Eyes together with last round's legs (before/legs.py) on invented ground: where does it stall, and over which cells?
The body here only follows the measured speeds; it cannot fall."""
import sys, math, time, numpy as np, warnings
from world import World, Bot
from measure import load, ROOT
import importlib.util
sp=importlib.util.spec_from_file_location('oldlegs',ROOT/'before/legs.py'); L=importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
SLOW=len(sys.argv)>4
class Walker(Bot):
    def __init__(s,*a,**k): super().__init__(*a,**k); s.cmd=np.zeros(3); s.on=False; s.vel=np.zeros(3)
    def walk(s,v,l=0,w=0): s.cmd=np.array([v,l,w],float); s.on=True
    def stand(s): s.on=False; s.wait(.3)
    def steps(s,**k): pass
    def foot_height(s,*a): pass
    def wait(s,dt):
        n=max(1,round(dt/.02))
        for _ in range(n):
            s.t+=.02; v,l,w=s.cmd if s.on else (0,0,0)
            rv,rl=L._real(dict(drift=(-.05,0.),gain=1.),np.array([[v,l,w]])) if s.on else (np.zeros(1),np.zeros(1))
            if s.on and SLOW and 0<v<.17: rv=np.array([.0]); rl=rl*.3      # on rough ground a slow command does not carry me
            s.vel+=np.clip(np.array([rv[0],rl[0],w])-s.vel,-.04,.04); c,n2=math.cos(s.p[2]),math.sin(s.p[2])
            d=np.array([c*s.vel[0]-n2*s.vel[1],n2*s.vel[0]+c*s.vel[1]])*.02; s.p[:2]+=d; s.p[2]+=s.vel[2]*.02
            s.err[:2]+=np.hypot(*d)*s.drift*np.array([math.cos(s.a),math.sin(s.a)])
        s.moving=s.on; s.v=s.vel[0]
        if s.t>90: raise RuntimeError('over')
    def feel(s):
        f=super().feel(); q=(s.t%1.1)/1.1; f['foot_in_air']='none' if not s.on or q%.5<.07 else ('left' if q<.5 else 'right'); return f
def go(E,seed,wk={},bk={},verbose=False):
    w=World(seed,**wk); b=Walker(w,seed,**bk); mem={}; way=[]; bad=[]
    X,Y=E._GX,E._GY; near=np.zeros(X.shape,bool)
    for k,p,r,h in w.things: near|=np.hypot(X-p[0],Y-p[1])<r+.12
    near|=np.hypot(X-w.pole[0],Y-w.pole[1])<.10
    try:
        while True:
            s=E.see(b,mem)
            way.append((b.t,*b.p)); K=s['map_kind']; d=np.hypot(X-b.p[0],Y-b.p[1]); m=(d<1)&~near
            bad.append(((K>=3)&m).sum())
            if L.act(b,s,mem)=='done': break
    except RuntimeError: pass
    way=np.array(way); D=math.dist(b.p[:2],w.pole)
    # longest time on one spot
    st=0
    for i in range(0,len(way),5):
        far=np.nonzero(np.hypot(way[i:,1]-way[i,1],way[i:,2]-way[i,2])>.3)[0]; e=way[i+far[0],0] if len(far) else way[-1,0]
        if e-way[i,0]>st: st=e-way[i,0]; at=way[i,1:3]
    return dict(t=b.t,left=D,res=mem['legs'].get('result'),stall=st,at=at,bad=np.mean(bad),notes=[n for n in b.notes if 'legs' in n[1]],mem=mem,b=b,w=w,s=s)
if __name__=='__main__':
    warnings.simplefilter('ignore'); E=load(sys.argv[1])
    for sd in map(int,sys.argv[2].split(',')):
        for wk,bk in ((dict(),dict()),(dict(short=True),dict(left_over=.5)))[int(sys.argv[3]):int(sys.argv[3])+1]:
            o=go(E,sd,wk,bk); print(sys.argv[1],sd,wk,o['res'],f"t {o['t']:.0f} left {o['left']:.2f} longest stall {o['stall']:.0f}s at {o['at'].round(1)} false bad cells within 1 m {o['bad']:.2f}",[(round(t),n[6:50]) for t,n in o['notes'][2:8]],flush=True)
