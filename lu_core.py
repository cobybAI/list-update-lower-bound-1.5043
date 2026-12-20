"""Independent exact verifier for list-update lower bounds (partial cost model).
Written from scratch for the audit; does not import or reuse any package code.
All arithmetic is integer (Python int / numpy int64 with overflow-safe bounds)."""
import itertools, heapq
import numpy as np

def perms(n):
    P = list(itertools.permutations(range(1, n + 1)))
    return P, {p: i for i, p in enumerate(P)}

def inv(p, q):
    pos = {v: i for i, v in enumerate(q)}
    a = [pos[v] for v in p]
    return sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])

def step_cost_dijkstra(n):
    """C[x][i][j] = min cost to go from list P[i] to list P[j] while serving one request to x,
    computed by Dijkstra on an explicit state graph (NOT via the closed-form lemma):
      phase 0: paid adjacent swaps (cost 1)  -> access x (cost = #items before x) -> phase 1
      phase 1: free exchange: move x to any earlier position (cost 0) -> phase 2
      phase 2: paid adjacent swaps (cost 1)."""
    P, idx = perms(n)
    N = len(P)
    nb = []
    for p in P:
        l = []
        for k in range(n - 1):
            q = list(p); q[k], q[k + 1] = q[k + 1], q[k]
            l.append(idx[tuple(q)])
        nb.append(l)
    C = np.zeros((n + 1, N, N), dtype=np.int64)
    for x in range(1, n + 1):
        for s in range(N):
            # dist over (phase, perm)
            INF = 10 ** 9
            d = {}
            pq = [(0, 0, s)]
            while pq:
                c, ph, u = heapq.heappop(pq)
                if (ph, u) in d: continue
                d[(ph, u)] = c
                if ph in (0, 2):
                    for v in nb[u]:
                        if (ph, v) not in d: heapq.heappush(pq, (c + 1, ph, v))
                if ph == 0:
                    p = P[u]; k = p.index(x)
                    heapq.heappush(pq, (c + k, 1, u))
                if ph == 1:
                    p = list(P[u]); k = p.index(x)
                    for t in range(k + 1):
                        q = p[:k] + p[k + 1:]; q.insert(t, x)
                        heapq.heappush(pq, (c, 2, idx[tuple(q)]))
            for t in range(N):
                C[x][s][t] = d[(2, t)]
    return C

def step_cost_formula(n):
    """The closed-form claimed in Gemini's Lemma 2 (used only to cross-check)."""
    P, idx = perms(n); N = len(P)
    C = np.zeros((n + 1, N, N), dtype=np.int64)
    I = np.array([[inv(p, q) for q in P] for p in P])
    for x in range(1, n + 1):
        for s, p in enumerate(P):
            k = p.index(x); B = p[:k]
            for t, q in enumerate(P):
                qx = q.index(x)
                C[x][s][t] = k + I[s][t] - sum(1 for y in B if q.index(y) > qx)
    return C

def minplus(Cx, V):
    """out[i] = min_j Cx[i,j] + V[j]  (vectorised, exact ints)"""
    return (Cx + V[None, :]).min(axis=1)

import os as _os
def load_C(n):
    """step-cost table, computed by Dijkstra (cached next to this file)."""
    f = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), f'C{n}.npy')
    if _os.path.exists(f):
        return np.load(f)
    C = step_cost_dijkstra(n); np.save(f, C); return C
