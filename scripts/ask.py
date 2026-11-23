"""Interactive WattBot: ask your own questions with the t04 pipeline settings.

Usage:  python scripts/ask.py                       (interactive; empty line or 'q' quits)
        python scripts/ask.py "question" [unit]     (one question)
Optional unit after ' | ', e.g.  How much water ... per kWh? | liters per kWh
Without a unit the model picks the source's unit; use 'is_blank' for a word/phrase answer.
Costs ~$0.001-0.002 per question (cached: repeating a question is free).
"""
from __future__ import annotations

import asyncio
import sys
import textwrap
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wattbot.pipeline import Config, WattBot  # noqa: E402

DEFAULT_UNIT = "the unit used by the source (state it in the explanation)"
T04 = Config(model="anthropic/claude-haiku-5.5", n_samples=1, temperature=0.0, top_k=15,
             n_examples=4, rerank="remote", rerank_model="cohere/rerank-5-pro")


def show(a, spent: float) -> None:
    w = lambda s: textwrap.fill(str(s), 100, initial_indent="  ", subsequent_indent="  ")
    unit = "" if a.unit == DEFAULT_UNIT else f"   unit: {a.unit}"
    print(f"\nANSWER: {a.answer}\n  value: {a.value}{unit}")
    print(f"  sources: {', '.join(a.refs) if a.refs else '(none: not answerable from the corpus)'}")
    if a.quote and a.quote != "is_blank":
        print("QUOTE:\n" + w(a.quote))
    print("WHY:\n" + w(a.explanation))
    print(f"  (cost so far ${spent:.4f})\n")


async def main() -> None:
    train = pd.read_csv(ROOT / "data/train_QA.csv", encoding="utf-8-sig")
    meta = pd.read_csv(ROOT / "data/metadata.csv", encoding="utf-8-sig")
    print("Loading index ...", flush=True)
    bot = WattBot(T04, train, meta)

    async def ask(line: str) -> None:
        q, _, unit = line.partition("|")
        a = await bot.answer("chat", q.strip(), unit.strip() or DEFAULT_UNIT)
        show(a, bot.llm.spent + bot.ret.remote.spent)

    if len(sys.argv) > 1:
        await ask(sys.argv[1] + (" | " + sys.argv[2] if len(sys.argv) > 2 else ""))
        return
    print("Ask about AI's energy, carbon and water footprint (122 papers). Empty line quits.")
    while True:
        try:
            line = input("? ").strip()
        except EOFError:
            break
        if line.lower() in ("", "q", "quit", "exit"):
            break
        try:
            await ask(line)
        except Exception as e:  # noqa: BLE001
            print(f"  error: {e!r}\n")


if __name__ == "__main__":
    asyncio.run(main())
