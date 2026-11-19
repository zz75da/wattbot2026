# Report: e05_haiku_agl__quote_or_value  (vs e05_haiku_agl)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.913 | [0.883, 0.940] | 0.910 | 0.901 |
| dev | 185 | 0.914 | [0.879, 0.945] | 0.914 | 0.898 |
| holdout | 60 | 0.907 | [0.843, 0.962] | 0.900 | 0.908 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.926 | 0.923 | 15 |
| Table | 38 | 0.909 | 0.895 | 4 |
| Figure | 17 | 0.856 | 0.824 | 3 |
| Math | 25 | 0.799 | 0.800 | 5 |
| CrossPaper | 19 | 0.724 | 0.737 | 5 |
| Reconcile | 11 | 0.880 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_text=9, wrong_number=7, rounding=3, answered_unanswerable=1, list_expected=1, needless_blank=1

Paired diff vs e05_haiku_agl: all -0.0030 [-0.0055, -0.0008]; holdout -0.0039 [-0.0089, +0.0000]; value +0 fixed / -0 broken
Verdict: significant loss
