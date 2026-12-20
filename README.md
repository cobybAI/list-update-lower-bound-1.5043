# Lean 4 recomputation (finite certification only)
Toolchain `leanprover/lean4:v4.15.0`, core library only.
- `LUAudit.lean`: permutations of 5 items, transition costs (shortest-path fixpoint), the converter DP, two-item games, offline/online DP for certificates.
- `Certificates.lean`: **generated** from `../certificates/*.json` by `../verifier/gen_lean_certificates.py`.
- `Theorems.lean`: statements checked with `native_decide` (compiled via `precompileModules`).
- `Main.lean`: executable printing all computed values.

`native_decide` trusts the Lean compiler in addition to the kernel. Nothing here formalises the list-update game, Yao's principle or the composition theorem.
