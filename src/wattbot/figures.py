"""Step 1b — figure descriptions with a vision LLM (WattBot 2025 lesson: +7 to +11 pts).

Text extraction cannot see chart bars, map legends or numbers drawn inside figures; ~7% of train
questions are Figure questions. Every page whose text has a figure caption ("Figure 3", "Fig. 2")
is rendered to an image and described by a vision model; each description becomes a "figure"
chunk in the index (see index.py), searchable by BM25 and embeddings like any other passage.

Output: corpus/figures/<doc_id>.json = [{"page", "label", "description"}]
Run: python -m wattbot.figures [--limit N] [--docs a,b]
Cost: ~768 pages x ~$0.0005 with Claude Haiku 5.5 (cached in the LLM cache).
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import re
from pathlib import Path

import pymupdf

from .llm import LLM, parse_json

ROOT = Path(__file__).resolve().parents[2]
PDF_DIR, PARSED, OUT = ROOT / "corpus" / "pdfs", ROOT / "corpus" / "parsed", ROOT / "corpus" / "figures"
CAPTION = re.compile(r"(?m)^\s*(Figure|Fig\.|FIGURE)\s*\d+")
MODEL = "anthropic/claude-haiku-5.5"

PROMPT = """This is page {page} of the document "{title}" ({doc_id}).
Describe every figure, chart, map or diagram on this page so that a search engine can answer \
questions about it WITHOUT seeing the image. For each figure give:
- its label and full caption (e.g. "Figure 3: ...");
- the chart type; axis titles, units and ranges;
- ALL legend entries / categories, and how many there are;
- every number you can read (bar labels, data points with approximate values, annotations), \
grouped by series, e.g. "Mixtral sparse bsz=1: total ~2.0 s (optimizer 0.4 s, ...)";
- one sentence with the main takeaway.
Use the exact wording printed in the figure. Ignore plain text paragraphs and text-only tables.
Return JSON: {{"figures": [{{"label": "Figure 3", "description": "..."}}]}} — an empty list if the \
page has no figure."""


def render(pdf: Path, page: int, width: int = 1400) -> str:
    with pymupdf.open(pdf) as doc:
        p = doc[page - 1]
        zoom = width / p.rect.width
        pix = p.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
        return base64.b64encode(pix.tobytes("jpeg", jpg_quality=80)).decode()


def visual_pages(pdf: Path) -> set[int]:
    """Pages dominated by a picture (>= 12% of the page) or a vector chart (>= 150 paths):
    catches figures whose caption is inside the image (e.g. maps in reports)."""
    out = set()
    with pymupdf.open(pdf) as doc:
        for p in doc:
            area = p.rect.width * p.rect.height
            img = max((pymupdf.Rect(i["bbox"]).get_area() / area for i in p.get_image_info()), default=0)
            if img >= 0.12 or len(p.get_drawings()) >= 150:
                out.add(p.number + 1)
    return out


def figure_pages(doc_ids: list[str] | None = None) -> list[tuple[dict, int]]:
    """Pages with a figure caption in the text OR visually dominated by a figure (918 pages)."""
    todo = []
    for f in sorted(PARSED.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if doc_ids and d["id"] not in doc_ids:
            continue
        vis = visual_pages(PDF_DIR / f"{d['id']}.pdf")
        for p in d["pages"]:
            if CAPTION.search(p["text"]) or p["page"] in vis:
                todo.append(({"id": d["id"], "title": d["title"]}, p["page"]))
    return todo


async def describe(llm: LLM, doc: dict, page: int) -> list[dict]:
    img = render(PDF_DIR / f"{doc['id']}.pdf", page)
    msg = [{"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img}"}},
        {"type": "text", "text": PROMPT.format(page=page, title=doc["title"], doc_id=doc["id"])}]}]
    try:
        raw = await llm.chat(msg, reasoning=None, max_tokens=2500, model=MODEL)
    except Exception as e:  # noqa: BLE001
        print("  failed", doc["id"], page, repr(e)[:120], flush=True)
        return []
    figs = parse_json(raw).get("figures") or []
    return [{"page": page, "label": str(f.get("label", "")), "description": str(f.get("description", ""))}
            for f in figs if isinstance(f, dict) and str(f.get("description", "")).strip()]


async def main(limit: int = 0, docs: list[str] | None = None) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    todo = figure_pages(docs)[: limit or None]
    llm = LLM(MODEL, max_concurrent=8)
    print(f"{len(todo)} figure pages", flush=True)
    results = await asyncio.gather(*[describe(llm, d, p) for d, p in todo])
    by_doc: dict[str, list] = {}
    for (d, _), figs in zip(todo, results):
        by_doc.setdefault(d["id"], []).extend(figs)
    for doc_id, figs in by_doc.items():
        (OUT / f"{doc_id}.json").write_text(json.dumps(figs, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(v) for v in by_doc.values())
    print(f"{n} figure descriptions for {len(by_doc)} docs; LLM calls={llm.calls}, spent=${llm.spent:.3f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--docs", default="")
    a = ap.parse_args()
    asyncio.run(main(a.limit, [x for x in a.docs.split(",") if x] or None))
