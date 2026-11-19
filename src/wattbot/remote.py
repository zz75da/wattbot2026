"""Hosted embedding + reranking through OpenRouter (/embeddings and /rerank endpoints).

Why this exists: on this laptop the GTX 1650 Ti is pinned at 300 MHz by a thermal/power cap
(nvidia-smi: P8, sw_thermal_slowdown active), so local inference ran ~100x slower than normal
(10.8k chunks did not finish in 3 h). Hosted models are also *larger* than what fits in 4 GB:

  * embeddings: qwen/qwen3-embedding-8b  (4096-d, $0.01 / M tokens -> whole corpus ~ $0.04)
  * reranker:   qwen/qwen3-reranker-8b   (~$0.20 / M tokens -> ~ $0.004 per question)

Every call is cached in SQLite (corpus/cache/remote.sqlite), so re-runs are free and identical.
Synchronous on purpose: the retriever is called from worker threads.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
CACHE = ROOT / "corpus" / "cache" / "remote.sqlite"
API = "https://openrouter.ai/api/v1"

EMBED_MODEL = "qwen/qwen3-embedding-8b"
RERANK_MODEL = "cohere/rerank-5-pro"
# Qwen3-Embedding is instruction-aware: queries get a task instruction, documents get none.
QUERY_INSTRUCTION = ("Instruct: Given a question about the energy use, carbon emissions, water use or "
                     "other environmental impacts of AI, retrieve passages from scientific papers and "
                     "reports that contain the answer\nQuery: ")


class Remote:
    def __init__(self):
        self.http = httpx.Client(timeout=120, headers={
            "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(CACHE, check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS c (k TEXT PRIMARY KEY, v TEXT, cost REAL)")
        self.lock = threading.Lock()
        self.spent = 0.0

    # ---- plumbing ----------------------------------------------------------------------
    def _get(self, k):
        with self.lock:
            row = self.db.execute("SELECT v FROM c WHERE k=?", (k,)).fetchone()
        return json.loads(row[0]) if row else None

    def _put(self, k, v, cost):
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO c VALUES (?,?,?)", (k, json.dumps(v), cost))
            self.db.commit()
            self.spent += cost

    def _post(self, path, body):
        for attempt in range(6):
            try:
                r = self.http.post(f"{API}/{path}", json=body)
                if r.status_code == 200:
                    return r.json()
                err = f"{r.status_code} {r.text[:200]}"
            except httpx.HTTPError as e:
                err = repr(e)
            time.sleep(2 ** attempt)
        raise RuntimeError(f"OpenRouter {path} failed: {err}")

    @staticmethod
    def _key(*parts) -> str:
        return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()

    # ---- embeddings --------------------------------------------------------------------
    def _embed_batch(self, texts: list[str], model: str) -> list[list[float]]:
        j = self._post("embeddings", {"model": model, "input": texts})
        data = sorted(j["data"], key=lambda d: d["index"])
        cost = float((j.get("usage") or {}).get("cost", 0) or 0)
        for t, d in zip(texts, data):
            self._put(self._key("emb", model, t), d["embedding"], cost / len(texts))
        return [d["embedding"] for d in data]

    def embed(self, texts: list[str], *, query: bool = False, model: str = EMBED_MODEL,
              batch: int = 32, workers: int = 4, progress: bool = False) -> np.ndarray:
        texts = [(QUERY_INSTRUCTION + t) if query else t for t in texts]
        out: list = [self._get(self._key("emb", model, t)) for t in texts]
        todo = [i for i, v in enumerate(out) if v is None]
        batches = [todo[i:i + batch] for i in range(0, len(todo), batch)]

        def run(idx):
            for i, v in zip(idx, self._embed_batch([texts[i] for i in idx], model)):
                out[i] = v
            return len(idx)

        done = 0
        with ThreadPoolExecutor(workers) as ex:
            for n in ex.map(run, batches):
                done += n
                if progress and (done // batch) % 20 == 0:
                    print(f"  embedded {done}/{len(todo)}  (${self.spent:.3f})", flush=True)
        v = np.asarray(out, dtype=np.float32)
        return v / np.linalg.norm(v, axis=1, keepdims=True)

    # ---- reranking ---------------------------------------------------------------------
    def rerank(self, query: str, docs: list[str], *, model: str = RERANK_MODEL) -> np.ndarray:
        k = self._key("rr", model, query, docs)
        hit = self._get(k)
        if hit is not None:
            return np.asarray(hit, dtype=np.float32)
        j = self._post("rerank", {"model": model, "query": query, "documents": docs})
        scores = [0.0] * len(docs)
        for r in j["results"]:
            scores[r["index"]] = float(r["relevance_score"])
        self._put(k, scores, float((j.get("usage") or {}).get("cost", 0) or 0))
        return np.asarray(scores, dtype=np.float32)
