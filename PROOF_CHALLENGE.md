# Adversarial re-check of the single-run converter proof (Theorem 4)

Goal: break the general-n proof of E[ON(T_{n-1}...T_1)] >= 3/2 C(n,3) + I_before + E[I_after].

| Attack | Outcome |
|---|---|
| **Information leak.** v1 of the corrected manuscript said the online player may be "told the offline list at all times". Offline moves a tripled item to the front at its first request, so that would reveal the multiplicity early. | **Real error in v1 wording; fixed.** With early knowledge, the first type-B block gives min E[ON - I_2] = 1/2 < 1 when I_1 = 1 (`check_pair.py` control). The theorem now states the information model explicitly (requests as issued; offline list only at block starts) and Remark 5 shows the assumption is necessary. The computations always used the correct model, so no number changes. |
| Pair projection: does the online player's dependence on other items' requests break the pairwise lemmas? | No. Within a block, the order of the pair's requests is fixed at the block start, and the pair's multiplicities are independent of all other coin flips. Conditioning on the history and on the other items' flips leaves a deterministic two-item strategy. Note that the pair's *future block types* do depend on other items' flips. That is why the argument is block-by-block with F_i-measurable types, not "condition on all other flips at once". |
| Block types: can a pair go back to type A, skip type B, or reach the end in type A? | No. Positions > k are frozen from T_k on, so non-A is absorbing. The first non-A block has exactly one item in the top k, because only one item sits at position k+1. T_1 cannot be type A. |
| Random stopping index i*. | {i* = i} is F_i-measurable. Multiplying each conditional inequality by F_i-measurable indicators and summing is valid; the telescoping is pathwise. |
| Event E (x in front when the next request arrives) might depend on the multiplicity. | It is decided before the next request, which is the first point where the multiplicity becomes observable. Paid swaps made after the first access but before the next request are inside E. |
| Paid swaps interleaved with other items' requests; extra swaps; free exchanges putting y in front. | Covered: in the first B block, free exchanges move only x and only forward. Every case bound counts the minimum number of pair transpositions. The exact two-item game (paid swaps at any time, run ends observable) gives min E[ON - I_2] = I_1 for one, two and three runs. |
| Teia's type-A inequality with paid exchanges (the published proofs tabulate only undominated actions). | Exact two-item game value 3/2 / 5/2, so it holds with equality (Python and Lean). |
| Offline cost accounting: OFF_xy = 1 per type-A block, 0 otherwise, sum C(n,3). | Correct. The adversary's actual offline cost is used; optimality is not needed. |
| Whole-theorem check independent of the proof. | Full-information exact DP (online knows all past requests and the offline list at block starts): min slack exactly 0 for n = 3, 4, 5, 6 (m = 1) and n <= 5 (m = 2, 3). Negative controls are rejected. The n = 5 cases are also in Lean. |
| Composition needs +E[I_after] (not only I_before). | Yes. With only the weak form (Ambühl's eq. 2.16), round t+1 could start with free inversions. The strong form is exactly what telescopes. |

Conclusion: the proof stands after the wording fix. Residual risk is in the pen-and-paper composition/Yao argument, which follows AGvS 2001 and is not formalised.
