# Report: e11_fin  (vs e07_figs)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.944 | [0.919, 0.967] | 0.943 | 0.937 |
| dev | 185 | 0.933 | [0.901, 0.961] | 0.930 | 0.930 |
| holdout | 60 | 0.979 | [0.949, 0.998] | 0.983 | 0.956 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.958 | 0.959 | 8 |
| Table | 38 | 0.980 | 0.974 | 1 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.822 | 0.800 | 5 |
| CrossPaper | 19 | 0.780 | 0.789 | 4 |
| Reconcile | 11 | 0.898 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_number=6, wrong_text=6, rounding=1, answered_unanswerable=1

Paired diff vs e07_figs: all +0.0061 [+0.0000, +0.0153]; holdout +0.0125 [+0.0000, +0.0375]; value +2 fixed / -0 broken
Verdict: within noise
