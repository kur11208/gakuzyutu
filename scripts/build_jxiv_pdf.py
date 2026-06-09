from __future__ import annotations

import csv
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
PAPER_MD = ROOT / "paper" / "jxiv_noapi_lm_preprint.md"
OUT_PDF = ROOT / "packages" / "jxiv_upload" / "jxiv_noapi_lm_preprint.pdf"
FONT_SERIF = "C:/Windows/Fonts/NotoSerifJP-VF.ttf"
FONT_SANS = "C:/Windows/Fonts/NotoSansJP-VF.ttf"


def register_fonts() -> tuple[str, str]:
    pdfmetrics.registerFont(TTFont("NotoSerifJP", FONT_SERIF))
    pdfmetrics.registerFont(TTFont("NotoSansJP", FONT_SANS))
    return "NotoSerifJP", "NotoSansJP"


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("**", "")
    )


def inline_markup(text: str) -> str:
    text = esc(text)
    text = re.sub(r"\[([0-9]+)\]", r"<sup>[\1]</sup>", text)
    return text


def build_styles(serif: str, sans: str) -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName=sans,
            fontSize=17,
            leading=23,
            alignment=TA_CENTER,
            wordWrap="CJK",
            spaceAfter=7,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            parent=base["Normal"],
            fontName=sans,
            fontSize=10,
            leading=14,
            alignment=TA_CENTER,
            wordWrap="CJK",
            spaceAfter=8,
        ),
        "author": ParagraphStyle(
            "author",
            parent=base["Normal"],
            fontName=serif,
            fontSize=10,
            leading=15,
            alignment=TA_CENTER,
            wordWrap="CJK",
            spaceAfter=2,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName=sans,
            fontSize=13,
            leading=17,
            spaceBefore=9,
            spaceAfter=5,
            wordWrap="CJK",
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName=serif,
            fontSize=9.3,
            leading=14,
            firstLineIndent=9,
            alignment=TA_JUSTIFY,
            wordWrap="CJK",
            spaceAfter=4,
        ),
        "body_noindent": ParagraphStyle(
            "body_noindent",
            parent=base["BodyText"],
            fontName=serif,
            fontSize=9.3,
            leading=14,
            alignment=TA_LEFT,
            wordWrap="CJK",
            spaceAfter=4,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["BodyText"],
            fontName=serif,
            fontSize=8.2,
            leading=11,
            wordWrap="CJK",
        ),
    }


def render_table(lines: list[str], styles: dict[str, ParagraphStyle]) -> Table:
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(set(c) <= {"-", ":"} for c in cells):
            continue
        rows.append([Paragraph(inline_markup(c), styles["small"]) for c in cells])
    col_widths = None
    if rows and len(rows[0]) == 2:
        col_widths = [42 * mm, 132 * mm]
    elif rows and len(rows[0]) == 7:
        col_widths = [34 * mm, 12 * mm, 25 * mm, 25 * mm, 27 * mm, 26 * mm, 25 * mm]
    table = Table(rows, colWidths=col_widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "NotoSerifJP"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAEAEA")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#777777")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return table


def parse_markdown(md: str, styles: dict[str, ParagraphStyle]) -> list:
    story = []
    lines = md.splitlines()
    i = 0

    # Title block.
    title = lines[0].lstrip("# ").strip()
    story.append(Paragraph(inline_markup(title), styles["title"]))
    i = 2
    story.append(Paragraph(inline_markup(lines[i].strip()), styles["subtitle"]))
    i += 2
    while i < len(lines) and not lines[i].startswith("## "):
        if lines[i].strip():
            story.append(Paragraph(inline_markup(lines[i].strip()), styles["author"]))
        i += 1
    story.append(Spacer(1, 5 * mm))

    para: list[str] = []
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            if para:
                story.append(Paragraph(inline_markup("".join(para)), styles["body"]))
                para = []
            story.append(Paragraph(inline_markup(line[3:].strip()), styles["h1"]))
            i += 1
            continue
        if line.startswith("|"):
            if para:
                story.append(Paragraph(inline_markup("".join(para)), styles["body"]))
                para = []
            t_lines = []
            while i < len(lines) and lines[i].startswith("|"):
                t_lines.append(lines[i])
                i += 1
            story.append(render_table(t_lines, styles))
            story.append(Spacer(1, 3 * mm))
            continue
        if not line.strip():
            if para:
                text = "".join(para).strip()
                style = styles["body_noindent"] if text.startswith("**") or re.match(r"^[0-9]+\\.", text) else styles["body"]
                story.append(Paragraph(inline_markup(text), style))
                para = []
            i += 1
            continue
        para.append(line.strip())
        i += 1

    if para:
        story.append(Paragraph(inline_markup("".join(para)), styles["body"]))
    return story


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("NotoSerifJP", 8)
    canvas.drawCentredString(A4[0] / 2, 10 * mm, f"- {doc.page} -")
    canvas.restoreState()


def main() -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    serif, sans = register_fonts()
    styles = build_styles(serif, sans)
    story = parse_markdown(PAPER_MD.read_text(encoding="utf-8"), styles)
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=17 * mm,
        title="外部API非依存の証拠検証付きRAGによる日本語質問応答の未支持主張抑制",
        author="Hiromasa Kurihara",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(OUT_PDF)


if __name__ == "__main__":
    main()
