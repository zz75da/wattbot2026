"""Step 2 — chunk parsed pages and build the two indexes (lexical BM25 + dense embeddings).

Chunking: sliding window of ~CHUNK_WORDS words with OVERLAP words, inside each document, in
page order; each chunk remembers its start page. Tables become their own chunks.
Every chunk gets a *contextual header* "title (doc_id, year) p.N" prepended before
embedding/BM25, so a passage like "it uses 3 Wh" stays attached to the paper it came from.

Outputs (corpus/index/): chunks.jsonl, dense.npy (float16, L2-normalised), dense_meta.json
Run: .venv/Scripts/python -m wattbot.index            (hosted qwen3-embedding-8b, default)
     .venv/Scripts/python -m wattbot.index --local    (local Qwen3-Embedding-0.6B on the GPU)
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PARSED = ROOT / "corpus" / "parsed"
INDEX = ROOT / "corpus" / "index"
FIGURES = ROOT / "corpus" / "figures"

CHUNK_WORDS = 180
OVERLAP = 60
TABLE_MAX_WORDS = 450
EMBED_MODEL = "Qwen/Qwen3-Embedding-0.6B"   # local fallback; hosted default is in remote.py

_TOKEN = re.compile(r"[a-z0-9]+(?:[.,][0-9]+)*")


def bm25_tokens(text: str) -> list[str]:
    """Lower-case alnum tokens; keeps numbers like 1.5 or 11,390 intact (numbers matter here)."""
    return _TOKEN.findall(text.lower())


def make_chunks() -> list[dict]:
    chunks: list[dict] = []
    for f in sorted(PARSED.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        header = f"{doc['title']} ({doc['id']}, {doc['year']})"
        # word stream with page tags
        words: list[tuple[str, int]] = []
        for p in doc["pages"]:
            words += [(w, p["page"]) for w in p["text"].split()]
            for t_i, md in enumerate(p["tables"]):
                tw = md.split()[:TABLE_MAX_WORDS]
                chunks.append({
                    "doc_id": doc["id"], "page": p["page"], "kind": "table",
                    "header": f"{header} p.{p['page']} [table {t_i + 1}]",
                    "text": " ".join(tw),
                })
        # figure descriptions written by a vision LLM (figures.py), one chunk per figure
        fig_file = FIGURES / f"{doc['id']}.json"
        if fig_file.exists():
            for fig in json.loads(fig_file.read_text(encoding="utf-8")):
                chunks.append({
                    "doc_id": doc["id"], "page": fig["page"], "kind": "figure",
                    "header": f"{header} p.{fig['page']} [{fig['label']} — figure, described from the image]",
                    "text": " ".join(fig["description"].split()[:TABLE_MAX_WORDS]),
                })
        step = CHUNK_WORDS - OVERLAP
        for start in range(0, max(1, len(words) - OVERLAP), step):
            win = words[start:start + CHUNK_WORDS]
            if not win:
                break
            chunks.append({
                "doc_id": doc["id"], "page": win[0][1], "kind": "text",
                "header": f"{header} p.{win[0][1]}",
                "text": " ".join(w for w, _ in win),
            })
    for i, c in enumerate(chunks):
        c["cid"] = i
    return chunks


def embed_texts(texts: list[str], batch_size: int = 16) -> np.ndarray:
    import torch
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(EMBED_MODEL, device="cuda",
                                model_kwargs={"torch_dtype": torch.float16})
    model.max_seq_length = 512
    emb = model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                       show_progress_bar=True, convert_to_numpy=True)
    return emb.astype(np.float16)


def main(local: bool = False) -> None:
    INDEX.mkdir(parents=True, exist_ok=True)
    chunks = make_chunks()
    with (INDEX / "chunks.jsonl").open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"{len(chunks)} chunks ({sum(c['kind'] == 'table' for c in chunks)} tables, "
          f"{sum(c['kind'] == 'figure' for c in chunks)} figures)")
    texts = [f"{c['header']}\n{c['text']}" for c in chunks]
    if local:
        emb, backend, model = embed_texts(texts), "local", EMBED_MODEL
    else:
        from .remote import EMBED_MODEL as REMOTE_MODEL, Remote
        rm = Remote()
        emb = rm.embed(texts, progress=True).astype(np.float16)
        backend, model = "remote", REMOTE_MODEL
        print(f"embedding cost: ${rm.spent:.4f}")
    np.save(INDEX / "dense.npy", emb)
    (INDEX / "dense_meta.json").write_text(json.dumps({"backend": backend, "model": model,
                                                       "shape": list(emb.shape)}))
    print("dense:", emb.shape, backend, model)


if __name__ == "__main__":
    import sys
    main(local="--local" in sys.argv)
