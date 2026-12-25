import math, numpy as np
def r2(v): return [round(float(x),3) for x in v]
def toworld(bot,p):
    w=bot.where(); c,s=math.cos(w['heading']),math.sin(w['heading'])
    return [w['x']+c*p[0]-s*p[1], w['y']+s*p[0]+c*p[1], p[2]]
def tome(bot,p):
    w=bot.where(); c,s=math.cos(w['heading']),math.sin(w['heading']); a,b=p[0]-w['x'],p[1]-w['y']
    return [c*a+s*b,-s*a+c*b,p[2]]
def bar(bot,z,near,tol=.18,cams=("eyes","head"),dz=.06):
    """grey vertical bar near a place (my frame), at height z"""
    for cam in cams:
        r=bot.camera(cam,step=2); p=np.asarray(r['picture']).astype(int); q=np.asarray(r['points'])
        v=p.mean(-1); grey=(p.max(-1)-p.min(-1)<22)&(v>70)&(v<200)
        with np.errstate(invalid='ignore'):
            m=grey&(abs(q[...,2]-z)<dz)&(np.hypot(q[...,0]-near[0],q[...,1]-near[1])<tol)
        a=q[m]
        if len(a)>8:
            f=np.percentile(a[:,0],25); a=a[a[:,0]<f+.025]
            return [float(np.median(a[:,0]))+.008,float(np.median(a[:,1])),z],len(a),cam
    return None
