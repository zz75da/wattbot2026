"""Evaluation hygiene: frozen hold-out split, per-type breakdown, bootstrap CIs, paired run diff.

Why: with 245 questions, one LLM sample per question flips ~13 answers between identical runs,
i.e. +-1 pt of pure noise. Decisions must therefore be made on
  * a frozen HOLD-OUT (60 questions, stratified). It was not fully independent: hold-out questions
    served as few-shot examples and 2 of them were in the audit behind the e11 rules, so its score
    is probably optimistic (see "Erratum: use of the hold-out" in WRITEUP.md),
  * paired bootstrap confidence intervals (same questions, two runs),
  * per-evidence-type scores, so a gain on tables is not hidden by a loss on figures.

Per-question score (official weights): 0.75 * value + 0.20 * citation F1 + 0.05 * NA.

Run:
  python -m wattbot.evaluate e05_haiku_agl                 # report one run
  python -m wattbot.evaluate e06_x --base e05_haiku_agl    # paired comparison
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA, RUNS = ROOT / "data", ROOT / "runs"
HOLDOUT = RUNS / "holdout_ids.txt"
TYPES = ["Quote", "Table", "Figure", "Math", "CrossPaper", "Reconcile", "is_NA"]
N_HOLDOUT, SEED, N_BOOT = 60, 2026, 5000

sys.path.insert(0, str(DATA))
import Score  # noqa: E402  official metric


def gold() -> pd.DataFrame:
    return pd.read_csv(DATA / "train_QA.csv", encoding="utf-8-sig").set_index("id")


def holdout_ids() -> list[str]:
    """Frozen, stratified 60-question hold-out (created once, then read from disk)."""
    if HOLDOUT.exists():
        return HOLDOUT.read_text().split()
    g = gold()
    flags = g[["is_NA", "Figure", "Table", "Math", "CrossPaper"]].fillna(0).astype(int)
    stratum = flags.astype(str).agg("".join, axis=1) + g["Cohort"].astype(str)
    rng = np.random.default_rng(SEED)
    order = rng.permutation(len(g))
    # sort by stratum then random -> systematic sample every k-th item = proportional strata
    keys = sorted(range(len(g)), key=lambda i: (stratum.iloc[i], order[i]))
    step = len(g) / N_HOLDOUT
    ids = sorted(g.index[keys[int(j * step)]] for j in range(N_HOLDOUT))
    HOLDOUT.parent.mkdir(exist_ok=True)
    HOLDOUT.write_text("\n".join(ids) + "\n")
    return ids


def row_scores(run: str) -> pd.DataFrame:
    g = gold()
    p = pd.read_csv(RUNS / run / "predictions.csv").set_index("id")
    rows = []
    for qid in g.index:
        if qid not in p.index:
            continue
        sol, sub = g.loc[qid].to_dict(), p.loc[qid].to_dict()
        b = Score.row_bits(sol, sub)
        val, na = float(bool(b["val"])), float(bool(b["na"]))
        ref = float(Score.ref_prf(sol["ref_id"], sub["ref_id"])[2])   # headline uses F1
        rows.append({"id": qid, "val": val, "ref": ref, "na": na,
                     "score": 0.75 * val + 0.20 * ref + 0.05 * na,
                     "err": error_type(sol, sub, bool(b["val"]))})
    df = pd.DataFrame(rows).set_index("id")
    ho = set(holdout_ids())
    df["split"] = ["holdout" if i in ho else "dev" for i in df.index]
    return df.join(g[[t for t in TYPES if t in g.columns]].fillna(0).astype(int))


def error_type(sol: dict, sub: dict, val_ok: bool) -> str:
    """Coarse, automatic error category (value component only)."""
    if val_ok:
        return "ok"
    gb, pb = Score.is_blank(sol["answer_value"]), Score.is_blank(sub["answer_value"])
    if gb:
        return "answered_unanswerable"
    if pb:
        return "needless_blank"
    gl, pl = Score.parse_listish(sol["answer_value"]), Score.parse_listish(sub["answer_value"])
    if Score.listish_kind(sol["answer_value"]) == "list" and pl is None:
        return "list_expected"
    try:
        gv = float(sol["answer_value"]) if gl is None else None
        pv = float(sub["answer_value"])
        if gv:
            r = pv / gv
            if any(abs(r - s) / s < 2e-3 for s in (1e3, 1e6, 1e9, 1e-3, 1e-6, 1e-9, 100, 0.01)):
                return "scale_or_unit"
            if abs(r - 1) < 0.05:
                return "rounding"
        return "wrong_number"
    except (TypeError, ValueError):
        return "wrong_text"


def boot_ci(x: np.ndarray, n: int = N_BOOT, seed: int = 0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    m = x[rng.integers(0, len(x), (n, len(x)))].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def report(run: str, base: str | None = None) -> str:
    df = row_scores(run)
    out = [f"# Report: {run}" + (f"  (vs {base})" if base else ""), ""]
    out.append("| subset | n | score | 95% CI | value | ref F1 |")
    out.append("|---|---|---|---|---|---|")
    for name, sub in (("all", df), ("dev", df[df.split == "dev"]), ("holdout", df[df.split == "holdout"])):
        lo, hi = boot_ci(sub.score.to_numpy())
        out.append(f"| {name} | {len(sub)} | {sub.score.mean():.3f} | [{lo:.3f}, {hi:.3f}] | "
                   f"{sub.val.mean():.3f} | {sub.ref.mean():.3f} |")
    out += ["", "| evidence type | n | score | value | wrong |", "|---|---|---|---|---|"]
    for t in [t for t in TYPES if t in df.columns]:
        s = df[df[t] == 1]
        out.append(f"| {t} | {len(s)} | {s.score.mean():.3f} | {s.val.mean():.3f} | {int((s.val == 0).sum())} |")
    out += ["", "Error categories (value component): " + ", ".join(
        f"{k}={v}" for k, v in df.err.value_counts().items() if k != "ok")]
    if base:
        b = row_scores(base).reindex(df.index)
        d = (df.score - b.score).to_numpy()
        lo, hi = boot_ci(d)
        ho = (df.split == "holdout").to_numpy()
        hlo, hhi = boot_ci(d[ho])
        fixed = int(((b.val == 0) & (df.val == 1)).sum())
        broken = int(((b.val == 1) & (df.val == 0)).sum())
        out += ["", f"Paired diff vs {base}: all {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]; "
                    f"holdout {d[ho].mean():+.4f} [{hlo:+.4f}, {hhi:+.4f}]; "
                    f"value +{fixed} fixed / -{broken} broken"]
        out.append("Verdict: " + ("significant gain" if lo > 0 else "significant loss" if hi < 0
                                  else "within noise"))
    text = "\n".join(out)
    (RUNS / run / "report.md").write_text(text + "\n", encoding="utf-8")
    return text


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--base")
    a = ap.parse_args()
    print(report(a.run, a.base))
