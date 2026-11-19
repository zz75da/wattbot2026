# Report: e05_haiku_agl__quote_and_value  (vs e05_haiku_agl)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.914 | [0.884, 0.942] | 0.910 | 0.906 |
| dev | 185 | 0.915 | [0.880, 0.945] | 0.914 | 0.900 |
| holdout | 60 | 0.910 | [0.846, 0.965] | 0.900 | 0.925 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.927 | 0.923 | 15 |
| Table | 38 | 0.912 | 0.895 | 4 |
| Figure | 17 | 0.856 | 0.824 | 3 |
| Math | 25 | 0.802 | 0.800 | 5 |
| CrossPaper | 19 | 0.720 | 0.737 | 5 |
| Reconcile | 11 | 0.874 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_text=9, wrong_number=7, rounding=3, answered_unanswerable=1, list_expected=1, needless_blank=1

Paired diff vs e05_haiku_agl: all -0.0018 [-0.0050, +0.0013]; holdout -0.0006 [-0.0067, +0.0056]; value +0 fixed / -0 broken
Verdict: within noise
