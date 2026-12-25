import sys,warnings; warnings.simplefilter('ignore')
from loop import *
E=load(sys.argv[1]); w=World(0); b=Walker(w,0); mem={}
for n in range(60):
    s=E.see(b,mem); L.act(b,s,mem); m=mem['legs']
    if n in(3,20,59):
        e=mem['eyes'];K=s['map_kind']; print('t',round(b.t,1),'me',b.p.round(2),'cmd',m['cmd'],m['mode'],'offend',m['offend'],'route',len(m['route']),m['route_cost'])
        for i in range(44,12,-1): print(f"{-1+.05*i:5.2f} "+''.join('.' if k==0 else str(k) for k in K[i,46:75][::-1]))
        i,j=np.nonzero((K>=3)&(np.hypot(E._GX,E._GY)<1)); print([(round(E._GX[a,c],2),round(E._GY[a,c],2),int(K[a,c]),round(e['H'][a,c],2),round(e['LO'][a,c],2),int(e['gap'][a,c]),round(e['moved'][a,c],1)) for a,c in zip(i,j)][:12])
print(b.notes[:9]); print([t for t in w.things if math.hypot(*t[1])<1.6])
