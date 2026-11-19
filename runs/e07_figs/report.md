# Report: e07_figs  (vs e06a_prompt)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.938 | [0.912, 0.961] | 0.935 | 0.937 |
| dev | 185 | 0.929 | [0.896, 0.958] | 0.924 | 0.930 |
| holdout | 60 | 0.966 | [0.926, 0.996] | 0.967 | 0.956 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.954 | 0.954 | 9 |
| Table | 38 | 0.941 | 0.921 | 3 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.792 | 0.760 | 6 |
| CrossPaper | 19 | 0.780 | 0.789 | 4 |
| Reconcile | 11 | 0.898 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_text=7, wrong_number=6, rounding=2, answered_unanswerable=1

Paired diff vs e06a_prompt: all +0.0082 [-0.0037, +0.0220]; holdout +0.0192 [+0.0000, +0.0542]; value +3 fixed / -1 broken
Verdict: within noise
