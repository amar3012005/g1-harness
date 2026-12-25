import see
def run(bot):
    bot.steps(lift=.10)
    bot.step_to(3.6,0,0)
    bot.note(str(bot.where())+str(bot.feel()))
    see.show(bot,1.2,5.2,.1,1.6,.2)
