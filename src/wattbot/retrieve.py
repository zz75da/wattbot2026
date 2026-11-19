"""Step 3 — hybrid retrieval + cross-encoder reranking.

  queries ──► BM25 top-K  ┐
          └─► dense top-K ┴─► Reciprocal Rank Fusion ──► top-N candidates ──► cross-encoder rerank ──► top-k

* BM25 catches exact tokens (model names, acronyms, numbers); dense catches paraphrases.
* RRF (Cormack et al., 2009) fuses ranked lists without calibrating their scores: score = Σ 1/(60+rank).
* The cross-encoder reads (question, passage) jointly — much more accurate than either
  first-stage retriever, but too slow to run on all ~15k chunks, hence the two stages.
"""
from __future__ import annotations

import json
import threading
from functools import cached_property
from pathlib import Path

import numpy as np

from .index import EMBED_MODEL, INDEX, bm25_tokens

RERANK_MODEL = "BAAI/bge-reranker-v2-m3"   # local fallback; hosted default: remote.RERANK_MODEL
RRF_K = 60
GPU_LOCK = threading.RLock()   # one GPU, several async questions in flight -> serialise GPU calls


class Retriever:
    def __init__(self, index_dir: Path = INDEX, rerank_backend: str = "remote",
                 rerank_model: str = "cohere/rerank-5-pro"):
        self.chunks = [json.loads(l) for l in (index_dir / "chunks.jsonl").open(encoding="utf-8")]
        self.dense = np.load(index_dir / "dense.npy").astype(np.float32)
        meta = index_dir / "dense_meta.json"
        self.embed_backend = json.loads(meta.read_text())["backend"] if meta.exists() else "local"
        self.rerank_backend = rerank_backend      # "remote" | "local" | "none"
        self.rerank_model = rerank_model          # hosted model when backend == "remote"
        from rank_bm25 import BM25Okapi
        self.bm25 = BM25Okapi([bm25_tokens(c["header"] + " " + c["text"]) for c in self.chunks])

    @cached_property
    def remote(self):
        from .remote import Remote
        return Remote()

    # lazily load the GPU models (so BM25-only experiments don't pay for them)
    @cached_property
    def embedder(self):
        import torch
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer(EMBED_MODEL, device="cuda", model_kwargs={"torch_dtype": torch.float16})
        m.max_seq_length = 512
        return m

    @cached_property
    def reranker(self):
        import torch
        from sentence_transformers import CrossEncoder
        return CrossEncoder(RERANK_MODEL, device="cuda", max_length=512,
                            model_kwargs={"torch_dtype": torch.float16})

    def embed_queries(self, queries: list[str]) -> np.ndarray:
        # Qwen3-Embedding is instruction-tuned: queries get the "query" prompt, documents none.
        if self.embed_backend == "remote":
            return self.remote.embed(queries, query=True)
        with GPU_LOCK:
            return self.embedder.encode(queries, prompt_name="query", normalize_embeddings=True,
                                        convert_to_numpy=True).astype(np.float32)

    def candidates(self, queries: list[str], per_list: int = 40, n_out: int = 60) -> list[int]:
        fused: dict[int, float] = {}
        qv = self.embed_queries(queries)
        for q, v in zip(queries, qv):
            dense_rank = np.argsort(-(self.dense @ v))[:per_list]
            bm = self.bm25.get_scores(bm25_tokens(q))
            bm_rank = np.argsort(-bm)[:per_list]
            for ranking in (dense_rank, bm_rank):
                for r, cid in enumerate(ranking):
                    fused[int(cid)] = fused.get(int(cid), 0.0) + 1.0 / (RRF_K + r + 1)
        return [cid for cid, _ in sorted(fused.items(), key=lambda x: -x[1])[:n_out]]

    def rerank(self, question: str, cids: list[int], top_k: int) -> list[tuple[int, float]]:
        if self.rerank_backend == "none":       # keep fusion order
            return [(c, 1.0 / (i + 1)) for i, c in enumerate(cids[:top_k])]
        docs = [f"{self.chunks[c]['header']}\n{self.chunks[c]['text']}" for c in cids]
        if self.rerank_backend == "remote":
            scores = self.remote.rerank(question, docs, model=self.rerank_model)
        else:
            with GPU_LOCK:
                scores = self.reranker.predict([(question, d) for d in docs], batch_size=16,
                                               show_progress_bar=False)
        order = np.argsort(-scores)[:top_k]
        return [(cids[i], float(scores[i])) for i in order]

    def search(self, question: str, queries: list[str], top_k: int = 12,
               n_candidates: int = 60, subq_k: int = 0) -> list[tuple[int, float]]:
        """Rerank the fused candidates against the question; with subq_k > 0 also rerank them
        against each planner sub-query and add its top subq_k passages (multi-hop questions:
        the passage holding the 2nd input of a calculation scores low against the whole question)."""
        qs = [question] + [q for q in queries if q.strip() and q.strip() != question.strip()]
        cands = self.candidates(qs, n_out=n_candidates)
        hits = self.rerank(question, cands, top_k)
        if subq_k:
            seen = {c for c, _ in hits}
            for q in qs[1:]:
                added = 0
                for c, s in self.rerank(q, cands, len(cands)):   # one (cached) call per sub-query
                    if added == subq_k:
                        break
                    if c not in seen:
                        hits.append((c, s))
                        seen.add(c)
                        added += 1
        return hits
