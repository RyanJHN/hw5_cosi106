"""CLI: lint a syllabus and print a 'what you might worry about' summary.

Output is designed as a draft for the agent to refine, not a final report.
"""
from __future__ import annotations
import sys
from pathlib import Path

from extract import extract
from rules import run_rules, RuleResult


def concerns_summary(path: Path, results: list[RuleResult]) -> str:
    failed = [r for r in results if not r.passed]
    passed = [r for r in results if r.passed]

    lines = [f"# Concerns about: {path.name}", ""]
    if not failed:
        lines.append("No structural gaps detected by the checklist.")
    else:
        lines.append(
            f"The checklist found **{len(failed)} potential gap(s)** a student "
            "might worry about:"
        )
        lines.append("")
        for r in failed:
            lines.append(f"- **{r.description}** — _{r.concern}_")
            lines.append(f"    - checklist detail: {r.detail}")
    lines.append("")
    lines.append("Checklist items satisfied on a text match (may still be ambiguous):")
    for r in passed:
        lines.append(f"- {r.description}")
    lines.append("")
    lines.append(
        "_This is a first-pass draft produced by string matching. Some gaps "
        "may be false alarms; some items marked 'satisfied' may still be "
        "ambiguous in practice. The agent refines this against the syllabus text._"
    )
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python lint.py <syllabus-file>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    text = extract(path)
    results = run_rules(text)
    print(concerns_summary(path, results))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
