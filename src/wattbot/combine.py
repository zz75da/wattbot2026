"""Evidence-matched selection between two generators (instead of majority voting).

Two runs of *different model families* on the SAME retrieved context (planner pinned).
  * values agree            -> keep the primary run's row;
  * one abstains            -> take the answer (needless blanks cost 0.75; true NA is 2% of train);
  * values disagree         -> score each candidate's evidence against the parsed corpus:
        quote found verbatim in one of its cited docs   (cite.quote_score >= 0.6)  +1
        the answer value printed inside that quote                                 +1
    highest evidence wins; ties go to the primary run.
A majority vote cannot tell "1.2 vs 12" apart; checking which value the quoted evidence
actually contains can.

Run: python -m wattbot.combine <primary_run> <secondary_run> --name <new_run> [--split test]
"""
from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

import pandas as pd

from . import cite
from .pipeline import BLANK, vote_key

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs"


def _load(run: str, split: str):
    f = RUNS / run / ("predictions.csv" if split == "train" else "submission.csv")
    df = pd.read_csv(f).set_index("id")
    samples = {}
    for line in (RUNS / run / "samples.jsonl").open(encoding="utf-8"):
        r = json.loads(line)
        samples[r["id"]] = r["samples"][0] if r["samples"] else {}
    return df, samples


def _refs(x) -> list[str]:
    try:
        v = ast.literal_eval(str(x))
        return [str(i) for i in v] if isinstance(v, list) else []
    except (ValueError, SyntaxError):
        return []


def evidence(row: pd.Series, sample: dict) -> float:
    quote = str(row.get("supporting_materials") or sample.get("supporting_quote") or "")
    refs = _refs(row["ref_id"])
    if not refs or not quote or quote == BLANK:
        return 0.0
    qs = max(cite.quote_score(r, quote) for r in refs)
    score = 1.0 if qs >= 0.6 else qs
    v = str(row["answer_value"])
    qwords = set(re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", quote.lower().replace(",", "")))
    try:
        if cite._num_forms(float(v)) & qwords:
            score += 1
    except ValueError:
        toks = re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", v.lower())
        if toks and all(t in qwords for t in toks):
            score += 1
    return score


JUDGE_PROMPT = """Two independent assistants answered the same question from the same document \
excerpts. Decide which answer is correct, using ONLY the quoted evidence and reasoning below \
(check that each quote really states the claimed quantity, for the right entity, metric, scope \
and year, and re-check any arithmetic).

QUESTION: {question}
EXPECTED answer_unit: {unit}

ANSWER A: {va}
  cited: {ra}
  quote: {qa}
  reasoning: {ea}

ANSWER B: {vb}
  cited: {rb}
  quote: {qb}
  reasoning: {eb}

Return JSON: {{"analysis": "2-4 sentences", "winner": "A" or "B"}}. If both look equally \
supported, answer "A"."""


async def _judge(llm, model, question, unit, ra_row, sa, rb_row, sb) -> str:
    from .llm import parse_json
    f = lambda row, s, k: str(row.get(k) if k in row else s.get(k, ""))  # noqa: E731
    prompt = JUDGE_PROMPT.format(
        question=question, unit=unit,
        va=ra_row["answer_value"], ra=ra_row["ref_id"], qa=ra_row.get("supporting_materials", ""),
        ea=sa.get("explanation", ""), vb=rb_row["answer_value"], rb=rb_row["ref_id"],
        qb=rb_row.get("supporting_materials", ""), eb=sb.get("explanation", ""))
    raw = await llm.chat([{"role": "user", "content": prompt}], model=model, reasoning="medium",
                         max_tokens=3000)
    return str(parse_json(raw).get("winner", "A")).strip().upper()[:1]


def combine_judge(primary: str, secondary: str, name: str, split: str = "train",
                  judge: str = "anthropic/claude-sonnet-5.5") -> pd.DataFrame:
    """Like combine(), but disagreements (both answered) are settled by a stronger judge LLM."""
    import asyncio
    from .llm import LLM
    a, sa = _load(primary, split)
    b, sb = _load(secondary, split)
    qfile = ROOT / "data" / ("train_QA.csv" if split == "train" else "test_Q.csv")
    qs = pd.read_csv(qfile, encoding="utf-8-sig").set_index("id")
    out, log = a.copy(), {"agree": 0, "fill_blank": 0, "keep_a": 0, "take_b": 0}
    todo = []
    for qid in a.index:
        va, vb = str(a.loc[qid, "answer_value"]), str(b.loc[qid, "answer_value"])
        if vote_key(va) == vote_key(vb):
            log["agree"] += 1
        elif va == BLANK and vb != BLANK:
            out.loc[qid] = b.loc[qid]
            log["fill_blank"] += 1
        elif vb == BLANK:
            log["keep_a"] += 1
        else:
            todo.append(qid)
    llm = LLM(judge, max_concurrent=2)   # new-account limit: 20 req/min

    async def run():
        return await asyncio.gather(*[
            _judge(llm, judge, qs.loc[q, "question"], qs.loc[q, "answer_unit"], a.loc[q].to_dict(),
                   sa.get(q, {}), b.loc[q].to_dict(), sb.get(q, {})) for q in todo])
    for q, w in zip(todo, asyncio.run(run())):
        if w == "B":
            out.loc[q] = b.loc[q]
            log["take_b"] += 1
        else:
            log["keep_a"] += 1
    d = RUNS / name
    d.mkdir(exist_ok=True)
    out.reset_index().to_csv(d / ("predictions.csv" if split == "train" else "submission.csv"), index=False)
    (d / "config.json").write_text(json.dumps({"combine": [primary, secondary], "judge": judge,
                                               "log": log, "judge_cost": llm.spent}, indent=1))
    print(name, log, f"judge spent ${llm.spent:.3f}")
    return out


def combine(primary: str, secondary: str, name: str, split: str = "train") -> pd.DataFrame:
    a, sa = _load(primary, split)
    b, sb = _load(secondary, split)
    out, log = a.copy(), {"agree": 0, "fill_blank": 0, "keep_a": 0, "take_b": 0}
    for qid in a.index:
        va, vb = str(a.loc[qid, "answer_value"]), str(b.loc[qid, "answer_value"])
        if vote_key(va) == vote_key(vb):
            log["agree"] += 1
            continue
        if va == BLANK and vb != BLANK:
            out.loc[qid] = b.loc[qid]
            log["fill_blank"] += 1
            continue
        if vb == BLANK:
            log["keep_a"] += 1
            continue
        ea, eb = evidence(a.loc[qid], sa.get(qid, {})), evidence(b.loc[qid], sb.get(qid, {}))
        if eb > ea:
            out.loc[qid] = b.loc[qid]
            log["take_b"] += 1
        else:
            log["keep_a"] += 1
    d = RUNS / name
    d.mkdir(exist_ok=True)
    out.reset_index().to_csv(d / ("predictions.csv" if split == "train" else "submission.csv"), index=False)
    (d / "config.json").write_text(json.dumps({"combine": [primary, secondary], "log": log}, indent=1))
    print(name, log)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("primary")
    ap.add_argument("secondary")
    ap.add_argument("--name", required=True)
    ap.add_argument("--split", default="train")
    ap.add_argument("--judge", default="", help="LLM that settles disagreements (else evidence rule)")
    a = ap.parse_args()
    if a.judge:
        combine_judge(a.primary, a.secondary, a.name, a.split, a.judge)
    else:
        combine(a.primary, a.secondary, a.name, a.split)
