from datetime import datetime
from io import BytesIO
import re

import fitz
from docx import Document as WordDocument
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from app.services.document_service import (
    build_review_checklist,
    extract_citations,
    extract_glossary,
    extract_reasoning_steps,
    extract_timeline,
    generate_legal_summary,
)
from app.services.legal_search_service import rank_legal_matches


SECTIONS = (
    ("Key facts", "facts"),
    ("Issues for review", "issues"),
    ("Laws and provisions", "laws"),
    ("Precedents mentioned", "precedents"),
    ("Reasoning passages", "reasoning"),
    ("Conclusion passages", "conclusion"),
)


def collect_brief_data(document, text: str) -> dict:
    analysis = extract_reasoning_steps(text)
    citations = extract_citations(text)
    timeline = extract_timeline(text)
    glossary = extract_glossary(text)
    issues = analysis.get("issues") or []
    return {
        "file_name": document.file_name,
        "case_name": document.case_name or "Not identified",
        "court": document.court or "Not identified",
        "year": document.year or "Not identified",
        "generated_date": datetime.now().strftime("%d %B %Y"),
        "summary": document.summary or generate_legal_summary(text),
        "analysis": analysis,
        "conference_questions": [
            f"What record or source passage supports this issue: {issue}"
            for issue in issues
        ] or [
            "Which factual disputes could change the legal analysis?",
            "Which dates, orders, or procedural steps need confirmation?",
        ],
        "citations": citations,
        "timeline": timeline,
        "glossary": glossary,
        "review_checklist": build_review_checklist(text, analysis, citations, timeline),
        "similar_cases": rank_legal_matches(text, top_k=8),
    }


def _items(data: dict, key: str) -> list[str]:
    return data.get("analysis", {}).get(key) or ["No passage was detected. Review this section in the original document."]


def _shade_cell(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def _style_table(table) -> None:
    table.style = "Light Shading Accent 1"
    for row in table.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(3)
                for run in paragraph.runs:
                    run.font.name = "Aptos"
                    run.font.size = Pt(9)


def create_docx_brief(data: dict) -> bytes:
    doc = WordDocument()
    section = doc.sections[0]
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.68)
    section.left_margin = Inches(0.78)
    section.right_margin = Inches(0.78)

    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor(43, 54, 64)
    normal.paragraph_format.space_after = Pt(5)
    for style_name, size, color in (("Title", 24, "17324D"), ("Heading 1", 15, "17324D"), ("Heading 2", 11, "A66A20")):
        style = doc.styles[style_name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run("LEGALLENS AI  |  DOCUMENT REVIEW")
    run.bold = True
    run.font.name = "Aptos"
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(95, 111, 126)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer.add_run("CONFIDENTIAL WORKING COPY  •  Verify all material against the original record")
    footer_run.font.size = Pt(8)
    footer_run.font.color.rgb = RGBColor(95, 111, 126)
    footer.add_run("   |   Page ")
    page_field = OxmlElement("w:fldSimple")
    page_field.set(qn("w:instr"), "PAGE")
    footer._p.append(page_field)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(3)
    title = p.add_run("CASE REVIEW BRIEF")
    title.bold = True
    title.font.name = "Aptos Display"
    title.font.size = Pt(24)
    title.font.color.rgb = RGBColor(23, 50, 77)
    subtitle = doc.add_paragraph("Prepared from an uploaded judgment for research and human review")
    subtitle.paragraph_format.space_after = Pt(14)
    for run in subtitle.runs:
        run.italic = True
        run.font.color.rgb = RGBColor(95, 111, 126)

    metadata = doc.add_table(rows=0, cols=2)
    metadata_data = (("CASE", data["case_name"]), ("COURT", data["court"]), ("YEAR", str(data["year"])), ("SOURCE DOCUMENT", data["file_name"]), ("PREPARED", data["generated_date"]))
    for label, value in metadata_data:
        cells = metadata.add_row().cells
        cells[0].text = label
        cells[1].text = str(value)
        _shade_cell(cells[0], "EAF0F5")
        if cells[0].paragraphs[0].runs:
            cells[0].paragraphs[0].runs[0].bold = True
    _style_table(metadata)

    doc.add_heading("Executive summary", level=1)
    doc.add_paragraph(data["summary"])

    for heading, key in SECTIONS:
        doc.add_heading(heading, level=1)
        for passage in _items(data, key):
            doc.add_paragraph(passage, style="List Bullet")

    doc.add_heading("Questions for the review conference", level=1)
    for question in data["conference_questions"]:
        doc.add_paragraph(question, style="List Bullet")

    doc.add_heading("Procedural timeline", level=1)
    if data["timeline"]:
        table = doc.add_table(rows=1, cols=2)
        table.rows[0].cells[0].text = "DATE DETECTED"
        table.rows[0].cells[1].text = "EVENT PASSAGE"
        for cell in table.rows[0].cells:
            _shade_cell(cell, "17324D")
            for run in cell.paragraphs[0].runs:
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
        for item in data["timeline"]:
            cells = table.add_row().cells
            cells[0].text = item["date"]
            cells[1].text = item["event"]
        _style_table(table)
    else:
        doc.add_paragraph("No full dates were detected. Review dates in the source manually.")

    doc.add_heading("Citation review", level=1)
    doc.add_paragraph("Automated pattern matches only. Confirm citation details and authority independently.")
    if data["citations"]:
        table = doc.add_table(rows=1, cols=3)
        for cell, label in zip(table.rows[0].cells, ("REFERENCE", "REVIEW STATUS", "CONTEXT / LOOKUP")):
            cell.text = label
            _shade_cell(cell, "17324D")
            for run in cell.paragraphs[0].runs:
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
        for item in data["citations"]:
            cells = table.add_row().cells
            cells[0].text = item["citation"]
            cells[1].text = item["status"]
            cells[2].text = f"{item['note']}\n{item.get('lookup_url', '')}\n{item.get('excerpt', '')}"
        _style_table(table)
    else:
        doc.add_paragraph("No likely citations were detected. Check the original document manually.")

    doc.add_heading("Plain-language glossary", level=1)
    if data["glossary"]:
        table = doc.add_table(rows=1, cols=2)
        table.rows[0].cells[0].text = "TERM"
        table.rows[0].cells[1].text = "GENERAL EXPLANATION"
        for cell in table.rows[0].cells:
            _shade_cell(cell, "17324D")
            for run in cell.paragraphs[0].runs:
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
        for item in data["glossary"]:
            cells = table.add_row().cells
            cells[0].text = item["term"]
            cells[1].text = item["definition"]
        _style_table(table)
    else:
        doc.add_paragraph("No terms from the built-in glossary were detected.")

    doc.add_heading("Human review checklist", level=1)
    for item in data["review_checklist"]:
        doc.add_paragraph(f"☐  {item['item']}", style="List Bullet")

    doc.add_heading("Candidate related cases", level=1)
    if data["similar_cases"]:
        for item in data["similar_cases"]:
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(f"{item['case_name']} ({item.get('court', 'Court not identified')}, {item.get('year', 'year not identified')})").bold = True
            p.add_run(f"\nMatched topics: {', '.join(item.get('matched_topics') or []) or 'not specified'}")
            p.add_run(f"\nReview status: {item.get('source_type', 'Candidate only; verify source')}")
            if item.get("source_record_url") or item.get("source_url"):
                p.add_run(f"\nSource: {item.get('source_record_url') or item.get('source_url')}")
    else:
        doc.add_paragraph("No candidate cases were found in the available library.")

    doc.add_heading("Important use note", level=1)
    warning = doc.add_paragraph()
    warning.paragraph_format.space_before = Pt(4)
    warning.paragraph_format.space_after = Pt(10)
    warning.add_run("This is an automated research aid, not legal advice or a court filing. Extracted passages, dates, summaries, glossary definitions, citations, and case matches may be incomplete or incorrect. Verify all material against the original judgment and authoritative records before relying on or circulating it.").bold = True

    output = BytesIO()
    doc.save(output)
    return output.getvalue()


def create_pdf_brief(data: dict) -> bytes:
    output = BytesIO()
    pdf = fitz.open()
    page_width, page_height = 612, 792
    margin_x, content_width = 52, 508
    y = 64
    page = pdf.new_page(width=page_width, height=page_height)
    font_regular = "helv"
    font_bold = "hebo"
    navy = (0.09, 0.20, 0.30)
    muted = (0.36, 0.43, 0.49)
    gold = (0.67, 0.42, 0.12)
    ink = (0.16, 0.20, 0.24)

    def new_page():
        nonlocal page, y
        page = pdf.new_page(width=page_width, height=page_height)
        y = 62

    def wrapped_lines(text: str, fontsize: float, fontname: str, width: float) -> list[str]:
        words = re.sub(r"\s+", " ", str(text)).split()
        lines, current = [], ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if current and fitz.get_text_length(candidate, fontname=fontname, fontsize=fontsize) > width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines or [""]

    def paragraph(text: str, fontsize: float = 9.5, color=ink, bold: bool = False, indent: float = 0, after: float = 7):
        nonlocal y
        fontname = font_bold if bold else font_regular
        lines = wrapped_lines(text, fontsize, fontname, content_width - indent)
        line_height = fontsize * 1.42
        needed = line_height * len(lines) + after
        if y + needed > page_height - 55:
            new_page()
        for line in lines:
            page.insert_text((margin_x + indent, y + fontsize), line, fontname=fontname, fontsize=fontsize, color=color)
            y += line_height
        y += after

    def heading(text: str):
        nonlocal y
        if y + 38 > page_height - 55:
            new_page()
        y += 8
        page.insert_text((margin_x, y + 12), text.upper(), fontname=font_bold, fontsize=11, color=navy)
        y += 20
        page.draw_line((margin_x, y), (margin_x + content_width, y), color=(0.82, 0.86, 0.89), width=0.7)
        y += 8

    # First-page masthead and case information.
    page.draw_rect(fitz.Rect(0, 0, page_width, 13), color=navy, fill=navy)
    page.insert_text((margin_x, 35), "LEGALLENS AI  /  DOCUMENT REVIEW", fontname=font_bold, fontsize=8, color=muted)
    page.insert_text((margin_x, 78), "CASE REVIEW BRIEF", fontname=font_bold, fontsize=22, color=navy)
    page.insert_text((margin_x, 98), "Prepared from an uploaded judgment for research and human review", fontname=font_regular, fontsize=9, color=muted)
    y = 118
    meta_text = f"CASE: {data['case_name']}\nCOURT: {data['court']}     YEAR: {data['year']}\nSOURCE DOCUMENT: {data['file_name']}     PREPARED: {data['generated_date']}"
    meta_lines = meta_text.splitlines()
    meta_height = 19 + 13 * len(meta_lines)
    page.draw_rect(fitz.Rect(margin_x, y, margin_x + content_width, y + meta_height), color=(0.87, 0.90, 0.92), fill=(0.96, 0.97, 0.98), width=0.7)
    for index, line in enumerate(meta_lines):
        page.insert_text((margin_x + 12, y + 15 + 13 * index), line, fontname=font_bold if index == 0 else font_regular, fontsize=8.2, color=navy if index == 0 else ink)
    y += meta_height + 8

    def finish_page_numbers():
        total = len(pdf)
        for index, current in enumerate(pdf):
            current.draw_line((margin_x, page_height - 40), (page_width - margin_x, page_height - 40), color=(0.82, 0.86, 0.89), width=0.6)
            current.insert_text((margin_x, page_height - 24), "CONFIDENTIAL WORKING COPY  ·  VERIFY AGAINST THE ORIGINAL RECORD", fontname=font_regular, fontsize=7, color=muted)
            current.insert_text((page_width - margin_x - 50, page_height - 24), f"Page {index + 1} of {total}", fontname=font_regular, fontsize=7, color=muted)

    heading("Executive summary")
    paragraph(data["summary"])
    for title, key in SECTIONS:
        heading(title)
        for item in _items(data, key):
            paragraph(f"•  {item}", indent=8, after=4)

    heading("Questions for the review conference")
    for question in data["conference_questions"]:
        paragraph(f"•  {question}", indent=8, after=4)

    heading("Procedural timeline")
    if data["timeline"]:
        for item in data["timeline"]:
            paragraph(item["date"], fontsize=9, color=gold, bold=True, after=1)
            paragraph(item["event"], indent=8, after=5)
    else:
        paragraph("No full dates were detected. Review dates in the source manually.")

    heading("Citation review")
    paragraph("Automated pattern matches only. Confirm citation details and authority independently.", fontsize=8.5, color=muted)
    if data["citations"]:
        for item in data["citations"]:
            paragraph(item["citation"], fontsize=9.5, color=navy, bold=True, after=1)
            paragraph(f"{item['status']} — {item['note']}", fontsize=8.5, after=2)
            paragraph(item.get("excerpt", ""), fontsize=8, color=muted, indent=8, after=2)
            if item.get("lookup_url"):
                paragraph(f"Lookup: {item['lookup_url']}", fontsize=7.5, color=muted, indent=8, after=6)
    else:
        paragraph("No likely citations were detected. Check the original document manually.")

    heading("Plain-language glossary")
    for item in data["glossary"] or [{"term": "No terms detected", "definition": "No terms from the built-in glossary were found."}]:
        paragraph(item["term"], fontsize=9, color=navy, bold=True, after=1)
        paragraph(item["definition"], fontsize=8.5, indent=8, after=5)

    heading("Human review checklist")
    for item in data["review_checklist"]:
        paragraph(f"[ ]  {item['item']}", fontsize=9, indent=4, after=4)

    heading("Candidate related cases")
    if data["similar_cases"]:
        for item in data["similar_cases"]:
            paragraph(f"{item['case_name']} ({item.get('court', 'Court not identified')}, {item.get('year', 'year not identified')})", fontsize=9, color=navy, bold=True, after=1)
            paragraph(f"Matched topics: {', '.join(item.get('matched_topics') or []) or 'not specified'}", fontsize=8.5, indent=8, after=1)
            paragraph(item.get("source_type", "Candidate only; verify source"), fontsize=8, color=muted, indent=8, after=2)
            source = item.get("source_record_url") or item.get("source_url")
            if source:
                paragraph(f"Source: {source}", fontsize=7.5, color=muted, indent=8, after=6)
    else:
        paragraph("No candidate cases were found in the available library.")

    heading("Important use note")
    paragraph("This is an automated research aid, not legal advice or a court filing. Extracted passages, dates, summaries, glossary definitions, citations, and case matches may be incomplete or incorrect. Verify all material against the original judgment and authoritative records before relying on or circulating it.", fontsize=8.5, color=navy, bold=True)

    finish_page_numbers()
    pdf.save(output, garbage=4, deflate=True)
    pdf.close()
    return output.getvalue()
