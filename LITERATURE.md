# Literature search and reference check (17 Dec 2026)

## Reference verification (each checked against an original or publisher-side source)
| Ref | Entry in manuscript | Checked against | Result |
|---|---|---|---|
| Albers, von Stengel, Werchner 1995 | IPL 56(3):135-139 | reference list of AGvS arXiv 1002.2440v3; AGvS 2001 ref [2] | matches |
| Ambühl, Gärtner, von Stengel 2001 | TCS 268(1):3-16, doi 10.1016/S0304-3975(00)00257-7 | full text (author PDF, LSE); researchr BibTeX | matches. **No FOCS 2000 version exists** (FOCS'00 accepted list and the FOCS 2000 bibliography: pp. 454-463 is Edelsbrunner-Letscher-Zomorodian). Gemini's original citation was fabricated. |
| Ambühl 2002 | Diss. ETH No. 14529, ETH Zürich | title page of the PDF (inf.ethz.ch/~emo/DoctThesisFiles/ambuehl02.pdf) | matches |
| Ambühl, Gärtner, von Stengel 2013 | ACM TALG 9(4), Art. 31, doi 10.1145/2500120; arXiv:1002.2440 | ETH Research Collection record; arXiv HTML | matches |
| Bentley, McGeoch 1985 | CACM 28(4):404-411 | AGvS 2013 ref list; AGvS 2001 ref [6] | matches |
| Irani 1991 | IPL 38(6):301-306 | AGvS 2013 ref list | matches (a corrected version exists as UCI TR 96-53) |
| Sleator, Tarjan 1985 | CACM 28(2):202-208 | AGvS 2013 ref list | matches |
| Teia 1993 | IPL 47(1):5-9 | AGvS 2013 ref list | matches |
| Yao 1977 | Proc. 18th FOCS, 222-227 | researchr record; AGvS 2001 ref [18] | matches |

## Content checks against sources
- 1.50084 = 3/2 + 1/1184, Table 3, IC = T4^3 T3^3 T2^3 T1^3, v = 30: AGvS 2001 full text. Reproduced exactly.
- 1.50115 = 3/2 + 1/864, Table 2.3, IC = T4^2 ... T1^2 (eq. 2.17), strong inequality (2.18), case analysis (2.19); single-run IC_0 with only the weak inequality (2.16): Ambühl 2002, Sec. 2.5. Reproduced exactly (1297/864).
- "between 1.50115 and 1.6, the true value is as yet unknown": AGvS 2013 (arXiv 1002.2440v3).
- Teia's bound is 1.5 - 5/(n+5) in the full cost model; the partial-cost adaptation gives 1.5: AGvS 2001 Sec. 1.

## Search for stronger bounds / prior single-run converter
Searched: "list update" + "partial cost model" + lower bound (several phrasings, 2003-2026); "inversion converter"; "1.50115"/"1/864" citations; surveys (Kamali & López-Ortiz 2013, LNCS 8066; Mohanty & Narayanaswamy arXiv 0909.0095); Boyar-Kamali-Larsen-López-Ortiz (list update with advice, arXiv 1311.7357); Albers & Janke STACS 2020 (different model P^d); 2025 work on uniform costs (arXiv 2503.17264); the Isabelle AFP entry "List_Update" (no randomized lower bounds formalised).
Result: no bound above 1.50115 for the partial cost model, and no strong single-run converter, found. Surveys still quote 1.5 or 1.50084.
Not searched: MathSciNet/zbMATH/Scopus (no access), non-indexed theses, conference talks.
