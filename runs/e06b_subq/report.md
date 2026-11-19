# Report: e06b_subq  (vs e06a_prompt)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.927 | [0.899, 0.953] | 0.922 | 0.929 |
| dev | 185 | 0.929 | [0.896, 0.958] | 0.924 | 0.932 |
| holdout | 60 | 0.922 | [0.860, 0.973] | 0.917 | 0.922 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.940 | 0.938 | 12 |
| Table | 38 | 0.941 | 0.921 | 3 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.793 | 0.760 | 6 |
| CrossPaper | 19 | 0.822 | 0.842 | 3 |
| Reconcile | 11 | 0.892 | 0.909 | 1 |
| is_NA | 5 | 0.800 | 0.800 | 1 |

Error categories (value component): wrong_text=8, wrong_number=6, rounding=3, answered_unanswerable=1, list_expected=1

Paired diff vs e06a_prompt: all -0.0025 [-0.0191, +0.0147]; holdout -0.0250 [-0.0625, +0.0000]; value +3 fixed / -4 broken
Verdict: within noise
