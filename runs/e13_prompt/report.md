# Report: e13_prompt  (vs e11_fin)

| subset | n | score | 95% CI | value | ref F1 |
|---|---|---|---|---|---|
| all | 245 | 0.945 | [0.920, 0.967] | 0.943 | 0.938 |
| dev | 185 | 0.943 | [0.914, 0.968] | 0.941 | 0.938 |
| holdout | 60 | 0.950 | [0.904, 0.988] | 0.950 | 0.939 |

| evidence type | n | score | value | wrong |
|---|---|---|---|---|
| Quote | 194 | 0.949 | 0.948 | 10 |
| Table | 38 | 0.980 | 0.974 | 1 |
| Figure | 17 | 0.956 | 0.941 | 1 |
| Math | 25 | 0.854 | 0.840 | 4 |
| CrossPaper | 19 | 0.784 | 0.789 | 4 |
| Reconcile | 11 | 0.895 | 0.909 | 1 |
| is_NA | 5 | 1.000 | 1.000 | 0 |

Error categories (value component): wrong_text=8, wrong_number=5, rounding=1

Paired diff vs e11_fin: all +0.0005 [-0.0152, +0.0161]; holdout -0.0283 [-0.0658, +0.0000]; value +3 fixed / -3 broken
Verdict: within noise
