import math,world
def run(bot):
    world.to(bot,9.6,1.7,2.4)
    w=bot.where(); c,s=math.cos(w['heading']),math.sin(w['heading'])
    P=bot.camera("eyes",step=4)["points"]
    # u,v in eyes.jpg pixels -> place counted from start
    for v in range(300,720,30): bot.note(str(v)+": "+" ".join("%d:%.1f,%.1f,%.1f"%(u,w['x']+p[0]*c-p[1]*s,w['y']+p[0]*s+p[1]*c,p[2]) for u in range(0,960,80) for p in [P[int(v/720*P.shape[0]),int(u/960*P.shape[1])]]))
