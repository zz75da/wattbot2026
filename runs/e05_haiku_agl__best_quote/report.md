# Report: e05_haiku_agl__best_quote  (vs e05_haiku_agl)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.911 | [0.880, 0.939] | 0.910 | 0.892 |
| dev | 185 | 0.911 | [0.875, 0.943] | 0.914 | 0.882 |
| holdout | 60 | 0.909 | [0.845, 0.965] | 0.900 | 0.922 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.924 | 0.923 | 15 |
| Table | 38 | 0.911 | 0.895 | 4 |
| Figure | 17 | 0.856 | 0.824 | 3 |
| Math | 25 | 0.795 | 0.800 | 5 |
| CrossPaper | 19 | 0.699 | 0.737 | 5 |
| Reconcile | 11 | 0.862 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_text=9, wrong_number=7, rounding=3, answered_unanswerable=1, list_expected=1, needless_blank=1

Paired diff vs e05_haiku_agl: all -0.0047 [-0.0089, -0.0007]; holdout -0.0011 [-0.0100, +0.0078]; value +0 fixed / -0 broken
Verdict: significant loss
