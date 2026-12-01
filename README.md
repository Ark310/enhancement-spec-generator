# Enhancement Spec Generator

A Claude Code plugin that turns a messy brain dump (ticket text, client emails, meeting notes) into a formal, fully populated enhancement specification `.docx`.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![python-docx](https://img.shields.io/badge/python--docx-1.x-2B579A)
![pytest](https://img.shields.io/badge/tests-37%20passing-0A9EDC?logo=pytest&logoColor=white)
![Claude Code Plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Built with Claude Code](https://img.shields.io/badge/Built%20with-Claude%20Code-D97757)

<!-- showcase:banner:start -->
> 🧭 Part of **Abdul Raqeeb Khatri's portfolio**: [📂 Hub](https://github.com/Ark310/portfolio) · [🌐 Site](https://portfolio.khatris.ca) · [💼 Experience](https://github.com/Ark310/experience)
<!-- showcase:banner:end -->

## Overview

In a software-services team, every client enhancement request needs a written specification before it can be estimated and scheduled. Writing those specs by hand meant copying fields from a request form into a Word template, rewriting rough notes into consistent prose, and chasing down the fields that were left blank. The result varied a lot from author to author.

This plugin adds a `/spec` slash command to Claude Code. It runs a strict, five-phase interview, refuses to move on while any section is blank or vague, and then hands a validated JSON state to a small Python engine that fills the organisation's Word template, table by table and heading by heading.

The split is deliberate: **Claude handles the conversation and the prose, Python handles the document.** The `.docx` output is deterministic and tested, and the LLM never edits the Word file directly.

<!-- showcase:why-impact:start -->
## 💡 Why I Built It

Every client enhancement request needed a written spec before it could be estimated. Writing them by hand meant copying fields into a Word template and chasing blanks, and the quality varied from author to author.

## 📈 Impact

- A strict five-phase interview refuses to move on while any section is blank or vague, so every spec comes out complete.
- Claude handles the conversation and prose while tested Python fills the organisation's Word template deterministically, so the file format is never left to the LLM.
- Designed, built, calibrated against real tickets and released as v1.0.0 in about two working days.

`37 tests` · `v1.0.0 in ~2 days`
<!-- showcase:why-impact:end -->

## Features

- **Five-phase interview**: brain dump, auto-mapping, strict section-by-section confirmation, final review, generation.
- **No-blanks validator**: `validate_spec.py` rejects empty fields, too-short narratives and vague placeholders (`TBD`, `?`, `see ticket`, `ask client`) before any document is written.
- **Template-preserving engine**: `fill_spec.py` opens a clone of the template and rewrites only the sections it owns. Styles, numbering and the SOP boilerplate are left intact.
- **Stubbed reviewer-only sections**: signoff, hours of effort, threats and scheduling are filled with explicit `{To be completed by ...}` placeholders, so they are never auto-generated.
- **House-style prose**: a style reference (declarative, one topic per paragraph, no marketing language) is loaded into context before Claude writes any narrative.
- **Screenshot support**: screenshots are appended under a `Screenshots / Mockups` heading only when they point to real files on disk.
- **Clear exit codes**: `1` validation failed, `2` output exists (use `--force`), `3` template missing. SKILL.md tells Claude how to recover from each one.
- **Plugin packaging**: `plugin.json` plus a `.claude-plugin/` marketplace manifest, so a team installs it once and gets updates on sync.

## Tech Stack

- **Runtime:** Claude Code plugin (skill defined in `SKILL.md`)
- **Document engine:** Python 3.10+, [python-docx](https://python-docx.readthedocs.io/) with raw OOXML for list numbering
- **Testing:** pytest (27 validator unit tests + 10 end-to-end smoke tests)

## Architecture

```mermaid
flowchart LR
    U[User brain dump<br/>tickets, emails, notes, files] --> S["/spec skill<br/>(SKILL.md, Claude)"]
    R[style reference<br/>section map<br/>golden sample JSON] --> S
    S -->|confirmed JSON state| V[validate_spec.py<br/>normalize + validate]
    V --> F[fill_spec.py<br/>python-docx engine]
    T[(Word template)] --> F
    F --> D[spec.docx]
```

## Getting Started

### Install the plugin

```bash
git clone https://github.com/Ark310/enhancement-spec-generator.git
cd enhancement-spec-generator
pip install python-docx
claude plugin install ./spec-generator
```

Then run `/spec` inside Claude Code.

### Provide a template

The plugin fills **your** organisation's Word template, which is not included here. Place it at:

```
spec-generator/skills/spec-generator/assets/spec_template.docx
```

It needs a Document Control table (label/value rows), Signoff, Change Record and Hours of Effort tables, and the headings listed in `assets/section_map.md`. To try the plugin without one, generate the synthetic stand-in:

```bash
cd spec-generator/skills/spec-generator
python scripts/sample_template.py assets/spec_template.docx
```

### Run the engine directly

```bash
cd spec-generator/skills/spec-generator
python scripts/fill_spec.py --input assets/example_spec_input.json \
    --template assets/spec_template.docx --out example_spec.docx
```

### Run the tests

```bash
cd spec-generator/skills/spec-generator/scripts
python -m pytest -q
```

## Configuration

| Item | Where | Notes |
|---|---|---|
| Word template | `assets/spec_template.docx` | Your own template. `*.docx` is git-ignored |
| Prose style | `assets/woodgrove_style_reference.md` | Swap in your house style |
| Field mapping | `assets/section_map.md` | Request-form field to Word location |
| Plugin owner | `plugin.json`, `.claude-plugin/*.json` | Set your own name and email |

The company, client and product names in the assets (Contoso, Woodgrove Bank, Fabrikam, SalesHub) are fictional placeholders.

## Project Structure

```
enhancement-spec-generator/
├── README.md
└── spec-generator/                    # the plugin
    ├── plugin.json
    ├── .claude-plugin/                # marketplace + plugin manifests
    ├── CHANGELOG.md
    └── skills/spec-generator/
        ├── SKILL.md                   # the /spec interview (5 phases, hard rules)
        ├── assets/
        │   ├── section_map.md
        │   ├── woodgrove_style_reference.md
        │   └── example_spec_input.json   # golden sample (fictional)
        └── scripts/
            ├── validate_spec.py       # no-blanks validator
            ├── fill_spec.py           # .docx engine
            ├── sample_template.py     # synthetic template for tests/demos
            ├── test_validate_spec.py
            └── test_fill_spec.py
```

## Project Journey

The whole plugin was designed, built, calibrated and released as v1.0.0 in about two working days (25 to 27 May 2026). The commit history in this repo is the real one, sanitized.

1. **Design first (25 May).** A brainstorming session produced a written design spec: the five-phase state machine, a strict "never invent content" rule, and the split between Claude (conversation and prose) and Python (document). That design became a 10-task implementation plan, and each task maps to one or two commits here.
2. **Assets and golden sample.** The team's template, a prose-voice exemplar and an Excel-to-Word field map were captured as reference assets. A golden-sample JSON became the contract between the skill and the engine.
3. **Validator with TDD.** `validate_spec.py` was written test-first. A code-review pass then made `validate()` pure (no mutation), made section reads None-safe, and widened coverage.
4. **The `.docx` engine.** `fill_spec.py` rewrites sections by locating headings and deleting down to the next heading of the same or higher level. Review feedback added bounds checks, `WARN` lines for missing headings, and named constants for the stub strings.
   - *What was hard:* the template did not register `List Bullet` / `List Number` as named styles, so bullets and numbered steps are built as `List Paragraph` plus raw `w:numPr` numbering XML.
5. **SKILL.md.** This file carries the interview script, the vagueness triggers, the exit-code recovery rules and a "What you do NOT do" list.
6. **Real-ticket calibration (26 May).** Dry runs against three past enhancement tickets showed that one source was a UI walkthrough and another was only a support-portal activity log with a single comment. That gap is why the CHANGELOG flags inferred content as "conservative fabrication, review before sharing". The calibration outputs contained real client data, so they are **not** in this repo.
7. **v1.0.0 and packaging (26 to 27 May).** Release, a post-release polish pass, then a `.claude-plugin` marketplace manifest so the team could install it.
8. **Portfolio rebuild (Sep 2026).** The plugin was renamed from a company-prefixed name to `spec-generator`, client, people and ticket identifiers were replaced with fictional ones, the private template and calibration documents were removed, and `sample_template.py` was added so the tests run without the private template.

## 🤖 Built with AI

- **Claude Code + Superpowers workflow:** brainstorming, then a written design spec, then a 10-task plan, then subagent-driven implementation with a code review after each task. The `fix(validator): address code review…` and `fix(engine): address code review…` commits come from those review loops.
- **Commits:** 14 of the 15 original commits are carried over (one commit only vendored binary template files and became empty once they were removed), plus 2 portfolio commits. 7 of the original commits already had a `Co-Authored-By: Claude Sonnet 4.6` trailer. Every commit in this repo carries a Claude co-author trailer.
- **Tests:** 37 automated tests (27 validator, 10 end-to-end). Claude wrote them TDD-style from the plan, and they all pass against the synthetic template.
- **Size:** about 1,100 lines of Python and skill instructions (`fill_spec.py` 428, `validate_spec.py` 175, `SKILL.md` 126, tests 299).
- **Claude as the product:** at runtime the plugin itself is Claude. It interviews the user, maps free text to a schema and writes prose in the house style, while deterministic code owns the file format.

## License

MIT, see [LICENSE](LICENSE).

<!-- showcase:footer:start -->
---

<p align="center"><a href="https://github.com/Ark310/portfolio">← Back to the portfolio hub</a> · <a href="https://portfolio.khatris.ca">Interactive site</a> · <a href="https://github.com/Ark310/experience">Experience</a></p>

**Related projects:** [Knowledge Base Assistant](https://github.com/Ark310/knowledge-base-assistant) · [BLNS: Sanctions Screening R&D](https://github.com/Ark310/blns-sanctions-screening-rag) · [Local LLM Setup](https://github.com/Ark310/local-llm-setup)
<!-- showcase:footer:end -->

## Author

**Abdul Raqeeb Khatri**, [GitHub @Ark310](https://github.com/Ark310)
