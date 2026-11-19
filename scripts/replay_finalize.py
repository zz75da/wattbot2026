"""Re-apply the CURRENT finalize() to a finished run's saved samples -> new run, at $0.
Lets deterministic post-processing changes be measured on train and applied to an already
generated test submission without new LLM calls (single-sample runs only).
Usage: python scripts/replay_finalize.py SRC_RUN NEW_RUN [--split test]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wattbot.pipeline import BLANK, finalize  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--split", default="train")
a = ap.parse_args()

fname = "predictions.csv" if a.split == "train" else "submission.csv"
qs = pd.read_csv(ROOT / "data" / ("train_QA.csv" if a.split == "train" else "test_Q.csv"),
                 encoding="utf-8-sig").set_index("id")
df = pd.read_csv(ROOT / "runs" / a.src / fname)
samples = {}
for line in (ROOT / "runs" / a.src / "samples.jsonl").open(encoding="utf-8"):
    r = json.loads(line)
    samples[r["id"]] = r["samples"]
changed = []
for i, row in df.iterrows():
    ss = samples.get(row["id"]) or []
    if len(ss) != 1 or str(row["answer_value"]) == BLANK:
        continue
    q = qs.loc[row["id"]]
    new = finalize(ss[0], q["question"], q["answer_unit"])
    old = str(row["answer_value"])
    if new != old and new != BLANK:
        df.at[i, "answer_value"] = new
        changed.append((row["id"], old, new))
out = ROOT / "runs" / a.dst
out.mkdir(exist_ok=True)
df.to_csv(out / fname, index=False)
(out / "samples.jsonl").write_text((ROOT / "runs" / a.src / "samples.jsonl").read_text(encoding="utf-8"),
                                   encoding="utf-8")
(out / "config.json").write_text(json.dumps({"replay_of": a.src, "changed": changed}, indent=1))
for c in changed:
    print(*c)
print(f"{len(changed)} values changed")
