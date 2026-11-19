# Report: e03_vote5  (vs e02_fmt)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.823 | [0.781, 0.863] | 0.812 | 0.820 |
| dev | 185 | 0.821 | [0.771, 0.867] | 0.816 | 0.798 |
| holdout | 60 | 0.827 | [0.749, 0.901] | 0.800 | 0.886 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.832 | 0.825 | 34 |
| Table | 38 | 0.872 | 0.842 | 6 |
| Figure | 17 | 0.818 | 0.765 | 4 |
| Math | 25 | 0.772 | 0.760 | 6 |
| CrossPaper | 19 | 0.665 | 0.684 | 6 |
| Reconcile | 11 | 0.798 | 0.818 | 2 |
| is_NA | 5 | 0.600 | 0.600 | 2 |

Error categories (value component): wrong_number=19, wrong_text=15, needless_blank=7, answered_unanswerable=2, rounding=2, list_expected=1

Paired diff vs e02_fmt: all +0.0136 [-0.0094, +0.0374]; holdout +0.0081 [-0.0458, +0.0672]; value +8 fixed / -4 broken
Verdict: within noise
