from datetime import datetime, timedelta, timezone
import os
import re
import html
import reportlab

import markdown
from bs4 import BeautifulSoup, NavigableString, Tag

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    ListFlowable,
    ListItem,
    KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


# ==================================================
# 1. FONT REGISTRATION
# ==================================================

FONT_PATH = "C:/Windows/Fonts/"

def register_pdf_fonts():
    

    folder = "C:/Windows/Fonts/"
    files = ["arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"]

    # On Linux servers Arial is missing: use ReportLab's built-in Vera fonts
    if not os.path.exists(os.path.join(folder, files[0])):
        folder = os.path.join(os.path.dirname(reportlab.__file__), "fonts")
        files = ["Vera.ttf", "VeraBd.ttf", "VeraIt.ttf", "VeraBI.ttf"]

    names = ["Arial", "Arial-Bold", "Arial-Italic", "Arial-BoldItalic"]

    for name, filename in zip(names, files):
        pdfmetrics.registerFont(
            TTFont(name, os.path.join(folder, filename))
        )

    pdfmetrics.registerFontFamily(
        "Arial",
        normal="Arial",
        bold="Arial-Bold",
        italic="Arial-Italic",
        boldItalic="Arial-BoldItalic"
    )

    registered = pdfmetrics.getRegisteredFontNames()

    if "Arial" not in registered:
        raise FileNotFoundError(
            "Arial font not found in Windows Fonts folder."
        )

    pdfmetrics.registerFontFamily(
        "Arial",
        normal="Arial",
        bold="Arial-Bold",
        italic="Arial-Italic",
        boldItalic="Arial-BoldItalic"
    )


register_pdf_fonts()


# ==================================================
# 2. TEXT CLEANING
# ==================================================

def clean_pdf_text(text):

    text = str(text or "")

    replacements = {
        "\u2011": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2212": "-",
        "\u00A0": " ",
        "\u25A0": "-",
        "\u25AA": "-"
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text


# ==================================================
# 3. INLINE HTML TO REPORTLAB PARAGRAPH
# ==================================================

def inline_to_reportlab(element):

    if isinstance(element, NavigableString):
        return html.escape(clean_pdf_text(str(element)))

    if not isinstance(element, Tag):
        return ""

    tag = element.name.lower()

    content = "".join(
        inline_to_reportlab(child)
        for child in element.children
    )

    if tag in ("strong", "b"):
        return f"<b>{content}</b>"

    if tag in ("em", "i"):
        return f"<i>{content}</i>"

    if tag == "code":
        return (
            '<font name="Courier" color="#334155">'
            + content +
            '</font>'
        )

    if tag == "a":

        url = html.escape(
            clean_pdf_text(element.get("href", "")),
            quote=True
        )

        if url.startswith(("http://", "https://")):
            return (
                f'<link href="{url}" color="#2563EB">'
                f'{content}</link>'
            )

        return content

    if tag == "br":
        return "<br/>"

    if tag == "sup":
        return f"<super>{content}</super>"

    if tag == "sub":
        return f"<sub>{content}</sub>"

    return content


# ==================================================
# 4. PDF STYLES
# ==================================================

def create_pdf_styles():

    styles = getSampleStyleSheet()

    return {

        "title": ParagraphStyle(
            "ResearchTitle",
            parent=styles["Title"],
            fontName="Arial-Bold",
            fontSize=27,
            leading=33,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1F4E79"),
            spaceAfter=8
        ),

        "subtitle": ParagraphStyle(
            "ResearchSubtitle",
            parent=styles["Normal"],
            fontName="Arial",
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#64748B"),
            spaceAfter=20
        ),

        "h1": ParagraphStyle(
            "ResearchH1",
            parent=styles["Heading1"],
            fontName="Arial-Bold",
            fontSize=17,
            leading=22,
            textColor=colors.HexColor("#1F4E79"),
            spaceBefore=16,
            spaceAfter=9,
            keepWithNext=True
        ),

        "h2": ParagraphStyle(
            "ResearchH2",
            parent=styles["Heading2"],
            fontName="Arial-Bold",
            fontSize=13,
            leading=18,
            textColor=colors.HexColor("#2563A6"),
            spaceBefore=12,
            spaceAfter=7,
            keepWithNext=True
        ),

        "h3": ParagraphStyle(
            "ResearchH3",
            parent=styles["Heading3"],
            fontName="Arial-Bold",
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#334155"),
            spaceBefore=9,
            spaceAfter=5,
            keepWithNext=True
        ),

        "body": ParagraphStyle(
            "ResearchBody",
            parent=styles["BodyText"],
            fontName="Arial",
            fontSize=9.5,
            leading=15,
            textColor=colors.HexColor("#334155"),
            spaceAfter=8,
            splitLongWords=True,
            wordWrap="CJK"
        ),

        "small": ParagraphStyle(
            "ResearchSmall",
            parent=styles["BodyText"],
            fontName="Arial",
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#64748B"),
            splitLongWords=True,
            wordWrap="CJK"
        ),

        "table": ParagraphStyle(
            "ResearchTable",
            parent=styles["BodyText"],
            fontName="Arial",
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#334155"),
            splitLongWords=True,
            wordWrap="CJK"
        ),

        "table_header": ParagraphStyle(
            "ResearchTableHeader",
            parent=styles["BodyText"],
            fontName="Arial-Bold",
            fontSize=8,
            leading=11,
            textColor=colors.white
        ),

        "quote": ParagraphStyle(
            "ResearchQuote",
            parent=styles["BodyText"],
            fontName="Arial-Italic",
            fontSize=9,
            leading=14,
            leftIndent=15,
            textColor=colors.HexColor("#475569"),
            spaceAfter=10
        )
    }


# ==================================================
# 5. MARKDOWN TABLE CONVERTER
# ==================================================

def convert_markdown_table(table_tag, styles):

    rows = []

    for row_index, tr in enumerate(table_tag.find_all("tr")):

        cells = []

        for cell in tr.find_all(["th", "td"], recursive=False):

            cell_text = inline_to_reportlab(cell)

            style = (
                styles["table_header"]
                if cell.name == "th"
                else styles["table"]
            )

            cells.append(
                Paragraph(cell_text or " ", style)
            )

        if cells:
            rows.append(cells)

    if not rows:
        return None

    max_columns = max(len(row) for row in rows)

    for row in rows:
        while len(row) < max_columns:
            row.append(Paragraph(" ", styles["table"]))

    available_width = A4[0] - 90
    column_width = available_width / max_columns

    pdf_table = Table(
        rows,
        colWidths=[column_width] * max_columns,
        repeatRows=1,
        hAlign="LEFT"
    )

    pdf_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#1F4E79")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            (
                "BACKGROUND",
                (0, 1),
                (-1, -1),
                colors.HexColor("#F8FAFC")
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#CBD5E1")
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                6
            ),
            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                6
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                7
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                7
            )
        ])
    )

    return pdf_table


# ==================================================
# 6. MARKDOWN TO PDF FLOWABLES
# ==================================================

def markdown_to_flowables(report, styles):

    html_content = markdown.markdown(
        clean_pdf_text(report),
        extensions=[
            "tables",
            "fenced_code",
            "sane_lists",
            "nl2br"
        ]
    )

    soup = BeautifulSoup(
        html_content,
        "html.parser"
    )

    story = []

    for element in soup.contents:

        if isinstance(element, NavigableString):
            continue

        if not isinstance(element, Tag):
            continue

        tag = element.name.lower()

        # Headings
        if tag in ("h1", "h2", "h3"):

            style = styles[tag]

            story.append(
                Paragraph(
                    inline_to_reportlab(element),
                    style
                )
            )

        # Paragraphs
        elif tag == "p":

            story.append(
                Paragraph(
                    inline_to_reportlab(element),
                    styles["body"]
                )
            )

        # Tables
        elif tag == "table":

            table = convert_markdown_table(
                element,
                styles
            )

            if table:
                story.append(table)
                story.append(Spacer(1, 12))

        # Lists
        elif tag in ("ul", "ol"):

            items = []

            for li in element.find_all("li", recursive=False):

                item_text = inline_to_reportlab(li)

                items.append(
                    ListItem(
                        Paragraph(
                            item_text,
                            styles["body"]
                        ),
                        leftIndent=12
                    )
                )

            if items:

                bullet_type = (
                    "bullet" if tag == "ul" else "1"
                )

                story.append(
                    ListFlowable(
                        items,
                        bulletType=bullet_type,
                        # "•" for bullet lists, numbers for numbered lists
                        start="•" if tag == "ul" else "1",
                        leftIndent=20,
                        bulletFontName="Arial",
                        bulletFontSize=8,
                        spaceAfter=8
                    )
                )

        # Blockquotes
        elif tag == "blockquote":

            story.append(
                Paragraph(
                    inline_to_reportlab(element),
                    styles["quote"]
                )
            )

        # Code blocks
        elif tag == "pre":

            code_text = clean_pdf_text(
                element.get_text()
            )

            code_style = ParagraphStyle(
                "CodeBlock",
                parent=styles["small"],
                fontName="Courier",
                backColor=colors.HexColor("#F1F5F9"),
                borderPadding=7,
                leading=12
            )

            story.append(
                Paragraph(
                    html.escape(code_text).replace(
                        "\n", "<br/>"
                    ),
                    code_style
                )
            )

            story.append(Spacer(1, 8))

        # Horizontal line
        elif tag == "hr":

            story.append(
                HRFlowable(
                    width="100%",
                    thickness=0.6,
                    color=colors.HexColor("#CBD5E1"),
                    spaceBefore=8,
                    spaceAfter=8
                )
            )

    return story


# ==================================================
# 7. HEADER AND FOOTER
# ==================================================

def add_page_header_footer(canvas, document):

    canvas.saveState()

    page_width, page_height = A4

    # Header
    canvas.setFont("Arial-Bold", 9)
    canvas.setFillColor(
        colors.HexColor("#1F4E79")
    )

    canvas.drawString(
        45,
        page_height - 25,
        "ResearchIQ"
    )

    canvas.setStrokeColor(
        colors.HexColor("#CBD5E1")
    )

    canvas.line(
        45,
        page_height - 32,
        page_width - 45,
        page_height - 32
    )

    # Footer
    canvas.setFont("Arial", 8)
    canvas.setFillColor(
        colors.HexColor("#64748B")
    )

    canvas.line(
        45,
        35,
        page_width - 45,
        35
    )

    canvas.drawString(
        45,
        22,
        "AI-Powered Research & Evidence Verification"
    )

    canvas.drawRightString(
        page_width - 45,
        22,
        f"Page {document.page}"
    )

    canvas.restoreState()


# ==================================================
# 8. MAIN PDF GENERATOR
# ==================================================

def generate_research_pdf(
    question,
    report,
    verification,
    filename
):

    verification = verification or {}

    styles = create_pdf_styles()

    document = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=55,
        bottomMargin=50,
        title="ResearchIQ Research Report",
        author="ResearchIQ",
        subject=clean_pdf_text(question)
    )

    story = []

    # --------------------------------------------------
    # COVER / TITLE
    # --------------------------------------------------

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "ResearchIQ",
            styles["title"]
        )
    )

    story.append(
        Paragraph(
            "AI-Powered Research & Evidence Verification Report",
            styles["subtitle"]
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1.2,
            color=colors.HexColor("#2563A6"),
            spaceAfter=18
        )
    )

    # Research question
    story.append(
        Paragraph(
            "Research Question",
            styles["h2"]
        )
    )

    story.append(
        Paragraph(
            html.escape(
                clean_pdf_text(question)
            ),
            styles["body"]
        )
    )

    india_time = timezone(timedelta(hours=5, minutes=30))

    generated_time = datetime.now(india_time).strftime(
        "%d %B %Y, %I:%M %p"
    )

    story.append(
        Paragraph(
            f"<b>Generated on:</b> {generated_time}",
            styles["small"]
        )
    )

    story.append(Spacer(1, 15))

    # --------------------------------------------------
    # RESEARCH FINDINGS
    # --------------------------------------------------

    story.append(
        Paragraph(
            "Research Findings",
            styles["h1"]
        )
    )

    story.extend(
        markdown_to_flowables(
            report or "",
            styles
        )
    )

    story.append(Spacer(1, 15))

    # --------------------------------------------------
    # EVIDENCE VERIFICATION
    # --------------------------------------------------

    claims = verification.get("claims", [])

    if not isinstance(claims, list):
        claims = []

    total = len(claims)

    statuses = [
        str(claim.get("status", "")).upper()
        for claim in claims
        if isinstance(claim, dict)
    ]

    supported = statuses.count("SUPPORTED")
    partial = statuses.count("PARTIALLY SUPPORTED")
    contradicted = statuses.count("CONTRADICTED")
    insufficient = statuses.count("INSUFFICIENT EVIDENCE")

    # Same score as the dashboard (calculated in verifier.py)
    score = verification.get("quality_report", {}).get("quality_score", 0)

    story.append(
        Paragraph(
            "Evidence Verification",
            styles["h1"]
        )
    )

    summary_data = [
        [
            "Total Claims",
            "Supported",
            "Partially Supported",
            "Support Score"
        ],
        [
            str(total),
            str(supported),
            str(partial),
            f"{score}%"
        ]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[
            1.25 * inch,
            1.35 * inch,
            1.15 * inch,
            1.45 * inch
        ]
    )

    summary_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#1F4E79")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            (
                "BACKGROUND",
                (0, 1),
                (-1, 1),
                colors.HexColor("#EFF6FF")
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#CBD5E1")
            ),
            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, -1),
                "Arial"
            ),
            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                8
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Arial-Bold"
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                8
            )
        ])
    )

    story.append(summary_table)
    story.append(Spacer(1, 12))

    # Automatically generated summary
    summary_text = (
        f"Out of {total} claims: {supported} supported, "
        f"{partial} partially supported, {contradicted} contradicted "
        f"and {insufficient} with insufficient evidence."
    )

    story.append(
        Paragraph(
            summary_text,
            styles["body"]
        )
    )

    # --------------------------------------------------
    # CLAIM LEVEL VERIFICATION
    # --------------------------------------------------

    story.append(
        Paragraph(
            "Claim-Level Verification",
            styles["h1"]
        )
    )

    for index, claim in enumerate(claims, start=1):

        if not isinstance(claim, dict):
            continue

        claim_text = html.escape(
            clean_pdf_text(claim.get("claim", ""))
        )

        status = html.escape(
            clean_pdf_text(claim.get("status", "Unknown"))
        )

        evidence = html.escape(
            clean_pdf_text(
                claim.get(
                    "evidence_excerpt",
                    "Not available"
                )
            )
        )

        source_title = html.escape(
            clean_pdf_text(
                claim.get(
                    "source_title",
                    "Not available"
                )
            )
        )

        source_url = clean_pdf_text(
            claim.get(
                "source_url",
                "Not available"
            )
        )

        reason = html.escape(
            clean_pdf_text(
                claim.get(
                    "reason",
                    "Not available"
                )
            )
        )

        if source_url.startswith(("http://", "https://")):

            safe_url = html.escape(
                source_url,
                quote=True
            )

            source_display = (
                f'<link href="{safe_url}" color="#2563EB">'
                f'{html.escape(source_url)}</link>'
            )

        else:
            source_display = html.escape(source_url)

        claim_elements = [

            Paragraph(
                f"<b>Claim {index}:</b> {claim_text}",
                styles["body"]
            ),

            Paragraph(
                f"<b>Status:</b> {status}",
                styles["body"]
            ),

            Paragraph(
                f"<b>Evidence:</b> {evidence}",
                styles["body"]
            ),

            Paragraph(
                f"<b>Source:</b> {source_title}",
                styles["body"]
            ),

            Paragraph(
                f"<b>Source URL:</b> {source_display}",
                styles["small"]
            ),

            Paragraph(
                f"<b>Reason:</b> {reason}",
                styles["body"]
            ),

            Spacer(1, 10)
        ]

        story.extend(claim_elements)

    # --------------------------------------------------
    # DISCLAIMER
    # --------------------------------------------------

    story.append(
        HRFlowable(
            width="100%",
            thickness=0.5,
            color=colors.HexColor("#CBD5E1"),
            spaceBefore=10,
            spaceAfter=10
        )
    )

    disclaimer = (
        "<b>Disclaimer:</b> Supported claims count fully and partially "
        "supported claims count half. An AI model makes these judgments, "
        "so the score does not prove factual correctness. "
        "Check the original sources."
    )

    story.append(
        Paragraph(
            disclaimer,
            styles["small"]
        )
    )

    # --------------------------------------------------
    # BUILD PDF
    # --------------------------------------------------

    document.build(
        story,
        onFirstPage=add_page_header_footer,
        onLaterPages=add_page_header_footer
    )

    return filename
