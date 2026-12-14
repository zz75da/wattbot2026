"""Build the two WattBot Word documents.

  1. WattBot2026_Project_Document.docx  — technical record: project, decisions, code, results
  2. WattBot2026_Learning_Guide.docx    — cram-style pedagogic summary to learn from the project

Run:  uv run -q --python 3.12 --with python-docx docs/build_docs.py
Facts live in docs/project_data.py; experiment results are read from runs/*/score.txt.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import project_data as P  # noqa: E402
from docgen import Doc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


# ----------------------------------------------------------------------------- results
def load_runs() -> list[dict]:
    """Collect every train run that produced a score (runs/<name>/score.txt + config.json)."""
    out = []
    for d in sorted((ROOT / "runs").glob("*/")):
        st, cf = d / "score.txt", d / "config.json"
        if not st.exists():
            continue
        txt = st.read_text(encoding="utf-8")
        m = re.search(r"SCORE ([0-9.]+)", txt)
        n = re.search(r"(\d+) questions in (\d+)s, LLM calls=(\d+), spent=\$([0-9.]+)", txt)
        cfg = json.loads(cf.read_text()) if cf.exists() else {}
        comp = {k: re.search(rf"{k}\S*\s*[:=]\s*([0-9.]+)", txt) for k in ("answer_value", "ref_id", "is_NA")}
        out.append({
            "name": d.name, "score": float(m.group(1)) if m else None,
            "n": int(n.group(1)) if n else 0, "cost": float(n.group(4)) if n else 0.0,
            "secs": int(n.group(2)) if n else 0, "cfg": cfg,
            "note": P.EXPERIMENT_NOTES.get(d.name, ""),
        })
    return out


def run_rows(runs):
    rows = []
    for r in runs:
        c = r["cfg"]
        rows.append((r["name"], f"{r['n']}", c.get("model", "").split("/")[-1],
                     f"k={c.get('top_k', '')}, n={c.get('n_samples', '')}, ex={c.get('n_examples', '')}",
                     f"{r['score']:.3f}" if r["score"] is not None else "-",
                     f"${r['cost']:.2f}", r["note"]))
    return rows


def best_run(runs):
    full = [r for r in runs if r["score"] is not None and r["n"] >= 200]
    pool = full or [r for r in runs if r["score"] is not None]
    return max(pool, key=lambda r: r["score"]) if pool else None


# ============================================================================ DOCUMENT 1
def project_document(runs):
    d = Doc(footer="WattBot 2026 — Project Document")
    d.title("WattBot 2026", "Project document — RAG system for AI energy & emissions Q&A")
    best = best_run(runs)
    d.kv([
        ("Competition", "Kaggle — WattBot 2026 (ML+X, UW–Madison)"),
        ("URL", "https://www.kaggle.com/competitions/WattBot2026"),
        ("Kaggle user", "zzda75"),
        ("Deadline", P.DEADLINE),
        ("Repository", r"C:\Users\zobir\myProjects\wattbot"),
        ("Best local score", f"{best['score']:.3f} on {best['n']} train questions ({best['name']})"
         if best else "not measured yet"),
        ("Last updated", P.LAST_UPDATED),
    ])
    d.h1("Contents")
    d.toc()
    d.page_break()

    # 1 ------------------------------------------------------------------------------
    d.h1("1. Executive summary")
    for para in P.SUMMARY:
        d.p(para)

    # 2 ------------------------------------------------------------------------------
    d.h1("2. The competition")
    d.p("Goal: answer 317 test questions about the environmental footprint of AI using only a fixed "
        "corpus of 122 papers and reports. Each answer has a value (number, range, list, category or "
        "1/0), the supporting document ids, a verbatim supporting quote and an explanation — or the "
        "explicit abstention token 'is_blank' when the corpus cannot support an answer.")
    d.h2("Scoring (WattBot Score 2026)")
    d.table(["Component", "Weight", "Rule"], P.METRIC_ROWS, (3.2, 1.8, 12.0))
    d.h2("Answer-value formats found in train_QA.csv")
    d.table(["Format", "Example", "How it is scored"], P.FORMAT_ROWS, (4.0, 4.0, 9.0))
    d.h2("Rules that shape the solution")
    d.bullets(P.RULES)

    # 3 ------------------------------------------------------------------------------
    d.h1("3. Step log")
    d.table(["Date", "Step", "What was done", "Outcome"], P.STEP_LOG, (2.0, 3.2, 6.0, 5.8), font=8.5)

    # 4 ------------------------------------------------------------------------------
    d.h1("4. Architecture")
    d.p("The system is a classic two-stage RAG pipeline (retrieve, then generate) with the "
        "refinements that won WattBot 2025 and that current literature supports:")
    d.code(P.ARCHITECTURE_DIAGRAM, font=7.5)
    d.h2("Repository layout")
    d.code(P.REPO_LAYOUT, font=7.5)

    # 5 ------------------------------------------------------------------------------
    d.h1("5. Design decisions")
    d.table(["Decision", "Alternatives considered", "Why this choice / evidence"],
            P.DESIGN_DECISIONS, (4.0, 4.5, 8.5), font=8.5)
    d.h2("Decision log")
    d.table(["Date", "Decision", "Rationale"], P.DECISIONS, (2.0, 5.0, 10.0), font=8.5)

    # 6 ------------------------------------------------------------------------------
    d.h1("6. Code walkthrough")
    for mod in P.CODE_WALKTHROUGH:
        d.h2(mod["title"])
        d.p(mod["purpose"])
        if mod.get("points"):
            d.bullets(mod["points"])
        if mod.get("code"):
            d.code(mod["code"])

    # 7 ------------------------------------------------------------------------------
    d.h1("7. Experiments")
    d.p("Every experiment is a command `python -m wattbot.run --split train --name <id> ...`; its "
        "configuration, predictions, per-sample model outputs and official score report are saved "
        "in runs/<id>/. LLM calls are cached, so re-running costs nothing. Scores below come from "
        "the official Score.py on train_QA.csv (few-shot examples exclude the question itself).")
    if runs:
        d.table(["Run", "Qs", "Model", "Settings", "Score", "Cost", "Notes"], run_rows(runs),
                (2.2, 1.0, 2.3, 3.0, 1.4, 1.3, 5.8), font=8)
    else:
        d.p("No experiment yet.", italic=True)
    if P.RETRIEVAL_RESULTS:
        d.h2("Retrieval-only evaluation (no LLM, free)")
        d.p(P.RETRIEVAL_RESULTS_TEXT)
        d.table(["Variant", "hit@5", "hit@10", "hit@15", "recall@15"], P.RETRIEVAL_RESULTS,
                (4.0, 3.0, 3.0, 3.0, 4.0))
    if P.FINDINGS:
        d.h2("Findings")
        d.bullets(P.FINDINGS)

    # 8 ------------------------------------------------------------------------------
    d.h1("8. Submissions")
    d.table(["Date", "Run", "Public LB", "Selected", "Notes"], P.SUBMISSIONS, (2.2, 2.5, 2.3, 2.0, 8.0),
            empty_rows=max(0, 3 - len(P.SUBMISSIONS)))

    # 9 ------------------------------------------------------------------------------
    d.h1("9. Lessons from WattBot 2025 and the literature")
    d.table(["Topic", "What was shown", "How we apply it"], P.LESSONS, (3.0, 8.0, 6.0), font=8.5)
    d.h2("Recent research consulted")
    d.bullets(P.LITERATURE)

    # 10 -----------------------------------------------------------------------------
    d.h1("10. Costs and resources")
    d.bullets(P.COSTS)

    # 11 -----------------------------------------------------------------------------
    d.h1("11. Next steps and final checklist")
    d.table(["When", "Work"], P.NEXT_STEPS, (3.0, 14.0))
    shot = DOCS / "local" / "img" / "official_ranking.png"   # local only, not in git
    if shot.exists():
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.shared import Cm, Pt
        d.d.add_picture(str(shot), width=Cm(15))
        d.d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap = d.d.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run("The host's official announcement of the final ranking (zzda75 = this project).")
        r.italic = True
        r.font.size = Pt(9)
    d.bullets(P.CHECKLIST)

    d.h1("12. References")
    d.bullets(P.REFERENCES)
    d.save(DOCS / "WattBot2026_Project_Document.docx")


# ============================================================================ DOCUMENT 2
def learning_guide(runs):
    d = Doc(accent=(0x6B, 0x2C, 0x91), footer="WattBot 2026 — Learning Guide (cram sheet)")
    d.title("RAG in one project", "Cram-style learning guide built from the WattBot 2026 competition")
    d.callout("How to use this guide.",
              "Each section = one idea: what it is, why it matters, how it is done in our code, and "
              "the trap to avoid. Read the 1-page summary, then the concept cards, then test yourself "
              "with the questions at the end (answers included).", fill="EFE6F7")
    d.h1("Contents")
    d.toc()
    d.page_break()

    d.h1("1. The whole project on one page")
    for para in P.CRAM_ONE_PAGE:
        d.p(para)
    d.code(P.ARCHITECTURE_DIAGRAM, font=7.5)

    d.h1("2. Concept cards")
    for c in P.CONCEPT_CARDS:
        d.h2(c["name"])
        d.p(c["what"], bold_lead="What: ")
        d.p(c["why"], bold_lead="Why: ")
        d.p(c["how"], bold_lead="In our code: ")
        if c.get("code"):
            d.code(c["code"])
        d.callout("Trap:", c["trap"])

    d.h1("3. The pipeline step by step")
    for s in P.CRAM_STEPS:
        d.h2(s["title"])
        d.bullets(s["points"])

    d.h1("4. Numbers worth remembering")
    d.table(["Fact", "Value"], P.KEY_NUMBERS + _run_numbers(runs), (11.0, 6.0))

    d.h1("5. Metric cheat-sheet")
    d.table(["Component", "Weight", "Rule"], P.METRIC_ROWS, (3.2, 1.8, 12.0))
    d.table(["Format", "Example", "How it is scored"], P.FORMAT_ROWS, (4.0, 4.0, 9.0))
    d.callout("Rule of thumb:", P.METRIC_RULE_OF_THUMB)

    d.h1("6. What we learned (experiments)")
    d.bullets(P.FINDINGS or ["(filled in as experiments run)"])

    d.h1("7. Self-test")
    for i, (q, a) in enumerate(P.SELF_TEST, 1):
        d.p(q, bold_lead=f"Q{i}. ")
        d.p(a, italic=True)

    d.h1("8. Glossary")
    d.table(["Term", "Meaning"], P.GLOSSARY, (4.0, 13.0))

    d.h1("9. Command cheat-sheet")
    d.code(P.COMMANDS)
    d.save(DOCS / "WattBot2026_Learning_Guide.docx")


def _run_numbers(runs):
    best = best_run(runs)
    if not best:
        return []
    return [("Our best local train score so far", f"{best['score']:.3f} ({best['name']})"),
            ("Cost of that run", f"${best['cost']:.2f} for {best['n']} questions")]


if __name__ == "__main__":
    runs = load_runs()
    project_document(runs)
    learning_guide(runs)
