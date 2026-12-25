import math
def goto(bot,x,y,h=None):
    """walk to a place in room coordinates (where()), facing h degrees at the end"""
    for k in range(4):
        w=bot.where(); a=w['heading']
        dx,dy=x-w['x'],y-w['y']
        f=math.cos(a)*dx+math.sin(a)*dy; l=-math.sin(a)*dx+math.cos(a)*dy
        d=math.hypot(f,l)
        t=0 if h is None else (h-math.degrees(a)+180)%360-180
        if d<.08 and abs(t)<8: break
        if d>.5:
            b=math.degrees(math.atan2(l,f)); bot.step_to(0,0,b)
            bot.step_to(d,0,0)
        elif d>.08: bot.step_to(f,l,0)
        else: bot.step_to(0,0,t)
    return bot.where()
def balls(bot,cam="eyes"):
    """orange-brown round thing: pixels redder than the floor? just give rows of points"""
def run(bot):
    for p in [(1.45,-.33,None),(2.25,.3,None),(2.65,.3,60)]:
        goto(bot,*p)
    bot.note(bot.where())
