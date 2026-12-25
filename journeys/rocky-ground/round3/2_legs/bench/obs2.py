import sys,re; sys.path.insert(0,'bench')
from fk import *
r=np.random.default_rng(0); res={}
for g in (11,13,14,15,107):
    q=np.load(f'reports/run_{g}.npz')['q']; fps=25.; y=np.unwrap(yaw(q)); w=27;k=np.ones(w)/w
    X=np.stack([np.convolve(q[:,i],k,'same') for i in(0,1)],1); Y=np.convolve(y,k,'same')
    txt=open(f'reports/run_{g}.md').read()
    cmds=[(float(a),float(b),float(c),float(d)) for a,b,c,d in re.findall(r'^ +([\d.]+) s  walk\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)',txt,re.M)]
    L=landings(q,fps); n=len(q); since=np.zeros(n); side=np.zeros(n)
    for a in L:
        i=int(a[0]*fps)+1; since[i:]=(np.arange(n-i))/fps; side[i:]=1 if a[1] else -1
    mx=q[:,:2]+r.normal(0,.01,(n,2)); mh=y+r.normal(0,.01,n)
    for tau in (.25,.4,.6,.9):
     for th in (.15,.3,.5):
      for A,B in ((0,0),(.05,.04)):
        c=np.array([mx[0,0],mx[0,1],mh[0]]); v=np.zeros(3); E=[];Eh=[]
        for i in range(1,n):
            tt=i/fps; cc=[z for z in cmds if z[0]<=tt-.3]; u=np.array(cc[-1][1:]) if cc else np.zeros(3)
            goal=np.array([.95*u[0],.6*u[1]-.13*u[2],u[2]]); v+=np.clip(goal-v,-1/fps*np.array([1,1,4]),1/fps*np.array([1,1,4]))
            h=c[2]; c+=np.array([v[0]*cos(h)-v[1]*sin(h),v[0]*sin(h)+v[1]*cos(h),v[2]])/fps
            t=min(since[i],.6); s=side[i]*A*sin(pi*min(t+.06,.6)/.6); yo=-side[i]*B*cos(pi*min(t,.55)/.55)
            c[2]+=1/fps/th*(mh[i]-yo-c[2]); z=np.array([mx[i,0]+sin(c[2])*s,mx[i,1]-cos(c[2])*s]); c[:2]+=1/fps/tau*(z-c[:2])
            if 40<i<n-90: d=c[:2]-X[i]; E.append(-sin(Y[i])*d[0]+cos(Y[i])*d[1]); Eh.append(c[2]-Y[i])
        res.setdefault((tau,th,A),[]).append((np.mean(np.square(E)),np.mean(np.square(Eh)),np.max(np.abs(E))))
for k,v in res.items(): v=np.array(v); print(k,'lat rms %.4f heading rms %.4f max %.3f'%(np.sqrt(v[:,0].mean()),np.sqrt(v[:,1].mean()),v[:,2].max()))
