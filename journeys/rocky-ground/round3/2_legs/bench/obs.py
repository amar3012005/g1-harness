"""which estimate of my middle line (without the swaying) is closest to the real one, on my recorded runs"""
import sys,re; sys.path.insert(0,'bench')
from fk import *
r=np.random.default_rng(0); res={}
SW=[]
for g in (11,13,14,15,107):
    q=np.load(f'reports/run_{g}.npz')['q']; fps=25.; y=np.unwrap(yaw(q)); w=27;k=np.ones(w)/w
    X=np.stack([np.convolve(q[:,i],k,'same') for i in(0,1)],1); Y=np.convolve(y,k,'same')
    txt=open(f'reports/run_{g}.md').read()
    cmds=[(float(a),float(b),float(c),float(d)) for a,b,c,d in re.findall(r'^ +([\d.]+) s  walk\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)',txt,re.M)]
    L=landings(q,fps); n=len(q)
    # phase: time since the last landing, sign by side
    since=np.zeros(n); side=np.zeros(n)
    for a in L:
        i=int(a[0]*fps); since[i:]=(np.arange(n-i))/fps; side[i:]=1 if a[1] else -1
    lat=-np.sin(Y)*(q[:,0]-X[:,0])+np.cos(Y)*(q[:,1]-X[:,1]); yo=y-Y
    sl=slice(40,n-90); SW.append(np.stack([since[sl],side[sl],lat[sl],yo[sl]],1))
    mx=q[:,:2]+r.normal(0,.01,(n,2)); mh=y+r.normal(0,.01,n)
    for tau in (.4,.7,1.0,1.5):
      for comp in (0,.05,.06):
        c=np.array([mx[0,0],mx[0,1],mh[0]]); v=np.zeros(3); E=[];Eh=[]
        for i in range(1,n):
            tt=i/fps; cc=[z for z in cmds if z[0]<=tt-.3]; u=np.array(cc[-1][1:]) if cc else np.zeros(3)
            goal=np.array([.95*u[0],.6*u[1]-.13*u[2],u[2]]); v+=np.clip(goal-v,-1/fps*np.array([1,1,4]),1/fps*np.array([1,1,4]))
            h=c[2]; c+=np.array([v[0]*cos(h)-v[1]*sin(h),v[0]*sin(h)+v[1]*cos(h),v[2]])/fps
            s=side[i]*comp*sin(pi*min(since[i],.55)/.55)
            z=np.array([mx[i,0]+s*sin(mh[i])*-1*-1 if 0 else mx[i,0]+sin(mh[i])*s, mx[i,1]-cos(mh[i])*s, mh[i]])
            a=1/fps/tau; c+=a*(z-c)
            if 40<i<n-90: d=c[:2]-X[i]; E.append(-sin(Y[i])*d[0]+cos(Y[i])*d[1]); Eh.append(c[2]-Y[i])
        res.setdefault((tau,comp),[]).append((np.mean(np.square(E)),np.mean(np.square(Eh)),np.max(np.abs(E))))
S=np.vstack(SW)
for a in np.arange(0,.7,.1):
    m=(S[:,0]>=a)&(S[:,0]<a+.1); print('since landing %.1f'%a,'sway to landed side %.3f'%(S[m,1]*S[m,2]).mean(),'yaw %.3f'%(S[m,1]*S[m,3]).mean(),m.sum())
print('raw lateral rms',np.sqrt((S[:,2]**2).mean()),'yaw',np.sqrt((S[:,3]**2).mean()))
for k,v in res.items(): v=np.array(v); print(k,'lat rms %.4f heading rms %.4f max %.3f'%(np.sqrt(v[:,0].mean()),np.sqrt(v[:,1].mean()),v[:,2].max()))
