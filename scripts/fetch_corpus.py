"""Fetch each corpus document listed in data/metadata.csv ONCE and cache it.

Competition rule: fetch each document once, cache it, no bulk crawling.
-> sequential, 3 s delay between requests, skips files already cached.

Run: uv run --python 3.12 --with pandas --with requests scripts/fetch_corpus.py
"""
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "corpus" / "pdfs"
LOG = ROOT / "corpus" / "fetch_log.csv"
DELAY_S = 3.0
HEADERS = {"User-Agent": "Mozilla/5.0 (research corpus fetch; single pass)"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = pd.read_csv(ROOT / "data" / "metadata.csv", encoding="utf-8-sig")
    rows = []
    for i, r in meta.iterrows():
        dest = OUT / f"{r['id']}.pdf"
        if dest.exists() and dest.stat().st_size > 0:
            rows.append((r["id"], r["url"], "cached", dest.stat().st_size, ""))
            continue
        status, size, note = "error", 0, ""
        # metadata sometimes points at the arXiv abstract page; fetch the same pinned version's PDF
        url = r["url"].replace("arxiv.org/abs/", "arxiv.org/pdf/")
        try:
            resp = requests.get(url, headers=HEADERS, timeout=60, allow_redirects=True)
            ctype = resp.headers.get("Content-Type", "")
            if resp.ok and (resp.content[:4] == b"%PDF"):
                dest.write_bytes(resp.content)
                status, size = "ok", len(resp.content)
            else:
                note = f"HTTP {resp.status_code}, {ctype}"
                if resp.ok:  # keep non-PDF payloads for manual inspection
                    (OUT / f"{r['id']}.notpdf").write_bytes(resp.content)
        except Exception as e:  # noqa: BLE001
            note = repr(e)[:200]
        rows.append((r["id"], r["url"], status, size, note))
        print(f"[{i + 1}/{len(meta)}] {r['id']}: {status} {size // 1024} KB {note}", flush=True)
        time.sleep(DELAY_S)
    pd.DataFrame(rows, columns=["id", "url", "status", "bytes", "note"]).to_csv(LOG, index=False)
    log = pd.DataFrame(rows, columns=["id", "url", "status", "bytes", "note"])
    print(log.status.value_counts().to_string())
    print(f"Total size: {log.bytes.sum() / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
