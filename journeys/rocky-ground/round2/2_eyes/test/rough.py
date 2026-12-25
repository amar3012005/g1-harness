"""python rough.py FOLDER case seeds : harsher grounds and a worse camera"""
import sys,warnings; warnings.simplefilter('ignore')
from measure import *
import world
CASES=[('long bumps 3cm',dict(),{},{}),('short 2cm',dict(short=True,bump=.02),{},{}),('short 3cm',dict(short=True),{},{}),
 ('short 4cm, sway 5 half left',dict(short=True,bump=.04),dict(sway=5.,left_over=.5),{}),('short 3cm, 2% wrong pixels',dict(short=True),dict(wrong=.02),{}),
 ('short 3cm, drift 4%, slow 0.2',dict(short=True),dict(drift=.04),dict(v=.2)),('short 4cm, sway 5 all left',dict(short=True,bump=.04),dict(sway=5.,left_over=1.),{}),('long 3cm, look each .3s',dict(),{},dict(dt=.3))]
def line(E,c,N):
    name,wk,bk,kw=CASES[c]; R=[];O=[]
    look=world.Bot.look
    def timed(s): t=time.perf_counter(); q=look(s); s.cost=1e3*(time.perf_counter()-t); return q
    world.Bot.look=timed
    for sd in range(100,100+N): r,o=missed(E,sd,wk,bk,**kw); R+=r;O.append(o)
    world.Bot.look=look
    cat=lambda k: np.concatenate([o[k] for o in O]) if sum(len(o[k]) for o in O) else np.zeros(1)
    return (f"{name:30s} good {100*cat('good').mean():.1f} worst {100*cat('good').min():.0f} | kinds2-5 "+' '.join(f"{100*np.mean(np.concatenate([o['share'][k] for o in O])):.2f}" for k in (2,3,4,5))+
     f" | shut {100*cat('strip').mean():.0f}% | false life {np.median(cat('life')):.1f}/{np.percentile(cat('life'),90):.1f}s n{len(cat('life'))} | ms {np.median(cat('ms')):.0f} | pole {np.mean([o['pole_first'] or 0 for o in O]):.2f} spread {np.max(cat('spread')):.2f} err {max(o.get('pole_err',9) for o in O):.2f} | ok {100*cat('ok').mean():.0f}% E{sum(len(o['mem']['eyes']['errors']) for o in O)} | met,missed,no 3-5: "+
     str({k:(sum(x[0]==k for x in R),sum(x[0]==k and not x[1] for x in R),sum(x[0]==k and not x[2] for x in R)) for k in ('hole','rock','stone')}))
if __name__=='__main__': print(line(load(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])),flush=True)
