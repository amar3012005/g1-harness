"""The gate.  Old and new run in the same rooms with the same sensor noise, several noises per room, and are compared pair by pair.
Accepted: more pairs won than lost, so clearly that luck alone would do it in at most one of ten cases, and no part clearly worse."""
from math import comb


def luck(won, lost):
    """how often a coin would give at least this many wins"""
    n = won + lost; return sum(comb(n, k) for k in range(won, n + 1)) / 2 ** n if n else 1.


def decide(old, new, least=4):
    """old, new: {case: [True, False, ...]}, the same rooms and noises in the same order  ->  (accepted, reasons)"""
    why = []; W = L = 0
    for c in sorted(set(old) | set(new)):
        o, n = old.get(c, []), new.get(c, [])
        if len(o) != len(n) or len(n) < least: why.append("%s was not tested enough" % c); continue
        w, l = sum(b and not a for a, b in zip(o, n)), sum(a and not b for a, b in zip(o, n)); W += w; L += l
        if l - w >= max(1, round(len(n) / 12)): why.append("%s got worse (%d, was %d of %d)" % (c, sum(n), sum(o), len(o)))
    if W <= L: why.append("not more right in total (%d won, %d lost)" % (W, L))
    elif luck(W, L) > .1: why.append("better, but it could be luck (%d won, %d lost, chance %.2f)" % (W, L, luck(W, L)))
    return not why, why
