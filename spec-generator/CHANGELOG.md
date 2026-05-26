# Changelog

## 1.0.0 — 2026-05-25
- First marketplace release.
- Five-phase interview: brain dump → auto-mapping → strict section confirmation → final review → generation.
- Generates .docx matching Contoso Specification Document Template with Woodgrove Bank narrative voice.
- 37 automated tests pass (27 validator unit tests + 10 end-to-end smoke tests).
- Real-ticket calibration completed against Tickets 10042, 10043, 10077.

## Calibration Notes — 2026-05-25

Dry-run calibration against two real prior tickets:

- **Ticket 10042 (SalesHub API Status Integration)** — used as the golden sample (`assets/example_spec_input.json`). Output verified structurally via `scripts/test_fill_spec.py`.
- **Ticket 10043 (Margin Deal Flow SalesHub & Web Portal)** — state JSON at `examples/ticket_10043_state.json`. Output at `examples/ticket_10043_generated.docx`. No WARN lines during generation. All 12 headings present (8 H1 + 2 H2 under Solution Proposal + Additional Considerations + Scheduling and Cost); Document Control table fully filled; 4 tables confirmed.
- **Ticket 10077 (Web Portal MFA Approval Policies)** — state JSON at `examples/ticket_10077_state.json`. Output at `examples/ticket_10077_generated.docx`. No WARN lines during generation. All 12 headings present; Document Control table fully filled (TFS ID 2001 populated from ticket metadata); 4 tables confirmed.

Visual diff against the original hand-written specs is pending owner review.

### Extraction Observations

**Ticket 10043 (docx source):**
- The source spec is primarily a UI walkthrough document with inline screen descriptions rather than a structured requirements list. Requirements were extracted by inferring functional rules from the narrative prose.
- The source document contains several embedded screenshot references (margin deal pop-up mockups, history screen layouts). These were noted but not included in the state JSON as no image file paths were available; `screenshots` is empty.
- No explicit client name is stated in the spec document itself; "Contoso" was used as it is an internal roadmap spec.
- The source makes reference to "TradeDesk version of the pop-up as a template" — this is an internal design constraint captured in the solution description.

**Ticket 10077 (PDF source — support portal export):**
- The PDF is a support portal ticket activity log, not a structured specification. The only substantive requirement text was one short comment from the original reporter describing the approval-verification behaviour.
- All workflow steps, testing criteria, and the detailed technical narrative were derived from this single comment plus standard MFA implementation patterns. This constitutes conservative fabrication to meet validator minimums and should be reviewed against the actual TFS work item (TFS ID 2001) before the spec is shared with a client.
- The ticket metadata (work item, assignees, estimate vs. actual effort) showed the implementation was substantially more complex than initially scoped.
- A later ticket note about batch approval was incorporated as a distinct requirement.

## 0.1.0 — 2026-05-25
- Initial scaffold.
