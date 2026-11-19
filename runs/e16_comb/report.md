# Report: e16_comb  (vs e11_fin)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.948 | [0.924, 0.970] | 0.947 | 0.941 |
| dev | 185 | 0.938 | [0.907, 0.965] | 0.935 | 0.936 |
| holdout | 60 | 0.979 | [0.949, 0.998] | 0.983 | 0.956 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.963 | 0.964 | 7 |
| Table | 38 | 0.980 | 0.974 | 1 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.822 | 0.800 | 5 |
| CrossPaper | 19 | 0.780 | 0.789 | 4 |
| Reconcile | 11 | 0.898 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_number=6, wrong_text=5, rounding=1, answered_unanswerable=1

Paired diff vs e11_fin: all +0.0039 [+0.0000, +0.0116]; holdout +0.0000 [+0.0000, +0.0000]; value +1 fixed / -0 broken
Verdict: within noise
