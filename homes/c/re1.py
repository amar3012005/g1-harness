from bigball import *
def st(bot,t):
    b=ball(bot,cam="eyes"); bot.note((t,"ball",rnd(b),"L",rnd(bot.hand("left")),"R",rnd(bot.hand("right")),rnd(list(bot.where().values())))); return b
def run(bot):
    bot.arms(left=[.1,.35,0,.2,0,0,0],right=[.1,-.35,0,.2,0,0,0]); bot.wait(1)
    b=st(bot,"arms back")
    bot.step_to(b[0]-.55,b[1]-.05,12); b=st(bot,"stepped bent")
    if b: bot.step_to(b[0]-.5,b[1],0); b=st(bot,"stepped bent")
