# Syllabus Reading Tool

A two-stage tool that reads a course syllabus and produces a short,
student-facing briefing of the things that matter.

Built as the artifact for COSI 106B HW5 (Spring 2026).

## What it does

1. **Linter** — a deterministic check against 12 rules (late policy,
   grading weights, AI policy, office hours, accommodations, etc.) that
   produces a draft list of "things a student might worry about."
2. **LLM agent** — reads both the syllabus text and the linter's draft,
   drops false alarms, keeps real gaps, and flags ambiguities the linter
   cannot see (contradictions, undefined terms, workload signals).

## Repo layout

```
syllabus_tool/
  extract.py    PDF / DOCX / MD -> plain text
  rules.py      the 12 lint rules (auditable spec)
  lint.py       CLI: lint one syllabus
  agent.py      CLI: agent refines the linter's draft
  run_all.py    batch pipeline on a whole folder of syllabi
syllabus/       input syllabi (your files go here)
outputs/        per-syllabus reports (generated)
```

## Install

Requires Python 3.10+.

```bash
python3 -m venv .venv
.venv/bin/pip install pypdf python-docx openai
```

## Set your OpenRouter key

The agent calls an LLM through OpenRouter. Get a key at
<https://openrouter.ai>, then export it in your shell:

```bash
export OPENROUTER_API_KEY=sk-or-...
```

Optional — pick a model (default is `anthropic/claude-sonnet-4.5`):

```bash
export OPENROUTER_MODEL=openai/gpt-4o-mini
```

## Usage

### Lint one syllabus

```bash
.venv/bin/python syllabus_tool/lint.py syllabus/MyClass.pdf
```

Prints a markdown report of potential gaps to stdout.

### Run the agent on one syllabus

```bash
.venv/bin/python syllabus_tool/agent.py syllabus/MyClass.pdf
```

Prints a refined, student-facing briefing to stdout.

### Run the full pipeline on a folder

```bash
.venv/bin/python syllabus_tool/run_all.py syllabus outputs
```

For each file in `syllabus/`, writes:

```
outputs/<syllabus-name>/
  concerns.md   # linter draft
  briefing.md   # agent's refined briefing
```

Add `--lint-only` to skip the agent (no API key needed):

```bash
.venv/bin/python syllabus_tool/run_all.py syllabus outputs --lint-only
```

## Supported input formats

`.pdf`, `.docx`, `.md`, `.txt`

## Notes

- The linter rules in `rules.py` are simple regex by design. They are meant
  to be auditable and, by extension, gameable — which is part of what the
  artifact is about.
- The agent is called once per syllabus. On seven syllabi this costs a few
  cents at current OpenRouter rates.
