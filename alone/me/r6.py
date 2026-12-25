import take_ball as t
def run(bot):
    r = False
    for _ in range(3):
        r = t.back(bot, .5)
        if r: break
        if not bot.fingers()['holding']: break
    t.show(bot); bot.note(("clear", r, "holding", bot.fingers()['holding'])); bot.note(bot.balls())
