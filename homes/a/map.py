import numpy as np
def show(bot,note=print):
    g=bot.look(); h=np.array(g["highest"]); a=np.array(g["ahead"]); l=np.array(g["left"])
    out="me %s  left %.2f..%.2f\n"%(g["me"],l[0],l[-1])
    for i in range(len(a)-1,-1,-2):
        r=h[i]; r=r[np.argsort(-l)]
        out+="%.2f "%a[i]+"".join("?" if not np.isfinite(x) else "." if x<.06 else "o" if x<.4 else "#" for x in r)+"\n"
    return out
def run(bot):
    [bot.note(x) for x in show(bot).split("\n")]
