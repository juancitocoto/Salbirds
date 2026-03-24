"""
Book Formatter — reads a Word manuscript (.docx) and outputs a
properly formatted .docx in industry-standard style for:
  • Novels
  • Short Stories
  • Children's Books
"""
from __future__ import annotations

import re
from enum import Enum
from pathlib import Path
from typing import List, Tuple

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from agent.models import BookFormatterConfig, BookType


# ---------------------------------------------------------------------------
# Paragraph classification
# ---------------------------------------------------------------------------

class ParaKind(str, Enum):
    TITLE = "title"
    AUTHOR = "author"
    CHAPTER = "chapter"
    SCENE_BREAK = "scene_break"
    BODY = "body"
    BLANK = "blank"


_CHAPTER_RE = re.compile(
    r"^(chapter|ch\.?|part|prologue|epilogue|interlude|section)\b",
    re.IGNORECASE,
)
_SCENE_BREAK_RE = re.compile(r"^[\*\#\-~=]{1,5}$")


def _classify(text: str, index: int) -> ParaKind:
    stripped = text.strip()
    if not stripped:
        return ParaKind.BLANK
    if _SCENE_BREAK_RE.match(stripped):
        return ParaKind.SCENE_BREAK
    if _CHAPTER_RE.match(stripped):
        return ParaKind.CHAPTER
    return ParaKind.BODY


# ---------------------------------------------------------------------------
# Read input manuscript
# ---------------------------------------------------------------------------

def read_manuscript(path: str) -> List[Tuple[str, ParaKind]]:
    """Extract paragraphs from a .docx file and classify each one."""
    doc = Document(path)
    paragraphs: List[Tuple[str, ParaKind]] = []

    for i, para in enumerate(doc.paragraphs):
        text = para.text
        style_name = (para.style.name or "").lower()

        # Honour explicit heading styles from the source document
        if "heading 1" in style_name or "title" in style_name:
            kind = ParaKind.CHAPTER
        elif "heading 2" in style_name or "subtitle" in style_name:
            kind = ParaKind.CHAPTER
        else:
            kind = _classify(text, i)

        paragraphs.append((text, kind))

    return paragraphs


# ---------------------------------------------------------------------------
# Helpers for building the output document
# ---------------------------------------------------------------------------

def _set_margins(doc: Document, top: float, bottom: float, left: float, right: float) -> None:
    """Set page margins in inches."""
    for section in doc.sections:
        section.top_margin = Inches(top)
        section.bottom_margin = Inches(bottom)
        section.left_margin = Inches(left)
        section.right_margin = Inches(right)


def _add_page_number(doc: Document) -> None:
    """Add page numbers to the footer (centre-aligned)."""
    for section in doc.sections:
        footer = section.footer
        para = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run()
        # Insert the PAGE field
        fld = OxmlElement("w:fldChar")
        fld.set(qn("w:fldCharType"), "begin")
        run._r.append(fld)

        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = " PAGE "
        run._r.append(instr)

        fld2 = OxmlElement("w:fldChar")
        fld2.set(qn("w:fldCharType"), "end")
        run._r.append(fld2)


def _add_running_header(doc: Document, title: str, author: str) -> None:
    """Add a running header: Author / Title — right-aligned."""
    header_text = f"{author} / {title}" if author and title else (title or author)
    for section in doc.sections:
        header = section.header
        para = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
        para.clear()
        para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = para.add_run(header_text)
        run.font.size = Pt(10)
        run.font.italic = True


def _set_para_font(para, font_name: str, font_size: float, bold: bool = False,
                   italic: bool = False, color: RGBColor | None = None) -> None:
    for run in para.runs:
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        if color:
            run.font.color.rgb = color


def _apply_line_spacing(para, spacing: float) -> None:
    """Apply line spacing (e.g. 2.0 = double)."""
    pPr = para._p.get_or_add_pPr()
    spacing_el = OxmlElement("w:spacing")
    spacing_el.set(qn("w:line"), str(int(spacing * 240)))
    spacing_el.set(qn("w:lineRule"), "auto")
    pPr.append(spacing_el)


# ---------------------------------------------------------------------------
# Build formatted documents
# ---------------------------------------------------------------------------

def _build_novel_or_short_story(
    paragraphs: List[Tuple[str, ParaKind]],
    config: BookFormatterConfig,
) -> Document:
    """
    Industry-standard manuscript format:
    • Times New Roman (or chosen font) 12pt
    • Double-spaced
    • 1-inch margins
    • Chapter headings centred on a new page
    • First-line indent 0.5" for body paragraphs
    • Scene breaks rendered as centred   #
    • Running header + page numbers
    """
    doc = Document()
    _set_margins(doc, 1.0, 1.0, 1.0, 1.0)

    font = config.font or "Times New Roman"
    body_size = 12.0
    spacing = 2.0  # double-spaced

    # --- Title page ---
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_para.add_run("\n\n\n" + (config.title or "Untitled"))
    run.font.name = font
    run.font.size = Pt(24)
    run.bold = True
    _apply_line_spacing(title_para, 1.0)

    if config.author:
        by_para = doc.add_paragraph()
        by_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = by_para.add_run(f"\nby {config.author}")
        run.font.name = font
        run.font.size = Pt(14)
        _apply_line_spacing(by_para, 1.0)

    doc.add_page_break()

    # --- Body ---
    first_body_after_chapter = False

    for text, kind in paragraphs:
        stripped = text.strip()

        if kind == ParaKind.BLANK:
            continue  # collapsed — double-spacing handles visual gaps

        if kind in (ParaKind.CHAPTER, ParaKind.TITLE):
            doc.add_page_break()
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(stripped.upper() if stripped else "")
            run.font.name = font
            run.font.size = Pt(body_size)
            run.bold = True
            _apply_line_spacing(para, spacing)
            # blank line after heading
            sep = doc.add_paragraph()
            _apply_line_spacing(sep, spacing)
            first_body_after_chapter = True
            continue

        if kind == ParaKind.SCENE_BREAK:
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run("#")
            run.font.name = font
            run.font.size = Pt(body_size)
            _apply_line_spacing(para, spacing)
            first_body_after_chapter = True  # no indent after scene break
            continue

        # Body paragraph
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(stripped)
        run.font.name = font
        run.font.size = Pt(body_size)
        _apply_line_spacing(para, spacing)

        # First paragraph after chapter/scene break: no indent
        if first_body_after_chapter:
            para.paragraph_format.first_line_indent = Inches(0)
            first_body_after_chapter = False
        else:
            para.paragraph_format.first_line_indent = Inches(0.5)

    if config.include_running_header:
        _add_running_header(doc, config.title or "Untitled", config.author or "")
    if config.include_page_numbers:
        _add_page_number(doc)

    return doc


def _build_childrens_book(
    paragraphs: List[Tuple[str, ParaKind]],
    config: BookFormatterConfig,
) -> Document:
    """
    Children's book layout:
    • Larger, friendly font (Calibri or chosen)
    • 1.5-spaced
    • Wider margins for illustrations
    • Each 'page' separated by a page break (scene break = new page)
    • Centred text option
    • Page numbers
    """
    doc = Document()
    _set_margins(doc, 1.25, 1.25, 1.25, 1.25)

    font = config.font or "Calibri"
    title_size = 28.0
    body_size = 18.0 if config.large_print else 16.0
    alignment = WD_ALIGN_PARAGRAPH.CENTER if config.center_text else WD_ALIGN_PARAGRAPH.LEFT
    spacing = 1.5

    # --- Title page ---
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_para.add_run("\n\n" + (config.title or "Untitled"))
    run.font.name = font
    run.font.size = Pt(title_size)
    run.bold = True
    _apply_line_spacing(title_para, 1.0)

    if config.author:
        by_para = doc.add_paragraph()
        by_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = by_para.add_run(f"\nWritten by {config.author}")
        run.font.name = font
        run.font.size = Pt(14)
        _apply_line_spacing(by_para, 1.0)

    doc.add_page_break()

    for text, kind in paragraphs:
        stripped = text.strip()

        if kind == ParaKind.BLANK:
            continue

        if kind in (ParaKind.CHAPTER, ParaKind.TITLE):
            doc.add_page_break()
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(stripped)
            run.font.name = font
            run.font.size = Pt(20)
            run.bold = True
            _apply_line_spacing(para, spacing)
            continue

        if kind == ParaKind.SCENE_BREAK:
            # In a children's book, scene breaks = new page
            doc.add_page_break()
            continue

        para = doc.add_paragraph()
        para.alignment = alignment
        run = para.add_run(stripped)
        run.font.name = font
        run.font.size = Pt(body_size)
        _apply_line_spacing(para, spacing)

    if config.include_page_numbers:
        _add_page_number(doc)

    return doc


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def format_manuscript(config: BookFormatterConfig) -> Path:
    """
    Read the manuscript at config.manuscript_path, apply formatting based on
    config.book_type, and save the result. Returns the output Path.
    """
    paragraphs = read_manuscript(config.manuscript_path)

    if config.book_type == BookType.CHILDRENS_BOOK:
        doc = _build_childrens_book(paragraphs, config)
    else:
        doc = _build_novel_or_short_story(paragraphs, config)

    from pathlib import Path as _Path
    from datetime import datetime
    import re as _re

    output_dir = _Path(__file__).parent.parent / "output"
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = _re.sub(r"[^\w\-]", "_", (config.title or "manuscript").lower())
    filename = f"formatted_{config.book_type.value}_{safe_title}_{timestamp}.docx"
    output_path = output_dir / filename
    doc.save(str(output_path))

    return output_path
