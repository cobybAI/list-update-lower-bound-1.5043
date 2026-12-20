"""Independent exact verification of a FLUP certificate {(sigma_i, tau_i, w_i)} on n=5 items.
   M  = min over deterministic online algorithms (arbitrary paid exchanges, no knowledge of
        whether/how the sequence continues, no knowledge of tau) of sum_i w_i (ON_i + I(pi_end, tau_i))
   OFF_i = exact minimum offline cost of serving sigma_i from id and ending in tau_i
   c(v) = (M + 3/2 v W) / (sum w_i OFF_i + v W)       [ratio of expectations]
Reads only sequences/targets/weights from the JSON (as data)."""
import sys, json, numpy as np
from fractions import Fraction as F
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lu_core import *

n = 5
P, idx = perms(n); N = len(P)
C = load_C(5)
I = np.array([[inv(p, q) for q in P] for p in P], dtype=np.int64)
ID = idx[tuple(range(1, n + 1))]

def offline_min(seq):
    d = np.full(N, 10 ** 9, dtype=np.int64); d[ID] = 0
    for x in seq:
        d = (d[:, None] + C[x]).min(axis=0)
    return d

def online_value(leaves):
    # build prefix tree
    from collections import defaultdict
    ends = defaultdict(list); nodes = {()}
    for s, t, w in leaves:
        ends[s].append((t, w))
        for k in range(len(s) + 1): nodes.add(s[:k])
    sub = defaultdict(int)
    for s, t, w in leaves:
        for k in range(len(s) + 1): sub[s[:k]] += w
    V = {}
    for u in sorted(nodes, key=len, reverse=True):
        val = np.zeros(N, dtype=object)
        val = np.zeros(N, dtype=np.int64)
        for t, w in ends[u]:
            val += w * I[:, idx[t]]
        for ch in nodes:
            if len(ch) == len(u) + 1 and ch[:len(u)] == u:
                x = ch[-1]
                val += (sub[ch] * C[x] + V[ch][None, :]).min(axis=1)
        V[u] = val
    return int(V[()][ID])

def check(leaves, name, claimed_off=None):
    leaves = [(tuple(s), tuple(t), int(w)) for s, t, w in leaves]
    W = sum(w for _, _, w in leaves)
    offs = []
    for s, t, w in leaves:
        offs.append(int(offline_min(s)[idx[t]]))
    SO = sum(w * o for (s, t, w), o in zip(leaves, offs))
    M = online_value(leaves)
    print(f"[{name}] leaves={len(leaves)} W={W} sum w*OFF={SO} M=min_D sum w(ON+I)={M}  M/SO={float(F(M,SO)):.6f}")
    if claimed_off is not None:
        bad = [(s, t, c, o) for (s, t, w), c, o in zip(leaves, claimed_off, offs) if c != o]
        print(f"   claimed OFF_i mismatches: {bad}")
    out = {}
    for v in (30, 20, 10, 0):
        c = (F(M) + F(3, 2) * v * W) / (SO + v * W)
        out[v] = c
        print(f"   v={v:2d}: c = {c} = {float(c):.10f}   excess over 3/2 = {float(c - F(3,2)):.3e}")
    return M, SO, W, offs, out

