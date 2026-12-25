import corridor as c
def run(bot):
    m=c.Memo(); m.look(bot)
    bot.arms(left=c.FOLD_L,right=c.FOLD_R); bot.hands(1,1); bot.wait(.8)
    bot.steps(lift=.08)
    w=bot.where()
    bot.step_to(0,1.45-w['y'],0)
    c.go(bot,m,9.,lane=1.48)
    m.look(bot)
    import numpy as np
    for x in np.arange(bot.where()['x'],bot.where()['x']+5,.3):
        q=m.o[abs(m.o[:,0]-x)<.15]; bot.note("%.1f: %s"%(x,sorted(set((round(float(a),1),round(float(h),1)) for a,h in q[:,1:]))[:40]))
