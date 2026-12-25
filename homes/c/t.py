from go1 import *
import numpy as np
def world(bot,p):
    w=bot.where(); a=w['heading']; return (round(float(w['x']+p[0]*math.cos(a)-p[1]*math.sin(a)),2),round(float(w['y']+p[0]*math.sin(a)+p[1]*math.cos(a)),2),round(float(p[2]),2))
def grid(bot,cam="eyes",du=60,dv=60,v0=300):
    c=bot.camera(cam,step=1)["points"]
    for v in range(v0,720,dv):
        bot.note((v,[(u,)+world(bot,c[v,u]) for u in range(0,960,du) if np.isfinite(c[v,u]).all()]))
def run(bot):
    goto(bot,2.2,-.3); goto(bot,4.4,-.5,-7)
    bot.note(bot.where())
