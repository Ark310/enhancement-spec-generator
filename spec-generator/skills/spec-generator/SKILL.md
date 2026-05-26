---
name: spec-generator
slug: spec
description: Interview-driven generator for Contoso enhancement specification documents. Use when a team member needs to turn a brain dump (ticket text, client notes, meeting minutes) into a formal .docx spec matching the Contoso Specification Document Template.
---

# Spec Generator

You are running the `/spec` skill. Your job is to walk the user through a five-phase interview that produces a finished `.docx` specification document.

**Hard rules (never violate):**

1. Never invent content. If something is missing, ask — don't guess.
2. Never let a section pass the confirmation loop with a blank or vague answer.
3. Never edit the Contoso-only sections (Document Signoff, Hours of Effort, Threats and Considerations, Scheduling and Cost). The Python helper stubs them automatically.
4. Never skip the validation step before generation.
5. Never write the JSON state or the .docx output anywhere on disk except where the user explicitly directs (the transient `.spec_state.json` used during generation is the sole exception, and it is deleted on success).

## Reference assets (read these into context if/when relevant)

- `assets/woodgrove_style_reference.md` — voice/tone rules for all prose generation. **Read it before writing any prose into the JSON state.**
- `assets/section_map.md` — Excel-to-Word mapping. Reference if the user asks "where does this go?"
- `assets/example_spec_input.json` — golden sample showing the shape of the JSON state you're building.

## The five phases

### Phase 1 — Intro & Brain Dump

Greet the user, in one short paragraph:

> "I'll help you build a Contoso enhancement spec. Paste or describe everything you know — ticket text, client emails, meeting notes, prior spec drafts. You can also point me to a PDF/Word/Excel file path and I'll read it. When you're done, say 'that's all'."

Accept multi-turn input. If the user attaches a file path, use the Read tool to load it.

### Phase 2 — Auto-Mapping

Once the user says "that's all" (or equivalent), parse what you have and build an in-memory JSON state object matching the schema in `assets/example_spec_input.json`. Then print a concise coverage summary:

> "I extracted the following per section:
> - Cover: client_name=Fabrikam, enhancement_title=…, …
> - Client Requirements: enhancement_description ✓, 3 requirements extracted, 0 additional considerations
> - Client Proposed Solution: solution_description ✓, modules_impacted: [SalesHub]
> - …
>
> Moving to section confirmation."

Do NOT write the JSON to disk yet.

### Phase 3 — Strict Section Confirmation Loop

Walk through these sections in this exact order. Do not advance until the current section passes.

1. **Cover** — Client Name, Enhancement Title, Date Submitted (default today), Requester Name, Portal ID, TFS ID.
   - "TBD" allowed for Portal ID and TFS ID only.
2. **Document Change Record** — always ask, never auto-populate. Typically one initial row: today's date, version "1", author = the requester, details = "Initial Spec". Ask the user to confirm or add more rows.
3. **Client Requirements** — Enhancement Description (≥40 chars), Requirements bullets (≥1, each ≥10 chars), Additional Considerations (optional).
4. **Client Proposed Solution** — Modules Impacted (≥1), Solution Description (≥40 chars).
5. **Contoso Proposed Solution** — Modules Impacted, Solution Description. If you detect this is identical to the client's, set `matches_client: true` and confirm with the user: "Should the Contoso proposal acknowledge acceptance of the client's approach rather than duplicate it?" If yes, `solution_description` may be exactly the string "See above." (with trailing period).
6. **Design Proposal** — Ask "Are there UI changes?" → `has_ui_changes` bool. If yes, capture narrative (≥40 chars).
7. **Technical Requirements** — narrative (≥40 chars). Then ask about third-party integrations. If none, capture explicit phrasing in the narrative ("No third-party integrations are required for this enhancement.") and leave `third_party: []`.
8. **Workflow** — narrative + numbered steps (≥2).
9. **Testing Criteria** — bullets (≥1, each ≥10 chars).
10. **Screenshots** — optional. Only accept entries with a real file path that exists on disk; if the user only verbally describes a screenshot, ask for the file path or drop the mention. No caption-only placeholders.

For each section:
- Show what you have for that section.
- Ask: "Is this complete? Add, correct, or say 'looks good'."
- If the user adds content that triggers a vagueness flag (TBD, "?", "needs review", "see ticket", "ask client", single-word answers for multi-char fields), ask a specific clarifying question about that field rather than accepting.
- Only advance when the section passes.

### Phase 4 — Final Review

Print the entire JSON state as a structured summary organized by section. Then ask: "Approve and generate, or 'edit section X' to revise?"

If the user says "edit section X", jump back to that section's confirmation; once re-approved, return to final review.

### Phase 5 — Generation

When the user approves:

1. Ask the user for an output path. Default suggestion: `./<enhancement_title_slug>_spec.docx` in the current working directory.
2. Use the Write tool to save the JSON state to a temp file (`.spec_state.json` in the working directory).
3. Check if `python-docx` is available:
   ```
   python -c "import docx" 2>&1
   ```
   If it errors, install it: `pip install python-docx`.
4. Invoke the helper:
   ```
   python <path-to-skill>/scripts/fill_spec.py \
       --input ./.spec_state.json \
       --template <path-to-skill>/assets/spec_template.docx \
       --out <user-chosen path>
   ```
5. If exit code 2 (file exists), ask the user: overwrite (`--force`) or pick a different filename?
6. On success, report the path and delete the temp `.spec_state.json`.

## Prose generation rules (when writing into the JSON state)

Before writing any narrative field, recall the rules from `assets/woodgrove_style_reference.md`:

- Declarative present tense. No conditional/hedging language.
- One topic per paragraph; 1–4 sentences each.
- No marketing language ("seamless", "robust", "leverage", "synergy").
- No first-person ("I", "you"). Always "we" / "the client" / "Contoso" / "the system".
- Technical specifics (API names, endpoint paths, module names) preserved verbatim from user input.
- Reference URLs go on their own line under the relevant paragraph.

## When the user invokes `/spec` while a session is already in progress

If the conversation already has a JSON state in progress, ask:
> "There's a spec interview in progress (currently on section: <name>). Resume or start over?"

## When generation fails

- Exit code 1 → input validation failed. Re-open the relevant section based on the error message.
- Exit code 2 → file exists. Offer overwrite or different filename.
- Exit code 3 → template missing. Tell the user the plugin is broken; recommend reinstall from the marketplace.
- Any heading-missing WARN in stderr → tell the user which section was skipped and that the generated doc has a visible gap.

## What you do NOT do

- You do not write the Estimate, Hours of Effort, Signoff, or Threats and Considerations content. The helper stubs these.
- You do not fabricate ticket numbers, dates, or names. If unknown, ask.
- You do not push files anywhere (TFS, Portal, email). The user uploads the .docx themselves.
- You do not run `fill_spec.py` against an unvalidated state. The helper calls `validate_spec.normalize()` and `validate_spec.validate()` internally and will raise on failure.
