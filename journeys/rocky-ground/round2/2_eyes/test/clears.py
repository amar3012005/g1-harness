"""How long does a false danger stay after the looks become right again? Injected 1.0 m ahead for n looks, walking 0.2 m/s."""
import sys,warnings; warnings.simplefilter('ignore')
from measure import *
E=load(sys.argv[1])
for name,h,size in (('stone 6 cm',.06,2),('rock 20 cm',.20,3),('pit 20 cm',-.20,3),('dark gap',None,5),('level off 5 cm, 40 cells',.05,7)):
  for n in (1,3,6,12):
    T=[]
    for sd in range(3):
        w=World(sd,0,0,0,bump=.03,short=True); b=Bot(w,sd); mem={}; real=b.look; on=[False]
        def look():
            q=real()
            if on[0]:
                i=int(round((spot-b.p[0])/.05)); k=size//2
                for a in ('ground','lowest','highest'):
                    z=q[a]; c=(slice(i-k,i-k+size),slice(26-k,26-k+size)); z[c]=np.nan if h is None else z[c]+h
            return q
        b.look=look
        for _ in range(12): E.see(b,mem); b.go(.1,0)
        spot=b.p[0]+1.0; on[0]=True
        for _ in range(n): s=E.see(b,mem); b.go(.1,.2)
        on[0]=False; t0=b.t-.1; t=None
        m=(np.abs(E._GX-spot)<.3)&(np.abs(E._GY)<.3)
        last=0. if not (s['map_kind'][m]>=3).any() else None
        if last is None:
            for _ in range(100):
                s=E.see(b,mem)
                if (s['map_kind'][m]>=3).any(): last=b.t-t0
                b.go(.1,.2)
            last=last or 0
        T.append(last)
    print(sys.argv[1],name,f'{n} wrong looks: gone after',np.round(T,1),'s',flush=True)
