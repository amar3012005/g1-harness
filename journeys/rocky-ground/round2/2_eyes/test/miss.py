import sys,warnings; warnings.simplefilter('ignore')
from measure import *
from rough import CASES
E=load(sys.argv[1]); _,wk,bk,kw=CASES[int(sys.argv[2])]
for sd in map(int,sys.argv[3].split(',')):
    X,Y=E._GX,E._GY; done=set()
    def f(s,b,w):
        c,n=math.cos(b.p[2]),math.sin(b.p[2]); e=b.mem
        for q,(k,p,r,h) in enumerate(w.things):
            if k=='rock': continue
            dx,dy=p[0]-b.p[0],p[1]-b.p[1]; a=c*dx+n*dy; l=-n*dx+c*dy
            if q in done or not (r+.3<a<r+.8 and abs(l)<.8): continue
            done.add(q); d=np.hypot(X-p[0]-b.err[0],Y-p[1]-b.err[1])<max(r,.05)
            if (k=='hole' and not (s['map_kind'][d]==4).mean()>.5) or (k=='stone' and not (s['map_kind'][d]>=2).any()):
                print(sd,k,'r',round(r,3),'h',round(h,3),'ahead',round(a,2),'left',round(l,2),'kinds',s['map_kind'][d],'H',e['H'][d].round(3),'HI',e['HI'][d].round(3),'gap',e['gap'][d],'W',(1/np.sqrt(e['W'][d])).round(4))
    w0=Bot.__init__
    class B2(Bot): pass
    import measure
    orig=E.see
    def see(b,mem): r=orig(b,mem); b.mem=mem['eyes']; return r
    E.see=see; run(E,sd,wk,bk,on_look=f,**kw); E.see=orig
