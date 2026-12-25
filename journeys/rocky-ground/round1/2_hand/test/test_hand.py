import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skill"))
import hand

class Bot:  # any call other than hands() raises AttributeError
    def __init__(self, over=False): self.sent, self.over = [], over
    def hands(self, left, right):
        if self.over: raise RuntimeError("run over")
        self.sent.append((left, right))

nan = float("nan")
looks = [{}, None, {"lean": [nan, nan], "tipping": [nan, nan]}, {"lean": [40, 0], "tipping": [200, 0]}]
for start in ({}, {"hand": None}, {"hand": {}}, {"hand": {"grip": nan}}):
    bot, mem = Bot(), dict(start)
    t = time.perf_counter()
    for k in range(1000):
        mem["legs"] = {"mode": ["look", "cross", "recover", "arrive"][k % 4]}
        hand.act(bot, looks[k % 4], mem)
    assert time.perf_counter() - t < 0.1
    assert bot.sent == [(0.5, 0.5)], bot.sent
mem = {}
try: hand.act(Bot(over=True), {}, mem)
except RuntimeError: pass
else: raise AssertionError("RuntimeError was swallowed")
assert "grip" not in mem["hand"]
print("ok")
