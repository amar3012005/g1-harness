import take_ball as t
def run(bot):
    bot.arms(left=t.HANG_L, right=t.HANG_R); bot.wait(1.2)
    for a, l in ((0, -.6), (0, -.6)):
        bot.note(bot.step_to(a, l, 0))
    b = t.see(bot, "stand"); w = bot.where(); bot.note((b, w, bot.fingers()['holding']))
    if b and b[1] > .75 and bot.fingers()['holding']:
        bot.note(bot.step_to(1.5, 0, -math_deg(w['heading']))); bot.note(bot.where())
    bot.note(("holding", bot.fingers()['holding'])); bot.note(bot.feel())
def math_deg(x):
    return x*57.3
