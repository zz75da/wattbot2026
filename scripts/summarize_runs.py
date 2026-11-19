"""Write runs/summary.csv: one line per train run (scores + config), without any competition data."""
import json
import re
from pathlib import Path

import pandas as pd

rows = []
for d in sorted(Path("runs").glob("*/")):
    st, cf = d / "score.txt", d / "config.json"
    if not st.exists():
        continue
    t = st.read_text(encoding="utf-8")
    g = lambda pat: (m.group(1) if (m := re.search(pat, t)) else "")  # noqa: E731
    cfg = json.loads(cf.read_text()) if cf.exists() else {}
    rows.append({"run": d.name, "score": g(r"SCORE ([0-9.]+)"), "n": g(r"(\d+) questions in"),
                 "value": g(r"value match\s*:\s*([0-9.]+)"), "ref_f1": g(r"ref F1\s*:\s*([0-9.]+)"),
                 "na": g(r"NA agreement\s*:\s*([0-9.]+)"), "llm_cost_usd": g(r"spent=\$([0-9.]+)"),
                 "model": cfg.get("model", ""), "n_samples": cfg.get("n_samples", ""),
                 "top_k": cfg.get("top_k", ""), "rerank": cfg.get("rerank_model", cfg.get("rerank", ""))})
pd.DataFrame(rows).to_csv("runs/summary.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))
