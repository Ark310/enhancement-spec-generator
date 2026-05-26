"""No-blanks validator for the spec-generator JSON state.

Raises ValidationError on the first rule failure. The skill is expected to
enforce the same rules during the interview so this is a belt-and-suspenders
check immediately before fill_spec.py runs.
"""

from __future__ import annotations

import os


class ValidationError(Exception):
    pass


MIN_NARRATIVE_CHARS = 40
MIN_BULLET_CHARS = 10
VAGUE_PHRASES = {
    "tbd", "to be determined", "needs review", "?", "see ticket",
    "ask client", "tbc", "n/a"
}


def _require_str(obj, key, label, *, min_len=1, allow_tbd=False):
    val = obj.get(key)
    if not isinstance(val, str) or val.strip() == "":
        raise ValidationError(f"{label} is required")
    if allow_tbd and val.strip().upper() == "TBD":
        return
    if len(val.strip()) < min_len:
        raise ValidationError(
            f"{label} must be at least {min_len} chars (got {len(val.strip())})"
        )
    if val.strip().lower() in VAGUE_PHRASES:
        raise ValidationError(f"{label} is too vague: '{val.strip()}'")


def normalize(state: dict) -> None:
    """Mutate state in place to drop entries that should be silently filtered
    (currently only screenshots whose files don't exist on disk)."""
    items = state.get("screenshots") or []
    state["screenshots"] = [s for s in items if os.path.exists(s.get("file_path", ""))]


def validate(state: dict) -> None:
    """Run every no-blanks rule. Raises ValidationError on first failure.

    Does NOT mutate state. Callers that want missing-screenshot filtering
    should call normalize(state) first."""
    _validate_cover(state.get("cover") or {})
    _validate_change_record(state.get("change_record") or [])
    _validate_client_requirements(state.get("client_requirements") or {})
    _validate_proposed_solution(
        state.get("client_proposed_solution") or {},
        "client_proposed_solution",
    )
    ds = state.get("vendor_proposed_solution") or {}
    _validate_proposed_solution(
        ds, "vendor_proposed_solution",
        allow_see_above=bool(ds.get("matches_client")),
    )
    _validate_design_proposal(state.get("design_proposal") or {})
    _validate_technical_requirements(state.get("technical_requirements") or {})
    _validate_workflow(state.get("workflow") or {})
    _validate_testing_criteria(state.get("testing_criteria") or [])
    _validate_screenshots(state.get("screenshots") or [])


def _validate_cover(cover: dict) -> None:
    _require_str(cover, "client_name", "cover.client_name")
    _require_str(cover, "enhancement_title", "cover.enhancement_title")
    _require_str(cover, "date_submitted", "cover.date_submitted")
    _require_str(cover, "requester_name", "cover.requester_name")
    _require_str(cover, "portal_id", "cover.portal_id", allow_tbd=True)
    _require_str(cover, "tfs_id", "cover.tfs_id", allow_tbd=True)


def _validate_change_record(entries) -> None:
    if not isinstance(entries, list) or len(entries) < 1:
        raise ValidationError("change_record must have at least 1 entry")
    for i, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise ValidationError(f"change_record[{i}] must be an object")
        for field in ("date", "version", "author", "details"):
            if not entry.get(field):
                raise ValidationError(
                    f"change_record[{i}].{field} is required"
                )


def _validate_bullet_list(items, label, *, min_items=1, min_chars=MIN_BULLET_CHARS):
    if not isinstance(items, list) or len(items) < min_items:
        raise ValidationError(
            f"{label} must have at least {min_items} item(s)"
        )
    for i, item in enumerate(items):
        if not isinstance(item, str) or len(item.strip()) < min_chars:
            raise ValidationError(
                f"{label}[{i}] must be at least {min_chars} chars"
            )


def _validate_client_requirements(cr: dict) -> None:
    _require_str(
        cr, "enhancement_description", "client_requirements.enhancement_description",
        min_len=MIN_NARRATIVE_CHARS
    )
    _validate_bullet_list(
        cr.get("requirements", []),
        "client_requirements.requirements",
        min_items=1,
    )
    # additional_considerations is optional (may be empty)


def _validate_proposed_solution(ps: dict, label: str, *, allow_see_above: bool = False) -> None:
    _validate_bullet_list(
        ps.get("modules_impacted", []),
        f"{label}.modules_impacted",
        min_items=1,
        min_chars=1,
    )
    desc = (ps.get("solution_description") or "").strip()
    if allow_see_above and desc.lower() == "see above.":
        # Canonical form requires the trailing period. Without it, fall through
        # to the normal length check which will reject as too short.
        return
    _require_str(
        ps, "solution_description", f"{label}.solution_description",
        min_len=MIN_NARRATIVE_CHARS,
    )


def _validate_design_proposal(dp: dict) -> None:
    has_ui = dp.get("has_ui_changes")
    if not isinstance(has_ui, bool):
        raise ValidationError("design_proposal.has_ui_changes must be a bool")
    if has_ui:
        _require_str(
            dp, "narrative", "design_proposal.narrative",
            min_len=MIN_NARRATIVE_CHARS,
        )


def _validate_technical_requirements(tr: dict) -> None:
    _require_str(
        tr, "narrative", "technical_requirements.narrative",
        min_len=MIN_NARRATIVE_CHARS,
    )
    # third_party may be empty; the interview enforces "N/A — no third-party" phrasing
    # in narrative when empty. No structural check here beyond presence.


def _validate_workflow(wf: dict) -> None:
    _require_str(wf, "narrative", "workflow.narrative", min_len=MIN_NARRATIVE_CHARS)
    steps = wf.get("steps", [])
    if not isinstance(steps, list) or len(steps) < 2:
        raise ValidationError("workflow.steps must have at least 2 entries")


def _validate_testing_criteria(items) -> None:
    _validate_bullet_list(items, "testing_criteria", min_items=1)


def _validate_screenshots(items: list) -> None:
    if not isinstance(items, list):
        raise ValidationError("screenshots must be a list")
    # Each remaining entry must point to an existing file (defense in depth;
    # normalize() should have already filtered, but a caller may have skipped it).
    for i, s in enumerate(items):
        if not os.path.exists(s.get("file_path", "")):
            raise ValidationError(
                f"screenshots[{i}].file_path does not exist on disk: {s.get('file_path')!r}"
            )
