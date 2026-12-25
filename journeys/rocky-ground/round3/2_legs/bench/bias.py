"""landings relative to the straight middle line: depends on turning? inner/outer foot"""
import sys; sys.path.insert(0,'bench')
from fk import *
R=[]
for D in ('reports','bench/try1'):
  for g in (11,12,13,14,15,107):
    q=np.load(f'{D}/run_{g}.npz')['q']; 
    if D=='reports' and g==12: q=q[:280]
    y=np.unwrap(yaw(q)); w=27;k=np.ones(w)/w
    X=np.stack([np.convolve(q[:,i],k,'same') for i in(0,1)],1); Y=np.convolve(y,k,'same'); n=len(q)
    sp=np.linalg.norm(np.gradient(X,axis=0),axis=1)*25; om=np.gradient(Y)*25
    for l in landings(q,25.):
        if l[6]-l[0]<.15: continue
        i=int((l[0]+.0)*25); 
        if 40<i<n-80 :
            # line position at touchdown, and where the line passes the foot
            s=1 if l[1] else -1; d=np.hypot(*(X-np.array(l[2:4])).T); d[:max(0,i-20)]=9; d[i+30:]=9; j=d.argmin()
            v=np.array(l[2:4])-X[j]; out=s*(-sin(Y[j])*v[0]+cos(Y[j])*v[1]); tang=np.arctan2(*(X[min(j+5,n-1)]-X[max(0,j-5)])[::-1])
            R.append((s*om[j],out,sp[j],(j-i)/25,s*(l[5]-Y[j]),(tang-Y[j]+pi)%(2*pi)-pi,om[j]))
R=np.array(R); wk=R[:,2]<.75
print('running steps',(~wk).sum(),'out %.3f sd %.3f'%(R[~wk,1].mean(),R[~wk,1].std()))
for a,b in ((-.9,-.3),(-.3,-.15),(-.15,.15),(.15,.3),(.3,.9)):
    m=wk&(R[:,0]>=a)&(R[:,0]<b); print('turn towards this foot %.2f..%.2f'%(a,b),m.sum(),'out mean %.3f sd %.3f min %.3f max %.3f foot yaw out %.2f'%(R[m,1].mean(),R[m,1].std(),R[m,1].min(),R[m,1].max(),R[m,4].mean()))
m=wk&(abs(R[:,6])>.25); print('path direction minus heading per turn rate',np.polyfit(R[wk,6],R[wk,5],1))
