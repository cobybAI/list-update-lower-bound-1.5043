"""Repair/extension: re-optimise adversary weights on a FIXED prefix tree for a given converter cost v.
LP (Charnes-Cooper):  max  V(root,id) + 1.5 v S   s.t.  sum_{u,tau} q(u,tau)(OFF(u,tau)+v) = 1,  S = sum q,
  P(u) = sum_tau q(u,tau) + sum_children P(ux)
  V(u,pi) <= sum_tau q(u,tau) I(pi,tau) + sum_x W(u,pi,x)
  W(u,pi,x) <= P(ux) C_x(pi,pi') + V(ux,pi')    for all pi'
LP output is only a candidate: weights are rounded to integers and re-verified EXACTLY by check_bound.py."""
import sys, json, numpy as np, scipy.sparse as sp
from scipy.optimize import linprog
from fractions import Fraction as F
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_bound import *

def solve(nodes, v, leaf_nodes=None):
    nodes = sorted(nodes, key=lambda u: (len(u), u))
    nid = {u: i for i, u in enumerate(nodes)}
    children = {u: [c for c in nodes if len(c) == len(u) + 1 and c[:len(u)] == u] for u in nodes}
    leaf_nodes = [u for u in nodes if u != ()] if leaf_nodes is None else leaf_nodes
    OFF = {u: offline_min(u) for u in leaf_nodes}
    # variable layout
    nq = len(leaf_nodes) * N
    qoff = 0; poff = nq; voff = poff + len(nodes)
    edges = [(u, c) for u in nodes for c in children[u]]
    eid = {e: i for i, e in enumerate(edges)}
    woff = voff + len(nodes) * N
    nv = woff + len(edges) * N
    qi = lambda li, t: qoff + li * N + t
    Pi = lambda u: poff + nid[u]
    Vi = lambda u, p: voff + nid[u] * N + p
    Wi = lambda e, p: woff + eid[e] * N + p
    rows, cols, vals, b = [], [], [], []
    r = 0
    lidx = {u: i for i, u in enumerate(leaf_nodes)}
    # V constraints
    for u in nodes:
        for p in range(N):
            rows.append(r); cols.append(Vi(u, p)); vals.append(1.0)
            if u in lidx:
                for t in range(N):
                    if I[p, t]:
                        rows.append(r); cols.append(qi(lidx[u], t)); vals.append(-float(I[p, t]))
            for c in children[u]:
                rows.append(r); cols.append(Wi((u, c), p)); vals.append(-1.0)
            b.append(0.0); r += 1
    # W constraints
    for (u, c) in edges:
        x = c[-1]; Cx = C[x]
        for p in range(N):
            for p2 in range(N):
                rows += [r, r, r]; cols += [Wi((u, c), p), Pi(c), Vi(c, p2)]
                vals += [1.0, -float(Cx[p, p2]), -1.0]; b.append(0.0); r += 1
    A_ub = sp.csr_matrix((vals, (rows, cols)), shape=(r, nv))
    # equalities
    er, ec, ev, eb = [], [], [], []
    k = 0
    for u in nodes:
        er.append(k); ec.append(Pi(u)); ev.append(1.0)
        if u in lidx:
            for t in range(N):
                er.append(k); ec.append(qi(lidx[u], t)); ev.append(-1.0)
        for c in children[u]:
            er.append(k); ec.append(Pi(c)); ev.append(-1.0)
        eb.append(0.0); k += 1
    for u in leaf_nodes:
        for t in range(N):
            er.append(k); ec.append(qi(lidx[u], t)); ev.append(float(OFF[u][t] + v))
    eb.append(1.0); k += 1
    A_eq = sp.csr_matrix((ev, (er, ec)), shape=(k, nv))
    cobj = np.zeros(nv); cobj[Vi((), ID)] = -1.0
    for li in range(len(leaf_nodes)):
        for t in range(N): cobj[qi(li, t)] -= 1.5 * v
    bounds = [(0, None)] * (nv)
    for i in range(voff, nv): bounds[i] = (None, None)
    res = linprog(cobj, A_ub=A_ub, b_ub=b, A_eq=A_eq, b_eq=eb, bounds=bounds, method='highs')
    q = res.x[:nq]
    sol = [(u, P[t], q[lidx[u] * N + t]) for u in leaf_nodes for t in range(N) if q[lidx[u] * N + t] > 1e-12]
    return -res.fun, sol

def round_and_verify(sol, v, scales=(10**3, 10**4, 10**5, 10**6, 10**7)):
    best = None
    tot = sum(w for _, _, w in sol)
    for S in scales:
        leaves = [(u, t, int(round(w / tot * S))) for u, t, w in sol]
        leaves = [l for l in leaves if l[2] > 0]
        M, SO, W, offs, out = check(leaves, f'rounded S={S}')
        if best is None or out[v] > best[0]: best = (out[v], leaves)
    return best

if __name__ == '__main__':
    v = int(sys.argv[1]); certfile = sys.argv[2]; outfile = sys.argv[3]
    data = json.load(open(certfile))
    seqs = [tuple(l['sequence']) for l in data['leaves']]
    nodes = {()}
    for s in seqs:
        for k in range(len(s) + 1): nodes.add(s[:k])
    val, sol = solve(nodes, v)
    print(f"LP value on prefix tree of {os.path.basename(certfile)} ({len(nodes)} nodes), v={v}: {val:.10f}; support {len(sol)}")
    best = round_and_verify(sol, v)
    print("BEST exact:", best[0], float(best[0]), "leaves", len(best[1]))
    json.dump({"format": "leaves: request sequence, target offline list, integer weight", "source": "reopt_lp.py output", "description": f"LP re-weighting for v={v}", "leaves": [{"sequence": list(u), "target": list(t), "weight": w} for u, t, w in best[1]]}, open(outfile, 'w'), indent=1)
