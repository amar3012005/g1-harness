import world
def run(bot):
    world.to(bot,11.8,1.9,0.0)
    d=bot.camera("eyes",step=4); P=d["points"]; n=P.shape
    for r in range(0,n[0],12): bot.note(" ".join("%.1f,%.1f,%.1f"%tuple(P[r,c]) for c in range(0,n[1],24)))
