# Report: e15_vote3  (vs e11_fin)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.938 | [0.911, 0.961] | 0.935 | 0.933 |
| dev | 185 | 0.929 | [0.896, 0.958] | 0.924 | 0.932 |
| holdout | 60 | 0.963 | [0.920, 0.996] | 0.967 | 0.939 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.949 | 0.948 | 10 |
| Table | 38 | 0.980 | 0.974 | 1 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.824 | 0.800 | 5 |
| CrossPaper | 19 | 0.783 | 0.789 | 4 |
| Reconcile | 11 | 0.898 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_number=7, wrong_text=7, rounding=1, answered_unanswerable=1

Paired diff vs e11_fin: all -0.0067 [-0.0180, +0.0005]; holdout -0.0158 [-0.0475, +0.0000]; value +0 fixed / -2 broken
Verdict: within noise
