from handle import *
S=dict(palm=(0,1,0),fingers=(1,0,0),side="right")
Z=1.0
def see(bot,H,tol=.15):
    n=bar(bot,1.3,tome(bot,H) if H else (.55,-.14),tol=tol,cams=("eyes",))
    if n:
        p=n[0]; p[2]=Z; return toworld(bot,p)
    bot.note("bar not seen"); return H
def run(bot):
    H=see(bot,None,.25)
    if not H: return
    bot.note(("bar",r2(tome(bot,H))))
    bot.hands(0.,-.1)
    bot.hand_to(.25,-.32,Z,1.2,**S)
    for k in range(4):
        m=tome(bot,H)
        if abs(m[0]-.43)<.05 and abs(m[1]+.20)<.06: break
        bot.step_to(m[0]-.43,m[1]+.20,0); H=see(bot,H)
        bot.note(("bar",r2(tome(bot,H)),"hand",bot.hand("right")))
    for off,sec,n in (((-.12,-.08,0),1.,3),((-.02,-.065,0),.8,3),((.005,-.03,0),.8,3),((.005,-.01,0),.6,2)):
        fix=[0,0,0]
        for t in range(n):
            m=tome(bot,H); w=[m[i]+off[i] for i in range(3)]
            bot.hand_to(*[w[i]+fix[i] for i in range(3)],sec,**S)
            H=see(bot,H,.1)
            h=bot.hand("right"); m=tome(bot,H); e=[m[i]+off[i]-h[i] for i in range(3)]
            if max(map(abs,e))<.012: break
            fix=[max(-.05,min(.05,fix[i]+.6*e[i])) for i in range(3)]
        bot.note((off,"hand",r2(h),"bar",r2(m)))
    for g in (.3,.6,1.):
        bot.hands(0.,g); bot.wait(.4)
    f=bot.fingers("right"); bot.note((f['position'],f['force'],f['holding']))
    a=bot.hand("right"); m0=r2(H)
    h=bot.hand_to(a[0]-.12,a[1],a[2],1.8,**S)
    f=bot.fingers("right"); H=see(bot,H,.25)
    bot.note(("PULL hand",r2(a),r2(h),f['force'],"bar world",m0,r2(H),bot.feel()['lean_ahead_deg']))
