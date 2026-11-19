# Report: e08_luna  (vs e07_figs)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.744 | [0.691, 0.793] | 0.727 | 0.744 |
| dev | 185 | 0.777 | [0.722, 0.830] | 0.762 | 0.776 |
| holdout | 60 | 0.641 | [0.531, 0.755] | 0.617 | 0.644 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.737 | 0.722 | 54 |
| Table | 38 | 0.766 | 0.737 | 10 |
| Figure | 17 | 0.788 | 0.765 | 4 |
| Math | 25 | 0.672 | 0.640 | 9 |
| CrossPaper | 19 | 0.589 | 0.579 | 8 |
| Reconcile | 11 | 0.737 | 0.727 | 3 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): needless_blank=52, wrong_text=8, wrong_number=4, answered_unanswerable=1, rounding=1, list_expected=1

Paired diff vs e07_figs: all -0.1946 [-0.2439, -0.1463]; holdout -0.3247 [-0.4392, -0.2081]; value +3 fixed / -54 broken
Verdict: significant loss
