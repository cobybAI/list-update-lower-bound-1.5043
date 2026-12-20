import sys, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lu_core import *
for n in (3, 4, 5):
    A = step_cost_dijkstra(n); B = step_cost_formula(n)
    print(n, 'triples', n * len(perms(n)[0]) ** 2, 'mismatches', int((A[1:] != B[1:]).sum()))
    np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'C{n}.npy'), A)
