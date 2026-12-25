import take_ball as t
def run(bot):
    r = t.grip(bot, t.see(bot, "stand")); t.show(bot); bot.note(r); bot.note(bot.hand()); bot.note(bot.balls()); bot.note(bot.fingers())
