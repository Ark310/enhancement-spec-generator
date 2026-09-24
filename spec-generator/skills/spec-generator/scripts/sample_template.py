"""Build a minimal, synthetic specification template for tests and demos.

The real plugin fills an organisation's own Word template (not shipped in this
repo). This script produces a stand-in with the same structure fill_spec.py
expects, so the engine and its smoke tests run out of the box:

- Table 0: Document Control (label / value rows)
- Table 1: Document Signoff (left blank for hand signoff)
- Table 2: Document Change Record (header + one empty row)
- Table 3: Hours of Effort (header + three feature rows)
- Headings: Introduction > CLIENT Requirements / Additional Considerations:,
  Solution Proposal, Design Proposal, Technical Requirements, Workflow,
  Scheduling and Cost, Threats and Considerations, Testing Protocol

Usage:
    python sample_template.py assets/spec_template.docx
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document

CONTROL_LABELS = ["Title", "Item", "Date", "Author", "Distribution",
                  "Portal Ticket", "TFS ID", "Control"]

SOP_TEXT = ("As per Standard Operating Procedure, all changes are verified by "
            "Quality Assurance in a test environment before release.")


def _table(doc, rows, cols, header=None):
    t = doc.add_table(rows=rows, cols=cols)
    t.style = "Table Grid"
    if header:
        for i, h in enumerate(header):
            t.rows[0].cells[i].text = h
    return t


def build(path: Path) -> Path:
    doc = Document()
    doc.add_paragraph("Enhancement Specification", style="Title")

    doc.add_paragraph("Document Control", style="Heading 1")
    ctl = _table(doc, len(CONTROL_LABELS), 2)
    for row, label in zip(ctl.rows, CONTROL_LABELS):
        row.cells[0].text = f"{label}:"

    doc.add_paragraph("Document Signoff", style="Heading 1")
    _table(doc, 3, 3, header=["Role", "Name", "Signature"])

    doc.add_paragraph("Document Change Record", style="Heading 1")
    _table(doc, 2, 4, header=["Date", "Version", "Author", "Change Details"])

    doc.add_paragraph("Introduction", style="Heading 1")
    doc.add_paragraph("{Describe the enhancement being requested.}")
    doc.add_paragraph("CLIENT Requirements", style="Heading 2")
    doc.add_paragraph("{Requirement}", style="List Paragraph")
    doc.add_paragraph("Additional Considerations:", style="Heading 2")
    doc.add_paragraph("{Consideration}", style="List Paragraph")

    for h in ["Solution Proposal", "Design Proposal", "Technical Requirements", "Workflow"]:
        doc.add_paragraph(h, style="Heading 1")
        doc.add_paragraph("{To be completed}")

    doc.add_paragraph("Scheduling and Cost", style="Heading 1")
    doc.add_paragraph("Estimated Start Date is To Be Determined")
    hours = _table(doc, 4, 3, header=["Feature", "Hours", "Cost"])
    for row, label in zip(hours.rows[1:], ["Database Work", "Backend Code", "Frontend Code"]):
        row.cells[0].text = label

    doc.add_paragraph("Threats and Considerations", style="Heading 1")
    doc.add_paragraph("{To be completed}")

    doc.add_paragraph("Testing Protocol", style="Heading 1")
    doc.add_paragraph(SOP_TEXT)

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))
    return path


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("spec_template.docx")
    print(f"Wrote {build(out)}")
