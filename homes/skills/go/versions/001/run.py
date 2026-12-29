"""Go there, called from the shelf.  The habit itself is go.py beside this file: an exact copy of homes/go.py of 25 December 2026, 03:37.
homes.shelf has put that go.py under the body's order go_to before this runs, so the skill and every other skill that orders go_to use the same version."""


def run(bot, ahead, left, near=0., facing=None, tall=False):
    r = bot.go_to(ahead, left, tall=tall, near=near, facing=facing); ok = bool(r.pop("arrived")); why = r.pop("why") or "I stand there"
    return dict(ok=ok, why=why, measured=r)
