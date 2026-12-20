"""Exact verification of a certificate file (certificates/*.json).
Weight-format files: leaves with integer 'weight'.  Baseline files: leaves with 'probability_numerator' for the
expected-ratio objective at a given v; converted exactly to weights w_i = q_i * L / (OFF_i + v).
Prints W, sum w*OFF, M = min_D sum w (ON + I), and c(v) = (M + 3/2 v W)/(sum w OFF + v W) for v = 30, 20, 10."""
import sys, os, json
from math import lcm
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_bound import check, offline_min, idx

def load(path):
    d = json.load(open(path))
    L = d['leaves']
    if 'weight' in L[0]:
        return d, [(tuple(l['sequence']), tuple(l['target']), l['weight']) for l in L], None
    v = d['v']
    offs = [int(offline_min(tuple(l['sequence']))[idx[tuple(l['target'])]]) for l in L]
    bad = [(l['sequence'], l['target'], l['published_OFF'], o) for l, o in zip(L, offs) if l['published_OFF'] != o]
    print('published OFF values that differ from exact offline minima:', bad)
    D = lcm(*[o + v for o in offs])
    return d, [(tuple(l['sequence']), tuple(l['target']), l['probability_numerator'] * D // (o + v)) for l, o in zip(L, offs)], v

if __name__ == '__main__':
    for p in sys.argv[1:]:
        d, leaves, v = load(p)
        print('==', os.path.basename(p), '|', d['source'])
        check(leaves, d['description'])
