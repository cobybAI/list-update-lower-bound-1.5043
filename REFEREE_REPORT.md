# Referee report: "Improved Lower Bounds for Randomized Online List Update in the Partial Cost Model" (Gemini, Dec 2026)

Auditor: Claude (independent adversarial audit), 17 Dec 2026. Not peer review. Not published or sent anywhere.
Submitted material audited: Gemini's original submission package (manuscript, certificates, Python/C++ verifiers, Lean draft). The original package is retained by the project and is not part of this repository.

> **Reading note.** Sections 1–7 are the first-round report on Gemini's original manuscript. Theorem numbers there refer to that manuscript, and file names such as `list_update_lower_bound_corrected.tex` refer to the first-round audit package, which `manuscript/main.tex` supersedes. The addendum at the end describes the release version.

## 1. Summary verdict

**The main numerical results are correct.** Every bound claimed in the manuscript was reproduced exactly by an independently written verifier (Python, integer arithmetic, no package code reused) and again inside Lean 4 (compiled recomputation, `native_decide`). The analytic ingredients (step-cost lemma, double-repetition converter, composition/Yao argument) are correct, with minor rigor gaps listed below.

**The literature framing is wrong in ways that must be fixed before any release:**

1. The prior record is not 1.50084. Ambühl's 2002 ETH dissertation (Diss. ETH No. 14529) proves **1.5 + 1/864 ≈ 1.5011574**, and Ambühl–Gärtner–von Stengel's later paper (arXiv 1002.2440, ACM TALG 2013) cites it as the best bound. I reproduced 1297/864 exactly from the thesis's Table 2.3 with my verifier.
2. **Theorem 3 (the "tightened" double-repetition converter IC^(2), v = 20) is not new.** It is in the same thesis, Section 2.5, eqs. (2.17)–(2.19), with essentially the same "last two runs" case analysis. The thesis's improvement from 1777/1184 to 1297/864 is exactly the switch from v = 30 to v = 20 on the same adversary distribution (verified: AGvS's Table 3 weights evaluated at v = 20 give 1297/864).
3. The citation "Ambühl, Gärtner, von Stengel, FOCS 2000, pp. 458–467" does not exist. The paper appeared only in Theoretical Computer Science 268 (2001) 3–16 (accepted May 2000). I checked the FOCS 2000 accepted-papers list: no such paper.
4. Consequently "26-year-old record" and "3.30× the excess" are wrong. Against the actual record (excess 1/864 ≈ 1.157·10⁻³) the improvement is **2.41×** at v = 20, and still **1.77×** at v = 30.

**What is genuinely new (to the extent I could check the literature):** the two finite adversary certificates D5 and D8, which raise the best known lower bound from 1.5011574 to **3756922/2499973 ≈ 1.5027850**. The bound is still above the old record with the original AGvS converter (v = 30): 20464873/13624682 ≈ 1.5020441.

**Audit addition (Claude, not Gemini):** a *single* run of each block, IC^(1) = T₄T₃T₂T₁ with v = C(5,3) = 10, already satisfies the strong converter inequality E[ON] ≥ 3/2·v + I_before + E[I_after]. Ambühl's thesis has only the weaker form without the I_after term (its eq. 2.16) and therefore uses two repetitions. With v = 10, Gemini's D8 weights give 9590503/6375102 ≈ 1.5043686, and LP re-optimised weights on the same prefix tree give **263718612/175299971 ≈ 1.5043848**. Proof and verification are in `manuscript/main.tex` (Theorem 4) and `docs/PROOF_CHALLENGE.md`. In the first round, originality was checked only against AGvS 2001, Ambühl 2002 and AGvS arXiv 1002.2440; the wider release search is in `docs/LITERATURE.md`.

**Release readiness:** the original manuscript is *not* release-ready, because of the false attributions and fabricated citation. The corrected manuscript in this package fixes them. It is mathematically ready for expert review, but it has not been peer reviewed, and the originality search is limited (see Section 5).

## 2. Theorem-by-theorem verdicts

| Item | Claim | Verdict | Evidence |
|---|---|---|---|
| Lemma 2 (single-step cost identity) | closed form for min cost π₀ →ₓ π₁ with paid + free exchanges | **Correct.** Proof is sound (lower bound by disjoint unit charges; achievability by the stated swap schedule). | Exhaustive Dijkstra on the explicit 3-phase move graph, n = 3, 4, 5: 0 mismatches in 108 / 2,304 / 72,000 triples. Also in Lean (fixpoint-checked relaxation). |
| Theorem 3 (IC_n^(2) converter) | E[ON] ≥ 3/2·v + I_before + E[I_after], v = 2C(n,3) | **Correct but not new** (Ambühl 2002, eqs. 2.17–2.19). Also not "tight": one repetition suffices (Section 4). | Full-information exact DP for n = 3, 4, 5 over all 120 starting online lists: slack exactly 0. Second, structurally different recursion (n = 3, 4) agrees. 2-item game with paid exchanges confirms both pair lemmas. |
| Theorem 4 (composition + Yao) | ratio c(D, v) is a lower bound for every randomized algorithm | **Correct.** Matches AGvS's construction, including revealing the offline list at the start of the converter. Minor gaps below. | Logic re-derived by hand. The model was validated by reproducing AGvS's 1777/1184 and the thesis's 1297/864 exactly. |
| Theorem 5 (D5, 16 leaves) | 6755/4496 (v = 20); 9215/6136 (v = 30) | **Verified exactly.** W = 164, Σw·OFF = 1216, M = 1835. All 16 stated OFF values equal the true offline minima. | Own verifier + Lean. |
| Theorem 6 (D8, 46 leaves) | 3756922/2499973 (v = 20); 20464873/13624682 (v = 30) | **Verified exactly.** W = 362479, Σw·OFF = 2750312, M = 4153318. | Own verifier + Lean. JSON matches the manuscript tables. |
| "Exact reproduction of AGvS 1777/1184" | | **Correct** (expected-ratio objective). | Reproduced. |
| Cutting-plane LP description | converges in 2–3 iterations | Not checked, and not needed: the final certificates are checked against *all* paid-exchange transitions. | — |
| Depth-6/7 values in the Discussion (1.502678, 1.502763) | | **Not reproduced** (no certificates supplied). Must not be stated as results. | — |
| "Excess increased 3.30×", "26-year-old record" | | **Wrong.** 2.41× over the real record (1.50116, 2002). | Thesis Table 2.3 reproduced. |
| Citations | AGvS "FOCS 2000, pp. 458–467" | **Fabricated.** Only the TCS 2001 paper exists. | FOCS'00 accepted list. |
| Teia's bound | "asymptotic lower bound of 1.5 in the partial cost model" | Imprecise. Teia proved 1.5 − 5/(n+5) in the full cost model; the adaptation to the partial cost model gives 1.5 (AGvS 2001, Sec. 1). | AGvS text. |
| Lean draft | "formalization draft, not compiled" | **Compiles** under Lean 4.15.0, but it only proves 2-state Boolean case tables, ic2OfflineCost 5 = 20, and two integer inequalities. It certifies nothing about the bound. | Compiled. |
| Gemini's verifiers | Python/C++ | Not used as evidence. The Python model, read for comparison, matches mine. | — |

## 3. Detailed comments on the analytic proofs

**Lemma 2.** Fine. The achievability step "bubble-sort L⁻ and L⁺" should say that only adjacent pairs that are inverted between π_mid and π₁ are swapped. As written it is correct but terse.

**Theorem 3 (converter).** The decomposition into Phase 1/2/3 is right, and the deterministic Phase-2 inequality ON ≥ I₁ + I₂ (x requested ≥ 2 times, y never) holds in all four cases. Gaps to fix:
- (a) The Teia block inequality E[ON − I_in + I_out] ≥ 3/2·OFF for T_k with both items in the top k is attributed to "exact two-state DP". It should be cited to AGvS 2001, eq. (9), or Ambühl 2002, eq. (2.12). Those proofs tabulate only the undominated online actions, so the paid-exchange case needs one line of argument. I checked it with an exact 2-item game in which the online may swap at any time and learns when a run ends: the minima are exactly 3/2 and 5/2.
- (b) r is random. The phases must be defined by the block types at block start (both in top k / exactly one / neither), which are measurable at the block start. Summation then uses conditional expectations. This is routine but should be written out.
- (c) Pairwise reduction: the online's behaviour on a pair depends on other items' requests. It is a randomized pair strategy whose randomness is independent of the pair's future multiplicities. That is the reason the pair lemmas transfer. Say so.

**Theorem 4 (composition).** Correct. Two small additions are needed: (i) for n > 5, the claim "remaining items untouched at the back" needs the projection argument (the online may move idle items, but projecting its list onto the 5 active items gives a 5-item algorithm that costs no more); (ii) the min over D exists because, modulo list states, there are finitely many deterministic strategies on a finite tree.

**Model check (most important adversarial test).** A wrong game model is the most likely way such a certificate fails: online knowing too much or too little, wrong leaf payoff, wrong step costs, or OFF values below the true minimum. I rebuilt the model from AGvS and checked it against two published numbers that the package did not encode in my verifier: 1777/1184 (AGvS Table 3, v = 30) and 1297/864 (thesis Table 2.3, v = 20). Both match exactly. Negative controls show the converter DP rejects false variants: no T₁ block gives slack −1, a coefficient of 2 on I_after gives −8, and an empty converter gives −20.

## 4. Repairs and extensions (about 15% of effort)

- **The original converter (v = 30) survives anyway.** The question "does the improvement survive if the new converter fails" is moot, since the converter is correct, but the answer is yes: D8 gives 1.5020441 > 1.5011574.
- **Single-run converter (new, audit).** Theorem 4 of `manuscript/main.tex`: for every n ≥ 2, IC_n^(1) = T_{n−1}⋯T₁ satisfies E[ON] ≥ 3/2·C(n,3) + I_before + E[I_after]. The only change from the two-run proof is Phase 2, which now holds in expectation: if the online keeps the stale order after the first request, it loses 1 when the item was single and gains 1 when it was tripled, each with probability 1/2. Checked by exact DP for n = 3, 4, 5 (slack 0) and by the 2-item game.
- **Re-optimised weights.** The LP over the D8 prefix tree (all 120 targets allowed at every node) gives 1.5027921 at v = 20, so Gemini's weights are essentially optimal for its tree (1.5027850), and 1.5043849 at v = 10. The rounded 45-leaf certificate gives 263718612/175299971 exactly (verified in Python and Lean).

## 5. Originality check: what was and wasn't checked

Checked directly: AGvS, TCS 268 (2001) (full text); Ambühl, Diss. ETH 14529 (2002) (full text, Ch. 2); AGvS, "Optimal lower bounds for projective list update algorithms", arXiv 1002.2440 / TALG 2013 (states 1.50115 as the record); Albers–Janke STACS 2020 (a different model, P^d); FOCS 2000 accepted list; web searches for post-2002 improvements in the partial cost model (none found). Not checked: Ambühl's later papers in full, the Albers–Lauer and other surveys in full, and non-indexed theses. A specialist in online algorithms would know if anything after 2002 beat 1.50116. Treat "new" as **likely, not certain**.

## 6. Lean status

`lean/` contains a Lean 4.15 project (core only, no Mathlib). Its scope is deliberately narrow: **it recomputes and checks every finite quantity** (step-cost table as a verified shortest-path fixpoint, step-cost lemma on all 72,000 triples, converter inequality for m = 1, 2, 3, offline minima, online Bellman values, and the exact fractions for D5, D8, the AGvS and thesis baselines, and the re-optimised certificate). It does **not** formalise the list-update game, Yao's principle, the composition theorem, or the converter theorem for general n. `native_decide` trusts the Lean compiler as well as the kernel. A negative control (a false value for D5) is rejected.

## 7. Required changes before any release

1. Replace the AGvS FOCS 2000 citation; cite TCS 2001 only.
2. Cite Ambühl 2002 as the record (1.5 + 1/864) and as the source of the IC^(2) converter; restate Theorem 3 as a re-proof.
3. Fix all comparisons (2.41×, not 3.30×; drop "26-year-old").
4. Remove or label the unreproduced depth-6/7 values.
5. Fix the Teia attribution.
6. Add the rigor fixes (a)–(c) and the n > 5 projection argument.
7. Describe the Lean file accurately.
All of these were done in the first-round corrected manuscript and carried into `manuscript/main.tex`.

---
## Addendum (v2, release preparation)
- Main result is now c* >= 263718612/175299971 (single-run converter + LP re-weighting on Gemini's D8 tree). The manuscript is rewritten around it, with authors "Gemini and Claude" and an explicit contribution statement.
- Adversarial re-check of the converter proof: one wording error found in v1 ("told the offline list at all times" leaks multiplicities); fixed, and the necessity of the assumption is now shown. See docs/PROOF_CHALLENGE.md.
- New evidence: exact converter DP for n = 6 (720 states, m = 1), with slack 0; step-cost lemma checked for n = 6 (3,110,400 triples).
- References re-checked against sources (docs/LITERATURE.md). The FOCS 2000 citation in Gemini's original is confirmed fabricated.
- Lean project extended: certificates are generated from the JSON files, and the two-item games in the proof plus the main bound are checked. Rebuilt from a clean environment (logs/).
