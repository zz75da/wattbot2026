"""Per-question diff of two train runs: which questions flipped right<->wrong (value component)."""
import sys
import pandas as pd
sys.path.insert(0, "data")
import Score  # noqa: E402

g = pd.read_csv("data/train_QA.csv", encoding="utf-8-sig").set_index("id")


def bits(run):
    p = pd.read_csv(f"runs/{run}/predictions.csv").set_index("id")
    return {i: (bool(Score.row_bits(g.loc[i].to_dict(), p.loc[i].to_dict())["val"]), p.loc[i, "answer_value"])
            for i in g.index if i in p.index}


a, b = bits(sys.argv[1]), bits(sys.argv[2])
gain = [i for i in a if not a[i][0] and b[i][0]]
loss = [i for i in a if a[i][0] and not b[i][0]]
print(f"{sys.argv[1]} -> {sys.argv[2]}: +{len(gain)} fixed, -{len(loss)} broken")
for tag, ids in (("FIXED", gain), ("BROKEN", loss)):
    for i in ids:
        print(f"  {tag} {i}: gold={g.loc[i, 'answer_value']} | {a[i][1]} -> {b[i][1]} | {g.loc[i, 'question'][:90]}")
