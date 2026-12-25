import take_ball as t
def run(bot):
    r = t.leave_stand(bot); t.show(bot); bot.note(("still holding", r, bot.fingers()['holding']))
    if r: bot.note(bot.step_to(0, -.6, 0)); bot.note(bot.step_to(0, -.6, 0))
    bot.note([[round(v, 2) for v in b] for b in bot.balls()]); bot.note(bot.where()); bot.note(bot.fingers()['holding'])
