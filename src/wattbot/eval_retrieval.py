"""Retrieval-only evaluation on train (free: no LLM calls).

For each answerable train question we know the gold documents (ref_id). We measure, for each
retrieval variant, the share of questions whose top-k passages include >= 1 gold document
(hit@k) and the mean share of gold documents found (doc recall@k).
Retrieval quality is an upper bound on answer quality, so we tune it first, cheaply.
Run: python -m wattbot.eval_retrieval
"""
from __future__ import annotations

import ast

import numpy as np
import pandas as pd

from .index import bm25_tokens
from .retrieve import RRF_K, Retriever
from .run import DATA


def gold_docs(x) -> set[str]:
    try:
        v = ast.literal_eval(str(x))
        return {str(i) for i in (v if isinstance(v, (list, tuple)) else [v])}
    except Exception:  # noqa: BLE001
        return {p.strip(" '\"") for p in str(x).strip("[]").split(",") if p.strip(" '\"")}


def main() -> None:
    train = pd.read_csv(DATA / "train_QA.csv", encoding="utf-8-sig")
    train = train[train["answer_value"].astype(str) != "is_blank"]
    r = Retriever()
    qs = train["question"].tolist()
    golds = [gold_docs(x) for x in train["ref_id"]]
    qv = r.embed_queries(qs)

    def dense(i, k):
        return list(np.argsort(-(r.dense @ qv[i]))[:k])

    def bm25(i, k):
        return list(np.argsort(-r.bm25.get_scores(bm25_tokens(qs[i])))[:k])

    def rrf(i, k, per=40):
        f: dict[int, float] = {}
        for lst in (dense(i, per), bm25(i, per)):
            for rank, c in enumerate(lst):
                f[int(c)] = f.get(int(c), 0) + 1 / (RRF_K + rank + 1)
        return [c for c, _ in sorted(f.items(), key=lambda x: -x[1])[:k]]

    def reranked(model):
        def fn(i, k, n=60):
            r.rerank_model = model
            return [c for c, _ in r.rerank(qs[i], rrf(i, n), k)]
        return fn

    variants = {"bm25": bm25, "dense": dense, "rrf": rrf,
                "rrf+qwen3-rerank-8b": reranked("qwen/qwen3-reranker-8b"),
                "rrf+cohere-rerank-5-pro": reranked("cohere/rerank-5-pro")}
    ks = (5, 10, 15, 25)
    rows = []
    cache = {}
    for name, fn in variants.items():
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(8 if "rerank" in name else 1) as ex:
            for i, res_i in enumerate(ex.map(lambda j: fn(j, max(ks)), range(len(qs)))):
                cache[(name, i)] = res_i
        for k in ks:
            hit, rec = [], []
            for i, g in enumerate(golds):
                docs = {r.chunks[c]["doc_id"] for c in cache[(name, i)][:k]}
                hit.append(bool(docs & g))
                rec.append(len(docs & g) / max(1, len(g)))
            rows.append({"variant": name, "k": k, "hit@k": np.mean(hit), "doc_recall@k": np.mean(rec)})
        print(name, "done", flush=True)
    res = pd.DataFrame(rows).pivot(index="variant", columns="k", values=["hit@k", "doc_recall@k"])
    print(res.round(3).to_string())
    print(f"remote spend: ${r.remote.spent:.4f}")
    (DATA.parent / "runs").mkdir(exist_ok=True)
    res.round(4).to_csv(DATA.parent / "runs" / "retrieval_eval.csv")


if __name__ == "__main__":
    main()
