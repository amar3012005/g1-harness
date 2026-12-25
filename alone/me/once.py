import take_ball as t
def run(bot):
    bot.note("stand: %s" % t.from_stand(bot)); bot.note(bot.feel()); bot.note(bot.balls())
