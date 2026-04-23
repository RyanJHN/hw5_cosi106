"""Deterministic lint rules for a syllabus.

Each rule has a `concern` message phrased from the student's perspective --
what they should worry about if the rule fails. The linter's job is to
produce a draft list of concerns. The agent's job is to refine that draft
against the actual syllabus text.
"""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Callable


@dataclass
class RuleResult:
    rule_id: str
    description: str
    passed: bool
    detail: str
    concern: str  # what the student should worry about if this failed


Rule = tuple[str, str, str, Callable[[str], tuple[bool, str]]]


def _has_any(text: str, patterns: list[str]) -> tuple[bool, str]:
    low = text.lower()
    hits = [p for p in patterns if re.search(p, low)]
    return (bool(hits), f"matched: {hits}" if hits else "no match found")


def _check_email(text: str) -> tuple[bool, str]:
    m = re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    return (bool(m), f"found {len(m)} email(s): {m[:3]}" if m else "no email found")


def _check_grade_weights(text: str) -> tuple[bool, str]:
    pcts = [int(m) for m in re.findall(r"(\d{1,3})\s*%", text)]
    if not pcts:
        return (False, "no percentages found")
    total = sum(p for p in pcts if 1 <= p <= 100)
    return (
        100 in pcts or _sum_to_100(pcts),
        f"percentages seen: {pcts[:20]} (raw sum={total})",
    )


def _sum_to_100(nums: list[int]) -> bool:
    nums = [n for n in nums if 1 <= n <= 100]
    reachable = {0}
    for n in nums:
        reachable |= {r + n for r in reachable if r + n <= 100}
        if 100 in reachable:
            return True
    return False


RULES: list[Rule] = [
    (
        "contact_email",
        "Instructor contact email present",
        "You may not know how to reach the instructor outside class.",
        _check_email,
    ),
    (
        "office_hours",
        "Office hours mentioned",
        "You may not know when or how to get one-on-one help.",
        lambda t: _has_any(t, [r"office hours?", r"student hours?"]),
    ),
    (
        "grade_weights_sum",
        "Grading weights visibly sum to 100%",
        "You may not be able to compute your own grade, or the weights may not add up.",
        _check_grade_weights,
    ),
    (
        "late_policy",
        "Late / extension policy present",
        "You won't know what happens if you submit an assignment late.",
        lambda t: _has_any(t, [r"late (work|submission|policy|assignment)", r"extension", r"past the deadline"]),
    ),
    (
        "attendance_policy",
        "Attendance policy present",
        "You won't know whether missing class affects your grade.",
        lambda t: _has_any(t, [r"attendance", r"absences?"]),
    ),
    (
        "academic_integrity",
        "Academic integrity / honor code statement present",
        "Expectations around collaboration and plagiarism may be unclear.",
        lambda t: _has_any(t, [r"academic integrity", r"academic honesty", r"plagiaris", r"honor code"]),
    ),
    (
        "ai_policy",
        "AI / generative tool policy present",
        "You won't know whether (or how) you can use ChatGPT / Copilot / Claude on coursework.",
        lambda t: _has_any(t, [r"\bai\b", r"chatgpt", r"generative", r"large language model", r"\bllm\b", r"copilot"]),
    ),
    (
        "accommodations",
        "Disability / accommodations statement present",
        "You may not know how to request accommodations through SAS.",
        lambda t: _has_any(t, [r"accommodation", r"disabilit", r"student accessibility"]),
    ),
    (
        "required_materials",
        "Required textbook / materials listed",
        "You may not know what to buy or borrow before the course starts.",
        lambda t: _has_any(t, [r"textbook", r"required reading", r"required material", r"required text"]),
    ),
    (
        "schedule",
        "Weekly schedule or course calendar present",
        "You won't be able to plan around due dates and exam dates.",
        lambda t: _has_any(t, [r"week \d", r"schedule", r"course calendar", r"tentative schedule"]),
    ),
    (
        "mental_health",
        "Mental health / wellness resources mentioned",
        "You may not know the course acknowledges or points to BCC / wellness resources.",
        lambda t: _has_any(t, [r"mental health", r"counseling", r"wellness", r"bcc\b"]),
    ),
    (
        "learning_objectives",
        "Learning objectives / outcomes stated",
        "You may not know what you're supposed to be able to do by the end of the course.",
        lambda t: _has_any(t, [r"learning objectives?", r"learning outcomes?", r"course objectives?"]),
    ),
]


def run_rules(text: str) -> list[RuleResult]:
    out = []
    for rid, desc, concern, check in RULES:
        passed, detail = check(text)
        out.append(RuleResult(rid, desc, passed, detail, concern))
    return out
