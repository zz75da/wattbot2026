# Report: e09_comb  (vs e07_figs)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.942 | [0.917, 0.965] | 0.939 | 0.941 |
| dev | 185 | 0.934 | [0.901, 0.962] | 0.930 | 0.936 |
| holdout | 60 | 0.966 | [0.926, 0.996] | 0.967 | 0.956 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.959 | 0.959 | 8 |
| Table | 38 | 0.941 | 0.921 | 3 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.792 | 0.760 | 6 |
| CrossPaper | 19 | 0.780 | 0.789 | 4 |
| Reconcile | 11 | 0.898 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_number=6, wrong_text=6, rounding=2, answered_unanswerable=1

Paired diff vs e07_figs: all +0.0039 [+0.0000, +0.0116]; holdout +0.0000 [+0.0000, +0.0000]; value +1 fixed / -0 broken
Verdict: within noise
