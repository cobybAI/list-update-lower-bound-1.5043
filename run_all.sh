#!/usr/bin/env bash
# Reproduce every Python/C computation. Usage: bash verifier/run_all.sh [logdir]   (run from repo root)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; V="$ROOT/verifier"; L="${1:-$ROOT/logs/python}"; mkdir -p "$L" "$ROOT/logs/c"
cd "$V"
python3 check_stepcost.py              | tee "$L/step_cost_lemma.txt"
python3 check_converter.py             | tee "$L/converter_dp_n3_n5.txt"
python3 check_converter_controls.py    | tee "$L/converter_negative_controls.txt"
python3 check_pair.py                  | tee "$L/pair_games.txt"
python3 check_certificate.py "$ROOT"/certificates/*.json | tee "$L/certificates.txt"
python3 check_converter_explicit.py    | tee "$L/converter_explicit_recursion_n3_n4.txt"
python3 gen_lean_certificates.py
gcc -O3 -o "$V/c/conv_n" "$V/c/conv_n.c"
for a in "3 1" "4 1" "5 1" "5 2" "5 3" "6 1"; do "$V/c/conv_n" $a; done | tee "$ROOT/logs/c/conv_n.txt"
python3 reopt_lp.py 10 "$ROOT/certificates/D8_gemini.json" "$L/R45_rederived.json" | tee "$L/lp_reweighting_v10.txt"
python3 - "$ROOT/certificates/R45_claude.json" "$L/R45_rederived.json" <<'PY' | tee "$L/R45_rederived_compare.txt"
import json,sys
a=json.load(open(sys.argv[1]))['leaves']; b=json.load(open(sys.argv[2]))['leaves']
key=lambda l:(tuple(l['sequence']),tuple(l['target']))
print('re-derived LP certificate identical to certificates/R45_claude.json:', sorted(map(lambda l:(key(l),l['weight']),a))==sorted(map(lambda l:(key(l),l['weight']),b)))
PY
