"""Step 1 — PDF -> page records (text + tables as Markdown).

Output: corpus/parsed/<doc_id>.json  =  {"id", "title", "pages": [{"page", "text", "tables": [md, ...]}]}

Why PyMuPDF: fast (2,290 pages in ~1-2 min on CPU), keeps reading order per text block,
and `page.find_tables()` recovers table structure, which ~15% of train questions need.
Run: .venv/Scripts/python -m wattbot.parse
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd
import pymupdf

ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = ROOT / "corpus" / "pdfs"
OUT_DIR = ROOT / "corpus" / "parsed"


def clean(text: str) -> str:
    text = text.replace("­", "")                 # soft hyphens
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)      # de-hyphenate line breaks
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def table_to_md(tab) -> str | None:
    try:
        rows = tab.extract()
    except Exception:  # noqa: BLE001
        return None
    rows = [[(c or "").replace("\n", " ").strip() for c in r] for r in rows if r]
    rows = [r for r in rows if any(r)]
    if len(rows) < 2 or max(len(r) for r in rows) < 2:
        return None
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    md = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width]
    md += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(md)


def parse_pdf(path: Path) -> list[dict]:
    pages = []
    with pymupdf.open(path) as doc:
        for pno, page in enumerate(doc, start=1):
            blocks = page.get_text("blocks", sort=True)
            text = "\n\n".join(clean(b[4]) for b in blocks if b[6] == 0 and b[4].strip())
            tables = []
            try:
                for tab in page.find_tables().tables:
                    md = table_to_md(tab)
                    if md:
                        tables.append(md)
            except Exception:  # noqa: BLE001
                pass
            pages.append({"page": pno, "text": text, "tables": tables})
    return pages


def main(force: bool = False, workers: int = 4) -> None:
    """Parse all PDFs in parallel (table detection is CPU-heavy: ~1 s/page)."""
    from concurrent.futures import ProcessPoolExecutor
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    todo = [p for p in sorted(PDF_DIR.glob("*.pdf"))
            if force or not (OUT_DIR / f"{p.stem}.json").exists()]
    with ProcessPoolExecutor(workers) as ex:
        for msg in ex.map(parse_one, todo):
            print(msg, flush=True)


def parse_one(pdf: Path) -> str:
    meta = pd.read_csv(ROOT / "data" / "metadata.csv", encoding="utf-8-sig").set_index("id")
    out = OUT_DIR / f"{pdf.stem}.json"
    if True:
        pages = parse_pdf(pdf)
        rec = {
            "id": pdf.stem,
            "title": str(meta.loc[pdf.stem, "title"]) if pdf.stem in meta.index else pdf.stem,
            "year": str(meta.loc[pdf.stem, "year"]) if pdf.stem in meta.index else "",
            "pages": pages,
        }
        out.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
        n_tab = sum(len(p["tables"]) for p in pages)
        return f"{pdf.stem}: {len(pages)} pages, {n_tab} tables"


if __name__ == "__main__":
    main(force="--force" in sys.argv)
