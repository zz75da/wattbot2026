"""Project facts shared by both Word documents (edit here as the project evolves)."""

LAST_UPDATED = "2026-11-19"
DEADLINE = "2026-12-03 05:59 UTC (06:59 Paris)"

STEP_LOG = [  # (date, step, what was done, outcome / artefacts)
    ("2026-11-17", "1. Hardware inventory",
     "Collected PC specs (msinfo32) to size what can run locally.",
     "i7-10750H 6C/12T, 16 GB RAM (~2 GB free at idle), GTX 1650 Ti 4 GB VRAM. "
     "Local LLMs limited to ~3-4B at 4-bit; embeddings/rerankers fine on GPU."),
    ("2026-11-17", "2. Market scan of RAG challenges",
     "Searched the web and Kaggle for open RAG / LangChain data challenges and "
     "assessed hardware fit.",
     "Open on Kaggle: WattBot 2026 (3 Dec), mephi-llm-rag-sberquad (31 Dec, Russian). "
     "Most 2026 RAG hackathons already closed. Chosen: WattBot 2026."),
    ("2026-11-17", "3. Kaggle account & CLI",
     "Created Kaggle account (zzda75) and API token. Installed Kaggle CLI 2.2.5 via "
     "uv (Python 3.12) because the Python 3.9 client (1.7) cannot read KGAT tokens.",
     "CLI at ~/.local/bin/kaggle, token in ~/.kaggle/access_token. "
     "TODO: rotate the token (it was pasted into a chat log)."),
    ("2026-11-17", "4. Rules accepted",
     "Read and accepted the competition rules on Kaggle.",
     "Key constraints summarised in section 3."),
    ("2026-11-17", "5. Data download & first look",
     "kaggle competitions download WattBot2026 -p data; profiled the CSVs and Score.py.",
     "data/: metadata.csv (122 docs), train_QA.csv (245 Q), test_Q.csv (317 Q), "
     "Score.py, WRITEUP_TEMPLATE.md, CONTRIBUTE_QUESTIONS.md."),
    ("2026-11-17", "6. Project journal",
     "Created this Word journal + generator script (docs/build_journal.py).",
     "docs/WattBot2026_Project_Journal.docx"),
    ("2026-11-17", "7. Review of previous competitions",
     "Read the WattBot 2025 winner paper (KohakuRAG, arXiv 2603.07612), the 5th-place blog, "
     "the Bedrock 9-LLM benchmark, the SageMaker tutorial and the 2026 project page; "
     "profiled answer formats in train_QA.csv.",
     "Lessons summarised in section 8. Train: 26 range answers, 22 multi-ref questions, "
     "only 5/245 unanswerable (2%)."),
    ("2026-11-17", "8. Corpus download",
     "scripts/fetch_corpus.py: one sequential pass over metadata.csv URLs, 3 s delay, "
     "skip cached files (rule 7). 4 arXiv URLs pointed at /abs/ pages -> fetched the same "
     "version's /pdf/; script now handles this. Freed disk: 100 GB available.",
     "121/122 PDFs in corpus/pdfs/ (~320 MB), log in corpus/fetch_log.csv. agl2025 (Alliance "
     "for the Great Lakes) blocks scripts (HTTP 403) -> manual browser download."),
    ("2026-11-17", "9. LLM provider comparison",
     "Compared Azure AI Foundry vs OpenRouter prices for gpt-oss-120b, DeepSeek, Kimi, Grok.",
     "Similar prices; OpenRouter slightly cheaper and wider choice, Azure fine if credits. "
     "Estimated total API spend: ~$25-100 depending on models/ensemble size."),
    ("2026-11-19", "10. API key & environment",
     "OpenRouter account ($15 credit, key capped at $30) stored in .env (git-ignored). "
     "Project venv (uv, Python 3.12) with PyTorch 2.14 CUDA 12.6 on the GTX 1650 Ti; "
     "cloned KohakuRAG (Apache-2.0) as reference.",
     "Test call to gpt-oss-120b: OK, $0.00003. .gitignore excludes .env, data/, corpus/."),
    ("2026-11-19", "11. Architecture decision",
     "Chose to write a lean pipeline (src/wattbot) instead of running KohakuRAG as-is; "
     "checked 2026 RAG literature (hybrid + rerank, contextual retrieval, SciRet caveat).",
     "Modules: parse, index, retrieve, llm, pipeline, run, eval_retrieval."),
    ("2026-11-19", "12. Parsing",
     "PyMuPDF text blocks + find_tables() -> Markdown, 4 processes in parallel "
     "(table detection ~1 s/page).",
     "121 docs / 2,290 pages -> corpus/parsed/*.json."),
    ("2026-11-19", "13. Documentation",
     "Replaced the journal by two generated Word documents: Project Document (technical) "
     "and Learning Guide (cram style).",
     "docs/build_docs.py + docs/project_data.py"),
    ("2026-11-19", "14. GPU incident -> hosted embeddings",
     "Local embedding of 10,793 chunks ran >3 h without finishing. Benchmark: 50 fp16 matmuls "
     "took 26 s (~100x too slow); nvidia-smi showed the GTX 1650 Ti locked at P8 / 300 MHz with "
     "'sw thermal slowdown' + 'power cap' active. Moved embeddings and reranking to OpenRouter "
     "(new module remote.py, SQLite-cached).",
     "Index = qwen3-embedding-8b (4096-d) for ~$0.03; reranker = qwen3-reranker-8b (hosted). "
     "Local GPU path kept behind --local / --rerank local."),
    ("2026-11-19", "15. Retrieval evaluation",
     "Free retrieval-only benchmark on the 240 answerable train questions: BM25, dense, RRF, "
     "RRF + two hosted rerankers.", "RRF + rerank hit@10 = 0.917; Cohere rerank-5-pro chosen."),
    ("2026-11-19", "16. First train runs",
     "e01 baseline 0.811 (full train, $0.18 LLM). Error analysis -> prompt rules + finalize() "
     "repairs (e02, 0.813). Found that one sample per question is noisy (+13/-13 flips).",
     "Next: self-consistency voting (e03)."),
    ("2026-11-19", "17. Generator comparison + full corpus",
     "Compared 5-vote gpt-oss-120b (e03, 0.826) vs a single Claude Haiku 5.5 sample (e04, 0.855). "
     "User downloaded agl2025.pdf manually; parsed and re-indexed for $0.001.",
     "Generator = Claude Haiku 5.5; corpus complete (122 docs, 10,961 chunks)."),
    ("2026-11-19", "18. First submission + GitHub",
     "e05 (train 0.916) -> e05 config on test (t01, $0.48 LLM). Validated ids/columns, submitted. "
     "Created the public repo github.com/zz75da/wattbot2026: code, docs, run configs and a score "
     "summary only (no competition data, predictions or secrets).",
     "Public LB 0.909. main + tag v0.1-t01; experiments continue on branch dev."),
    ("2026-11-19", "19. Strategy review",
     "Compared an external strategy memo (evidence-first extraction, table/figure indexes, "
     "citation validation, model diversity, hold-out evaluation) with our measurements.",
     "Adopted: citation validator, table/figure index, independent verifier, hold-out + per-type "
     "reports. Already measured differently: hosted 8B embedder/reranker beat the local 0.6B "
     "plan; voting gave only +1.3 pts."),
    ("2026-11-19", "20. Evaluation hygiene",
     "evaluate.py: frozen stratified 60-question hold-out, per-type scores, bootstrap CIs, paired "
     "run comparison, automatic error categories.",
     "Noise level measured: 95% CI +/-3 pts (245 Qs), +/-6 pts (hold-out). Erratum 2026-12-28: the "
     "hold-out was not fully independent (few-shot examples, e11 rules), see WRITEUP.md."),
    ("2026-11-19", "21. Citation layer study",
     "cite.py checks quotes/values against the parsed corpus; 4 deterministic ref filters "
     "simulated offline on e05.", "None helps (correct and extra refs share the same signals) -> "
     "citation precision handled in the prompt instead."),
    ("2026-11-19", "22. Error-driven prompt fixes + multi-hop test",
     "e06a prompt fixes (0.930, LB 0.924); e06b per-sub-query reranking (no gain, not adopted).",
     "Submitted t02 -> public LB 0.924."),
    ("2026-11-19", "23. Figure descriptions (vision)",
     "figures.py: pages with a figure caption OR dominated by an image / vector chart (918 pages) "
     "rendered at 1400 px and described by Claude Haiku 5.5 (caption, axes, every legend entry "
     "with count, readable values). 750 descriptions -> 'figure' chunks in the index.",
     "$0.99; train 0.938, public LB 0.938 (t03)."),
    ("2026-11-19", "24. Second model family + verification",
     "combine.py: run a 2nd generator on identical context, keep agreements, settle the 28 "
     "disagreements by (a) an evidence rule against the corpus or (b) a Sonnet 5.5 judge.",
     "DeepSeek V4 Flash alone 0.911; evidence rule +0.4 (noise); judge -0.7. Haiku alone kept. "
     "Of 28 disagreements Haiku alone was right on 12, DeepSeek alone on 4: little to gain."),
    ("2026-11-19", "25. Error audit + deterministic post-processing",
     "scripts/audit_errors.py rebuilds each wrong question's context from the caches ($0): all 16 "
     "value errors of e07 had a gold doc in the top-15 -> reasoning, not retrieval. Arithmetic was "
     "never wrong (Math errors: 4 wrong input chosen, 1 rounding, 1 approximate stated ratio vs the exact one), so "
     "Python-side arithmetic was NOT built. finalize() gained 3-s.f. rounding of computed values "
     "and multiple-choice snapping; scripts/replay_finalize.py re-applies it to saved samples ($0). "
     "Sonnet 5.5 escalation on 63 calculation/multi-source questions: +1 fixed for $1.41, not adopted.",
     "e11_fin train 0.944 (+2 fixed / 0 broken), holdout 0.979; t04 public LB 0.942."),
    ("2026-11-19", "26. Validation of the free rules + one prompt test",
     "Rounding rule narrowed to raw float output (>= 5 s.f.): 10 of 163 scalar train golds keep "
     "4-5 s.f. Same train score, 9 test values changed instead of 17 (t04b, kept "
     "as a final-pick candidate). 'Name one of the two -> first' applies to 2 train questions only "
     "(overfitting) and a scope-blank rule contradicts the abstention decision: both dropped. "
     "Prompt rule 'compute a ~ratio from exact table values' fixed its target (q085) but net "
     "+0.1 train / -2.7 holdout from resampling flips -> reverted, code reproduces t04/t04b.",
     "e13 (3 rules) +3/-3; e14 (ratio rule only) +2/-2; $0.61. Loss split: value 0.043, "
     "citations 0.013, NA 0.0002."),
    ("2026-11-19", "27. Final-pick check, citation audit, reproducibility, write-up",
     "The 8 test values where narrowed rounding differs are all model-computed, and all 10 train "
     "golds with 4-5 s.f. are copied (already exempt) -> t04 rule kept, t04b dropped. Citations: "
     "0 over-citing, 8 under-citing (gold adds the paper that originated a quoted figure; worth "
     "0.002), 7 swaps, 6 tied to wrong values -> no rule. Clean clone of the GitHub repo + local "
     "corpus/cache + dummy API key reproduces t04 with 0 LLM calls; ref order made deterministic. "
     "Git history scanned: no secrets, no competition data. WRITEUP.md written (2,300 words).",
     "Tag v0.4.1-t04 = t04 code + WRITEUP.md."),
    ("2026-11-19", "28. Free checks for source choice, wording, near-duplicates",
     "scripts/step1_checks.py ($0). (a) Question-passage word overlap puts a gold passage first in "
     "4 of 11 source-choice errors (reranker: same 4) and in 193 of 203 correct single-source "
     "questions (reranker 199) -> no candidate-list format. (b) 41/45 categorical golds are verbatim "
     "in the gold quote; model answers are verbatim in their own quote 43/45. A question-echo "
     "stripping rule fixed 2-3 and broke 7 per run -> rejected. (c) Test vs train: 9 test questions "
     "with cosine >= 0.95, 24 >= 0.90; the nearest train question is already example #1 for all "
     "317; t04 equals the neighbour's gold on 1 of 24 (q556, a different GPU, independently 1).",
     "No paid run justified by these checks."),
    ("2026-11-19", "29. 3-sample vote validation (train)",
     "e15_vote3: sample 0 = e07 (temperature 0, cached), samples 1-2 at 0.7, finalize() on each "
     "sample, majority vote (sample 0 kept when all differ). 504 paid calls, $0.60. Samples 1/2 "
     "differ from sample 0 on 6.1% / 3.3% of questions. Overrides (1 and 2 agree against 0): 5 -> "
     "0 fixed, 2 broken (q107 holdout, q506 dev), 3 neutral.",
     "Train 0.938 vs 0.944, holdout 0.963 vs 0.979. Gate (+2 net fixes) not met: test samples not "
     "run, $0.78 kept in reserve."),
    ("2026-11-19", "30. e09 rule re-checked on the final pipeline ($0)",
     "DeepSeek V4 Flash samples re-finalized with the current finalize() (e08_fin, 14 values "
     "rounded), then combined with e11_fin by the evidence rule (e16_comb): 219 agree, 25 keep "
     "Haiku, 1 switch (q102, dev, fixed). Holdout: 0 switches.",
     "Train 0.948 vs 0.944 (+1 fixed / 0 broken), holdout unchanged. The rule fires on 1 train "
     "question (< 3, the overfitting floor) and would change ~1 test answer. The +1 is "
     "real (deterministic replay, no sampling noise) but too small: no DeepSeek test run, no t05."),
]

LESSONS = [  # (topic, lesson from 2025, how we apply it in 2026)
    ("Prompt order", "Putting retrieved context BEFORE the question was the largest single "
     "ablation gain in KohakuRAG (+10 to +33 pts).", "Context first, question + rules last."),
    ("Query planning", "LLM planner writing ~4 reformulated queries (synonyms, expanded "
     "acronyms, sub-questions) gave +11 to +36 pts.", "Planner with 4 queries, merge + dedup hits."),
    ("Hybrid retrieval", "Adding BM25 to dense retrieval: +3 to +8 pts; the 5th-place team "
     "found BM25 alone beat dense alone.", "BM25 + dense (Qwen3-Embedding locally) with RRF fusion."),
    ("Hierarchy", "Retrieve sentences/paragraphs, then expand with parent + neighbours.",
     "Small chunks for search, bigger window sent to the LLM."),
    ("Figures & tables", "Image captions by a vision LLM: +7 to +11 pts; text-only pipelines "
     "were capped on figure questions. Datalab markdown preserved tables.",
     "Table-aware parsing; vision captions for figures (Table 38 + Figure 17 train questions)."),
    ("Retry on blank", "If the model abstains, increase k and retry: big gains at low k.",
     "1-2 retries with larger k before accepting is_blank."),
    ("Ensembling", "Vote over 5-9 sampled runs, ignoring blanks if any run answers: +1 to +2 pts. "
     "Ensembles of similar models barely help.", "Self-consistency voting; mix model families."),
    ("Generator strength", "Model capacity mattered more than retrieval tuning (Grok-4.1-fast, "
     "Kimi-k2, Gemini-3-pro best; GPT-5-nano worst). Llama-4 Maverick ~98% of top at low cost.",
     "Use a strong API model; local LLMs only for dev."),
    ("Error profile", "Errors: unnecessary abstention 27%, wrong citation 24%, wrong value 22%, "
     "rounding 13%, range-vs-single type mismatch 12%.",
     "Explicit format rules (range vs value, percent, rounding) driven by answer_unit."),
    ("Citations", "The model citing the most finished last (fabricated refs on unanswerable Qs).",
     "Cite only docs that contain the quote; verify quote exists in the cited doc."),
    ("Leaderboard shake-up", "65% of teams dropped public -> private; top-10 public averaged "
     "-3.2 pts.", "Trust local CV on 245 train questions, not the public LB."),
    ("Engineering", "Silent JSON-parse fallbacks to blank and first-number extraction caused "
     "hidden errors; the eval harness took longest to build.",
     "Log parse failures; build the Score.py harness first."),
]

EXPERIMENTS = [  # (id, date, change, retrieval, generator, train score, notes)
    # ("E01", "2026-11-18", "Baseline", "BM25 top-5", "—", "0.xx", "")
]

SUBMISSIONS = [  # (date, experiment id, public LB score, selected?, notes)
    ("2026-11-19", "t01_haiku_agl", "0.909", "candidate",
     "Config of e05 (train 0.916): BM25 + qwen3-embedding-8b, RRF, Cohere rerank-5-pro, top-15, "
     "Claude Haiku 5.5, 1 sample. Public LB tracks train within 0.007. Git tag v0.1-t01."),
    ("2026-11-19", "t02_prompt", "0.924", "candidate",
     "Config of e06a (train 0.930): e05 + prompt fixes from error analysis. +1.5 on the public LB, "
     "matching the train gain. Git tag v0.2-t02."),
    ("2026-11-19", "t03_figs", "0.938", "candidate",
     "Config of e07 (train 0.938): e06a + vision figure descriptions. Public LB = train score. "
     "Git tag v0.3-t03."),
    ("2026-11-19", "t04_fin", "0.942", "candidate",
     "t03 answers re-finalized at $0 (3-s.f. rounding of computed values, multiple-choice snapping); "
     "train 0.944, holdout 0.979. Git tag v0.4-t04."),
]

DECISIONS = [  # (date, decision, rationale)
    ("2026-11-17", "Compete in WattBot 2026",
     "Open, English, small corpus, matches the project and fits the hardware; "
     "2025 edition has public winning write-ups."),
    ("2026-11-17", "Hybrid local/API architecture",
     "Rules allow any model. Embeddings + reranker run locally (4 GB VRAM); "
     "generation via an API LLM for numeric-extraction accuracy."),
    ("2026-11-17", "Abstain by default when evidence is weak",
     "2026 metric: answering an unanswerable question scores 0 on answer_value and is_NA."),
    ("2026-11-17", "Revised: abstain only when evidence is truly absent",
     "Only 2% of train questions are unanswerable, and unnecessary abstention was the #1 "
     "error in 2025 (27%) — a wrong blank loses 0.95 while a wrong answer on an NA "
     "question loses 0.80 on a rare case. Use retries + blank-filtered voting."),
    ("2026-11-17", "Start from the open-source KohakuRAG code",
     "2025 winner, recommended by the organisers; saves days with 16 days left. "
     "Adapt to 2026: 122 docs, ref F1 (0.20), ranges, answer_unit given."),
    ("2026-11-19", "Embeddings and reranker via hosted API instead of the local GPU",
     "The laptop GPU is throttled to 300 MHz (thermal/power cap), making local inference ~100x "
     "slower. Hosted qwen3-embedding-8b / qwen3-reranker-8b are 13x larger than the 0.6B models "
     "that fit in 4 GB VRAM, cost cents for the whole competition, and are cached so results "
     "stay reproducible. Competition rules allow any model."),
    ("2026-11-19", "Generator: Claude Haiku 5.5 instead of gpt-oss-120b",
     "+4.2 pts on full train with one sample, at $0.36 per 245 questions; 5-sample voting with "
     "gpt-oss gained only +1.3 pts for $0.87. Confirms the 2025 lesson that generator strength "
     "matters more than ensembling."),
    ("2026-11-19", "No paid escalation or 2nd generator; keep >= $2 reserve",
     "The audit showed retrieval is not the bottleneck and the remaining errors are source-choice "
     "ambiguities; Sonnet escalation fixed 1 of 63 for $1.41. Spend is reserved for final test runs."),
]

NEXT_STEPS = [  # revised 19 Nov after the error audit (train 0.944 / LB 0.942)
    ("Done 19 Nov", "Evaluation hygiene, citation study, prompt fixes, figure descriptions, 2nd model "
                    "+ verification, error audit, deterministic post-processing (t01-t04)."),
    ("Done 19 Nov", "Citation audit (no deterministic fix), clean-clone reproduction of t04, "
                    "WRITEUP.md + submission card in tag v0.4.1-t04."),
    ("Done 19 Nov", "e09 rule re-checked on the final pipeline (e16_comb, 1 switch): no t05. Kaggle "
                    "token rotated by the user."),
    ("Frozen 19 Nov", "No further paid runs. Final picks: t04 (main, LB 0.942) + t03 (rounding "
                      "hedge, LB 0.938) selected on Kaggle; third slot left empty. Submission card "
                      "(tag v0.4.2-t04) posted in the Writeup Index thread. Public rank 5th."),
    ("Final 7 Dec", "Competition closed. Private LB (44% of test): 4th, score 0.944 (winner 0.957, "
                    "3rd 0.953). Private scores: t04 0.944, t03 0.944, t02 0.935, t01 0.920 - the "
                    "public ranking of the submissions held; rounding/snapping was neutral on private. "
                    "Repo made public again on 6 Dec for the host's reproducibility check (secrets "
                    "audit clean)."),
    ("Official result", "After the writeup and code reviews the host published the final ranking "
                        "(only teams meeting the writeup and code requirements were eligible): "
                        "1st JuliusLit 0.957, 2nd RAGgedy Amp 0.954, 3rd zzda75 (this project) "
                        "0.945. Kaggle's leaderboard shows the t04/t03 private score rounded as "
                        "0.944."),
]

# =========================================================================== shared content
SUMMARY = [
    "WattBot 2026 is a Kaggle retrieval-augmented generation (RAG) challenge: answer 317 questions on "
    "the energy, carbon and water footprint of AI from 122 PDFs, with exact values, citations and "
    "quotes, and abstain when the corpus is silent.",
    "Our system parses the PDFs (text + tables), indexes ~15k overlapping chunks with both BM25 and a "
    "local embedding model (Qwen3-Embedding-0.6B on the laptop GPU), fuses the two rankings with "
    "Reciprocal Rank Fusion, reranks with a local cross-encoder (bge-reranker-v2-m3) and lets an API "
    "LLM (gpt-oss-120b via OpenRouter) answer in strict JSON, guided by format examples from similar "
    "training questions. Answers are normalised to the scorer's formats and, optionally, several "
    "samples are combined by majority vote.",
    "Everything runs on a 4 GB-VRAM laptop: only generation is outsourced to an API, at a few cents per "
    "hundred questions. LLM calls are cached on disk so experiments are reproducible and re-runs free.",
]

METRIC_ROWS = [
    ("answer_value", "0.75", "Numbers within ±0.1% relative; text exact after normalisation; "
                             "'is_blank' required on unanswerable questions (a guess scores 0)."),
    ("ref_id", "0.20", "F1 between cited and gold document ids (gold lists are exhaustive)."),
    ("is_NA", "0.05", "On unanswerable questions, answer_value, ref_id, ref_url and "
                      "supporting_materials must all be 'is_blank'."),
    ("answer_unit", "0.00", "Given in test_Q.csv; reported only."),
]

FORMAT_ROWS = [
    ("Single number", "53 (unit: percent)", "±0.1% relative tolerance"),
    ("True / False", "1 or 0", "exact"),
    ("Tuple (a,b)", "(1.5,4.0)", "every value required, order ignored"),
    ("Interval [lo,hi]", "[98.0,102.0]", "a single number inside the interval also scores"),
    ("Category", "Model A", "exact after normalisation (case, spaces, punctuation)"),
    ("Abstention", "is_blank", "only correct when the corpus cannot answer (2% of train)"),
]

RULES = [
    "Any model allowed (local or API) but must be disclosed; answers must be produced by code.",
    "2 submissions/day; 3 are scored on the private leaderboard at close, best one counts.",
    "Corpus PDFs are not redistributed: fetch once from metadata.csv URLs, cache, no bulk crawling.",
    "Top-3 teams publish a reproducible pipeline (public repo tag + WRITEUP.md).",
]

ARCHITECTURE_DIAGRAM = r"""
 metadata.csv ──► fetch_corpus.py ──► corpus/pdfs/*.pdf          (one polite pass, cached)
                                          │
                          parse.py (PyMuPDF: text blocks + tables -> Markdown)
                                          │
                          index.py: 180-word chunks, 60 overlap, + table chunks
                                    contextual header "title (doc_id, year) p.N"
                                ┌─────────┴──────────┐
                           BM25 (rank_bm25)    Qwen3-Embedding-0.6B (GPU, fp16)
                                └─────────┬──────────┘
 question ──► LLM query planner (3 queries: keywords / paraphrase / hypothetical answer)
                                          │
                     retrieve.py: top-40 per list per query ──► RRF fusion ──► 60 candidates
                                          │
                     bge-reranker-v2-m3 cross-encoder ──► top-15 passages
                                          │
 4 similar train Qs (format examples) ──► gpt-oss-120b (OpenRouter), context-first prompt, JSON
                                          │
                     normalise value (1/0, tuples, units) ─► vote over n samples ─► retry if blank
                                          │
                               submission.csv  (+ score.txt on train)
""".strip("\n")

REPO_LAYOUT = r"""
wattbot/
├─ data/                 competition files (train_QA, test_Q, metadata, Score.py)   [git-ignored]
├─ corpus/               pdfs/, parsed/, index/ (chunks.jsonl, dense.npy), cache/llm.sqlite [git-ignored]
├─ src/wattbot/
│   ├─ parse.py          PDF -> pages (text + tables)
│   ├─ index.py          chunking + embeddings
│   ├─ retrieve.py       BM25 + dense + RRF + cross-encoder
│   ├─ llm.py            OpenRouter client, disk cache, cost tracking
│   ├─ pipeline.py       planner, prompts, normalisation, voting
│   ├─ run.py            CLI: run train/test, score, write submission
│   └─ eval_retrieval.py retrieval-only metrics (free)
├─ scripts/fetch_corpus.py
├─ runs/<experiment>/    config.json, predictions.csv, samples.jsonl, score.txt
├─ docs/                 these Word documents + their generators
└─ third_party/KohakuRAG 2025 winner's code (Apache-2.0), used as reference
""".strip("\n")

DESIGN_DECISIONS = [
    ("Own lean pipeline, KohakuRAG as reference",
     "Run KohakuRAG as-is; LangChain/LlamaIndex",
     "KohakuRAG targets the 2025 format and needs Jina-v4 (too big for 4 GB). A ~600-line pipeline "
     "is easy to adapt to 2026 rules (tuples, F1 citations) and to explain; we reuse its proven ideas."),
    ("PyMuPDF parsing + find_tables()",
     "pypdf; marker/Docling (deep-learning parsers)",
     "Fast, CPU-only, keeps tables (15% of questions). Heavy DL parsers strain 4 GB VRAM and time."),
    ("180-word chunks, 60 overlap, contextual header",
     "Fixed 512-token chunks; sentence-level tree (KohakuRAG)",
     "Small chunks give precise retrieval; overlap avoids cutting facts; the title/doc header "
     "disambiguates pronouns ('this model') — Anthropic 'contextual retrieval' idea, simplified."),
    ("Hybrid BM25 + dense with RRF",
     "Dense only; BM25 only; weighted score sum",
     "BM25 wins on numbers/acronyms, dense on paraphrases; RRF needs no score calibration. "
     "2025: +3..8 pts from BM25; 2026 text+table benchmark: hybrid+rerank best."),
    ("Qwen3-Embedding-0.6B",
     "bge-m3, Jina v3, OpenAI embeddings",
     "Best MTEB retrieval in its size class (2025), 1.2 GB fp16 fits the GPU, free."),
    ("bge-reranker-v2-m3 cross-encoder",
     "No reranker; LLM reranking",
     "Large gains in recent benchmarks; must be validated on our data (SciRet warns rerankers can "
     "hurt on science text) -> measured with eval_retrieval.py."),
    ("gpt-oss-120b via OpenRouter",
     "Local 3-4B model; Azure AI Foundry; frontier models",
     "Strong reasoning at ~$0.05-0.15 per M input tokens; local models too weak at numeric "
     "extraction; OpenRouter cheaper than Azure and spend-capped."),
    ("Context-first prompt, strict JSON, unit given",
     "Question-first prompt; free text",
     "Largest ablation gain in 2025 (+10..33 pts); JSON makes parsing robust; answer_unit fixes scale."),
    ("Dynamic few-shot format examples",
     "Static examples; none",
     "Shows the exact conventions (1/0, tuples, percent as 53) for the question type at hand."),
    ("Abstain only on majority, retry wider",
     "Abstain on any doubt",
     "2% of train is unanswerable; needless abstention was 2025's #1 error (27%)."),
    ("Disk cache for all LLM calls",
     "No cache",
     "Reproducibility (rules require it) and $0 re-runs while iterating on post-processing."),
]

CODE_WALKTHROUGH = [
    {"title": "scripts/fetch_corpus.py — polite one-time download",
     "purpose": "Reads metadata.csv and downloads each PDF once (3 s apart, skips cached files), "
                "rewriting arXiv /abs/ links to /pdf/ of the same version. Logs status per document.",
     "code": 'url = r["url"].replace("arxiv.org/abs/", "arxiv.org/pdf/")\n'
             'resp = requests.get(url, headers=HEADERS, timeout=60)\n'
             'if resp.ok and resp.content[:4] == b"%PDF":   # trust the bytes, not the header\n'
             '    dest.write_bytes(resp.content)'},
    {"title": "src/wattbot/parse.py — PDF to pages",
     "purpose": "For each page: text blocks in reading order (de-hyphenated), plus every table found "
                "by PyMuPDF converted to Markdown. Runs 4 processes in parallel (table detection "
                "costs ~1 s/page; the corpus has 2,290 pages).",
     "code": 'blocks = page.get_text("blocks", sort=True)\n'
             'text = "\\n\\n".join(clean(b[4]) for b in blocks if b[6] == 0)\n'
             'for tab in page.find_tables().tables:\n'
             '    md = table_to_md(tab)          # "| a | b |" rows'},
    {"title": "src/wattbot/index.py — chunks and embeddings",
     "purpose": "Builds a word stream per document with page tags, cuts 180-word windows every 120 "
                "words, adds table chunks, prefixes each with 'title (doc_id, year) p.N', and embeds "
                "header+text with Qwen3-Embedding in fp16 (normalised, saved as float16).",
     "code": 'for start in range(0, len(words) - OVERLAP, CHUNK_WORDS - OVERLAP):\n'
             '    win = words[start:start + CHUNK_WORDS]\n'
             '    chunks.append({"doc_id": ..., "page": win[0][1], "header": header, "text": ...})\n'
             'emb = model.encode(texts, normalize_embeddings=True)   # cosine = dot product'},
    {"title": "src/wattbot/retrieve.py — hybrid search + rerank",
     "purpose": "For every query: dense top-40 (dot product) and BM25 top-40; Reciprocal Rank Fusion "
                "over all lists; 60 candidates go to the cross-encoder which scores (question, passage) "
                "pairs; the top-15 become the context. A lock serialises GPU use across async tasks.",
     "code": 'for ranking in (dense_rank, bm_rank):\n'
             '    for r, cid in enumerate(ranking):\n'
             '        fused[cid] = fused.get(cid, 0) + 1 / (60 + r + 1)      # RRF\n'
             'scores = reranker.predict([(question, passage) for passage in candidates])'},
    {"title": "src/wattbot/llm.py — API client with cache",
     "purpose": "OpenAI SDK pointed at OpenRouter; JSON mode; reasoning effort; retries with "
                "exponential back-off; every response cached in SQLite under a hash of the request; "
                "cost read from the usage block.",
     "code": 'k = sha256(json.dumps(payload, sort_keys=True))\n'
             'if (row := db.execute("SELECT v FROM c WHERE k=?", (k,)).fetchone()): return row[0]\n'
             'resp = await client.chat.completions.create(..., extra_body={"reasoning": {"effort": "medium"}})'},
    {"title": "src/wattbot/pipeline.py — the answering logic",
     "purpose": "plan() asks for 3 search queries; answer() retrieves, builds the context-first prompt "
                "with 4 format examples, samples n answers, retries with a wider search if most "
                "abstain, normalises values and votes; to_row() formats the submission row.",
     "points": [
         ("normalize_value(): ", "'53%'→53, '~1,200 kWh'→1200, 'True'→1, lists→'(a,b)'."),
         ("vote(): ", "groups samples by value (4 significant digits), majority wins, keeps citations "
                      "used by at least half of the agreeing samples."),
         ("to_row(): ", "blanks every evidence field when abstaining (is_NA rule)."),
     ]},
    {"title": "src/wattbot/run.py — experiments and submissions",
     "purpose": "Runs a split with chosen settings, writes runs/<name>/ (config, predictions, raw "
                "samples), and on train calls the official Score.score() and saves its report.",
     "code": "python -m wattbot.run --split train --name e01 --limit 60\n"
             "python -m wattbot.run --split test  --name sub01 --n-samples 3"},
]

EXPERIMENT_NOTES: dict[str, str] = {
    "e00_smoke": "20 random questions: end-to-end check of planner -> hybrid retrieval -> "
                 "Cohere rerank -> gpt-oss-120b JSON answer -> Score.py.",
    "e01_base": "Baseline. 18 of 50 wrong values cite agl2025, the one PDF missing from the corpus "
                "(403). Other errors: '[]' answers, dropped scale words (5.4 million -> 5.4), "
                "verbose categorical answers.",
    "e02_fmt": "Prompt: unit overrides question wording, scale words, short categorical answers; "
               "code: finalize() repairs '[]' and dropped million/billion. +13 fixed / -13 broken "
               "-> single-sample noise is as large as the fix.",
    "e03_vote5": "Self-consistency: 5 samples of gpt-oss-120b, majority vote. +1.3 pts for 4.7x the "
                 "cost of one sample.",
    "e04_haiku55": "Generator swapped to Claude Haiku 5.5 (one sample): +4.2 pts over gpt-oss-120b "
                   "and cheaper than 5-vote gpt-oss -> generator strength > voting.",
    "e05_haiku_agl": "Haiku 5.5 + agl2025 added to the corpus (manual download; 46 pages, 168 chunks).",
    "e06a_prompt": "Prompt: copy stated numbers instead of recomputing, no rounding of computed values, "
                   "same-metric inputs for cross-source maths, yes/no -> 1/0, cite usually one doc. "
                   "+1.4 pts (holdout +3.6), 7 fixed / 3 broken.",
    "e06b_subq": "e06a + 2 extra passages per planner sub-query (multi-hop). CrossPaper up, Math "
                 "down, overall -0.3 -> within noise, not adopted.",
    "e07_figs": "e06a + 750 figure descriptions from a vision LLM (Haiku 5.5 on 918 rendered pages, "
                "$0.99) indexed as 'figure' chunks. Figure questions 0.900 -> 0.956; holdout 0.966.",
    "e08_dsv4": "Second model family, same context (planner pinned to Haiku): DeepSeek V4 Flash alone "
                "0.911 (Math 0.68, CrossPaper 0.67).",
    "e08_luna": "GPT-5.6 luna alone: 0.744 -> discarded.",
    "e09_comb": "Haiku + DeepSeek, disagreements settled by an evidence rule (quote found in cited doc "
                "+ value inside quote): 1 switch, +0.4 (noise). Oracle ceiling 0.952.",
    "e10_judge": "Same, disagreements settled by Claude Sonnet 5.5 as judge: 4 switches, 0 fixed / "
                 "2 broken -> -0.7. Not adopted.",
    "e11_fin": "e07 samples re-finalized ($0): computed values rounded to 3 significant figures "
               "(scalar golds use source precision, tolerance is only 0.1%), categorical answers "
               "snapped to the option offered in the question. +2 fixed / 0 broken: 0.944, holdout 0.979.",
    "e16_comb": "e09 rule on the final pipeline: e11_fin + DeepSeek re-finalized, evidence rule. "
                "1 switch (q102 fixed), holdout 0: 0.948 vs 0.944. Real but fires on 1 question -> no t05.",
    "e12_sonnet_esc": "Escalation: questions whose answer shows a calculation or cites 2+ docs (63) "
                      "re-answered by Claude Sonnet 5.5 on the same context. Merged: 0.948 (+1 fixed, "
                      "0 broken, noise) for $1.41 -> not adopted (test would cost ~$1.6).",
}
RETRIEVAL_RESULTS: list[tuple] = [  # (variant, hit@5, hit@10, hit@15, recall@15)
    ("BM25 (lexical)", "0.833", "0.883", "0.888", "0.863"),
    ("Dense (qwen3-embedding-8b)", "0.838", "0.871", "0.871", "0.845"),
    ("RRF fusion (BM25 + dense)", "0.879", "0.892", "0.904", "0.877"),
    ("RRF + qwen3-reranker-8b", "0.904", "0.917", "0.917", "0.898"),
    ("RRF + cohere rerank-5-pro", "0.904", "0.917", "0.917", "0.899"),
]
RETRIEVAL_RESULTS_TEXT = (
    "240 answerable train questions, raw question as the only query (no planner). hit@k = share "
    "of questions with at least one gold document among the top-k passages; recall@15 = mean "
    "share of gold documents found. Cost: $0.04 to embed the corpus, ~$1.4 for both reranker "
    "passes (qwen ~$1.15, cohere ~$0.29).")
FINDINGS: list[str] = [
    "Retrieval: BM25 alone is as good as an 8B dense embedder on this corpus (numbers, acronyms "
    "and model names are exact-match tokens) — confirms the 2025 write-ups and arXiv 2604.01733.",
    "Fusing BM25 + dense with RRF adds ~4.5 pts hit@5 for free; a cross-encoder reranker adds "
    "another ~2.5 pts hit@5 and saturates at hit@10 = 0.917 (the ceiling is now the 60 fused "
    "candidates, not the ranking).",
    "Measured noise: one sample per question flips ~13 answers between identical runs; 95% CI of a "
    "245-question score is +/-3 pts. Only paired comparisons on the same questions are reliable.",
    "Citations cannot be cleaned with string checks: extra (wrong) refs contain the answer value as "
    "often as correct ones (80% vs 86%), because related papers repeat the same headline numbers.",
    "Prompt rules derived from error analysis (copy stated figures, don't round computed ones, cite "
    "one doc by default) gave +1.4 train / +1.5 public LB.",
    "Figures: text extraction misses map legends and bar values; describing the rendered page "
    "with a vision model (caption + axes + legend count + values) fixed most Figure questions "
    "(0.90 -> 0.96) for under $1. Caption detection alone misses figures whose caption is inside "
    "the image, so pages dominated by an image or vector drawing are added.",
    "Model diversity did not pay here: a 2nd family (DeepSeek V4) is right alone on only 4 of 245 "
    "questions, while switching risks 12 that Haiku had right; neither an evidence rule nor a "
    "stronger judge (Sonnet 5.5) picked the right side reliably. Verification needs a better "
    "signal than the quotes the generators themselves provide.",
    "Error audit: every remaining wrong answer (16) had a gold document in its context, and no "
    "calculation error was arithmetic: the model picks a plausible but different input (e.g. a "
    "widely quoted energy per query instead of the measured one, Google's 1 L/kWh instead of Amazon's 0.18). These are choices "
    "between defensible sources, which neither a 2nd model, a judge nor a stronger model fixes.",
    "Any prompt change resamples every answer: the same 2 categorical answers (a longer "
    "phrase replacing a shorter one) flipped in both prompt tests. Judge a prompt rule on the questions it "
    "targets and treat other changes as noise; the remaining fixes (~0.003 each) are noise-sized.",
    "Haiku 5.5 is a confident generator: two temperature-0.7 resamples change only 3-6% of "
    "answers, and when both agree against the temperature-0 answer they are wrong more often than "
    "right (0 fixed / 2 broken). Voting cannot fix errors the model makes consistently.",
    "Free wins come from matching the scorer exactly: rounding computed values to source precision "
    "and returning the literal option of a multiple-choice question fixed 2 answers, broke none.",
    "Two very different rerankers (Qwen3 8B, Cohere Rerank 5 Pro) score identically -> pick the "
    "cheaper one (Cohere, ~4x cheaper). Contrary to the SciRet warning, reranking helped here.",
]

LITERATURE = [
    "KohakuRAG (WattBot 2025 winner, arXiv 2603.07612): context-first prompt, LLM query planner, "
    "retry on blank, blank-filtered ensemble voting.",
    "From BM25 to Corrective RAG (arXiv 2604.01733, 2026): on text+table documents, hybrid retrieval "
    "+ cross-encoder reranking was best; BM25 beat dense retrieval; HyDE/multi-query helped little "
    "on precise numerical questions.",
    "SciRet (arXiv 2608.03860, 2026): RRF is a simple robust fusion; a general-domain reranker can "
    "hurt precision on scientific text — validate rerankers on your own data.",
    "SciRerankBench (arXiv 2508.08742): benchmark of rerankers for scientific RAG.",
    "Anthropic 'Contextual Retrieval' (2024): adding document context to chunks before embedding "
    "and BM25 cut retrieval failures by ~49%, ~67% with reranking.",
    "Self-consistency (Wang et al., 2022): sample several reasoning paths, take the majority answer.",
    "Reciprocal Rank Fusion (Cormack, Clarke & Büttcher, SIGIR 2009).",
]

COSTS = [
    "OpenRouter: $15 credit, key capped at $30. gpt-oss-120b ≈ $0.03-0.15 /M input tokens.",
    "Typical question: ~6-8k prompt tokens (15 passages) + reasoning -> well under $0.001.",
    "Local GPU (GTX 1650 Ti, 4 GB): embeddings (1.2 GB) + reranker (1.1 GB) in fp16.",
    "Disk: PDFs ~320 MB, parsed+index < 300 MB, models ~3.5 GB, Python env ~5 GB.",
]

CHECKLIST = [
    "☐ Rotate the Kaggle API token (it appeared in a chat log).",
    "☐ Public GitHub repo with a tag per submitted pipeline; WRITEUP.md + submission card.",
    "☐ Select 3 final submissions before " + DEADLINE + ".",
]

REFERENCES = [
    "Competition: https://www.kaggle.com/competitions/WattBot2026",
    "KohakuRAG paper: https://arxiv.org/abs/2603.07612 — code: https://github.com/KohakuBlueleaf/KohakuRAG",
    "Text+table retrieval benchmark: https://arxiv.org/abs/2604.01733",
    "SciRet: https://arxiv.org/pdf/2608.03860",
    "SciRerankBench: https://arxiv.org/abs/2508.08742",
    "Qwen3-Embedding: https://huggingface.co/Qwen/Qwen3-Embedding-0.6B",
    "bge-reranker-v2-m3: https://huggingface.co/BAAI/bge-reranker-v2-m3",
    "OpenRouter gpt-oss-120b: https://openrouter.ai/openai/gpt-oss-120b",
]

# =========================================================================== learning guide
CRAM_ONE_PAGE = [
    "Problem: a language model alone hallucinates numbers and cannot cite sources. RAG "
    "(Retrieval-Augmented Generation) first RETRIEVES relevant passages from a document collection, "
    "then asks the model to answer ONLY from them, with citations.",
    "Our recipe: (1) turn PDFs into text and tables; (2) cut them into small overlapping chunks with a "
    "header naming their source; (3) index the chunks twice — keywords (BM25) and meaning (embeddings); "
    "(4) for each question, generate a few search queries, search both indexes, merge rankings (RRF), "
    "re-score the best 60 with a cross-encoder and keep 15; (5) give these to the LLM with strict "
    "formatting rules and examples; (6) clean and vote the answers; (7) score locally with the "
    "official metric before submitting.",
    "The craft is in the details: formats (1/0, tuples, units), when to abstain, which documents to "
    "cite, and measuring each change on the training set.",
]

CONCEPT_CARDS = [
    {"name": "Retrieval-Augmented Generation (RAG)",
     "what": "Retrieve evidence, then generate an answer conditioned on it.",
     "why": "Grounds answers in sources, enables citations, works on private/new documents without retraining.",
     "how": "retrieve.py finds 15 passages; pipeline.py puts them in the prompt before the question.",
     "trap": "Answer quality is capped by retrieval: if the right passage is not retrieved, no prompt can fix it."},
    {"name": "PDF parsing",
     "what": "Turning PDF pages into clean text (and tables) in reading order.",
     "why": "Garbage in, garbage out: broken words, lost tables or merged columns ruin retrieval.",
     "how": "PyMuPDF text blocks + find_tables() -> Markdown; hyphenation repaired.",
     "trap": "Values that only exist in figures are invisible to text parsing (needs vision/OCR)."},
    {"name": "Chunking",
     "what": "Splitting documents into passages small enough to retrieve precisely.",
     "why": "Embeddings of long texts blur; tiny chunks lose context. Overlap prevents splitting a fact.",
     "how": "180-word windows, 60-word overlap, tables as separate chunks.",
     "code": "chunk = header + text   # 'Title (doc_id, 2024) p.7' + 180 words",
     "trap": "A chunk saying 'our model uses 3 Wh' is useless without knowing which paper — add a header."},
    {"name": "BM25 (lexical search)",
     "what": "Classic keyword scoring: rare words that appear often in a passage score high.",
     "why": "Exact matches matter here: model names, acronyms (PUE, WUE), numbers.",
     "how": "rank_bm25.BM25Okapi over lower-cased tokens that keep numbers like 1.5 intact.",
     "trap": "Misses paraphrases ('electricity' vs 'power consumption')."},
    {"name": "Dense embeddings (semantic search)",
     "what": "A neural model maps text to a vector; similar meanings -> nearby vectors (cosine).",
     "why": "Finds passages that answer the question in different words.",
     "how": "Qwen3-Embedding-0.6B, fp16 on GPU; queries use its 'query' instruction prompt.",
     "trap": "Weak on exact numbers and rare names; normalise vectors so dot product = cosine."},
    {"name": "Hybrid search + Reciprocal Rank Fusion",
     "what": "Run both searches and merge ranked lists: score = Σ 1/(60 + rank).",
     "why": "Each method catches what the other misses; RRF needs no score calibration.",
     "how": "retrieve.py: top-40 from each list for every query, fused into 60 candidates.",
     "trap": "Adding raw scores from different systems is meaningless (different scales)."},
    {"name": "Cross-encoder reranking",
     "what": "A model reads question and passage together and outputs a relevance score.",
     "why": "Much more accurate than vector similarity, but too slow for the whole corpus -> 2 stages.",
     "how": "bge-reranker-v2-m3 scores the 60 candidates; top-15 kept.",
     "trap": "Validate on your data: general rerankers can hurt on specialised text."},
    {"name": "Query planning / multi-query / HyDE",
     "what": "The LLM rewrites the question into several searches, incl. a hypothetical answer sentence.",
     "why": "Improves recall for compound or oddly-phrased questions (2025: big gains).",
     "how": "plan() returns 3 queries: keywords, paraphrase, hypothetical sentence.",
     "trap": "Can add noise on precise numeric questions — keep the original question as query #1."},
    {"name": "Prompt design for extraction",
     "what": "Context first, then question, explicit format rules, strict JSON output.",
     "why": "Long-context models attend best to the end; JSON is machine-parseable.",
     "how": "ANSWER_PROMPT in pipeline.py; answer_unit passed explicitly.",
     "trap": "Unstated conventions (percent as 53 vs 0.53) silently cost points — write them down."},
    {"name": "Dynamic few-shot examples",
     "what": "Show the model solved examples similar to the current question.",
     "why": "Teaches output conventions better than rules alone.",
     "how": "4 nearest training questions (by embedding) with their answer_value and unit.",
     "trap": "When evaluating on train, exclude the question itself (leakage = fake high score)."},
    {"name": "Abstention",
     "what": "Answering 'is_blank' when the documents do not contain the answer.",
     "why": "2026 metric: a guess on an unanswerable question scores 0.",
     "how": "Abstain only if most samples abstain, after a retry with 2x more passages.",
     "trap": "Only 2% of questions are unanswerable: over-abstaining costs far more than it saves."},
    {"name": "Self-consistency voting",
     "what": "Sample several answers (temperature > 0) and keep the most frequent.",
     "why": "Reduces random reasoning slips; 2025: +1-2 pts with 5-9 samples.",
     "how": "vote() groups normalised values; citations kept if used by half the agreeing samples.",
     "trap": "Costs n times more; similar samples add little — diversity matters."},
    {"name": "Citation F1",
     "what": "Harmonic mean of precision (cited docs that are right) and recall (right docs cited).",
     "why": "20% of the score; gold lists contain every document stating the answer.",
     "how": "Prompt asks for ALL documents that state the answer; vote keeps consensus citations.",
     "trap": "Citing everything kills precision; citing one of four gives F1 = 0.4."},
    {"name": "Evaluation-driven development",
     "what": "Every change is measured with the official metric on labelled data before submitting.",
     "why": "Public leaderboards are small and noisy (2025: most teams dropped on private).",
     "how": "run.py scores train runs with Score.py; eval_retrieval.py measures retrieval for free.",
     "trap": "Tuning on the public leaderboard = overfitting 2 submissions/day of noise."},
]

CRAM_STEPS = [
    {"title": "Step 0 — Understand the metric before coding",
     "points": ["Read Score.py: weights 0.75 / 0.20 / 0.05, tolerance ±0.1%, tuple vs interval rules.",
                "Profile train: 20% True/False, 26 intervals, 7 tuples, 2% unanswerable."]},
    {"title": "Step 1 — Get the data legally and reproducibly",
     "points": ["One polite pass, cache, log failures; fix arXiv abs→pdf; manual download if blocked."]},
    {"title": "Step 2 — Parse and chunk",
     "points": ["Text blocks + tables; overlap; contextual headers; keep page numbers for debugging."]},
    {"title": "Step 3 — Index and measure retrieval first",
     "points": ["BM25 + dense; measure hit@k against gold ref_id — free and fast.",
                "Pick fusion/reranking settings from numbers, not intuition."]},
    {"title": "Step 4 — Generate with rules, examples and JSON",
     "points": ["Context first; unit given; few-shot formats; is_blank only if truly absent."]},
    {"title": "Step 5 — Post-process like the scorer",
     "points": ["Normalise 1/0, percent, tuples, thousands separators; blank all evidence when abstaining."]},
    {"title": "Step 6 — Iterate cheaply, submit carefully",
     "points": ["Cache every call; small subsets first; error analysis by evidence type; "
                "2 submissions/day max; choose finals by local score."]},
]

KEY_NUMBERS = [
    ("Corpus", "122 documents (114 papers, 8 reports), 2,290 pages"),
    ("Questions", "245 train (with answers), 317 test"),
    ("Score weights", "0.75 value / 0.20 citations / 0.05 abstention"),
    ("Numeric tolerance", "±0.1% relative"),
    ("Unanswerable share (train)", "2% (5 / 245)"),
    ("True/False share (train)", "20% (48 / 245)"),
    ("2025 winner (KohakuRAG)", "0.861 private leaderboard"),
    ("Biggest 2025 error", "needless abstention (27% of errors)"),
    ("GPU memory used", "≈2.3 GB of 4 GB (embedder + reranker, fp16)"),
]

METRIC_RULE_OF_THUMB = (
    "A correct value is worth 0.75 — almost four times the citations. So: never abstain lightly, get "
    "the format exactly right, then cite every document that states the answer and nothing else.")

SELF_TEST = [
    ("Why combine BM25 and embeddings instead of using only embeddings?",
     "BM25 matches exact tokens (numbers, acronyms, model names) that embeddings blur; embeddings "
     "match paraphrases BM25 misses. Fusing both gives higher recall."),
    ("What does RRF compute and why not add the raw scores?",
     "Σ 1/(k + rank) over lists. Raw BM25 and cosine scores live on different scales; ranks are comparable."),
    ("Why rerank only 60 candidates?",
     "A cross-encoder processes each (question, passage) pair separately — accurate but slow; "
     "15k chunks per question would take minutes."),
    ("Why put the context before the question?",
     "Models attend most to the end of the prompt; the 2025 winner measured +10 to +33 points."),
    ("A question asks 'what range...'. Gold is (1.5,4.0). You answer 3. Score on value?",
     "0 — tuples require every value. For an interval [lo,hi] gold, 3 would have scored if inside."),
    ("Why is over-abstaining dangerous in WattBot 2026?",
     "Only 2% of questions are unanswerable; each needless is_blank loses 0.75 + 0.20."),
    ("How do you avoid leakage when using train questions as few-shot examples on train?",
     "Exclude the question being answered (leave-one-out). To keep a hold-out independent, also exclude "
     "all its questions from the examples: this project did not (see the erratum in WRITEUP.md)."),
    ("Why cache LLM calls?",
     "Reproducibility (required for top teams), zero-cost re-runs, crash safety."),
    ("What is HyDE?",
     "Hypothetical Document Embeddings: embed a fake answer sentence to retrieve passages that look like answers."),
    ("Why measure retrieval separately from the full pipeline?",
     "It is free and fast, and it bounds what generation can achieve; it isolates which stage fails."),
]

GLOSSARY = [
    ("RAG", "Retrieval-Augmented Generation: retrieve evidence, then generate from it."),
    ("Chunk", "A passage of a document indexed as one retrieval unit."),
    ("Embedding", "Vector representation of text; similarity = cosine of vectors."),
    ("BM25", "Okapi BM25 keyword relevance function (TF-IDF family)."),
    ("RRF", "Reciprocal Rank Fusion: merge rankings by summing 1/(k+rank)."),
    ("Bi-encoder", "Encodes query and document separately (fast, used for first-stage search)."),
    ("Cross-encoder", "Encodes query+document together (slow, accurate, used to rerank)."),
    ("HyDE", "Search with a hypothetical answer instead of the question."),
    ("Few-shot", "Showing solved examples in the prompt."),
    ("Self-consistency", "Majority vote over several sampled answers."),
    ("hit@k", "Share of questions with ≥1 relevant item in the top k results."),
    ("F1", "2·P·R/(P+R): balance of precision and recall."),
    ("fp16", "16-bit floats: halves GPU memory with negligible accuracy loss for inference."),
    ("Abstention", "Declining to answer ('is_blank') when evidence is missing."),
]

COMMANDS = r"""
# environment (once)
uv venv --python 3.12 .venv
uv pip install torch --index-url https://download.pytorch.org/whl/cu126
uv pip install -e . sentence-transformers rank_bm25 openai python-dotenv pymupdf pandas
# data
kaggle competitions download WattBot2026 -p data
python scripts/fetch_corpus.py
# build
python -m wattbot.parse        # PDFs -> corpus/parsed
python -m wattbot.index        # chunks + embeddings
python -m wattbot.eval_retrieval
# experiment on train, then submit
python -m wattbot.run --split train --name e01 --limit 60
python -m wattbot.run --split test --name sub01
kaggle competitions submit WattBot2026 -f runs/sub01/submission.csv -m "sub01"
# documents
uv run --with python-docx docs/build_docs.py
""".strip("\n")
