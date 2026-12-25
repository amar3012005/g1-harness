from handle import *
S=dict(palm=(0,1,0),fingers=(1,0,0),side="right")
def run(bot):
    n=bar(bot,1.0,(.63,-.22)); H=toworld(bot,n[0]); bot.note(n)
    bot.hand_to(.25,-.32,1.0,1.,**S)
    for k in range(3):
        m=tome(bot,H)
        if m[0]<.45: break
        bot.step_to(m[0]-.40,m[1]+.20,0)
        n=bar(bot,1.0,tome(bot,H),cams=("eyes","head"))
        if n: H=toworld(bot,n[0])
        bot.note((n and r2(n[0]),r2(tome(bot,H)),bot.hand("right")))
    bot.hands(0.,-.1)
    fix=[0,0,0]
    for off,sec in (((-.09,-.07,0),1.),((-.02,-.05,0),.8),((.0,-.02,0),.8),((.0,-.005,0),.6)):
        for t in range(2):
            m=tome(bot,H); w=[m[i]+off[i] for i in range(3)]
            bot.hand_to(*[w[i]+fix[i] for i in range(3)],sec,**S)
            h=bot.hand("right"); m=tome(bot,H); fix=[max(-.04,min(.04,fix[i]+.6*(m[i]+off[i]-h[i]))) for i in range(3)]
        bot.note((off,"hand",r2(h),"bar",r2(m)))
    for g in (.3,.6,1.):
        bot.hands(0.,g); bot.wait(.4)
    bot.note(bot.fingers("right")); bot.note(bot.hand("right"))
    a=bot.hand("right")
    h=bot.hand_to(a[0]-.10,a[1]+.0,a[2],1.5,**S)
    bot.note(("pulled",a,h,bot.fingers("right")['holding'],bot.feel()))
    n=bar(bot,.8,(h[0],h[1]),tol=.3); bot.note(("bar now",n,"was",r2(tome(bot,H))))
