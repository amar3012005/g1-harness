from handle import *
from fr3 import see,Z
A=math.radians(48)
D=(math.cos(A),math.sin(A),0)
S=dict(palm=(-D[1],D[0],0),fingers=D,side="right")
def run(bot):
    H=see(bot,None,.3)
    if not H: return
    bot.note(("bar",r2(tome(bot,H)),bot.where()))
    bot.hands(0.,.0)
    bot.hand_to(.24,-.36,Z,1.5,straight=False,**S)
    for k in range(4):
        m=tome(bot,H); t=math.degrees(-1.03-bot.where()['heading'])
        if abs(m[0]-.42)<.05 and abs(m[1]+.17)<.05 and abs(t)<8: break
        bot.step_to(m[0]-.42,m[1]+.17,t if abs(t)>5 else 0); H=see(bot,H,.2)
        bot.note(("bar",r2(tome(bot,H)),"hand",bot.hand("right"),round(t)))
    for d,sec,n in ((.13,1.,3),(.06,.8,3),(.03,.6,3),(.005,.6,3)):
        off=(-d*D[0],-d*D[1],0); fix=[0,0,0]
        for t in range(n):
            m=tome(bot,H); w=[m[i]+off[i] for i in range(3)]
            bot.hand_to(*[w[i]+fix[i] for i in range(3)],sec,**S)
            H=see(bot,H,.1)
            h=bot.hand("right"); m=tome(bot,H); e=[m[i]+off[i]-h[i] for i in range(3)]
            if max(map(abs,e))<.012: break
            fix=[max(-.05,min(.05,fix[i]+.6*e[i])) for i in range(3)]
        bot.note((d,"hand-bar",r2([h[i]-m[i] for i in range(3)]),"bar",r2(m)))
    for g in (.3,.6,1.):
        bot.hands(0.,g); bot.wait(.4)
    f=bot.fingers("right"); bot.note((f['position'],f['force'],f['holding']))
    a=bot.hand("right"); m0=r2(H)
    h=bot.hand_to(a[0]-.12,a[1],a[2],1.8,**S)
    f=bot.fingers("right"); H=see(bot,H,.25)
    bot.note(("PULL hand",r2(a),r2(h),f['force'],"bar world",m0,r2(H),bot.feel()['lean_ahead_deg']))
