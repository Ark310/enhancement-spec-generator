import json
from pathlib import Path

import pytest
from docx import Document

import fill_spec
import sample_template

ASSETS = Path(__file__).parent.parent / "assets"
GOLDEN = ASSETS / "example_spec_input.json"
TEMPLATE = ASSETS / "spec_template.docx"


@pytest.fixture
def generated(tmp_path):
    with open(GOLDEN, "r", encoding="utf-8") as f:
        state = json.load(f)
    # Use the organisation's template when installed; otherwise build the
    # synthetic stand-in (the real template is not shipped in this repo).
    template = TEMPLATE if TEMPLATE.exists() else sample_template.build(tmp_path / "template.docx")
    out = tmp_path / "smoke.docx"
    fill_spec.fill(state, template, out)
    return Document(str(out))


def _all_headings(doc):
    return [p.text.strip() for p in doc.paragraphs if (p.style.name or "").startswith("Heading ")]


def test_all_expected_top_level_headings_present(generated):
    headings = _all_headings(generated)
    for required in [
        "Introduction",
        "Solution Proposal",
        "Design Proposal",
        "Technical Requirements",
        "Workflow",
        "Scheduling and Cost",
        "Threats and Considerations",
        "Testing Protocol",
    ]:
        assert required in headings, f"missing heading: {required}"


def test_solution_proposal_has_two_h2_subsections(generated):
    headings = _all_headings(generated)
    assert "Client-Proposed Approach" in headings
    assert "Proposed Implementation" in headings


def test_document_control_table_filled(generated):
    table = generated.tables[0]
    rows = {row.cells[0].text.strip().rstrip(":").lower(): row.cells[1].text.strip()
            for row in table.rows}
    assert rows["title"] == "SalesHub API Status Integration"
    assert rows["item"] == "Fabrikam"
    assert rows["author"] == "Alex Chen"
    assert rows["distribution"] == "Contoso Internal"
    assert rows["portal ticket"] == "10042"
    assert rows["tfs id"] == "TBD"
    assert "spec-generator v" in rows["control"]


def test_document_signoff_table_cells_empty(generated):
    """Signoff (Table 1) is preserved blank for hand-signoff."""
    table = generated.tables[1]
    for row in table.rows[1:]:
        for cell in row.cells[1:]:
            assert cell.text.strip() == "", f"signoff cell not empty: {cell.text!r}"


def test_change_record_has_initial_entry(generated):
    table = generated.tables[2]
    assert len(table.rows) == 2
    cells = [c.text.strip() for c in table.rows[1].cells]
    assert cells[0] == "2026-05-25"
    assert cells[1] == "1"
    assert cells[2] == "Alex Chen"
    assert cells[3] == "Initial Spec"


def test_hours_of_effort_has_placeholder(generated):
    table = generated.tables[3]
    for row in table.rows[1:]:
        assert "Contoso Estimator" in row.cells[1].text
        assert "Contoso Estimator" in row.cells[2].text


def test_threats_section_has_placeholder(generated):
    paragraphs = [p.text for p in generated.paragraphs]
    text = "\n".join(paragraphs)
    assert "{To be completed by Contoso engineering review}" in text


def test_testing_protocol_preserves_sop_boilerplate(generated):
    paragraphs = [p.text for p in generated.paragraphs]
    assert any(p.startswith("As per Standard Operating Procedure") for p in paragraphs), \
        "SOP boilerplate was deleted"


def test_at_least_one_bullet_under_client_requirements(generated):
    paras = generated.paragraphs
    for i, p in enumerate(paras):
        if p.text.strip() == "CLIENT Requirements":
            following = [paras[j].text for j in range(i + 1, min(i + 6, len(paras)))]
            assert any(t.strip() for t in following), "no body content under CLIENT Requirements"
            return
    pytest.fail("CLIENT Requirements heading not found")


def test_screenshots_section_absent_when_no_screenshots(generated):
    headings = _all_headings(generated)
    assert "Screenshots / Mockups" not in headings
