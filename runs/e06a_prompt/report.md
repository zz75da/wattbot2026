# Report: e06a_prompt  (vs e05_haiku_agl)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.930 | [0.901, 0.955] | 0.927 | 0.926 |
| dev | 185 | 0.924 | [0.889, 0.954] | 0.919 | 0.928 |
| holdout | 60 | 0.947 | [0.897, 0.987] | 0.950 | 0.922 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.948 | 0.948 | 10 |
| Table | 38 | 0.941 | 0.921 | 3 |
| Figure | 17 | 0.900 | 0.882 | 2 |
| Math | 25 | 0.796 | 0.760 | 6 |
| CrossPaper | 19 | 0.786 | 0.789 | 4 |
| Reconcile | 11 | 0.898 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_number=7, wrong_text=7, rounding=2, answered_unanswerable=1, needless_blank=1

Paired diff vs e05_haiku_agl: all +0.0144 [-0.0042, +0.0342]; holdout +0.0364 [-0.0011, +0.0842]; value +7 fixed / -3 broken
Verdict: within noise
