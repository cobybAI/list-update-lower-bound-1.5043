"""Second, structurally different check of the converter: explicit recursion over the random
request tree, explicitly simulating the offline algorithm (triply-requested item to front at its
first request), memoised on (remaining-block-list, offline list, position-in-block, online list).
Online cost uses the Dijkstra step-cost tables. Exact Fractions."""
import sys, numpy as np
from fractions import Fraction as F
from functools import lru_cache
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lu_core import *

def converter(n, m):
    P, idx = perms(n); N = len(P)
    C = load_C(n)
    blocks = tuple(k for k in range(n - 1, 0, -1) for _ in range(m))
    @lru_cache(maxsize=None)
    def val(bi, j, run_start, off, on):
        # bi: block index, j: index into run_start (items requested in order of run_start list)
        if bi == len(blocks):
            return -F(inv(P[on], off))
        k = blocks[bi]
        if j == k:
            return val(bi + 1, 0, off, off, on)
        x = run_start[j]
        # offline treatment: once -> leave; thrice -> move x to front at first request
        off3 = list(off); off3.remove(x); off3 = tuple([x] + off3)
        best = None
        for s1 in range(N):
            c1 = int(C[x][on][s1])
            a = val(bi, j + 1, run_start, off, s1)
            # two more requests to x, online reacts to each
            b = min(int(C[x][s1][s2]) + min(int(C[x][s2][s3]) + val(bi, j + 1, run_start, off3, s3) for s3 in range(N)) for s2 in range(N)) if True else None
            tot = c1 + (a + b) / 2
            if best is None or tot < best: best = tot
        return best
    v = m * sum(k * (k - 1) // 2 for k in range(1, n))
    ident = tuple(range(1, n + 1))
    worst = min(val(0, 0, ident, ident, s) - inv(P[s], ident) - F(3, 2) * v for s in range(N))
    return v, worst

for n in (3, 4):
    for m in (1, 2, 3):
        print(n, m, converter(n, m))
