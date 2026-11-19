"""Offline citation-filter simulation on an existing run (no LLM calls)."""
import ast, json, shutil, sys
from pathlib import Path
import pandas as pd
from wattbot import cite
from wattbot.evaluate import report

base = sys.argv[1]
samples = {json.loads(l)["id"]: json.loads(l)["samples"] for l in open(f"runs/{base}/samples.jsonl", encoding="utf-8")}
pred = pd.read_csv(f"runs/{base}/predictions.csv")

def variant(name, fn):
    out = pred.copy()
    for i, row in out.iterrows():
        if row.answer_value == "is_blank" or row.ref_id == "is_blank":
            continue
        refs = ast.literal_eval(row.ref_id)
        s = samples[row.id][0]
        new = fn(refs, s.get("supporting_quote", ""), row.answer_value)
        out.at[i, "ref_id"] = str(new)
    d = Path(f"runs/{base}__{name}"); d.mkdir(exist_ok=True)
    out.to_csv(d / "predictions.csv", index=False)
    r = report(d.name, base)
    print(name, [l for l in r.splitlines() if l.startswith(("| all", "| holdout", "Paired"))])

variant("quote_or_value", lambda r, q, v: cite.filter_refs(r, q, v))
variant("quote_only", lambda r, q, v: [x for x in r if cite.quote_score(x, q) >= 0.5] or r)
variant("best_quote", lambda r, q, v: [max(r, key=lambda x: cite.quote_score(x, q))])
variant("quote_and_value", lambda r, q, v: [x for x in r if cite.quote_score(x, q) >= 0.5 or (len(r) > 1 and cite.value_in_doc(x, v) and cite.quote_score(x, q) > 0)] or r)
