import take_ball as t
def run(bot):
    t.leave_stand(bot); r = t.to_stand(bot)
    if r: r = t.over(bot)
    t.show(bot); bot.note(r); bot.note(bot.hand()); bot.note(bot.balls())
