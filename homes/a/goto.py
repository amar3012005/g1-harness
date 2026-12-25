"""walking to a place in the room, arms hanging, balance watched, no fussy corrections"""
import math
HANG=([.2,.15,0,.6,0,0,0],[.2,-.15,0,.6,0,0,0])
def wrap(a): return (a+math.pi)%(2*math.pi)-math.pi
def local(bot,x,y):
    w=bot.where(); c,s=math.cos(w['heading']),math.sin(w['heading']); dx,dy=x-w['x'],y-w['y']
    return c*dx+s*dy,-s*dx+c*dy
def calm(bot):
    bot.stand(); bot.wait(.8)
def lean(bot):
    f=bot.feel(); return max(abs(f['lean_ahead_deg']),abs(f['lean_left_deg']))
def drive(bot,err,limit=25):
    """err() -> ahead, left, turn, done. Smooth speeds; pauses when I lean"""
    t0=bot.where()['seconds']; v=[0,0,0]; worst=0
    while bot.where()['seconds']-t0<limit:
        a,l,t,done=err()
        if done: break
        L=lean(bot); worst=max(worst,L)
        if L>9: calm(bot); v=[0,0,0]; continue
        want=[max(-.3,min(.4,a)),max(-.25,min(.25,l)),max(-.6,min(.6,t))]
        v=[p+max(-.08,min(.08,q-p)) for p,q in zip(v,want)]
        bot.walk(*v); bot.wait(.12)
    calm(bot); return worst
def turn_to(bot,h,tol=.09):
    def e():
        t=wrap(h-bot.where()['heading']); return 0,0,math.copysign(max(.3,min(.6,1.5*abs(t))),t),abs(t)<tol
    return drive(bot,e,15)
def goto(bot,x,y,h=None,tol=.12):
    a,l=local(bot,x,y)
    if math.hypot(a,l)>tol:
        if math.hypot(a,l)>.45 and abs(math.atan2(l,a))>.5: turn_to(bot,bot.where()['heading']+math.atan2(l,a),.2)
        def e():
            a,l=local(bot,x,y); d=math.hypot(a,l); t=math.atan2(l,a) if d>.45 else 0
            k=max(.25,min(.45,1.2*d))/max(d,.01)
            return (a*k if abs(t)<.6 else 0),l*k,1.5*t,d<tol*.8
        drive(bot,e,20+4*math.hypot(a,l))
    if h is not None: turn_to(bot,h)
    w=bot.where(); bot.note("at %.2f %.2f %.2f, wanted %.2f %.2f %s"%(w['x'],w['y'],w['heading'],x,y,h))
