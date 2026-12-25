import goto,red,mapit
F=([.5,.05,0,-1.,0,0,0],[.5,-.05,0,-1.,0,0,0])
def run(bot):
    bot.arms(left=F[0],right=F[1]); bot.hands(1,1); bot.wait(.8)
    goto.goto(bot,.85,1.8); goto.goto(bot,1.6,2.55,-.5)
    P=mapit.cloud(bot,(0,-.7)); mapit.draw(bot,P,.8,4.5,0,4)
    bot.move_joints({"waist_yaw":-.7},1.); bot.wait(.4)
    w=bot.where()
    for b in red.blobs(bot): bot.note("%s"%b)
