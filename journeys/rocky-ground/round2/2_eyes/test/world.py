"""Invented rough ground and an invented depth camera, only to test eyes.py. Not the simulator."""
import math, numpy as np
RES=0.01
class World:
    def __init__(s, seed, holes=6, rocks=9, stones=6, bump=0.03, grain=0.005, short=False):
        r=s.r=np.random.default_rng(seed)
        s.x=np.arange(-1.5,10,RES); s.y=np.arange(-3.5,3.5,RES)
        X,Y=np.meshgrid(s.x,s.y,indexing='ij'); z=np.zeros_like(X)
        for _ in range(14):                       # rolling bumps, 0.6 to 1.6 m long (short: 0.3 to 0.8)
            k=2*np.pi/(r.uniform(.3,.8) if short else r.uniform(.6,1.6)); a=r.uniform(0,2*np.pi); z+=np.sin(k*(X*np.cos(a)+Y*np.sin(a))+r.uniform(0,7))
        z*=bump/2/np.percentile(np.abs(z),95)      # bump = height from valley to top
        g=r.normal(0,1,(len(s.x)//3+1,len(s.y)//3+1))
        z+=grain*np.repeat(np.repeat(g,3,0),3,1)[:len(s.x),:len(s.y)]
        s.pole=(r.uniform(6.6,7.1),r.uniform(-.7,.7)); s.things=[]
        def place(rad):
            for _ in range(300):
                p=(r.uniform(.9,7.5),r.uniform(-1.6,1.6))
                if math.dist(p,s.pole)<rad+.6 or abs(p[1]-s.pole[1]*p[0]/s.pole[0])<rad+.28: continue
                if all(math.dist(p,q[1])>rad+q[2]+.15 for q in s.things): return p
        s.clean=z.copy()
        for kind,n in (('hole',holes),('rock',rocks),('stone',stones)):
            for _ in range(n):
                rad={'hole':r.uniform(.15,.30),'rock':r.uniform(.09,.28),'stone':r.uniform(.035,.05)}[kind]
                p=place(rad)
                if p is None: continue
                h={'hole':-.30,'rock':r.uniform(.07,.20),'stone':r.uniform(.05,.08)}[kind]
                d=np.hypot(X-p[0],Y-p[1]); m=d<rad
                if kind=='hole': z[m]+=h
                else: z[m]+=h*np.sqrt(np.clip(1-(d[m]/rad)**4,0,1))
                s.things.append((kind,p,rad,h))
        s.base=z.copy(); s.z=z
        s.z[np.hypot(X-s.pole[0],Y-s.pole[1])<.04]=1.5
        s.X,s.Y=X,Y
    def at(s,x,y,a=None):
        a=s.z if a is None else a
        i=np.clip(np.rint((x+1.5)/RES).astype(int),0,a.shape[0]-1); j=np.clip(np.rint((y+3.5)/RES).astype(int),0,a.shape[1]-1)
        return a[i,j]
AZ=np.radians(np.arange(-58,58.1,.5)); EL=np.tan(np.radians(-np.arange(16,86,.4))); R=np.arange(.12,5.6,.012)
COL=np.arange(320); ROW=np.arange(240)
class Bot:
    def __init__(s,w,seed=0,sway=4.,left_over=.25,tremble=.01,drift=.015,speed=.5,feet=True,wrong=.004):
        s.w=w; s.r=np.random.default_rng(seed+99); s.t=0; s.p=np.zeros(3); s.sway=sway; s.lo=left_over
        s.tr=tremble; s.drift=drift; s.v=speed; s.feet=feet; s.wrong=wrong; s.notes=[]; s.err=np.zeros(3); s.moving=False; s.a=s.r.uniform(0,2*np.pi)
    def note(s,t): s.notes.append((round(s.t,2),t))
    def go(s,dt,v,turn=0.):
        s.moving=abs(v)>0; s.t+=dt; s.p[2]+=turn*dt
        d=v*dt; s.p[0]+=d*math.cos(s.p[2]); s.p[1]+=d*math.sin(s.p[2])
        s.err[:2]+=d*s.drift*np.array([math.cos(s.a),math.sin(s.a)])
        s.v=v
    def _me(s):
        return [s.p[0]+s.err[0]+s.r.normal(0,s.tr),s.p[1]+s.err[1]+s.r.normal(0,s.tr),s.p[2]+s.r.normal(0,.008)]
    def _lean(s):
        if not s.moving: return .5,.5
        return s.sway*math.sin(2*np.pi*s.t/.55), .8*s.sway*math.sin(2*np.pi*s.t/1.1+.6)
    def feel(s):
        a,b=s._lean(); return dict(lean_ahead_deg=a,lean_left_deg=b,falling_ahead_deg_s=20*math.cos(11.4*s.t)*s.moving,falling_left_deg_s=10.)
    def where(s):
        m=s._me(); return dict(x=m[0],y=m[1],heading=m[2],seconds=s.t)
    def _cast(s,az,slopes,ch,here):
        """first ground each ray meets: distance r (nan = none)"""
        c,n=np.cos(s.p[2]+az),np.sin(s.p[2]+az)
        cx=s.p[0]+.05*math.cos(s.p[2]); cy=s.p[1]+.05*math.sin(s.p[2])
        z=s.w.at(cx+R[None]*c[:,None],cy+R[None]*n[:,None])-here
        if s.feet:
            a=.05+R[None]*np.cos(az)[:,None]; l=R[None]*np.sin(az)[:,None]
            ph=(s.t%1.1)/1.1
            for side,q in ((.12,ph),(-.12,(ph+.5)%1)):
                f=.0 if not s.moving else .27*s.v*1.1*np.cos(2*np.pi*q); up=.05+(.07*max(0,-math.sin(2*np.pi*q)) if s.moving else 0)
                z=np.where((np.abs(a-f-.04)<.12)&(np.abs(l-side)<.045),np.maximum(z,up),z)
        sl=np.maximum.accumulate((z-ch)/R[None],axis=1)
        out=np.full((len(az),slopes.shape[1]),np.nan)
        for k in range(len(az)):
            q=np.searchsorted(sl[k],slopes[k]); ok=(q<len(R))&(q>0); out[k,ok]=R[q[ok]]
        return out
    def _noise(s,r,slopes):
        d=r*np.sqrt(1+slopes**2); e=.0022*d**2*s.r.normal(size=r.shape)
        bad=s.r.random(r.shape)<s.wrong; e=np.where(bad,d*s.r.uniform(-.3,.3,r.shape),e)
        d2=d+e; return r*d2/d, d2
    def look(s):
        la,ll=s._lean(); tl=np.radians([la*s.lo,ll*s.lo]); ch=1.2+.01*math.sin(11.4*s.t)*s.moving
        ph=(s.t%1.1)/1.1; side=.12 if ph<.5 else -.12
        c,n=math.cos(s.p[2]),math.sin(s.p[2]); here=float(np.median(s.w.at(s.p[0]-n*side+c*np.linspace(-.1,.1,9),s.p[1]+c*side+n*np.linspace(-.1,.1,9),s.w.base)))
        S=np.repeat(EL[None],len(AZ),0); r=s._cast(AZ,S,ch,here); r2,d=s._noise(r,S)
        a=.05+r2*np.cos(AZ)[:,None]; l=r2*np.sin(AZ)[:,None]; u=ch+S*r2 
        u=u-a*math.tan(tl[0])-l*math.tan(tl[1])
        ok=np.isfinite(r2)&(d<5); a,l,u=a[ok],l[ok],u[ok]
        i=np.rint(a/.05).astype(int); j=np.rint((l+1.3)/.05).astype(int); q=(i>=0)&(i<65)&(j>=0)&(j<53); k=i[q]*53+j[q]; u=u[q]
        cnt=np.bincount(k,minlength=65*53); 
        with np.errstate(all='ignore'): g=np.bincount(k,u,minlength=65*53)/cnt
        lo=np.full(65*53,np.inf); hi=-lo; np.minimum.at(lo,k,u); np.maximum.at(hi,k,u); lo[cnt==0]=hi[cnt==0]=np.nan
        # picture
        az=np.arctan((159.5-COL)/156); v=((119.5-ROW)/156)[None]*np.cos(az)[:,None]
        rp=s._cast(az,v,ch,here); xs=s.p[0]+.05*c; ys=s.p[1]+.05*n
        r3,d=s._noise(rp,v); P=np.stack([.05+r3*np.cos(az)[:,None],r3*np.sin(az)[:,None],ch+v*r3],2); P[~(d<5)]=np.nan
        pic=np.full((320,240,3),(140,115,85),np.uint8)
        dx,dy=s.w.pole[0]-xs,s.w.pole[1]-ys; D=math.hypot(dx,dy); b=math.atan2(dy,dx)-s.p[2]
        hit=(np.abs(np.sin(az-b))*D<.045)&(np.cos(az-b)>0); 
        zz=ch+v*D; m=hit[:,None]&(zz>0)&(zz<1.5); m&=~(np.isfinite(rp)&(rp<D-.15))
        pic[m]=(240,115,20); P[m&(D>4.95)]=np.nan
        return dict(ground=g.reshape(65,53),lowest=lo.reshape(65,53),highest=hi.reshape(65,53),ahead=.05*np.arange(65),left=-1.3+.05*np.arange(53),picture=pic.transpose(1,0,2),points=P.transpose(1,0,2),me=s._me(),seconds=s.t)
