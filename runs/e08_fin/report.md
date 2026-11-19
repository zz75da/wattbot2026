# Report: e08_fin  (vs e08_dsv4)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.914 | [0.883, 0.943] | 0.906 | 0.923 |
| dev | 185 | 0.912 | [0.875, 0.944] | 0.903 | 0.924 |
| holdout | 60 | 0.922 | [0.858, 0.975] | 0.917 | 0.922 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.930 | 0.923 | 15 |
| Table | 38 | 0.936 | 0.921 | 3 |
| Figure | 17 | 0.912 | 0.882 | 2 |
| Math | 25 | 0.705 | 0.680 | 8 |
| CrossPaper | 19 | 0.673 | 0.684 | 6 |
| Reconcile | 11 | 0.808 | 0.818 | 2 |
| is_NA | 5 | 1.000 | 1.000 | 0 |

Error categories (value component): wrong_text=10, wrong_number=6, needless_blank=4, rounding=3

Paired diff vs e08_dsv4: all +0.0031 [+0.0000, +0.0092]; holdout +0.0000 [+0.0000, +0.0000]; value +1 fixed / -0 broken
Verdict: within noise
