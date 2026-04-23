"""LLM-powered syllabus refinement via OpenRouter.

The agent takes two inputs:
  1. the full syllabus text
  2. the linter's draft "concerns" summary (produced by lint.py)

and produces a refined, student-facing briefing. It drops false alarms
(things the linter flagged that are actually covered in the syllabus in a
form the regex missed), keeps real gaps, adds ambiguities the linter
cannot detect, and prioritizes.

Reads OPENROUTER_API_KEY from env. Model via OPENROUTER_MODEL
(default: anthropic/claude-sonnet-4.5).
"""
from __future__ import annotations
import os
import sys
from pathlib import Path

from openai import OpenAI

from extract import extract
from rules import run_rules
from lint import concerns_summary


SYSTEM_PROMPT = """You are helping an undergraduate student make sense of a
course syllabus. A simple rule-based linter has produced a draft list of
"concerns" by string-matching the syllabus. You will receive both the
syllabus text and the linter's draft.

Your job is to REFINE the draft into a short, practical briefing for the
student. Specifically:

1. **Drop false alarms.** If the linter flagged something that the syllabus
   actually does cover (in a way the regex missed), say so and remove it
   from the worry list.
2. **Keep real gaps.** If the linter flagged something that really is
   missing or inadequate, keep it and add one sentence of concrete advice
   (e.g. "email the instructor before week 2 to confirm").
3. **Add concerns the linter could not see.** Ambiguous wording,
   contradictions between sections, buried deadlines, undefined terms,
   workload signals. Quote the syllabus text when you do.
4. **Prioritize.** Put the things that will bite a student first (grading,
   deadlines, late policy, AI use) above the things that are merely
   annoying.

Output format:

## What is actually fine
- (one line each, things the linter worried about but the syllabus handles)

## Real things to watch for
- **Topic** — one or two sentences. Quote syllabus text if useful.

## Things the linter could not catch
- **Topic** — one or two sentences. Quote syllabus text.

## If you only remember three things
1. ...
2. ...
3. ...

Keep the whole response under 450 words. Do not invent facts that are not
in the syllabus."""


def _client() -> OpenAI:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY not set")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key)


def refine(syllabus_text: str, linter_draft: str, model: str | None = None) -> str:
    model = model or os.environ.get("OPENROUTER_MODEL", "anthropic/claude-sonnet-4.5")
    user_msg = (
        "=== SYLLABUS TEXT ===\n"
        f"{syllabus_text}\n\n"
        "=== LINTER DRAFT OF CONCERNS ===\n"
        f"{linter_draft}\n"
    )
    resp = _client().chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        max_tokens=1400,
        temperature=0.2,
    )
    return resp.choices[0].message.content or ""


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python agent.py <syllabus-file>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    text = extract(path)
    draft = concerns_summary(path, run_rules(text))
    print(f"# Refined briefing: {path.name}\n")
    print(refine(text, draft))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
