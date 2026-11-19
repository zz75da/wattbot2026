"""Free checks (all from caches, $0):
 1a  source choice: does question-passage word overlap rank the gold passage first?
     (11 source-choice errors vs correctly answered single-ref questions)
 1c  test/train near-duplicates by embedding similarity; nearest example placed first?
Usage: python scripts/step1_checks.py [RUN]   (default e11_fin)
"""
from __future__ import annotations

import ast
import asyncio
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wattbot import evaluate  # noqa: E402
from wattbot.index import bm25_tokens  # noqa: E402
from wattbot.pipeline import Config, WattBot  # noqa: E402

STOP = set("""a an the of in on at to for from by with and or is are was were be been being as that
this these those it its what which who whom how many much does do did per than then into over under
about between according one two reported report reports paper study studies used using use
true false""".split())

SOURCE_CHOICE = ["q009", "q029", "q088", "q220",                       # wrong input chosen
                 "q057", "q102", "q135", "q162", "q212", "q427", "q468"]  # citation swaps


def refs(x):
    try:
        v = ast.literal_eval(str(x))
        return [str(i) for i in v] if isinstance(v, list) else []
    except (ValueError, SyntaxError):
        return []


def content(text):
    return {t for t in bm25_tokens(text) if t not in STOP and len(t) > 1}


def overlap(q, passage):
    qs = content(q)
    return len(qs & content(passage)) / max(1, len(qs))


async def main(run: str):
    gold = pd.read_csv(ROOT / "data/train_QA.csv", encoding="utf-8-sig").set_index("id")
    meta = pd.read_csv(ROOT / "data/metadata.csv", encoding="utf-8-sig")
    rs = evaluate.row_scores(run)
    bot = WattBot(Config(model="anthropic/claude-haiku-5.5"), gold.reset_index(), meta)

    # ---------------------------------------------------------------- 1a
    from rank_bm25 import BM25Okapi
    rows = []
    correct = [i for i in rs.index if rs.loc[i, "val"] == 1 and rs.loc[i, "ref"] == 1
               and len(refs(gold.loc[i, "ref_id"])) == 1]
    for qid in SOURCE_CHOICE + correct:
        q = gold.loc[qid, "question"]
        hits = bot.ret.search(q, await bot.plan(q), 15, 60, 0)
        ch = [bot.ret.chunks[c] for c, _ in hits]
        texts = [c["header"] + " " + c["text"] for c in ch]
        gdocs = set(refs(gold.loc[qid, "ref_id"]))
        bm = BM25Okapi([bm25_tokens(t) for t in texts]).get_scores(bm25_tokens(q))
        ov = np.array([overlap(q, t) for t in texts])
        rr = np.arange(len(ch))  # reranker order
        rec = {"id": qid, "group": "source_choice" if qid in SOURCE_CHOICE else "correct",
               "gold_in_ctx": any(c["doc_id"] in gdocs for c in ch)}
        for name, sc in [("overlap", ov), ("bm25", bm), ("rerank", -rr)]:
            top = ch[int(np.argmax(sc))]["doc_id"]
            rec[f"{name}_top_is_gold"] = top in gdocs
        rows.append(rec)
    df = pd.DataFrame(rows)
    print("== 1a: does the top-scoring passage come from a gold doc? ==")
    print(df.groupby("group")[["gold_in_ctx", "overlap_top_is_gold", "bm25_top_is_gold",
                               "rerank_top_is_gold"]].agg(["sum", "count"]).to_string())
    print(df[df.group == "source_choice"].to_string(index=False))

    # ---------------------------------------------------------------- 1c
    test = pd.read_csv(ROOT / "data/test_Q.csv", encoding="utf-8-sig")
    tv = bot.ret.embed_queries(test["question"].tolist())
    sims = tv @ bot.train_emb.T
    nn = sims.argmax(1)
    best = sims.max(1)
    print("\n== 1c: test -> nearest train question (cosine) ==")
    for th in (0.95, 0.90, 0.85, 0.80):
        print(f"  >= {th}: {(best >= th).sum()} of {len(test)}")
    order = np.argsort(-best)[:8]
    for i in order:
        print(f"  {best[i]:.3f} {test.id[i]} ~ {bot.train.id[nn[i]]} | {test.question[i][:80]}"
              f"\n        train: {bot.train.question[nn[i]][:80]} (unit {bot.train.answer_unit[nn[i]]})")
    # nearest train question is the first few-shot example?
    ok = 0
    for i in range(len(test)):
        ex = bot.examples(test.question[i], None)
        ok += ex.split("\n")[0].endswith(bot.train.question[nn[i]]) or \
            bot.train.question[nn[i]] in ex.split("\n")[0]
    print(f"  nearest train question is example #1 for {ok} of {len(test)} test questions")
    pd.DataFrame({"id": test.id, "nearest_train": bot.train.id[nn].values, "cos": best}).to_csv(
        ROOT / "runs/test_train_nearest.csv", index=False)
    print(f"spent ${bot.llm.spent:.4f} + ${bot.ret.remote.spent:.4f}")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "e11_fin"))
