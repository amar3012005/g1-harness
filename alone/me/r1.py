import take_ball as t
def run(bot):
    bot.step_to(.6, 0, 0); bot.step_to(0, 0, 55)
    r = t.to_stand(bot); t.show(bot); bot.note(r); bot.note(bot.balls()); bot.note(bot.feel())
