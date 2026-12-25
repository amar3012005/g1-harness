"""python run.py KIND YAW_DEG TABLE [slip]"""
import sys, math, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mockbot import Bot
import take
W = dict(box=("box", (.26, .27, .33)), vase=("round", (.19, .19, .24)), can=("round", (.07, .07, .16)), wide=("round", (.105, .105, .18)), round=("round", (.25, .25, .2)))
k, yaw, table = sys.argv[1], math.radians(float(sys.argv[2])), float(sys.argv[3])
b = Bot(W[k], (1.7, .1), yaw, table, "slip" in sys.argv); t = time.time()
take.take(b, 1.7, .1, table+W[k][1][2]/2)
print("PAPER END lifted %.3f between %s biggest step %.3f, %.1f s, thinking %.1f s, thing at" % (b.T[2]-table, b.between(), b.maxstep, b.t, time.time()-t), b.mine(b.T[None]).round(3), b.held and b.held[0])
