from handle import *
def run(bot):
    h=bar(bot,1.05,(1.33,-.57)); bot.note(h)
    if not h: return
    H=toworld(bot,h[0])
    bot.step_to(h[0][0]-.62,h[0][1]+.17,3)
    for k in range(3):
        n=bar(bot,1.05,tome(bot,H)); bot.note((n,r2(tome(bot,H))))
        if n: H=toworld(bot,n[0])
        m=tome(bot,H)
        if k<2 and (abs(m[0]-.62)>.05 or abs(m[1]+.17)>.05): bot.step_to(m[0]-.62,m[1]+.17,0)
    bot.hands(.0,0.)
    m=tome(bot,H)
    e=bot.hand_to(.30,-.28,1.05,2.,palm=(0,1,0),fingers=(1,0,0),straight=False,side="right")
    bot.note(("hand",e,bot.hand("right"),bot.where()))
    n=bar(bot,1.05,tome(bot,H)); bot.note((n,r2(tome(bot,H))))
