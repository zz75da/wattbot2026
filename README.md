# WattBot 2026 — evidence-first RAG

Solution code for the Kaggle competition [WattBot 2026](https://www.kaggle.com/competitions/WattBot2026):
answer questions about the energy, carbon and water footprint of AI from a fixed corpus of 122 papers and reports,
with the value, the supporting document ids and a verbatim quote — or `is_blank` when the corpus cannot support an answer.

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

## Reproduce
```
uv venv --python 3.12 && uv pip install -e .
# put OPENROUTER_API_KEY=... in .env ; competition files in data/ ; PDFs fetched by scripts/fetch_corpus.py
python -m wattbot.parse
python -m wattbot.index
python -m wattbot.eval_retrieval                 # free retrieval benchmark
python -m wattbot.run --split train --name e05 --model anthropic/claude-haiku-5.5
python -m wattbot.run --split test  --name t01 --model anthropic/claude-haiku-5.5
```
Competition data and the corpus are not redistributed (competition rules). Design notes and experiment log:
`docs/WattBot2026_Project_Document.docx`; learning guide: `docs/WattBot2026_Learning_Guide.docx`.
