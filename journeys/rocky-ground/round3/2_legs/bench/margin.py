"""real landings of my own reports against the map picture: overlap of the sole and distance to the next danger"""
import sys,re,os,glob; sys.path.insert(0,'bench')
from fk import *
from PIL import Image
D=sys.argv[1]; fa,fl=np.meshgrid(np.linspace(-.1,.1,21),np.linspace(-.03,.03,7))
for g in (11,12,13,14,15,107):
    q=np.load(f'{D}/run_{g}.npz')['q']; im=np.asarray(Image.open(f'{D}/run_{g}_map.jpg').convert('RGB')).astype(int)
    r,gn,b=im[...,0],im[...,1],im[...,2]
    hole=(r<70)&(gn<60)&(b<60); rock=(r>195)&(gn>195)&(b>195)
    # drop thin things (path, digits)
    from numpy.lib.stride_tricks import sliding_window_view as sw
    def opened(m,k=9):
        e=np.zeros_like(m); e[k//2:-(k//2),k//2:-(k//2)]=sw(m,(k,k)).all((2,3)); p=np.argwhere(e); o=np.zeros_like(m)
        for y,x in p: o[y-k//2:y+k//2+1,x-k//2:x+k//2+1]=True
        return o
    hole,rock=opened(hole),opened(rock); hz=np.argwhere(hole|rock); hy,hx=hz[:,0],hz[:,1]; X=(hx-160)/100; Y=(244-hy)/100; ish=hole[hy,hx]
    L=landings(q,25.); L=[l for l in L if l[6]-l[0]>.15]
    v=np.linalg.norm(np.gradient(q[:,:2],axis=0),axis=1)*25
    out=[]
    for l in L:
        px=l[2]+fa*cos(l[5])-fl*sin(l[5]); py=l[3]+fa*sin(l[5])+fl*cos(l[5])
        d=np.sqrt((px.ravel()[:,None]-X)**2+(py.ravel()[:,None]-Y)**2); k=np.unravel_index(d.argmin(),d.shape); i=int(l[0]*25)
        out.append((round(float(d.min())*100,1),'hole' if ish[k[1]] else 'rock',round(float(l[0]),1),round(float(v[max(0,i-8):i+8].mean()),2)))
    dd=np.array([o[0] for o in out]); w=np.convolve(q[:,0],np.ones(13)/13,'valid'); 
    print(g,'steps',len(out),'closest cm:',sorted(out)[:5],'| under 3 cm:',(dd<3).sum(),'| vmax %.2f'%np.convolve(v,np.ones(13)/13,'valid').max())
    if len(sys.argv)>2 and int(sys.argv[2])==g:
        for l,o in zip(L,out): print(' %.1f s %s foot (%.2f, %.2f) yaw %.2f'%(l[0],'left ' if l[1] else 'right',l[2],l[3],l[5]),o[:2])
