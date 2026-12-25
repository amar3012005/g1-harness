import numpy as np, math
def cloud(bot,yaws=(0,.8),step=3,world=True):
    R=[]
    for y in yaws:
        bot.move_joints({"waist_yaw":y},1.); bot.wait(.4)
        for cam in ("eyes","head"):
            s=bot.camera(cam,step); P=np.asarray(s["points"]).reshape(-1,3); P=P[np.isfinite(P).all(1)]
            w=bot.where(); c,n=math.cos(w['heading']),math.sin(w['heading'])
            R.append(np.c_[w['x']+c*P[:,0]-n*P[:,1],w['y']+n*P[:,0]+c*P[:,1],P[:,2]] if world else P)
    bot.move_joints({"waist_yaw":0.},.8)
    return np.concatenate(R)
def draw(bot,P,x0,x1,y0,y1,d=.1,zmax=1.45):
    """height in dm (one character, a=10 dm ...), rows ahead, columns left to right"""
    P=P[P[:,2]<zmax]; bot.note("      left %.1f ... %.1f"%(y1,y0))
    for x in np.arange(x0,x1,d):
        r=""
        for y in np.arange(y1,y0-.01,-d):
            q=(abs(P[:,0]-x)<d/2)&(abs(P[:,1]-y)<d/2)
            r+=" " if not q.any() else "0123456789abcdefg"[int(np.clip(round(10*P[q,2].max()),0,15))]
        bot.note("%5.1f |%s|"%(x,r.replace("0",".")))
def run(bot):
    P=cloud(bot,(0,.8,-.6)); draw(bot,P,0,5,-1.6,4)
