# Report: e08_dsv4  (vs e07_figs)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.911 | [0.880, 0.940] | 0.902 | 0.923 |
| dev | 185 | 0.908 | [0.870, 0.941] | 0.897 | 0.924 |
| holdout | 60 | 0.922 | [0.858, 0.975] | 0.917 | 0.922 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.930 | 0.923 | 15 |
| Table | 38 | 0.916 | 0.895 | 4 |
| Figure | 17 | 0.912 | 0.882 | 2 |
| Math | 25 | 0.675 | 0.640 | 9 |
| CrossPaper | 19 | 0.673 | 0.684 | 6 |
| Reconcile | 11 | 0.808 | 0.818 | 2 |
| is_NA | 5 | 1.000 | 1.000 | 0 |

Error categories (value component): wrong_text=10, wrong_number=6, rounding=4, needless_blank=4

Paired diff vs e07_figs: all -0.0270 [-0.0541, -0.0004]; holdout -0.0442 [-0.1075, +0.0117]; value +4 fixed / -12 broken
Verdict: significant loss
