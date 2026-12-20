"""Exact 2-item game for Teia's block lemma and the Phase-2 lemmas, with paid exchanges allowed at
any time and the online learning when a run ends (next request is a different item).
State: online order (0 = agrees with offline [x before y], 1 = inverted).
Block: first item f (front in offline) requested a in {1,3} times, then second item g requested b in {1,3}.
Offline: g tripled -> offline order becomes [g f] (inversion reference flips)."""
from fractions import Fraction as F
from functools import lru_cache
# a request to item z with online state s: cost 1 iff z is behind. Online may pay to swap before access
# (cost 1), access, then free-move z ahead (cost 0), then paid swap after (cost 1)  -> all reachable end
# states with their min cost:
def serve(order, z):
    # order: tuple of two items front-first. returns dict end_order -> min cost
    behind = order[1] == z
    other = (order[1], order[0])
    res = {}
    # option: no pre-swap
    c = 1 if behind else 0
    res[order] = c if not behind else c
    # free move z ahead after access
    if behind: res[other] = min(res.get(other, 99), c)
    # pre-swap (paid 1) then access
    if behind: res[other] = min(res.get(other, 99), 1 + 0)
    # post paid swaps
    for o, cc in list(res.items()):
        oo = (o[1], o[0]); res[oo] = min(res.get(oo, 99), cc + 1)
    return res

def run_value(order, z, cont):
    """z requested once, then w.p.1/2 twice more; online reacts after each request; cont(order, mult) gives
    continuation value, where online already KNOWS the multiplicity when cont is called
    (it may still do paid swaps there: handled by min over swaps in cont)."""
    best = None
    for o1, c1 in serve(order, z).items():
        once = cont(o1, 1)
        thr = min(c2 + min(c3 + cont(o3, 3) for o3, c3 in serve(o2, z).items()) for o2, c2 in serve(o1, z).items())
        v = c1 + F(1, 2) * (once + thr)
        best = v if best is None or v < best else best
    return best

def with_swaps(order, f):  # allow paid swap between runs
    other = (order[1], order[0])
    return min(f(order), 1 + f(other))

x, y = 'x', 'y'
def teia_block(start_inverted):
    order0 = (y, x) if start_inverted else (x, y)
    def after_f(o, a):
        return with_swaps(o, lambda o2: run_value(o2, y, lambda o3, b: with_swaps(o3, lambda o4:
               (1 if o4 != ((y, x) if b == 3 else (x, y)) else 0))))
    return with_swaps(order0, lambda o: run_value(o, x, after_f))  # = min E[ON + I_out]
for inv0 in (0, 1):
    val = teia_block(inv0)
    print(f"Teia block T_k (both in top k), I_in={inv0}: min E[ON + I_out] = {val};  needed 1.5*OFF + I_in = {F(3,2)+inv0}")

def phase2(m, start_inverted):
    # x (front in offline) requested in m runs, y never requested; min E[ON - I_out] (we need >= I_in)
    def rec(o, k):
        if k == m:
            return with_swaps(o, lambda o2: -(1 if o2 == (y, x) else 0))
        return with_swaps(o, lambda o2: run_value(o2, x, lambda o3, a: rec(o3, k + 1)))
    return rec((y, x) if start_inverted else (x, y), 0)
for m in (1, 2, 3):
    for inv0 in (0, 1):
        print(f"Phase 2 with {m} run(s) of x, I_1={inv0}: min E[ON - I_2] = {phase2(m, inv0)}  (need >= {inv0})")

# Information control: if the online player learned the multiplicity of x at its FIRST request
# (as it would if it could watch the offline list move a tripled item to the front), the single-run
# Phase-2 inequality fails. This shows the theorem's information assumption is necessary.
def phase2_clairvoyant(start_inverted):
    o0 = (y, x) if start_inverted else (x, y)
    best_by_a = []
    for a in (1, 3):
        def rest(o, k):
            if k == a:
                return with_swaps(o, lambda o2: -(1 if o2 == (y, x) else 0))
            return with_swaps(o, lambda o2: min(c + rest(o3, k + 1) for o3, c in serve(o2, x).items()))
        best_by_a.append(rest(o0, 0))
    return F(1, 2) * sum(best_by_a)
for inv0 in (0, 1):
    print(f"CONTROL (clairvoyant multiplicity), single run, I_1={inv0}: min E[ON - I_2] = {phase2_clairvoyant(inv0)}  (theorem needs >= {inv0}; failure expected for I_1=1)")
