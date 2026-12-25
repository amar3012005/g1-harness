from bigball import *
def L(bot,g,x,y,z,sec,**k):
    s="left" if g>0 else "right"
    return bot.hand_to(x,y,z,sec,side=s,palm=(0,-g,.15),fingers=(1,0,-.5),**k)
def show(bot,t):
    b=ball(bot,cam="eyes"); bot.note((t,"ball",rnd(b),"L",rnd(bot.hand("left")),"R",rnd(bot.hand("right")))); return b
def run(bot):
    b=show(bot,"start")
    for g in (1,-1): L(bot,g,b[0]-.03,b[1]+g*.18,.13,1.5)
    b=show(bot,"beside") or b
    for off in (.15,.13,.12):
        for g in (1,-1): L(bot,g,b[0]-.03,b[1]+g*off,.11,.6)
        n=show(bot,off)
        if n and n[3]>0: b=n
    bot.note(bot.fingers("left")); bot.note(bot.fingers("right"))
