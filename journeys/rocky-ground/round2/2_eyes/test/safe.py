"""Useless looks must never raise or leave a field out; and how long one call takes."""
from measure import *
import warnings
E=load('skill')
class B:
    k=0
    def look(s):
        s.k+=1; n=np.full((65,53),np.nan); z=np.zeros((65,53))
        return [None,{},dict(ground=n,me=[0,0,0],seconds=1.),dict(ground=z,lowest=n,highest=n,me=[np.nan]*3,seconds=2.,picture=None,points=None),dict(ground=z,me=[8.9,2.9,3.],seconds=3.,picture=np.zeros((240,320,3),np.uint8),points=np.full((240,320,3),np.nan)),dict(ground=z+np.inf,me=[50,50,0],seconds=4.)][s.k%6]
    def feel(s): return {}
    def where(s): return dict(x=0.,y=0.,heading=0.,seconds=1.)
b=B(); m={}
for i in range(60): s=E.see(b,m)
print(sorted(s),s['map_height'].shape,s['map_kind'].dtype,'own errors',m['eyes']['errors'][:2])
warnings.simplefilter('ignore'); look=Bot.look
def T(s): t=time.perf_counter(); q=look(s); s.cost=1e3*(time.perf_counter()-t); return q
Bot.look=T
for f in('before','skill'): r=run(load(f),3); print(f,'ms',np.percentile(r['ms'],[50,95]).round(1),r['mem']['eyes']['errors'])
