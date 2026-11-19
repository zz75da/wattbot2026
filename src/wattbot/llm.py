"""OpenRouter chat client with an on-disk cache and cost tracking.

* OpenAI-compatible API -> the `openai` SDK with base_url = OpenRouter.
* Every call is cached in SQLite keyed by a hash of (model, messages, params, sample_id):
  re-running an experiment costs $0, and a crash never loses paid work.
* `sample_id` lets us ask for several *independent* samples of the same prompt
  (self-consistency voting) while keeping each one cacheable.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncOpenAI

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
CACHE = ROOT / "corpus" / "cache" / "llm.sqlite"


class LLM:
    def __init__(self, model: str = "openai/gpt-oss-120b", max_concurrent: int = 8):
        self.model = model
        self.client = AsyncOpenAI(base_url="https://openrouter.ai/api/v1",
                                  api_key=os.environ["OPENROUTER_API_KEY"], timeout=180)
        self.sem = asyncio.Semaphore(max_concurrent)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(CACHE)
        self.db.execute("CREATE TABLE IF NOT EXISTS c (k TEXT PRIMARY KEY, v TEXT, cost REAL)")
        self.spent = 0.0      # $ spent in this process (cache hits are free)
        self.calls = 0

    def _key(self, payload: dict) -> str:
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()

    async def chat(self, messages: list[dict], *, temperature: float = 0.0, max_tokens: int = 4000,
                   reasoning: str | None = "medium", sample_id: int = 0, json_mode: bool = True,
                   model: str | None = None) -> str:
        model = model or self.model
        payload = {"model": model, "messages": messages, "t": temperature, "mt": max_tokens,
                   "r": reasoning, "s": sample_id, "j": json_mode}
        k = self._key(payload)
        row = self.db.execute("SELECT v FROM c WHERE k=?", (k,)).fetchone()
        if row:
            return row[0]
        extra: dict = {"usage": {"include": True}}
        if reasoning:
            extra["reasoning"] = {"effort": reasoning}
        kwargs = dict(model=model, messages=messages, temperature=temperature,
                      max_tokens=max_tokens, extra_body=extra)
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        async with self.sem:
            for attempt in range(8):
                try:
                    resp = await self.client.chat.completions.create(**kwargs)
                    text = resp.choices[0].message.content or ""
                    break
                except Exception as e:  # noqa: BLE001  (rate limits, transient 5xx)
                    if attempt == 7:
                        raise
                    # per-minute rate limits (429) need a pause of tens of seconds, not 1-2 s
                    await asyncio.sleep(15 * (attempt + 1) if "429" in str(e) else 2 ** attempt + 1)
                    if "response_format" in str(e):
                        kwargs.pop("response_format", None)
        cost = float(getattr(resp.usage, "cost", 0) or (resp.usage.model_extra or {}).get("cost", 0) or 0)
        self.spent += cost
        self.calls += 1
        if text.strip():
            self.db.execute("INSERT OR REPLACE INTO c VALUES (?,?,?)", (k, text, cost))
            self.db.commit()
        return text


def parse_json(text: str) -> dict:
    """Tolerant JSON extraction (models sometimes wrap JSON in prose or code fences)."""
    try:
        return json.loads(text)
    except Exception:  # noqa: BLE001
        pass
    try:
        s, e = text.index("{"), text.rindex("}") + 1
        return json.loads(text[s:e])
    except Exception:  # noqa: BLE001
        return {}
