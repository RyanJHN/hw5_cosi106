"""Two-stage pipeline: linter drafts concerns, agent refines them.

Writes one folder per syllabus under <output-folder>/<syllabus-stem>/:
  concerns.md  -- linter's draft of what a student might worry about
  briefing.md  -- agent's refined student-facing briefing
"""
from __future__ import annotations
import os
import re
import sys
from pathlib import Path

from extract import extract
from rules import run_rules
from lint import concerns_summary
from agent import refine


SUPPORTED = {".pdf", ".docx", ".md", ".txt"}


def _slug(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"\s+", "_", stem.strip())
    stem = re.sub(r"[^\w.\-]", "", stem)
    return stem or "syllabus"


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: python run_all.py <syllabus-folder> <output-folder>", file=sys.stderr)
        return 2
    src = Path(argv[1])
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)

    if not os.environ.get("OPENROUTER_API_KEY"):
        print(
            "ERROR: OPENROUTER_API_KEY is not set in this shell.\n"
            "  Run: export OPENROUTER_API_KEY=sk-or-...\n"
            "  Then re-run this script. (Linter-only mode: pass --lint-only to skip the agent.)",
            file=sys.stderr,
        )
        if "--lint-only" not in argv:
            return 1

    files = sorted([p for p in src.iterdir() if p.suffix.lower() in SUPPORTED])
    agent_failures = 0

    for f in files:
        print(f"-- {f.name}", file=sys.stderr)
        per = out / _slug(f.name)
        per.mkdir(parents=True, exist_ok=True)

        try:
            text = extract(f)
        except Exception as e:
            (per / "error.md").write_text(f"# {f.name}\n\nextract failed: {e}\n")
            continue

        draft = concerns_summary(f, run_rules(text))
        (per / "concerns.md").write_text(draft)

        if "--lint-only" in argv:
            print(f"   wrote {per}/concerns.md (lint-only)", file=sys.stderr)
            continue

        try:
            refined = refine(text, draft)
            (per / "briefing.md").write_text(f"# Refined briefing: {f.name}\n\n{refined}")
            print(f"   wrote {per}/concerns.md and briefing.md", file=sys.stderr)
        except Exception as e:
            agent_failures += 1
            (per / "briefing.md").write_text(f"# Refined briefing: {f.name}\n\nagent failed: {e}\n")
            print(f"   AGENT FAILED on {f.name}: {e}", file=sys.stderr)

    if agent_failures:
        print(
            f"\n{agent_failures} agent call(s) failed. Fix the error above and re-run.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
