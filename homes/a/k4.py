import math
def run(bot):
    w=bot.where(); c,s=math.cos(w['heading']),math.sin(w['heading'])
    P=bot.camera("eyes",step=2)["points"]
    for v in (260,300,360,375,385,400,440,460): bot.note(str(v)+": "+" ".join("%d:%.1f,%.1f,%.1f"%(u,w['x']+p[0]*c-p[1]*s,w['y']+p[0]*s+p[1]*c,p[2]) for u in (430,446,475,515,530,538,548,570,600) for p in [P[int(v/720*P.shape[0]),int(u/960*P.shape[1])]]))
