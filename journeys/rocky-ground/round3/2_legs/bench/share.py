import sys,re; sys.path.insert(0,'bench')
from fk import *
for t in range(1,7):
    T=[];s=[];D=[]
    for g in (11,12,13,14,15,107):
        q=np.load(f'bench/try{t}/run_{g}.npz')['q']; x=open(f'bench/try{t}/run_{g}.md').read()
        m=re.findall(r'([\d.]+) s  NOTE legs: standing at the pole, ([\d.]+)',x); T.append(float(m[0][0]) if m else None); D.append(m and m[0][1])
        k=np.ones(13)/13; X=np.stack([np.convolve(q[:,i],k,'valid') for i in(0,1)],1); d=np.linalg.norm(np.diff(X,axis=0),axis=1); s.append(round(float(d[d*25>.75].sum()/d.sum()),2))
    print(t,'arrival',T,'median',np.median(T),'share of way faster than 0.75 m/s',s,'mean %.2f'%np.mean(s),D)
