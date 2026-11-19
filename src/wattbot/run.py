"""Step 5 — run the pipeline on train (with local scoring) or test (submission file).

Examples:
  python -m wattbot.run --split train --limit 30 --name e01
  python -m wattbot.run --split test --name sub01 --n-samples 5
Outputs: runs/<name>/predictions.csv, runs/<name>/config.json, runs/<name>/score.txt
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import io
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from .pipeline import Config, WattBot

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def load_scorer():
    sys.path.insert(0, str(DATA))
    import Score  # official metric shipped with the competition
    return Score


async def run(args) -> None:
    cfg = Config(model=args.model, reasoning=args.reasoning, n_samples=args.n_samples,
                 top_k=args.top_k, n_examples=args.n_examples,
                 blank_vote_ratio=args.blank_ratio, temperature=args.temperature,
                 rerank=args.rerank, rerank_model=args.rerank_model, subq_k=args.subq_k,
                 planner_model=args.planner_model)
    train = pd.read_csv(DATA / "train_QA.csv", encoding="utf-8-sig")
    meta = pd.read_csv(DATA / "metadata.csv", encoding="utf-8-sig")
    qs = train if args.split == "train" else pd.read_csv(DATA / "test_Q.csv", encoding="utf-8-sig")
    if args.ids:
        qs = qs[qs["id"].isin(args.ids.split(","))]
    if args.limit:
        qs = qs.sample(n=min(args.limit, len(qs)), random_state=args.seed) if args.random else qs.head(args.limit)

    bot = WattBot(cfg, train, meta)
    out_dir = ROOT / "runs" / args.name
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "config.json").write_text(json.dumps({**asdict(cfg), **vars(args)}, indent=2))

    t0 = time.time()
    sem = asyncio.Semaphore(args.parallel)

    async def one(r):
        async with sem:
            try:
                a = await bot.answer(r["id"], r["question"], r["answer_unit"],
                                     exclude_train=args.split == "train")
            except Exception as e:  # noqa: BLE001  never lose the whole run for one question
                print(f"[error] {r['id']}: {e!r}", flush=True)
                return {"id": r["id"], "question": r["question"], "answer": "is_blank",
                        "answer_value": "is_blank", "answer_unit": r["answer_unit"],
                        "ref_id": "is_blank", "ref_url": "is_blank",
                        "supporting_materials": "is_blank", "explanation": f"error: {e!r}"[:200]}, None
            return bot.to_row(a, r["question"]), a

    results = await asyncio.gather(*[one(r) for _, r in qs.iterrows()])
    rows = [r for r, _ in results]
    pred = pd.DataFrame(rows)
    pred.to_csv(out_dir / "predictions.csv", index=False)
    with (out_dir / "samples.jsonl").open("w", encoding="utf-8") as f:
        for _, a in results:
            if a is not None:
                f.write(json.dumps({"id": a.id, "samples": [{k: v for k, v in s.items()}
                                                             for s in a.samples]}, default=str) + "\n")
    msg = f"{len(pred)} questions in {time.time() - t0:.0f}s, LLM calls={bot.llm.calls}, spent=${bot.llm.spent:.3f}"
    print(msg)

    if args.split == "train":
        Score = load_scorer()
        sol = train[train["id"].isin(pred["id"])].copy()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            s = Score.score(sol.copy(), pred.copy(), "id")
        report = buf.getvalue()
        (out_dir / "score.txt").write_text(f"SCORE {s:.4f}\n{msg}\n\n{report}", encoding="utf-8")
        print(report[:3000])
        print(f"SCORE {s:.4f}")
    else:
        sub = pred[["id", "answer", "answer_value", "answer_unit", "ref_id", "ref_url",
                    "supporting_materials", "explanation"]]
        sub.to_csv(out_dir / "submission.csv", index=False)
        print("wrote", out_dir / "submission.csv")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=["train", "test"], default="train")
    p.add_argument("--name", required=True)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--random", action="store_true")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--ids", default="")
    p.add_argument("--model", default="openai/gpt-oss-120b")
    p.add_argument("--reasoning", default="medium")
    p.add_argument("--n-samples", type=int, default=1)
    p.add_argument("--temperature", type=float, default=0.0)
    p.add_argument("--top-k", type=int, default=15)
    p.add_argument("--n-examples", type=int, default=4)
    p.add_argument("--blank-ratio", type=float, default=0.5)
    p.add_argument("--parallel", type=int, default=6)
    p.add_argument("--rerank", default="remote", choices=["remote", "local", "none"])
    p.add_argument("--rerank-model", default="cohere/rerank-5-pro")
    p.add_argument("--subq-k", type=int, default=0)
    p.add_argument("--planner-model", default="")
    asyncio.run(run(p.parse_args()))


if __name__ == "__main__":
    main()
