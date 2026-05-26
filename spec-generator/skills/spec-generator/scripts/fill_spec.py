"""Fill a Contoso enhancement spec .docx from a validated JSON state.

Opens a clone of the template, applies structural transformations in a fixed
order, writes the result to --out.

Usage:
    python fill_spec.py --input spec.json --template assets/spec_template.docx \
        --out output.docx [--force]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches
from docx.text.paragraph import Paragraph

import validate_spec

PLUGIN_ROOT = Path(__file__).resolve().parents[3]  # plugin root holds plugin.json


def _plugin_version() -> str:
    with open(PLUGIN_ROOT / "plugin.json", "r", encoding="utf-8") as f:
        return json.load(f).get("version", "0.0.0")


def fill(state: dict, template_path: Path, out_path: Path, *, force: bool = False) -> Path:
    """Build the .docx from the validated state and write it to out_path."""
    if out_path.exists() and not force:
        raise FileExistsError(f"{out_path} already exists (use --force to overwrite)")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    doc = Document(str(template_path))

    _fill_document_control(doc, state)
    _fill_change_record(doc, state.get("change_record", []))
    _fill_introduction(doc, state)
    _fill_solution_proposal(doc, state)
    _fill_design_proposal(doc, state.get("design_proposal", {}))
    _fill_technical_requirements(doc, state.get("technical_requirements", {}))
    _fill_workflow(doc, state.get("workflow", {}))
    _fill_threats_and_considerations(doc)
    _fill_hours_of_effort(doc)
    _fill_testing_protocol(doc, state.get("testing_criteria", []))
    _append_screenshots(doc, state.get("screenshots", []))

    doc.save(str(out_path))
    return out_path


# ----- Heading and paragraph helpers -----

def _find_heading(doc, heading_text):
    """Find the first paragraph whose style is any Heading level and whose
    text matches heading_text (case-insensitive)."""
    target = heading_text.strip().lower()
    for p in doc.paragraphs:
        if (p.style.name or "").startswith("Heading") and p.text.strip().lower() == target:
            return p
    return None


def _delete_paragraphs_until_next_heading(start_para, *, max_level):
    """Delete paragraphs after start_para up to (but not including) the next
    heading whose level is <= max_level. Returns the XML element of that next
    heading (or None if end-of-doc)."""
    body = start_para._element.getparent()
    cur = start_para._element.getnext()
    while cur is not None:
        if cur.tag == qn("w:p"):
            pPr = cur.find(qn("w:pPr"))
            style_name = None
            if pPr is not None:
                pStyle = pPr.find(qn("w:pStyle"))
                if pStyle is not None:
                    style_name = pStyle.get(qn("w:val"))
            if style_name and style_name.startswith("Heading"):
                try:
                    lvl = int(style_name[len("Heading"):].strip())
                except ValueError:
                    lvl = 99
                if lvl <= max_level:
                    return cur
        nxt = cur.getnext()
        body.remove(cur)
        cur = nxt
    return None


# numId mappings baked from the Contoso template's numbering part.
# numId=2 -> abstractNumId=1 (bullet •)
# numId=4 -> abstractNumId=7 (decimal 1.)
_BULLET_NUM_ID = "2"
_NUMBER_NUM_ID = "4"

# Logical style aliases that may not exist by name in every template.
# Map them to (base_style, numId | None).
_STYLE_ALIASES = {
    "List Bullet": ("List Paragraph", _BULLET_NUM_ID),
    "List Number": ("List Paragraph", _NUMBER_NUM_ID),
}


def _apply_numPr(para, num_id: str, ilvl: str = "0") -> None:
    """Attach a numbering definition to an existing paragraph."""
    pPr = para._element.get_or_add_pPr()
    # Remove any existing numPr first
    existing = pPr.find(qn("w:numPr"))
    if existing is not None:
        pPr.remove(existing)
    numPr = OxmlElement("w:numPr")
    ilvl_el = OxmlElement("w:ilvl")
    ilvl_el.set(qn("w:val"), ilvl)
    numId_el = OxmlElement("w:numId")
    numId_el.set(qn("w:val"), num_id)
    numPr.append(ilvl_el)
    numPr.append(numId_el)
    pPr.append(numPr)


def _insert_paragraph_after(paragraph, text, style="Normal"):
    """Insert a new paragraph immediately after `paragraph` and return the new
    Paragraph object.

    Handles "List Bullet" and "List Number" logical style names by using
    List Paragraph + numPr XML, since the Contoso template does not register
    those names as named styles.
    """
    new_p_xml = OxmlElement("w:p")
    paragraph._element.addnext(new_p_xml)
    new_para = Paragraph(new_p_xml, paragraph._parent)

    # Resolve logical aliases before touching the style object.
    num_id = None
    if style in _STYLE_ALIASES:
        style, num_id = _STYLE_ALIASES[style]

    if style:
        try:
            new_para.style = style
        except KeyError:
            pass  # fall back to document default

    if num_id is not None:
        _apply_numPr(new_para, num_id)

    if text:
        new_para.add_run(text)
    return new_para


# ----- Section fillers -----

def _fill_document_control(doc, state):
    """Fill Table 0 (Document Control) by left-cell label."""
    cover = state.get("cover", {})
    label_to_value = {
        "title": cover.get("enhancement_title", ""),
        "item": cover.get("client_name", ""),
        "date": cover.get("date_submitted", ""),
        "author": cover.get("requester_name", ""),
        "distribution": "Contoso Internal",
        "portal ticket": cover.get("portal_id", ""),
        "tfs id": cover.get("tfs_id", ""),
        "control": f"Draft v1, generated by spec-generator v{_plugin_version()}",
    }
    table = doc.tables[0]
    for row in table.rows:
        if len(row.cells) < 2:
            continue
        label = row.cells[0].text.strip().rstrip(":").lower()
        if label in label_to_value:
            row.cells[1].text = label_to_value[label]


def _fill_change_record(doc, entries):
    """Clear empty rows in Table 2 then add one row per entry."""
    table = doc.tables[2]
    # Remove all body rows (keep the header at row 0)
    for row in list(table.rows[1:]):
        row._element.getparent().remove(row._element)
    for entry in entries:
        row = table.add_row()
        row.cells[0].text = str(entry.get("date", ""))
        row.cells[1].text = str(entry.get("version", ""))
        row.cells[2].text = str(entry.get("author", ""))
        row.cells[3].text = str(entry.get("details", ""))


def _fill_introduction(doc, state):
    """Fill Introduction intro paragraph; CLIENT Requirements bullets; Additional
    Considerations bullets."""
    cr = state.get("client_requirements", {})

    intro = _find_heading(doc, "Introduction")
    if intro is not None:
        # Delete only down to the next H2 (not the next H1)
        _delete_paragraphs_until_next_heading(intro, max_level=2)
        _insert_paragraph_after(intro, cr.get("enhancement_description", ""))

    cr_heading = _find_heading(doc, "CLIENT Requirements")
    if cr_heading is not None:
        _delete_paragraphs_until_next_heading(cr_heading, max_level=2)
        anchor = cr_heading
        for item in cr.get("requirements", []):
            anchor = _insert_paragraph_after(anchor, item, style="List Bullet")

    ac_heading = _find_heading(doc, "Additional Considerations:")
    if ac_heading is not None:
        considerations = cr.get("additional_considerations", []) or []
        _delete_paragraphs_until_next_heading(ac_heading, max_level=1)
        if not considerations:
            ac_heading._element.getparent().remove(ac_heading._element)
        else:
            anchor = ac_heading
            for item in considerations:
                anchor = _insert_paragraph_after(anchor, item, style="List Bullet")


def _fill_solution_proposal(doc, state):
    """Solution Proposal H1 gets two H2 subsections: 'Client-Proposed Approach'
    and 'Proposed Implementation'."""
    heading = _find_heading(doc, "Solution Proposal")
    if heading is None:
        print("WARN: 'Solution Proposal' heading missing", file=sys.stderr)
        return
    _delete_paragraphs_until_next_heading(heading, max_level=1)

    cps = state.get("client_proposed_solution", {})
    dps = state.get("vendor_proposed_solution", {})

    anchor = heading

    h2_client = _insert_paragraph_after(anchor, "Client-Proposed Approach", style="Heading 2")
    anchor = h2_client

    mods = cps.get("modules_impacted", []) or []
    if mods:
        anchor = _insert_paragraph_after(anchor, "Modules impacted: " + ", ".join(mods))
    anchor = _insert_paragraph_after(anchor, cps.get("solution_description", ""))

    h2_proposed = _insert_paragraph_after(anchor, "Proposed Implementation", style="Heading 2")
    anchor = h2_proposed

    if dps.get("matches_client"):
        _insert_paragraph_after(
            anchor, "Contoso accepts the client-proposed approach as outlined above."
        )
    else:
        d_mods = dps.get("modules_impacted", []) or []
        if d_mods:
            anchor = _insert_paragraph_after(anchor, "Modules impacted: " + ", ".join(d_mods))
        _insert_paragraph_after(anchor, dps.get("solution_description", ""))


def _fill_design_proposal(doc, dp):
    heading = _find_heading(doc, "Design Proposal")
    if heading is None:
        print("WARN: 'Design Proposal' heading missing", file=sys.stderr)
        return
    _delete_paragraphs_until_next_heading(heading, max_level=1)
    if not dp.get("has_ui_changes"):
        _insert_paragraph_after(heading, "Backend-only enhancement; no UI changes.")
    else:
        _insert_paragraph_after(heading, dp.get("narrative", ""))


def _fill_technical_requirements(doc, tr):
    heading = _find_heading(doc, "Technical Requirements")
    if heading is None:
        print("WARN: 'Technical Requirements' heading missing", file=sys.stderr)
        return
    _delete_paragraphs_until_next_heading(heading, max_level=1)

    anchor = heading
    anchor = _insert_paragraph_after(anchor, tr.get("narrative", ""))

    third_party = tr.get("third_party", []) or []
    if third_party:
        h2 = _insert_paragraph_after(anchor, "Third-Party Integrations", style="Heading 2")
        anchor = h2
        for tp in third_party:
            name = tp.get("name", "")
            if name:
                p = _insert_paragraph_after(anchor, "")
                run = p.add_run(name)
                run.bold = True
                anchor = p
            docs_url = tp.get("docs_url", "")
            if docs_url:
                anchor = _insert_paragraph_after(anchor, docs_url)
            desc = tp.get("credentials_note", "")
            if desc:
                anchor = _insert_paragraph_after(anchor, desc)
            endpoints = tp.get("endpoints", []) or []
            for ep in endpoints:
                anchor = _insert_paragraph_after(anchor, ep, style="List Bullet")


def _fill_workflow(doc, wf):
    heading = _find_heading(doc, "Workflow")
    if heading is None:
        print("WARN: 'Workflow' heading missing", file=sys.stderr)
        return
    _delete_paragraphs_until_next_heading(heading, max_level=1)
    anchor = heading
    anchor = _insert_paragraph_after(anchor, wf.get("narrative", ""))
    for step in wf.get("steps", []) or []:
        anchor = _insert_paragraph_after(anchor, step, style="List Number")


def _fill_threats_and_considerations(doc):
    heading = _find_heading(doc, "Threats and Considerations")
    if heading is None:
        print("WARN: 'Threats and Considerations' heading missing", file=sys.stderr)
        return
    _delete_paragraphs_until_next_heading(heading, max_level=1)
    _insert_paragraph_after(heading, "{To be completed by Contoso engineering review}")


def _fill_hours_of_effort(doc):
    """Hours of Effort is Table 3 (4 rows x 3 cols, header + 3 data rows)."""
    if len(doc.tables) < 4:
        print("WARN: Hours of Effort table missing", file=sys.stderr)
        return
    table = doc.tables[3]
    for row in table.rows[1:]:
        # row[0] is the feature label — preserve.
        row.cells[1].text = "{To be completed by Contoso Estimator}"
        row.cells[2].text = "{To be completed by Contoso Estimator}"


def _fill_testing_protocol(doc, criteria):
    """Insert acceptance-criteria bullets directly under the heading, ABOVE the
    template's existing SOP paragraph (we keep the SOP text intact)."""
    heading = _find_heading(doc, "Testing Protocol")
    if heading is None:
        print("WARN: 'Testing Protocol' heading missing", file=sys.stderr)
        return
    # Do NOT delete the SOP boilerplate. Just insert bullets after the heading.
    anchor = heading
    for crit in criteria or []:
        anchor = _insert_paragraph_after(anchor, crit, style="List Bullet")


def _append_screenshots(doc, items):
    items = [s for s in (items or []) if os.path.exists(s.get("file_path", ""))]
    if not items:
        return
    doc.add_paragraph("Screenshots / Mockups", style="Heading 1")
    for s in items:
        caption = s.get("caption", "")
        if caption:
            doc.add_paragraph(caption)
        doc.add_picture(s["file_path"], width=Inches(6.0))


# ----- CLI entry point -----

def _main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    if not args.template.exists():
        print(f"ERROR: template not found at {args.template}", file=sys.stderr)
        return 3

    with open(args.input, "r", encoding="utf-8") as f:
        state = json.load(f)

    # Normalize then validate per the Task 6 contract.
    validate_spec.normalize(state)
    validate_spec.validate(state)

    try:
        fill(state, args.template, args.out, force=args.force)
    except FileExistsError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(_main())
