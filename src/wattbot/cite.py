"""Citation layer (ref_id = 20% of the score, scored by F1 against exhaustive gold sets).

Error analysis of e05: 52 extra cited docs vs 22 missing -> the generator over-cites related
papers. Here citations are treated as their own prediction: a doc is kept only when its text
actually supports the answer, checked deterministically against the parsed corpus:
  * quote check  — the model's verbatim supporting quote is found in the doc (word 6-gram overlap,
                   robust to PDF hyphenation/spacing),
  * value check  — the answer value (number in any common print form, or the categorical phrase)
                   occurs in the doc.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARSED = ROOT / "corpus" / "parsed"
_W = re.compile(r"[a-z0-9]+(?:\.[0-9]+)?")


def _words(text: str) -> list[str]:
    return _W.findall(text.lower().replace(",", ""))


@lru_cache(maxsize=None)
def doc_text(doc_id: str) -> str:
    f = PARSED / f"{doc_id}.json"
    if not f.exists():
        return ""
    d = json.loads(f.read_text(encoding="utf-8"))
    return "\n".join(p["text"] + "\n" + "\n".join(p["tables"]) for p in d["pages"])


@lru_cache(maxsize=None)
def _shingles(doc_id: str, n: int = 6) -> frozenset:
    w = _words(doc_text(doc_id))
    return frozenset(tuple(w[i:i + n]) for i in range(len(w) - n + 1))


@lru_cache(maxsize=None)
def _wordset(doc_id: str) -> frozenset:
    return frozenset(_words(doc_text(doc_id)))


def quote_score(doc_id: str, quote: str, n: int = 6) -> float:
    """Share of the quote's word 6-grams found in the doc (1.0 = verbatim)."""
    w = _words(quote or "")
    if len(w) < n:
        return float(bool(w) and all(x in _wordset(doc_id) for x in w))
    grams = [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]
    sh = _shingles(doc_id, n)
    return sum(g in sh for g in grams) / len(grams)


def _num_forms(x: float) -> set[str]:
    forms = {f"{x:g}", f"{x:.1f}", f"{x:.2f}", f"{x:.3f}"}
    if x.is_integer():
        forms.add(str(int(x)))
    for scale in (1e3, 1e6, 1e9):          # "5.4 million" printed instead of 5400000
        if abs(x) >= scale and (x / scale) == round(x / scale, 3):
            forms.add(f"{x / scale:g}")
    if 0 < abs(x) < 1:                      # 0.53 printed as 53%
        forms.add(f"{x * 100:g}")
    return {f.rstrip("0").rstrip(".") if "." in f else f for f in forms}


def value_in_doc(doc_id: str, value: str) -> bool:
    v = str(value).strip()
    if not v or v == "is_blank":
        return False
    parts = [p.strip() for p in v.strip("()[]").split(",")] if v[0] in "([" else [v]
    ws = _wordset(doc_id)
    for p in parts:
        try:
            x = float(p)
            if not (_num_forms(x) & ws):
                return False
        except ValueError:
            toks = _words(p)
            if toks and not all(t in ws for t in toks):
                return False
    return True


def filter_refs(refs: list[str], quote: str, value: str, min_quote: float = 0.5) -> list[str]:
    """Keep refs whose text holds the quote or the value; never return an empty list
    (fall back to the best quote match, then to the original list)."""
    if not refs:
        return refs
    qs = {r: quote_score(r, quote) for r in refs}
    keep = [r for r in refs if qs[r] >= min_quote or value_in_doc(r, value)]
    if keep:
        return keep
    best = max(refs, key=lambda r: qs[r])
    return [best] if qs[best] > 0 else refs
