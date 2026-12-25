"""ground 107 from the map picture, walked by my bench body: does my belief about dangers fit the truth where the foot came close?"""
import sys; sys.path.insert(0,'bench'); sys.argv=['x']
import sim,numpy as np,math
from PIL import Image
from numpy.lib.stride_tricks import sliding_window_view as sw
def masks(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(int); r,g,b=im[...,0],im[...,1],im[...,2]
    def op(m,k=9):
        e=np.zeros_like(m); e[4:-4,4:-4]=sw(m,(k,k)).all((2,3)); o=np.zeros_like(m)
        for y,x in np.argwhere(e): o[y-4:y+5,x-4:x+5]=True
        return o
    return op((r<70)&(g<60)&(b<60)),op((r>195)&(g>195)&(b>195))
hole,rock=masks('bench/try2/run_107_map.jpg')
class W(sim.World):
    def __init__(s):
        super().__init__(1); s.pole=(7.07,.78); s.z=np.zeros_like(s.z); s.kind[:]=0
        px=np.rint(160+100*sim.GX).astype(int); py=np.rint(244-100*sim.GY).astype(int); ok=(px>=0)&(px<hole.shape[1])&(py>=0)&(py<hole.shape[0])
        for m,k,z in((hole,1,-.3),(rock,2,.1)):
            t=np.zeros_like(ok); t[ok]=m[py[ok],px[ok]]; s.kind[t]=k; s.z[t]=z
near=[]
for n in range(3):
    w=W(); b=sim.Bot(w,n); e=sim.load('before/eyes.py','e'); l=sim.load('bench/legs_c.py','l'); mem={}; c=0
    try:
      while b.t<12:
        s=e.see(b,mem); s['pole_xy']=list(w.pole); s['pole_sure']='measured' if b.t>5 else 'direction'
        l.act(b,s,mem)
        m=mem['legs']
        for f in b.feet[c:]:
            t,side,x,y,h=f; i,j=np.nonzero(w.kind>0); d=np.hypot(-1.5+.025*i-x,-4+.025*j-y); k=d.argmin()
            I,J=np.nonzero(m['hard']>.4); D=np.hypot(-1+.05*I-x,-3+.05*J-y).min() if len(I) else 9
            if d[k]<.16: print(n,round(t,1),'left' if side>0 else 'right',round(x,2),round(y,2),'true danger to foot middle %.3f'%d[k],'believed %.3f'%D,'line error %.3f'%math.hypot(m['me'][0]-b.p[0],m['me'][1]-b.p[1]),b.log[-1])
        c=len(b.feet)
    except sim.Over: pass
    print(n,b.hits)
