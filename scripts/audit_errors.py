"""Free error audit: for every value-wrong question of a run, rebuild the retrieved context from
the caches (planner, embeddings and rerank are all cached -> $0) and classify the failure as
  retrieval  : no gold doc in the top-k context
  partial    : gold doc present but the gold value string is not in the context text
  reasoning  : gold doc AND gold value in context, model still wrong
Usage: python scripts/audit_errors.py RUN [--other RUN2]  -> runs/RUN/audit.csv
"""
from __future__ import annotations

import argparse
import ast
import asyncio
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "third_party"))

from wattbot import evaluate  # noqa: E402
from wattbot.cite import _num_forms  # noqa: E402
from wattbot.pipeline import Config, WattBot  # noqa: E402


def refs(x):
    try:
        v = ast.literal_eval(str(x))
        return [str(i) for i in v] if isinstance(v, list) else [str(v)]
    except (ValueError, SyntaxError):
        return []


def value_in(text: str, gold: str) -> bool:
    t = text.lower().replace(",", "")
    words = set(re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", t))
    try:
        return bool(_num_forms(float(gold)) & words)
    except ValueError:
        g = gold.strip("[]'\" ").lower()
        return g in t


async def main(run: str, other: str | None):
    rs = evaluate.row_scores(run)
    gold = pd.read_csv(ROOT / "data" / "train_QA.csv", encoding="utf-8-sig").set_index("id")
    pred = pd.read_csv(ROOT / "runs" / run / "predictions.csv").set_index("id")
    o = pd.read_csv(ROOT / "runs" / other / "predictions.csv").set_index("id") if other else None
    ors = evaluate.row_scores(other) if other else None
    wrong = rs.index[rs["val"] < 1].tolist()
    meta = pd.read_csv(ROOT / "data" / "metadata.csv", encoding="utf-8-sig")
    bot = WattBot(Config(model="anthropic/claude-haiku-5.5"), gold.reset_index(), meta)
    rows = []
    for qid in wrong:
        g = gold.loc[qid]
        queries = await bot.plan(g["question"])
        hits = bot.ret.search(g["question"], queries, 15, 60, 0)
        ctx, docs = bot.context(hits)
        gdocs = [d for d in refs(g["ref_id"]) if d]
        gold_val = str(g["answer_value"])
        doc_hit = any(d in docs for d in gdocs)
        val_hit = value_in(ctx, gold_val)
        is_na = gold_val == "is_blank"
        cause = ("na" if is_na else "retrieval" if not doc_hit
                 else "reasoning" if val_hit or g["Math"] == 1 else "partial")
        rows.append({
            "id": qid, "Math": g["Math"], "CrossPaper": g["CrossPaper"], "Table": g["Table"],
            "Figure": g["Figure"], "gold": gold_val, "pred": pred.loc[qid, "answer_value"],
            "other": o.loc[qid, "answer_value"] if o is not None else "",
            "both_wrong": bool(o is not None and ors.loc[qid, "val"] < 1),
            "gold_docs": gdocs, "pred_docs": refs(pred.loc[qid, "ref_id"]),
            "gold_doc_in_ctx": doc_hit, "gold_val_in_ctx": val_hit, "cause": cause,
            "err": rs.loc[qid, "err"], "unit": g["answer_unit"], "question": g["question"],
        })
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "runs" / run / "audit.csv", index=False)
    print(f"spent ${bot.llm.spent:.4f} (LLM) + ${bot.ret.remote.spent:.4f} (remote)")
    print(df["cause"].value_counts().to_string())
    for name, sub in [("MATH", df[df.Math == 1]), ("BOTH-WRONG", df[df.both_wrong])]:
        print(f"\n== {name} ({len(sub)}) ==")
        print(sub["cause"].value_counts().to_string())
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--other")
    a = ap.parse_args()
    asyncio.run(main(a.run, a.other))
