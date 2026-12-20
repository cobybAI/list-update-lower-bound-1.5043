"""Exact full-information DP for the inversion converter IC_n^(m) = T_{n-1}^m ... T_1^m.
Online knows everything except future multiplicities (it may even know the offline list).
Checks:  min_online E[ON(IC) - I_after] - I_before  >=  1.5*v   for every (pi_before, tau_before),
which is exactly the converter property used in the composition theorem:
      E[ON(IC)] >= 1.5 v + I_before + E[I_after].
Also reports the weaker AGvS inequality (10): E[ON] >= 1.5 v + I_before - E[I_after]."""
import sys, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lu_core import *

def run(n, m, sign_after):
    P, idx = perms(n); N = len(P)
    C = load_C(n)
    I = np.array([[inv(p, q) for q in P] for p in P], dtype=np.int64)
    pcs = []
    for k in range(n - 1, 0, -1):
        for _ in range(m):
            for j in range(k):
                pcs.append(j)
    L = len(pcs)
    SCALE = 2 ** L
    # G[t][s]: tau index t, pi index s ; terminal value = sign_after * I(pi,tau) (we minimise ON + sign*I_after ... )
    # we minimise E[ON - I_after] (sign_after=-1)  or  E[ON + I_after] (sign_after=+1)
    G = (sign_after * I.T * SCALE).astype(np.int64)   # G[t][s] = sign*I(P[s],P[t])
    front = np.zeros((N, n), dtype=np.int64)
    for t, q in enumerate(P):
        for j in range(n):
            r = list(q); x = r.pop(j); r.insert(0, x)
            front[t][j] = idx[tuple(r)]
    for j in reversed(pcs):
        newG = np.empty_like(G)
        for t, q in enumerate(P):
            x = q[j]; Cx = C[x] * SCALE
            once = G[t]
            tp = front[t][j]
            thr = minplus(Cx, minplus(Cx, G[tp]))   # after first request: two more requests to x
            tot = once + thr
            assert (tot % 2 == 0).all()
            newG[t] = minplus(Cx, tot // 2)
        G = newG
    v = m * sum(k * (k - 1) // 2 for k in range(1, n))
    t0 = idx[tuple(range(1, n + 1))]
    vals = G[t0]  # tau_before = id; by relabelling symmetry this covers all pairs
    worst = None
    for s in range(N):
        lhs = vals[s] - I[s][t0] * SCALE  # min E[ON + sign*I_after] - I_before
        slack = lhs - 3 * v * SCALE // 2
        if worst is None or slack < worst[0]: worst = (slack, P[s])
    return v, worst[0] / SCALE, worst[1]

for n in (3, 4, 5):
    for m in (1, 2, 3):
        v, sl, p = run(n, m, -1)
        v2, sl2, p2 = run(n, m, +1)
        print(f"n={n} m={m} v={v}:  min[E(ON - I_after) - I_before] - 1.5v = {sl} (at pi_before={p});"
              f"  AGvS(10) slack min[E(ON + I_after) - I_before] - 1.5v = {sl2}")
