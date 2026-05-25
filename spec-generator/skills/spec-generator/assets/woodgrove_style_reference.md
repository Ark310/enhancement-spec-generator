# Woodgrove Bank Narrative Voice — Style Reference

This file is loaded into Claude's context during the `/spec` interview so prose generation matches the Woodgrove Bank Integration Scope style.

## Voice characteristics

- **Declarative, present tense.** "We are going to implement…" / "Woodgrove Bank does not have…". Not passive, not conditional ("might", "could").
- **Topical H1 headings, short.** "Overview", "Authorization", "Webhooks" — not full-sentence headings.
- **One topic per paragraph.** 1–4 sentences each. No multi-topic walls of text.
- **Reference URLs inline, naked.** Doc links on their own line under the relevant paragraph; the helper renders them via the `Hyperlink` character style.
- **Definition lists for taxonomies.** Bulleted list, each bullet: `<type name> — <definition>`.
- **Pragmatic, not aspirational.** Concrete actions, not "ideally we should…".
- **Acronyms used freely after first definition.** Spell out on first mention (TradeDesk, MFA, TFS).

## Tone calibration

- Professional but not legalese.
- Technical specificity preserved verbatim — never paraphrase API names, endpoints, or module names.
- No first person ("I", "you"). Always "we" / "the client" / "Contoso" / "the system".

## Forbidden

- Emojis.
- Marketing language: "seamless", "robust", "best-in-class", "leverage", "synergy".
- Hedging adverbs: "very", "quite", "rather".
- Apology / hedging clauses: "Please note that…", "It should be mentioned that…".
- Section summaries at the end of sections.
- Boilerplate openers: "The purpose of this document is…".

## Section-specific rules

1. **Introduction intro paragraph** — frame what's being asked and why, then segue into requirements. 2–4 sentences.
2. **Solution Proposal → Proposed Implementation** — name what we're doing, name the modules/endpoints involved, link references. No hedging.
3. **Workflow** — prefer numbered steps when the flow is sequential. Each step starts with a verb.
4. **Technical Requirements → Third-Party Integrations** — per integration: bold name inline, doc URL on own line, one-paragraph description.
5. **Never invent specifics.** If a needed detail isn't in the JSON state, ask the user — don't fabricate.

## Worked example (from Woodgrove Bank Integration Scope)

> **Account Type definitions**
>
> Woodgrove Bank has 4 different types of accounts and we will need to account for this in the API.
>
> - Single Currency Real Accounts — These are house accounts with unique account numbers and one currency per account.
> - Single Currency Virtual Accounts — These are subwallet accounts with unique account numbers and one currency per account directly linked to a real account.
> - Multi-Currency Real Accounts — These are house accounts with a single account number with multiple currencies.
> - Multi-Currency Virtual Accounts — These are subwallet accounts with a single account number with multiple currencies.

Note: short topical heading; one-sentence orienting paragraph; definition list; no hedging; no closing summary.
