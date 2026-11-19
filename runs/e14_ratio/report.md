# Report: e14_ratio  (vs e11b_fin)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.946 | [0.922, 0.967] | 0.943 | 0.942 |
| dev | 185 | 0.944 | [0.915, 0.969] | 0.941 | 0.941 |
| holdout | 60 | 0.951 | [0.905, 0.989] | 0.950 | 0.944 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.950 | 0.948 | 10 |
| Table | 38 | 0.980 | 0.974 | 1 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.859 | 0.840 | 4 |
| CrossPaper | 19 | 0.795 | 0.789 | 4 |
| Reconcile | 11 | 0.914 | 0.909 | 1 |
| is_NA | 5 | 1.000 | 1.000 | 0 |

Error categories (value component): wrong_text=8, wrong_number=5, rounding=1

Paired diff vs e11b_fin: all +0.0013 [-0.0119, +0.0155]; holdout -0.0272 [-0.0658, +0.0011]; value +2 fixed / -2 broken
Verdict: within noise
