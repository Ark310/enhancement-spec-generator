import json
from pathlib import Path

import pytest

from validate_spec import ValidationError, validate

GOLDEN_PATH = Path(__file__).parent.parent / "assets" / "example_spec_input.json"


@pytest.fixture
def golden():
    with open(GOLDEN_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def test_golden_sample_is_valid(golden):
    validate(golden)  # should not raise


def test_missing_client_name_fails(golden):
    golden["cover"]["client_name"] = ""
    with pytest.raises(ValidationError, match="client_name"):
        validate(golden)


def test_missing_enhancement_title_fails(golden):
    del golden["cover"]["enhancement_title"]
    with pytest.raises(ValidationError, match="enhancement_title"):
        validate(golden)


def test_portal_id_tbd_is_allowed(golden):
    golden["cover"]["portal_id"] = "TBD"
    validate(golden)  # should not raise


def test_portal_id_empty_string_fails(golden):
    golden["cover"]["portal_id"] = ""
    with pytest.raises(ValidationError, match="portal_id"):
        validate(golden)


def test_change_record_empty_fails(golden):
    golden["change_record"] = []
    with pytest.raises(ValidationError, match="change_record"):
        validate(golden)


def test_change_record_entry_missing_author_fails(golden):
    golden["change_record"][0]["author"] = ""
    with pytest.raises(ValidationError, match="change_record"):
        validate(golden)


def test_enhancement_description_too_short_fails(golden):
    golden["client_requirements"]["enhancement_description"] = "Short."
    with pytest.raises(ValidationError, match="enhancement_description"):
        validate(golden)


def test_requirements_empty_fails(golden):
    golden["client_requirements"]["requirements"] = []
    with pytest.raises(ValidationError, match="requirements"):
        validate(golden)


def test_requirement_bullet_too_short_fails(golden):
    golden["client_requirements"]["requirements"][0] = "short"
    with pytest.raises(ValidationError, match="requirements"):
        validate(golden)


def test_client_proposed_solution_short_fails(golden):
    golden["client_proposed_solution"]["solution_description"] = "Too short."
    with pytest.raises(ValidationError, match="client_proposed_solution"):
        validate(golden)


def test_client_proposed_modules_empty_fails(golden):
    golden["client_proposed_solution"]["modules_impacted"] = []
    with pytest.raises(ValidationError, match="modules_impacted"):
        validate(golden)


def test_vendor_see_above_allowed_when_matches_client(golden):
    golden["vendor_proposed_solution"]["solution_description"] = "See above."
    golden["vendor_proposed_solution"]["matches_client"] = True
    validate(golden)  # should not raise


def test_vendor_see_above_rejected_when_not_matches(golden):
    golden["vendor_proposed_solution"]["solution_description"] = "See above."
    golden["vendor_proposed_solution"]["matches_client"] = False
    with pytest.raises(ValidationError, match="vendor_proposed_solution"):
        validate(golden)


def test_design_proposal_no_ui_changes_narrative_optional(golden):
    golden["design_proposal"]["has_ui_changes"] = False
    golden["design_proposal"]["narrative"] = None
    validate(golden)


def test_design_proposal_has_ui_changes_requires_narrative(golden):
    golden["design_proposal"]["has_ui_changes"] = True
    golden["design_proposal"]["narrative"] = ""
    with pytest.raises(ValidationError, match="design_proposal.narrative"):
        validate(golden)


def test_technical_requirements_short_fails(golden):
    golden["technical_requirements"]["narrative"] = "Too short."
    with pytest.raises(ValidationError, match="technical_requirements.narrative"):
        validate(golden)


def test_workflow_single_step_fails(golden):
    golden["workflow"]["steps"] = ["Only one step."]
    with pytest.raises(ValidationError, match="workflow.steps"):
        validate(golden)


def test_testing_criteria_empty_fails(golden):
    golden["testing_criteria"] = []
    with pytest.raises(ValidationError, match="testing_criteria"):
        validate(golden)


def test_screenshot_missing_file_dropped(tmp_path, golden):
    fake = tmp_path / "does_not_exist.png"
    golden["screenshots"] = [{"file_path": str(fake), "caption": "fake"}]
    validate(golden)  # validator drops the entry rather than raising
    # We assert side-effect: validate() mutates the list in place.
    assert golden["screenshots"] == []
