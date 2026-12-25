# go to a place counted from where I started: x ahead, y left, h heading (rad)
import math
def to(bot,x,y,h=None,**k):
    w=bot.where(); c,s=math.cos(w['heading']),math.sin(w['heading']); dx,dy=x-w['x'],y-w['y']
    f=None if h is None else math.degrees(math.atan2(math.sin(h-w['heading']),math.cos(h-w['heading'])))
    r=bot.go_to(dx*c+dy*s,-dx*s+dy*c,facing=f,**k); bot.note(str(r)+str(bot.where())); return r
