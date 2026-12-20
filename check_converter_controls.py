"""Negative controls: the fast DP must REJECT properties that are false."""
import sys, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lu_core import *
def run(n, blocks, coefA):
    P, idx = perms(n); N = len(P)
    C = load_C(n)
    I = np.array([[inv(p, q) for q in P] for p in P], dtype=np.int64)
    pcs = [j for k in blocks for j in range(k)]
    S = 2 ** len(pcs)
    G = (-coefA * I.T * S).astype(np.int64)
    front = np.zeros((N, n), dtype=np.int64)
    for t, q in enumerate(P):
        for j in range(n):
            r = list(q); x = r.pop(j); r.insert(0, x); front[t][j] = idx[tuple(r)]
    for j in reversed(pcs):
        newG = np.empty_like(G)
        for t, q in enumerate(P):
            Cx = C[q[j]] * S
            tot = G[t] + minplus(Cx, minplus(Cx, G[front[t][j]]))
            newG[t] = minplus(Cx, tot // 2)
        G = newG
    v = sum(k * (k - 1) // 2 for k in blocks)
    t0 = idx[tuple(range(1, n + 1))]
    return v, min((G[t0][s] - I[s][t0] * S - 3 * v * S // 2) / S for s in range(N))
print('IC5^(1) with coefficient 2 on I_after (should be <0):', run(5, [4,3,2,1], 2))
print('T4 T3 T2 only, no T1 (should be <0):', run(5, [4,3,2], 1))
print('T4 T4 T3 T3 T2 T2 (no T1):', run(5, [4,4,3,3,2,2], 1))
print('T4 T3 T2 T1 (IC^(1)):', run(5, [4,3,2,1], 1))
print('T4 only:', run(5, [4], 1))
print('empty converter:', run(5, [], 1))
