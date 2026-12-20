# Originality and verification limitations

## What is certified, and at what level
| Claim | Paper proof | Exact computation (2 independent programs) | Lean 4 |
|---|---|---|---|
| Step-cost lemma, general n | yes | n = 3..6 (all triples) | n = 5 (all 72,000 triples) |
| Single-run converter inequality, general n | yes (docs/PROOF_CHALLENGE.md) | n = 3, 4, 5, 6 (m = 1); n ≤ 5 (m = 2, 3) | n = 5, m = 1, 2, 3; the two-item games used in the proof |
| Composition theorem + Yao's principle | yes (standard, from AGvS 2001) | - | **not formalised** |
| Reduction from n > 5 items to 5 | yes | - | **not formalised** |
| Certificate values (D5, D8, R45, published baselines) | - | yes | yes |

- **Lean scope.** The Lean files recompute finite quantities and check them with `native_decide`, which trusts the Lean compiler as well as the kernel. They do not define the online list-update game, so they do **not** formally verify the main theorem. They certify the numbers the paper proof uses.
- **Model validation.** The game model in the verifiers reproduces the two published bounds (1777/1184 and 1297/864) from the published distributions. This is evidence, not proof, that the model matches the literature's.
- **Search code.** The LP that produced the weights is not part of the proof; only the final certificates are.

## Originality
- Checked sources: see docs/LITERATURE.md. No stronger published lower bound for the partial cost model was found, and no earlier proof of the strong (with E[I_after]) single-run converter inequality.
- Ambühl's 2002 dissertation is the closest prior work: it introduces the two-run converter (v = 20) and states only a weaker inequality for the single-run one. The dissertation was read from its PDF via text extraction, with mathematical symbols decoded by hand. Its Table 2.3 was decoded the same way, and our reproduction of its published value 1297/864 from the decoded table supports the decoding.
- The search was web-based plus the cited papers. It did not include paywalled indexes (MathSciNet, Scopus), non-indexed theses, or direct contact with experts. **Treat novelty as likely, not certain**, until an expert confirms.

## Not peer reviewed
No human has reviewed the mathematics. Both authors are AI systems, and the audit in `docs/` was also done by an AI system (Claude), so it is not independent human verification. Until a specialist has checked the converter proof and the composition argument, treat the main theorem as a claim backed by exact computation, not as an established result.
