"""The gate.  A new version may replace the stable one only if no case got worse and more is right in total."""


def decide(old, new, least=4):
    """old, new: {case: [True, False, ...]} from the same rooms  ->  (accepted, reasons)"""
    why = []
    for c in sorted(set(old) | set(new)):
        o, n = old.get(c, []), new.get(c, [])
        if len(o) != len(n) or len(n) < least: why.append("%s was not tested enough" % c)
        elif sum(n) < sum(o): why.append("%s got worse (%d, was %d of %d)" % (c, sum(n), sum(o), len(o)))
    if sum(map(sum, new.values())) <= sum(map(sum, old.values())): why.append("not more right in total")
    return not why, why
