"""Step 4 — answer questions: plan queries -> retrieve -> generate (n samples) -> vote -> format.

Design choices (see docs for the evidence behind each):
  * Query planning: the LLM rewrites the question into extra search queries (keywords,
    expanded acronyms, a hypothetical answer sentence = HyDE). KohakuRAG 2025: +11..36 pts.
  * Context BEFORE question in the prompt (largest single effect in KohakuRAG ablations).
  * Dynamic few-shot: the 4 most similar *training* questions show the expected answer
    FORMAT (units, 1/0, tuples). Leave-one-out when evaluating on train.
  * Retry with a wider search when the model abstains (2025's #1 error was needless abstention).
  * Self-consistency: n sampled answers, majority vote on normalised values.
"""
from __future__ import annotations

import asyncio
import math
import re
from collections import Counter
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .llm import LLM, parse_json
from .retrieve import Retriever

BLANK = "is_blank"

PLANNER_PROMPT = """You write search queries for a retrieval system over ~120 scientific papers and \
industry reports on the energy use, carbon emissions and water use of AI and data centers.

Question: {question}

Write 3 queries that together maximise the chance of retrieving the passage(s) that answer it:
1. a keyword query with the key entities, model/company names, metrics and numbers;
2. a paraphrase that expands acronyms and uses alternative technical terms;
3. a hypothetical sentence, phrased as it might appear in a paper, that would contain the answer.
If the question combines several facts, make queries target the different facts instead.
Return JSON: {{"queries": ["...", "...", "..."]}}"""

SYSTEM_PROMPT = """You are WattBot, a meticulous research assistant answering questions about the \
environmental footprint of AI (energy, carbon, water, hardware) using ONLY the document excerpts \
provided. You never use outside knowledge. Answers are graded automatically, so the output format \
must be exact."""

ANSWER_PROMPT = """<excerpts>
{context}
</excerpts>

Answer-format examples from similar questions (format only — their facts are irrelevant here):
{examples}

QUESTION: {question}
EXPECTED answer_unit: {unit}

Rules for answer_value:
- Numeric answers: the number only, expressed in the EXPECTED answer_unit (it overrides the \
wording of the question), no unit text, no thousands separators, no "~" or "%". \
Scale words belong in the number unless the unit itself contains them: unit "liters" + source \
"5.4 million liters" -> 5400000; unit "USD" + "$2.3 billion" -> 2300000000; unit "million \
gallons" + "3 million gallons" -> 3. "percent" -> 53 for 53% (not 0.53). "multiplier" -> 40 for \
"40x". Copy numbers exactly as printed (no extra rounding, no extra digits).
- If any excerpt states the requested number directly (including a ratio such as "40 times" or a \
rounded summary figure such as "about 1.9 billion gallons"), copy that stated number instead of \
recomputing it. Only when no excerpt states it, compute it from excerpt values and do NOT round \
the result (keep at least 4 significant digits); give a whole number only when the question asks \
to estimate a count of days, hours, GPUs or similar.
- Calculations that combine several sources: find each input quantity in the excerpt that \
reports exactly that quantity (same metric, same scope, same year) before computing.
- Categorical and name answers: copy the source's words exactly (no titles like "Senator", no \
changed word forms, no British/American respelling).
- "True or False" and yes/no questions: 1 if true/yes, 0 if false/no.
- If the question asks for a range, two values, or several items: a tuple "(a,b)" with every value.
- If the value can only be read approximately from a chart, give your single best estimate.
- Categorical answers (expected unit is_blank): the shortest exact name or phrase used in the \
excerpts, usually 1-4 words, without qualifiers the question does not ask for (e.g. "rebound" \
not "rebound effects category"; "Jevons paradox" not "the Jevons paradox effect"). Never return \
an empty list or empty string when you know the answer.
- When the question asks what an organisation *reports or claims*, give that reported figure.
- Use "is_blank" ONLY if the excerpts genuinely do not contain the information. Read every \
excerpt, including tables, before concluding that.

Rules for ref_id (scored by precision AND recall): the doc_id of the document the answer is \
taken from — usually exactly one. Add another doc_id only if (a) it supplies one of the numbers \
combined in a calculation, or (b) the question explicitly refers to several studies/sources. Do \
not cite documents that merely repeat, discuss or relate to the figure. Use [] if answer_value \
is is_blank.

Return JSON with keys in this order:
"explanation": 1-3 sentences linking the evidence to the answer (mention any unit conversion),
"answer": a short natural-language answer,
"answer_value": string,
"ref_id": list of doc_ids,
"supporting_quote": the verbatim sentence(s) from the excerpts that support the answer ("" if blank)"""


# ----------------------------------------------------------------------------- formatting

_NUM = re.compile(r"^[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?$", re.I)


def normalize_value(raw, question: str) -> str:
    """Make the model's answer_value match the scorer's expectations."""
    if isinstance(raw, (list, tuple)):
        raw = "(" + ",".join(str(x) for x in raw) + ")"
    v = str(raw if raw is not None else "").strip().strip('"').strip()
    if not v or v.lower() in {"is_blank", "none", "null", "n/a", "na", "unknown"}:
        return BLANK
    if question.lower().lstrip().startswith("true or false"):
        low = v.lower()
        if low in {"1", "true", "yes"} or (low.startswith("true")):
            return "1"
        if low in {"0", "false", "no"} or (low.startswith("false")):
            return "0"
    if v.lower().rstrip(".") in {"yes", "true"}:     # yes/no question not phrased "True or False"
        return "1"
    if v.lower().rstrip(".") in {"no", "false"}:
        return "0"
    # strip decorations from a plain number: "~1,200 kWh", "53%", "40x"
    if not v.startswith(("(", "[")):
        cand = re.sub(r"^[~≈<>]=?\s*", "", v).replace(",", "")
        cand = re.sub(r"\s*(%|x|×)$", "", cand)
        if _NUM.match(cand):
            return _fmt_num(cand)
        m = re.match(r"^([-+]?\d+(?:\.\d+)?)\s*[a-zA-Z/%² ]{0,20}$", cand)
        if m:
            return _fmt_num(m.group(1))
    else:
        inner = [p.strip() for p in v.strip("()[]").split(",")]
        inner = [_fmt_num(p.replace("%", "")) if _NUM.match(p.replace("%", "")) else p for p in inner]
        return "(" + ",".join(inner) + ")"
    return v


_SCALE = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12}
_SCALED = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(thousand|million|billion|trillion)\b", re.I)


def finalize(sample: dict, question: str, unit: str) -> str:
    """normalize_value + two deterministic repairs seen in error analysis (e01):
    1. empty list/tuple although the model wrote a short answer -> use that answer (categorical);
    2. scale word dropped: answer says "5.4 million liters" but unit is "liters" -> 5400000."""
    v = normalize_value(sample.get("answer_value"), question)
    if v in ("()", "(,)", ""):
        v = BLANK
        ans = str(sample.get("answer") or "").strip().rstrip(".")
        if (str(unit).lower() == "is_blank" and sample.get("ref_id") and 0 < len(ans.split()) <= 8
                and not re.search(r"\b(not|no|cannot|unknown|unclear)\b", ans, re.I)):
            v = ans
    u = str(unit).lower()
    if _NUM.match(v) and not any(w in u for w in _SCALE) and u not in ("percent", "multiplier", "is_blank"):
        x = float(v)
        text = f"{sample.get('answer', '')} {sample.get('explanation', '')}"
        for num, word in _SCALED.findall(text):
            if abs(float(num.replace(",", "")) - x) < 1e-9 * max(1, abs(x)):
                return _fmt_num(repr(x * _SCALE[word.lower()]))
    if u == "is_blank" and v != BLANK:
        v = snap_choice(v, question)
    if _NUM.match(v):
        v = round_computed(v, sample)
    return v


# question offers options: "...placed: substitution, induction, or scale effects?"
_CHOICES = re.compile(r"([\w\-' ]+(?:,\s*[\w\-' ]+)+,?\s+or\s+[\w\-' ]+)\?\s*$")


def snap_choice(v: str, question: str) -> str:
    """Categorical answer to a multiple-choice question -> exactly the offered option
    ("Induction impacts" -> "induction"; e07 audit, q439)."""
    m = _CHOICES.search(question)
    if not m:
        return v
    opts = [o.strip().lower() for o in re.split(r",\s*(?:or\s+)?|\s+or\s+", m.group(1)) if o.strip()]
    low = v.lower()
    hits = [o for o in opts if re.search(rf"\b{re.escape(o)}", low)]
    return hits[0] if len(hits) == 1 and hits[0] != low else v


_CALC = re.compile(r"[/÷×*]|\bdivid|\bmultipl|\bsubtract|\bminus\b|\bratio\b|=\s*~?\d", re.I)


def round_computed(v: str, sample: dict) -> str:
    """A value the model COMPUTED (not copied) -> 3 significant figures. Gold scalars for derived
    quantities are written at source precision (1.33, 7.52, 86.8) and the scorer allows only
    +-0.1%, so 1.3333 fails; bracketed golds are +-2% wide, which 3 s.f. (<=0.5%) always fits.
    Copied values are never touched (value found in the quote, or no calculation in the
    explanation): the 10 train golds with 4-5 s.f. (150.4, 178.97, 2.907) are all copied ones."""
    x = float(v)
    if x == 0 or x.is_integer() or len(re.sub(r"[^0-9]", "", f"{x:.10g}").strip("0")) <= 3:
        return v
    quote = str(sample.get("supporting_quote") or "").replace(",", "")
    if v in quote or not _CALC.search(str(sample.get("explanation") or "")):
        return v       # copied from the source, or no calculation shown
    return _fmt_num(f"{x:.3g}")


def _fmt_num(s: str) -> str:
    x = float(s)
    return str(int(x)) if x.is_integer() and abs(x) < 1e15 else repr(x)


def vote_key(v: str):
    if v == BLANK:
        return BLANK
    if _NUM.match(v):
        x = float(v)
        return ("num", float(f"{x:.4g}"))
    return ("txt", re.sub(r"[^a-z0-9.,()]", "", v.lower()))


# ----------------------------------------------------------------------------- pipeline

@dataclass
class Config:
    model: str = "openai/gpt-oss-120b"
    reasoning: str = "medium"
    n_samples: int = 1
    temperature: float = 0.0
    top_k: int = 15
    n_candidates: int = 60
    retry_top_k: int = 30
    n_examples: int = 4
    blank_vote_ratio: float = 0.5   # answer blank only if > this share of samples abstain
    rerank: str = "remote"          # remote (hosted qwen3-reranker-8b) | local | none
    rerank_model: str = "cohere/rerank-5-pro"   # = qwen3-reranker-8b on recall, ~4x cheaper
    subq_k: int = 0                 # extra passages per planner sub-query (multi-hop), 0 = off
    planner_model: str = ""         # "" = same as model; fix it to compare generators on identical context


@dataclass
class Answer:
    id: str
    value: str
    unit: str
    refs: list[str]
    quote: str
    answer: str
    explanation: str
    samples: list[dict] = field(default_factory=list)


class WattBot:
    def __init__(self, cfg: Config, train: pd.DataFrame, meta: pd.DataFrame):
        self.cfg = cfg
        self.llm = LLM(cfg.model)
        self.ret = Retriever(rerank_backend=cfg.rerank, rerank_model=cfg.rerank_model)
        self.meta = meta.set_index("id")
        self.train = train.reset_index(drop=True)
        self.train_emb = self.ret.embed_queries(self.train["question"].tolist())

    # -- helpers ---------------------------------------------------------------------
    def examples(self, question: str, exclude_id: str | None) -> str:
        if self.cfg.n_examples <= 0:
            return "(none)"
        v = self.ret.embed_queries([question])[0]
        order = np.argsort(-(self.train_emb @ v))
        out = []
        for i in order:
            r = self.train.iloc[i]
            if r["id"] == exclude_id:
                continue
            out.append(f"- Q: {r['question']}\n  unit: {r['answer_unit']} -> answer_value: {r['answer_value']}")
            if len(out) >= self.cfg.n_examples:
                break
        return "\n".join(out)

    def context(self, hits: list[tuple[int, float]]) -> tuple[str, set[str]]:
        blocks, docs = [], set()
        for n, (cid, _) in enumerate(hits, 1):
            c = self.ret.chunks[cid]
            docs.add(c["doc_id"])
            blocks.append(f"[{n}] doc_id={c['doc_id']} | {c['header']}\n{c['text']}")
        return "\n\n".join(blocks), docs

    async def plan(self, question: str) -> list[str]:
        raw = await self.llm.chat([{"role": "user", "content": PLANNER_PROMPT.format(question=question)}],
                                  reasoning="low", max_tokens=1500,
                                  model=self.cfg.planner_model or None)
        qs = parse_json(raw).get("queries") or []
        return [str(q) for q in qs if str(q).strip()][:4]

    async def generate(self, question: str, unit: str, ctx: str, examples: str, sample_id: int) -> dict:
        prompt = ANSWER_PROMPT.format(context=ctx, examples=examples, question=question, unit=unit)
        raw = await self.llm.chat(
            [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
            temperature=self.cfg.temperature if sample_id == 0 else max(0.7, self.cfg.temperature),
            reasoning=self.cfg.reasoning, sample_id=sample_id)
        return parse_json(raw)

    # -- main ------------------------------------------------------------------------
    async def answer(self, qid: str, question: str, unit: str, exclude_train: bool = False) -> Answer:
        queries = await self.plan(question)
        loop = asyncio.get_running_loop()
        hits = await loop.run_in_executor(None, self.ret.search, question, queries,
                                          self.cfg.top_k, self.cfg.n_candidates, self.cfg.subq_k)
        ctx, ctx_docs = self.context(hits)
        ex = self.examples(question, qid if exclude_train else None)

        samples = await asyncio.gather(*[self.generate(question, unit, ctx, ex, s)
                                         for s in range(self.cfg.n_samples)])
        for s in samples:
            s["_value"] = finalize(s, question, unit)

        # retry with a wider net when most samples abstain
        if sum(s["_value"] == BLANK for s in samples) > self.cfg.n_samples * self.cfg.blank_vote_ratio:
            hits2 = await loop.run_in_executor(None, self.ret.search, question, queries,
                                               self.cfg.retry_top_k, self.cfg.n_candidates * 2, self.cfg.subq_k)
            ctx2, docs2 = self.context(hits2)
            more = await asyncio.gather(*[self.generate(question, unit, ctx2, ex, 100 + s)
                                          for s in range(self.cfg.n_samples)])
            for s in more:
                s["_value"] = finalize(s, question, unit)
            samples, ctx_docs = more, docs2

        return self.vote(qid, unit, samples, ctx_docs)

    def vote(self, qid: str, unit: str, samples: list[dict], ctx_docs: set[str]) -> Answer:
        n_blank = sum(s["_value"] == BLANK for s in samples)
        if n_blank > len(samples) * self.cfg.blank_vote_ratio or n_blank == len(samples):
            return Answer(qid, BLANK, unit, [], BLANK, BLANK,
                          (samples[0].get("explanation") or "No supporting evidence in the corpus.").strip()
                          or "No supporting evidence in the corpus.", samples)
        answered = [s for s in samples if s["_value"] != BLANK]
        counts = Counter(vote_key(s["_value"]) for s in answered)
        win_key = counts.most_common(1)[0][0]
        winners = [s for s in answered if vote_key(s["_value"]) == win_key]
        # refs: keep doc ids cited by at least half of the agreeing samples, and present in context
        # dict.fromkeys, not set: keeps the model's order, so output does not depend on PYTHONHASHSEED
        ref_counts = Counter(r for s in winners for r in dict.fromkeys(_as_list(s.get("ref_id"))))
        refs = [r for r, c in ref_counts.items() if c >= math.ceil(len(winners) / 2)
                and (r in ctx_docs or r in self.meta.index)]
        best = winners[0]
        return Answer(qid, best["_value"], unit, refs,
                      str(best.get("supporting_quote") or "").strip(),
                      str(best.get("answer") or "").strip(),
                      str(best.get("explanation") or "").strip() or "See supporting quote.",
                      samples)

    # -- output ----------------------------------------------------------------------
    def to_row(self, a: Answer, question: str) -> dict:
        if a.value == BLANK:
            return {"id": a.id, "question": question, "answer": BLANK, "answer_value": BLANK,
                    "answer_unit": a.unit, "ref_id": BLANK, "ref_url": BLANK,
                    "supporting_materials": BLANK, "explanation": a.explanation or BLANK}
        urls = [str(self.meta.loc[r, "url"]) for r in a.refs if r in self.meta.index]
        return {"id": a.id, "question": question, "answer": a.answer or a.value,
                "answer_value": a.value, "answer_unit": a.unit,
                "ref_id": str(a.refs) if a.refs else BLANK, "ref_url": str(urls) if urls else BLANK,
                "supporting_materials": a.quote or BLANK, "explanation": a.explanation}


def _as_list(x) -> list[str]:
    if isinstance(x, list):
        return [str(i).strip() for i in x if str(i).strip() and str(i).strip() != BLANK]
    if isinstance(x, str) and x.strip() and x.strip() != BLANK:
        return [p.strip(" '\"") for p in x.strip("[]").split(",") if p.strip(" '\"")]
    return []
