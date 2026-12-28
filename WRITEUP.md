# WattBot 2026 — evidence-first hybrid RAG with a measured error budget

> **Erratum, 28 December 2026.** The hold-out set was not as independent as this write-up first stated, so its
> 0.979 score is probably optimistic. See [Erratum: use of the hold-out](#erratum-use-of-the-hold-out).

## Submission card

```nix
code_url: https://github.com/zz75da/wattbot2026/tree/v0.4.1-t04
writeup_url: https://github.com/zz75da/wattbot2026/blob/v0.4.1-t04/WRITEUP.md
generation_model: anthropic/claude-haiku-5.5       # answers + query planner (OpenRouter), temperature 0, 1 sample
embedding_model: qwen/qwen3-embedding-8b           # hosted, 4096-d
reranker_model: cohere/rerank-5-pro                # hosted, via OpenRouter /rerank
other_models: anthropic/claude-haiku-5.5 (vision)  # offline: describes 918 figure pages -> 750 indexed figure chunks
leaderboard_score: 0.942                           # public LB, submission t04
external_data: none                                # corpus = the 122 documents in metadata.csv
hardware: laptop CPU (i7-10750H); all models hosted, no local GPU in the answer path
cost_estimate: ~$1.4 to rebuild index + figures and answer the test set; $11.5 total incl. all experiments
wall_clock: ~3-4 min for the 317 test questions (6 parallel requests), index already built
```

## Results at a glance

| Run | Change | Train (245) | Holdout (60) | Public LB |
|---|---|---|---|---|
| e01 | baseline: BM25+dense RRF, Cohere rerank, gpt-oss-120b | 0.811 | | |
| e03 | 5-sample self-consistency voting (gpt-oss) | 0.826 | | |
| e04 | Claude Haiku 5.5, one sample | 0.855 | | |
| e05 | + the one corpus PDF that had failed to download (agl2025) | 0.916 | | 0.909 (t01) |
| e06a | prompt rules from error analysis | 0.930 | 0.947 | 0.924 (t02) |
| e07 | + vision descriptions of figures | 0.938 | 0.966 | 0.938 (t03) |
| e11 | + deterministic post-processing, re-applied to e07's answers at $0 | 0.944 | 0.979 | **0.942 (t04)** |

All train scores use the official `Score.py` (ref component = F1). The 60-question holdout is a
frozen, stratified split (by NA/Table/Figure/Math/CrossPaper/Cohort) that is never used for few-shot
examples or rule writing. **Measured noise:** one sample per question flips ~13 answers between two
identical runs; the 95% bootstrap CI of a 245-question score is about ±3 points. Every decision
below was taken on a *paired* comparison (same questions, fixed/broken counts), not on a headline
number. The public LB has tracked train within 0.007 on all four submissions.

> **Corrected on 28 December 2026:** the hold-out *was* used for few-shot examples and rule writing. See the
> [erratum](#erratum-use-of-the-hold-out) just below.

### Erratum: use of the hold-out

*Added on 28 December 2026. The original paragraph above is left unchanged.*

The statement that the hold-out is "never used for few-shot examples or rule writing" is **wrong**:

- **Few-shot examples.** On train, the 4 nearest questions are taken from all 244 other train questions, hold-out
  included. 125 of the 185 development questions and 38 of the 60 hold-out questions had at least one hold-out
  question, with its reference answer, among their examples. No question ever saw its own entry, but for 3 hold-out
  questions an example carried the same (non True/False) answer value.
- **Rule writing.** The e11 post-processing rules came from an audit of all 16 remaining value errors on the 245
  questions, 2 of them in the hold-out. One of these 2 was fixed by the new rules, which is the whole move of the
  hold-out from 0.966 (e07) to 0.979 (e11).
- **Model selection.** The split was frozen after e05: the model, voting and corpus choices had already been compared
  on all 245 questions, and the hold-out score was read at each later step.

**Effect on 0.979.** It is not an independent estimate and is probably optimistic. The size of the bias was not
measured. The set is also small: the 95% interval is [0.949, 0.998], and a random draw of 60 questions differs from
the other 185 by at least as much (4.5 points) in about 11% of cases. The leaderboard scores, computed on test
questions whose answers we never had, are the better estimate. **The submitted answers and the leaderboard scores are
not affected**: using the train questions as examples for the test set is part of the described method.

## Approach

**Corpus and index.** Each document listed in `metadata.csv` is fetched once
(`scripts/fetch_corpus.py`, sequential, 3 s delay) and parsed with PyMuPDF into page text plus
markdown tables. Text is cut into 180-word windows with 60-word overlap; every table becomes its
own chunk. Every chunk gets a *contextual header* — `title (doc_id, year) p.N [table k]` — before
it is embedded and BM25-indexed, so a passage saying "it uses 3 Wh" stays attached to its paper.
Figures: any page with a figure caption, or dominated by an image (≥12% of the page) or a vector
chart (≥150 drawing paths), is rendered at 1400 px and described by Claude Haiku 5.5 (caption,
axes and units, every legend entry and how many there are, every readable number). The 750
descriptions become `figure` chunks. Total index: 11,711 chunks (481 tables, 750 figures).

**Retrieval.** An LLM planner writes up to 4 reformulations of the question. For the question and
each reformulation we take BM25 top-40 and dense top-40 (qwen3-embedding-8b, instruction-prefixed
queries), fuse everything with Reciprocal Rank Fusion (k=60) into 60 candidates, and rerank them
against the original question with Cohere Rerank 5 Pro; the top 15 go to the generator. If the
generator abstains, we retry once with 30 passages from 120 candidates.

| Retrieval variant (240 answerable train Qs, raw question only) | hit@5 | hit@10 | recall@15 |
|---|---|---|---|
| BM25 | 0.833 | 0.883 | 0.863 |
| Dense (qwen3-embedding-8b) | 0.838 | 0.871 | 0.845 |
| RRF (BM25 + dense) | 0.879 | 0.892 | 0.877 |
| RRF + Qwen3-Reranker-8B | 0.904 | 0.917 | 0.898 |
| RRF + Cohere Rerank 5 Pro | 0.904 | 0.917 | 0.899 |

BM25 alone matches an 8B embedder here: the questions hinge on exact tokens (model names,
acronyms, numbers). Two very different rerankers score identically, so we kept the ~4x cheaper one.

**Generation.** Context first, question and rules last (the 2025 winner's biggest ablation). The
prompt gives the expected `answer_unit`, the 4 most similar train questions with their answer
formats (excluding the question itself on train), and rules derived from error analysis: express
the number in the expected unit, including scale words ("5.4 million liters" with unit liters ->
5400000); copy a stated figure rather than recompute it; for cross-source calculations take each
input from the passage that reports exactly that metric, scope and year; categorical answers are
the shortest exact phrase from the source; True/False -> 1/0. Output is strict JSON (value,
short answer, ref_ids, verbatim supporting quote, explanation).

**Post-processing (`finalize`).** Deterministic repairs that each come from a counted error class:
number normalisation (separators, `%`, `~`, `x`); a dropped scale word restored from the model's
own answer text; empty lists replaced by the short answer; multiple-choice answers snapped to the
literal option offered in the question (e.g. "Green shades" -> "green"); and values the model
*computed* (a calculation in its explanation, the value not present in its quote) rounded to 3
significant figures. The rounding matters because the scorer allows ±0.1% and scalar gold values
for derived quantities are written at source precision (e.g. 1.23): 1.2345 fails. All 10
train golds with 4-5 significant figures are copied values, which the rule never touches.
`scripts/replay_finalize.py` re-applies `finalize` to saved answers, so this was measured on train
(+2 fixed, 0 broken) and applied to the test answers without a single new LLM call.

**Engineering.** Every remote call (LLM, embedding, rerank) is cached in SQLite, keyed on model and
exact input. `scripts/audit_errors.py` rebuilds the exact context of any question from the cache for
free, and from a fresh clone of the tag, with the corpus and cache in place and a dummy API key,
`python -m wattbot.run --split test` reproduces the t04 answers with 0 LLM calls (0 differing
values, identical ref sets).

### What did not work (negative results)

- **Self-consistency voting** (5 samples, gpt-oss-120b): +1.3 pts for 4x the cost; switching to a
  stronger generator with one sample gave +4.2. Generator strength beat ensembling.
- **3-sample vote with the final generator** (sample 0 = the submitted temperature-0 answer,
  samples 1-2 at temperature 0.7). Haiku is rarely uncertain: the two extra samples differ from
  the main one on only 6.1% and 3.3% of questions. They overrode the main answer (both agreeing
  on another value) on 5 questions: 0 fixed, 2 broken, 3 neutral. Train 0.938 vs 0.944, holdout
  0.963 vs 0.979; $0.60. Not run on test.
- **Per-sub-query reranking** (adding each planner sub-query's top-2 passages, aimed at multi-hop
  questions): CrossPaper up, Math down, -0.3 overall. Not adopted.
- **A second model family as verifier.** DeepSeek V4 Flash on identical context scored 0.911;
  GPT-5.6 luna 0.744. Haiku and DeepSeek disagree on 28 questions: Haiku alone is right on 12,
  DeepSeek alone on 4, both on 7, neither on 5, so a perfect picker reaches only 0.952.
  Choosing by evidence (quote in the cited doc + value in the quote) switches 1 answer, also on
  the final pipeline (+0.4: deterministic, but tiny);
  a Claude Sonnet 5.5 judge fixed 0 and broke 2. Their quotes cannot
  separate the answers.
- **Escalating hard questions** (any answer with a calculation or 2+ refs, 63 train questions) to
  Claude Sonnet 5.5 on the same context: +1 fixed, 0 broken, $1.41. Not worth it on test.
- **More prompt rules after e06a.** Three targeted rules (compute an approximate stated ratio from the exact
  table values; "name one of the two" -> the first; abstain on a scope mismatch) each fixed the
  question they targeted, but a prompt change resamples every answer and the same two categorical
  answers flipped (a longer phrase replaced a shorter one) in both tests: +3/-3 and +2/-2. Two of
  the rules also failed a pattern check on the gold (one applies to 2 questions; abstention
  contradicts the 2% NA base rate). All reverted.
- **Choosing the source by question-passage word overlap.** On the 11 errors where the model
  picked a defensible but different source, the passage with the highest overlap with the question
  came from a gold document in only 4 cases, the same 4 as the reranker's top passage; on 203
  correctly answered single-source questions overlap was *worse* than the reranker (193 vs 199
  correct tops). A candidate-list answer format with overlap-based selection was not built.
- **Stripping question-echo words from categorical answers** (dropping a word
  of the answer that only repeats the question). 41 of 45 categorical golds are verbatim spans of the
  gold quote, and the model's answers already are spans of its own quote (43/45); the issue is
  span length. The rule fixed 2-3 lengthened answers per run but broke 7, because the gold often
  keeps the question's word.
- **String-based citation filtering** (drop refs whose text does not contain the quote or value):
  extra, wrong refs contain the answer value almost as often as correct ones (80% vs 86%), because
  related papers repeat the same headline numbers.

### Where the remaining loss is

On train after e11, the score lost is 0.043 on values, 0.013 on citations and 0.0002 on abstention.
A free audit of all 16 remaining value errors showed: **every one had a gold document among the 15
passages given to the model**, and **no calculation error was arithmetic**. Four calculations used
a plausible but different input (a widely quoted energy per chat query instead of the measured one; Google's 1 L/kWh on-site
water instead of Amazon's 0.18; a household-electricity figure from another paper), one copied an
approximate stated ratio instead of the exact one from the table, seven are categorical wording, one is a
misread chart, one answered an unanswerable question with a near-miss scope. These are judgment
calls between defensible sources, which is why neither a second model, a judge nor a larger model
moved the score; a Python calculator would have fixed none of them.

## Knowing when not to answer

No retrieval-score threshold. Only 2% of train questions are unanswerable, and a needless blank
costs 0.95 of a question's points while answering a true NA costs 0.80 on a rare case, so the
system is tuned to answer. The model may return `is_blank` only if the excerpts genuinely lack the
information; when it does, we retry once with twice the passages from twice the candidates, and
only a second abstention is accepted. When abstaining, all evidence fields are blanked. Train NA
component: 0.996 (one unanswerable question answered, with a figure for all data centres where
the question asked about AI-dedicated ones). We tested an explicit "abstain on scope mismatch"
rule and rejected it: it trades a rare true NA for a risk of blanking valid answers.

## Handling sources that disagree

Three prompt rules, each from counted errors: (1) if a passage *states* the requested figure,
including a rounded summary like "about 1.9 billion gallons", copy it rather than recomputing from
other passages; (2) for calculations across sources, take each input from the passage that reports
exactly that quantity (same metric, scope, year); (3) when the question asks what an organisation
*reports*, give the reported figure. The pipeline picks; it does not explicitly reconcile. The
audit shows this is where most remaining errors are: e.g. site water (0.18 L/kWh, at the data
center) and source water (3.1 L/kWh, generating the electricity) are different stages that should
*add*, but the model treated a different provider's on-site figure as the input. A reconciliation
step that labels each candidate figure with its stage and scope before computing is what we would
build next.

## Citations

The prompt asks for the doc_id the answer is *taken from*, usually exactly one, plus another only
if it supplies an input to a calculation or the question explicitly refers to several studies.
Refs are kept only if the doc was in the retrieved context or exists in the metadata. Ref F1
went from 0.915 (e05) to 0.926 with this rule (e06a, together with the other prompt fixes) and
0.937 with figure chunks (e07). Audit of the 21 remaining imperfect
citations: **0 over-citing**; 8 under-citing (mostly the model cites the paper that *quotes* a
figure while the gold also cites the paper that *originated* it, e.g. GPT-3's 1,287 MWh via
jegham2025 vs patterson2021); 7 swaps between equally defensible single sources on conceptual
True/False questions; 6 tied to a wrong value. Adding papers named in the explanation fired once
and was wrong; tracing a number to its original source would need a provenance index we did not
build. The under-citing pool is worth 0.002.

## What we'd do with another week

1. **Provenance-aware reconciliation:** for each number in the context, record what it measures
   (site vs source, training vs inference, year, scope) and which document originated it; feed that
   table to the generator. Targets both the source-choice errors and the under-citing.
2. **Stability over a single sample:** run the final configuration 3 times and keep answers that
   are stable, using the measured ~13-flip noise to tell signal from luck.
3. **Better figure reading:** the one remaining figure error read the wrong panel; describing each
   panel separately would help.

## Reproduce

```
uv venv --python 3.12 && uv pip install -e .
# .env: OPENROUTER_API_KEY=... ; competition files (train_QA.csv, test_Q.csv, metadata.csv, Score.py) in data/
uv run --python 3.12 --with pandas --with requests scripts/fetch_corpus.py   # each document once
#   agl2025 returns HTTP 403 to scripts: download it in a browser from its metadata URL and save it as
#   corpus/pdfs/agl2025.pdf
python -m wattbot.parse
python -m wattbot.figures        # vision figure descriptions (~$1)
python -m wattbot.index          # hosted embeddings (~$0.04)
python -m wattbot.run --split test --name t04 --model anthropic/claude-haiku-5.5
#   -> runs/t04/submission.csv
python -m wattbot.run --split train --name e11 --model anthropic/claude-haiku-5.5   # train score
python -m wattbot.evaluate e11                                                       # report + CIs
```

With the original cache (`corpus/cache/`, 1.3 GB, not in the repo) this reproduces the submitted
answers exactly. From an empty cache, the hosted LLM is not bit-deterministic even at temperature
0, so expect a score within the measured ±3-point noise band, with the same model ids. In the
submitted t04 file the *order* of refs differs from a re-run in 6 multi-ref rows (a Python set,
since fixed); the scorer ignores ref order. Competition data and corpus documents are not
redistributed.

---

### Questions that may need a second look

- **q052 vs q183:** both ask for the same quantity from the same paper, but the two reference
  values are rounded differently; at ±0.1% tolerance they cannot both be matched by the same reading.
- **q507:** the source document spells the expected phrase in two ways (one word or two), and the
  scorer's text normalisation does not merge the two spellings.
- **q029 / q220:** the corpus "reports" more than one U.S. per-kWh electricity water figure
  (li2025b 3.1 L/kWh, shehabi2024 4.35 L/kWh) and more than one cloud provider's on-site WUE
  (Amazon 0.18, Google ~1 L/kWh); the question wording does not single out the gold's choice.
