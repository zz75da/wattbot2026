# WattBot 2026 — evidence-first RAG

Solution code for the Kaggle competition [WattBot 2026](https://www.kaggle.com/competitions/WattBot2026):
answer questions about the energy, carbon and water footprint of AI from a fixed corpus of 122 papers and reports,
with the value, the supporting document ids and a verbatim quote — or `is_blank` when the corpus cannot support an answer.

**Final result: 3rd place, private leaderboard score 0.945** (Kaggle user zzda75), after the host's
writeup and code reviews.

<p align="center">
  <img src="docs/img/official_ranking.png" alt="WattBot 2026 host announcement: final rankings, 1. JuliusLit 0.957, 2. RAGgedy Amp 0.954, 3. zzda75 0.945" width="700">
</p>

## Pipeline
```
PDF -> PyMuPDF text + tables (parse.py) -> 180-word chunks with contextual headers (index.py)
question -> LLM query planner -> BM25 + dense (qwen3-embedding-8b) -> RRF -> Cohere rerank-5-pro (retrieve.py)
         -> context-first prompt + few-shot -> Claude Haiku 5.5, strict JSON -> normalise / repair (pipeline.py)
```
Hosted models are reached through OpenRouter; every call is cached in SQLite so runs are reproducible.

## Results (official Score.py on the 245 train questions)
| run | change | score |
|---|---|---|
| e01 | baseline, gpt-oss-120b | 0.811 |
| e03 | 5-sample voting | 0.826 |
| e04 | Claude Haiku 5.5 generator | 0.855 |
| e05 | + missing agl2025 report in the corpus | 0.916 |
| e06a | prompt rules from error analysis | 0.930 |
| e07 | + vision descriptions of 750 figures | 0.938 |
| e11 | + deterministic post-processing (rounding of computed values, option snapping) | 0.944 |

Public leaderboard: t01 0.909, t02 0.924, t03 0.938, **t04 0.942**. Full report, negative results and
error audit: [WRITEUP.md](WRITEUP.md).

## Reproduce
```
uv venv --python 3.12 && uv pip install -e .
# put OPENROUTER_API_KEY=... in .env ; competition files in data/ ; PDFs fetched by scripts/fetch_corpus.py
# agl2025 returns HTTP 403 to scripts: download it in a browser, save as corpus/pdfs/agl2025.pdf
python -m wattbot.parse
python -m wattbot.figures                        # vision figure descriptions
python -m wattbot.index
python -m wattbot.eval_retrieval                 # free retrieval benchmark
python -m wattbot.run --split train --name e11 --model anthropic/claude-haiku-5.5
python -m wattbot.evaluate e11                    # per-type report, bootstrap CIs
python -m wattbot.run --split test  --name t04 --model anthropic/claude-haiku-5.5
```

## Licence
The source code of this repository (`src/`, `scripts/`, `docs/*.py`) is released under the [MIT licence](LICENSE).
It also applies to the same source code as published in tag `v0.4.2-t04` (commit `8c61bc8`), which predates the
licence file.

The licence does **not** cover, and grants no right on:
- the competition data (questions, reference answers, metadata), which are not in this repository;
- the articles and reports of the corpus, which are not in this repository and keep their own licences;
- the names, logos and screenshots of third parties, including `docs/img/official_ranking.png`;
- the hosted models, which are subject to their providers' terms.

Competition data and the corpus are not redistributed (competition rules). Design notes and experiment log:
`docs/WattBot2026_Project_Document.docx`; learning guide: `docs/WattBot2026_Learning_Guide.docx`.
