"""Typeset short Markdown manuscripts as PDF or DOCX."""
import argparse
import re
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape


def blocks(text):
    paragraph = []
    for line in text.splitlines() + [""]:
        line = line.strip()
        match = re.match(r"^(#{1,3}|>|[-*]|\d+\.)\s+(.+)$", line)
        if not line or match or line == r"\newpage":
            if paragraph:
                yield "body", " ".join(paragraph)
                paragraph.clear()
            if match:
                marker, content = match.groups()
                kind = {"#": "h1", "##": "h2", "###": "h3", ">": "quote"}.get(marker, "list")
                yield kind, content
            elif line:
                yield "break", ""
        else:
            paragraph.append(line)


def word(items):
    from docx import Document
    doc = Document()
    for kind, value in items:
        if kind == "break":
            doc.add_page_break()
        elif kind.startswith("h"):
            doc.add_heading(value, level=int(kind[1]))
        else:
            doc.add_paragraph(value, style={"quote": "Intense Quote", "list": "List Bullet"}.get(kind))
    out = BytesIO()
    doc.save(out)
    return out.getvalue()


def pdf(items, font=None):
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak

    family = "Times-Roman"
    if font:
        family = "BookFont"
        pdfmetrics.registerFont(TTFont(family, str(font)))
    styles = {}
    for kind, size in dict(h1=23, h2=17, h3=14, body=11, list=11, quote=11).items():
        styles[kind] = ParagraphStyle(kind, fontName=family, fontSize=size, leading=size * 1.4,
                                      leftIndent=16 if kind in ("quote", "list") else 0,
                                      spaceAfter=8, keepWithNext=kind.startswith("h"))
    story = []
    for kind, value in items:
        if kind == "break":
            story.append(PageBreak())
        else:
            prefix = "• " if kind == "list" else ""
            story.append(Paragraph(prefix + escape(value), styles[kind]))

    def footer(canvas, doc):
        canvas.setFont(family, 9)
        canvas.drawCentredString(doc.pagesize[0] / 2, 24, str(doc.page))

    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=(432, 648), leftMargin=48, rightMargin=48,
                            topMargin=50, bottomMargin=48, title="Manuscript")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return out.getvalue()


def build(source, fmt, font=None):
    source = Path(source)
    if fmt not in ("pdf", "docx") or source.suffix.lower() != ".md":
        raise ValueError("Expected Markdown input and pdf or docx output")
    items = list(blocks(source.read_text(encoding="utf-8-sig")))
    if not any(value for _, value in items):
        raise ValueError("Empty manuscript")
    data = pdf(items, font) if fmt == "pdf" else word(items)
    target = source.with_suffix("." + fmt)
    with target.open("xb") as file:
        file.write(data)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--format", choices=["pdf", "docx"], default="pdf")
    parser.add_argument("--font", help="PDF TrueType font with the required glyphs")
    args = parser.parse_args()
    if args.font and args.format != "pdf":
        parser.error("--font applies only to PDF")
    try:
        print(build(args.source, args.format, args.font))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
