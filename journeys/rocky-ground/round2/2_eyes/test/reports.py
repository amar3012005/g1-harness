import re,math,collections,numpy as np
for k in range(11,16):
    L=open(f'reports/run_{k}.md').read().split('\n'); cmd=(0,0,0); W=[]; use=collections.Counter(); last=None; go=[]; stands=0; n=[]; pole=None;seg=[]
    for l in L:
        m=re.match(r'\s+([\d.]+) s  (\w+)(.*)',l)
        if not m: continue
        t=float(m[1])
        if last is not None and t-last<1 and t>60: use[cmd]+=round(t-last,2)
        last=t if t>60 else None
        if m[2]=='walk': cmd=tuple(float(v) for v in m[3].strip('()').split(','))
        if m[2]=='stand': cmd='stand'
        if m[2]=='where' and t>60:
            x,y,h=[float(re.search(q+r': (-?[\d.]+)',m[3])[1]) for q in('x','y','heading')]; W.append((t,x,y,h))
        if m[2]=='foot_height' and t>60: n.append(m[3])
        if m[2] in('stand',): stands+=1
    W=np.array(W); print(k,'from',W[0,0],'to',W[-1,0],'moved',W[0,1:].round(2),'->',W[-1,1:].round(2)); 
    tot=sum(use.values()); f=sum(v for c,v in use.items() if c!='stand' and c[0]>=.14); 
    print('  time per command (s):',[(c,round(v,1)) for c,v in use.most_common(9)],'forward share %.0f%%'%(100*f/tot),'stands',stands); print('  foot heights',collections.Counter(n).most_common(8))
