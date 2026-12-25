"""Hand: both hands half closed for the whole run, sent once. Nothing is held."""

GRIP = 0.5  # 0 open, 1 fist: fingers tucked in, but still soft if I land on them


def act(bot, seen, mem):
    mine = mem.get("hand")
    if not isinstance(mine, dict):
        mine = mem["hand"] = {}
    if mine.get("grip") == GRIP:
        return
    bot.hands(GRIP, GRIP)  # a RuntimeError here means the run is over: let it through
    mine["grip"] = GRIP
