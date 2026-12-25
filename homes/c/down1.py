from bigball import *
def run(bot):
    bot.hands(0,0)
    bot.arms(left=[-.3,.6,0,.5,0,0,0],right=[-.3,-.6,0,.5,0,0,0]); bot.wait(.8)
    bot.bend(1.,2.5); bot.move_joints({"waist_pitch":.45},1.2); bot.wait(.3)
    b=ball(bot); bot.note(rnd(b)); bot.note((bot.hand("left"),bot.hand("right")))
    if b is None: return
    for s,g in (("left",1),("right",-1)):
        bot.hand_to(b[0]-.03,b[1]+g*.2,.16,1.5,straight=False,side=s,palm=(0,-g,.1),fingers=(1,0,-.6))
    b=ball(bot); bot.note(rnd(b)); bot.note((bot.hand("left"),bot.hand("right"))); bot.note(bot.feel())
