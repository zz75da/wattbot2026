# Report: e10_judge  (vs e07_figs)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.932 | [0.903, 0.956] | 0.927 | 0.934 |
| dev | 185 | 0.925 | [0.891, 0.955] | 0.919 | 0.933 |
| holdout | 60 | 0.950 | [0.899, 0.990] | 0.950 | 0.939 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.946 | 0.943 | 11 |
| Table | 38 | 0.941 | 0.921 | 3 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.792 | 0.760 | 6 |
| CrossPaper | 19 | 0.780 | 0.789 | 4 |
| Reconcile | 11 | 0.898 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_text=8, wrong_number=7, rounding=2, answered_unanswerable=1

Paired diff vs e07_figs: all -0.0066 [-0.0171, +0.0000]; holdout -0.0158 [-0.0475, +0.0000]; value +0 fixed / -2 broken
Verdict: within noise
