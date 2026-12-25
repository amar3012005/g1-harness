import sys,re; sys.path.insert(0,'bench')
from fk import *
np.set_printoptions(precision=3,suppress=True,linewidth=170)
D=sys.argv[1] if len(sys.argv)>1 else 'reports'
rel=[];A=[];B=[];phase=[]
for g in (11,13,14,15,107,12):
    q=np.load(f'{D}/run_{g}.npz')['q']; fps=25. if 1 else 0
    txt=open(f'{D}/run_{g}.md').read()
    cmds=[(float(a),float(b),float(c),float(d)) for a,b,c,d in re.findall(r'^ +([\d.]+) s  walk\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)',txt,re.M)]
    if g==12: q=q[:287]
    y=np.unwrap(yaw(q)); n=len(q); w=27; k=np.ones(w)/w
    X=np.stack([np.convolve(q[:,i],k,'valid') for i in(0,1)],1); Y=np.convolve(y,k,'valid'); off=13
    t=(np.arange(len(X))+off)/fps
    for a in landings(q,fps):
        tm=.5*(a[0]+a[6]); i=int(round(tm*fps))-off
        if 25<i<len(X)-60:
            d=np.array(a[2:4])-X[i]; h=Y[i]; s=1 if a[1] else -1
            rel.append((g,tm,s,cos(h)*d[0]+sin(h)*d[1],s*(-sin(h)*d[0]+cos(h)*d[1]),a[5]-h, (Y[min(i+12,len(Y)-1)]-Y[i-12])*fps/24))
    # commands -> real (velocity in body frame of the smoothed path), delay .25
    C=np.array([[c for c in cmds if c[0]<=max(tt-.35,cmds[0][0])][-1][1:] for tt in t])
    C=np.stack([np.convolve(C[:,i],k,'same') for i in range(3)],1)
    v=np.gradient(X,axis=0)*fps; om=np.gradient(Y)*fps
    vf=np.cos(Y)*v[:,0]+np.sin(Y)*v[:,1]; vl=-np.sin(Y)*v[:,0]+np.cos(Y)*v[:,1]
    sl=slice(40,len(X)-90); A.append(C[sl]); B.append(np.stack([vf,vl,om],1)[sl])
rel=np.array(rel); print('landing rel. to mean line: ahead',rel[:,3].mean(),rel[:,3].std(),'out',rel[:,4].mean(),rel[:,4].std(),np.percentile(rel[:,4],[2,10,50,90,98]),'yaw',rel[:,5].std(), 'n',len(rel))
print('corr out*side with turn', np.polyfit(rel[:,6],rel[:,4]*rel[:,2]-rel[:,2]*rel[:,4].mean(),1), 'foot yaw outward',(rel[:,5]*rel[:,2]).mean())
A=np.vstack(A);B=np.vstack(B); M=np.c_[A,np.ones(len(A))]
S,res,_,_=np.linalg.lstsq(M,B,rcond=None); print('rows vf vl om <- v s w 1'); print(S.T); print('resid std',(B-M@S).std(0))
