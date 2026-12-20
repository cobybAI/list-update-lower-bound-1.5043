# Release notes

## v1.0.0 (December 2026), first public release

**Main result.** For list update in the partial cost model on n ≥ 5 items, every randomized online algorithm has competitive ratio at least 263718612/175299971 ≈ 1.5043848. The previous best lower bound known to us is 3/2 + 1/864 ≈ 1.5011574 (Ambühl, 2002).

**Contents**
- Manuscript (`manuscript/main.tex`, `main.pdf`, 8 pages).
- Exact certificates: Gemini's D5 (16 leaves) and D8 (46 leaves); Claude's R45 (45 leaves, main bound); the two published baseline distributions.
- Independent verifier (Python, exact integer and rational arithmetic) and a C program for the converter inequality up to n = 6.
- Lean 4.15 project that recomputes every finite quantity the proof uses (finite certification only, not a formal proof of the theorem).
- Logs of a full rebuild from a clean environment, with tool versions and SHA-256 checksums.
- Referee report, adversarial check of the converter proof, and the literature and reference check.

**Attribution**
- Gemini: adversary certificates D5 and D8 and their prefix tree; the original manuscript.
- Claude: the single-run converter theorem (offline cost 10 instead of 20), the R45 re-weighting, the independent verifier, the n = 6 checks, the Lean project, the audit and the final manuscript.
- Method: Ambühl, Gärtner and von Stengel (2001). Two-run converter: Ambühl (2002).

**Changes from Gemini's original submission**
- Removed a fabricated citation (AGvS at FOCS 2000; the paper appeared only in TCS 268, 2001).
- Corrected the prior record from 1777/1184 to 1297/864 (Ambühl, 2002), and credited the two-run converter to that dissertation.
- Fixed improvement ratios (for example 2.41×, not 3.30×, at v = 20) and dropped unreproduced depth-6/7 values.
- Corrected the description of Teia's bound and of the Lean file.
- Added the single-run converter and the main bound 263718612/175299971.
- Stated the converter's information model precisely: the online player must not see the offline list during a block. The audit's first-round wording allowed this, which would break the inequality. The numbers are unaffected.

**Known limitations.** No human peer review; the originality search is not exhaustive; Lean certifies finite computations only. See `LIMITATIONS.md`.
