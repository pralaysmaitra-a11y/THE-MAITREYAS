#!/usr/bin/env python3
"""Generate the viewership PPTX, companion DOCX, and offline Plotly dashboard."""

import json
import tempfile
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches as PptxInches
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "viewership_traffic.json"
README_PATH = ROOT / "README.md"
LICENSE_PATH = ROOT / "LICENSE"
PPTX_PATH = ROOT / "viewership_details.pptx"
DOCX_PATH = ROOT / "viewership_companion.docx"
HTML_PATH = ROOT / "viewership_dashboard.html"
W, H = 1600, 900
NAVY = "#12243a"
NAVY2 = "#1c3551"
BLUE = "#3e7df5"
MINT = "#5cd7b5"
PALE = "#edf3f8"
WHITE = "#ffffff"
INK = "#162b43"
MUTED = "#65768c"


def load_traffic():
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    start = date.fromisoformat(payload["window_start"])
    end = date.fromisoformat(payload["window_end"])
    days = (end - start).days + 1
    expected = [(start.fromordinal(start.toordinal() + n)).isoformat() for n in range(days)]
    if days != 14 or days != payload["window_days"]:
        raise ValueError("The traffic snapshot must cover exactly its declared 14-day window.")
    if [row["date"] for row in payload["daily"]] != expected:
        raise ValueError("Traffic snapshot dates are missing, duplicated, or out of order.")
    metric_names = ("views", "unique_views", "clones", "unique_cloners")
    if any(row[key] != 0 for row in payload["daily"] for key in metric_names):
        raise ValueError("Refusing to generate artifacts from metrics that differ from the verified snapshot.")
    return payload


def font(size, bold=False):
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf"]
        if bold
        else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/Library/Fonts/Arial.ttf"]
    )
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            pass
    return ImageFont.load_default()


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def base_slide(title, eyebrow, dark=False):
    bg = Image.new("RGB", (W, H), NAVY if dark else PALE)
    d = ImageDraw.Draw(bg)
    if dark:
        d.ellipse((1110, -180, 1770, 490), fill=NAVY2)
        d.ellipse((1320, 495, 1660, 835), outline="#294663", width=2)
        for i in range(8):
            x = 1190 + i * 57
            d.line((x, 0, x - 350, 390), fill="#1e3b58", width=1)
    d.text((82, 44), eyebrow.upper(), font=font(18, True), fill=MINT if dark else BLUE)
    d.text((82, 92), title, font=font(44, True), fill=WHITE if dark else INK)
    rounded(d, (1250, 45, 1517, 103), 18, "#213953" if dark else "#ffffff")
    d.text((1273, 64), "OPEN INTERACTIVE HTML  >", font=font(13, True), fill=WHITE if dark else BLUE)
    d.line((82, 836, 1518, 836), fill="#34506b" if dark else "#d7e1eb", width=2)
    d.text((82, 852), "GITHUB REPOSITORY TRAFFIC  ·  16–29 DEC 2026  ·  14 DAYS", font=font(13, True), fill="#aab9ca" if dark else MUTED)
    d.text((1280, 852), "THE-MAITREYAS", font=font(13, True), fill="#aab9ca" if dark else MUTED)
    return bg, d


def badge(draw, xy, text, dark=False):
    x, y = xy
    rounded(draw, (x, y, x + 244, y + 42), 16, "#204b4c" if dark else "#d9f6ec")
    draw.ellipse((x + 17, y + 14, x + 31, y + 28), fill=MINT)
    draw.text((x + 43, y + 12), text, font=font(14, True), fill="#c6ffeb" if dark else "#176554")


def draw_cover(payload):
    im, d = base_slide("A quieter kind of signal", "Repository viewership · a 14-day snapshot", True)
    badge(d, (84, 180), "NO ACTIVITY REPORTED")
    d.text((84, 272), "Four measures. Four zeros.", font=font(36, True), fill=WHITE)
    d.text((84, 330), "Views, unique views, clones, and unique cloners.", font=font(22), fill="#c1ccda")
    d.text((84, 387), "A precise snapshot of GitHub repository traffic.", font=font(22), fill="#c1ccda")
    # Four small connected nodes make the overview legible without implying volume.
    points = [(116, 557), (370, 557), (624, 557), (878, 557)]
    d.line((points[0][0], 583, points[-1][0], 583), fill="#55718b", width=3)
    titles = ["VIEWS", "UNIQUE VIEWS", "CLONES", "UNIQUE CLONERS"]
    for (x, y), label in zip(points, titles):
        d.ellipse((x, y, x + 54, y + 54), fill=NAVY2, outline=MINT, width=3)
        d.text((x + 19, y + 10), "0", font=font(28, True), fill=WHITE)
        d.text((x - 3, y + 76), label, font=font(13, True), fill="#d2deea")
    d.text((84, 714), "A dedication to", font=font(17), fill="#aebdcd")
    d.text((84, 747), "Mr. Prakash Chandra Maitra  ·  Mrs. Atashi Maitra", font=font(24, True), fill=WHITE)
    return im


def draw_overview(payload):
    im, d = base_slide("The whole picture, at a glance", "01 / Overview")
    badge(d, (82, 166), "0 EVENTS REPORTED")
    labels = [
        ("VIEWS", "0", "Repository page views"),
        ("UNIQUE VIEWS", "0", "Distinct viewers"),
        ("CLONES", "0", "Repository clones"),
        ("UNIQUE CLONERS", "0", "Distinct cloners"),
    ]
    x0, y0, card_w, gap = 82, 248, 338, 132
    for i, (label, value, caption) in enumerate(labels):
        x = x0 + i * (card_w + gap)
        rounded(d, (x, y0, x + card_w, y0 + 218), 22, WHITE)
        d.text((x + 28, y0 + 29), label, font=font(16, True), fill=MUTED)
        d.text((x + 28, y0 + 76), value, font=font(62, True), fill=BLUE)
        d.text((x + 28, y0 + 161), caption, font=font(16), fill=INK)
    rounded(d, (82, 515, 1518, 770), 22, NAVY)
    d.text((116, 548), "ONE REPORTING WINDOW", font=font(16, True), fill=MINT)
    d.text((116, 588), "16–29 December 2026", font=font(31, True), fill=WHITE)
    d.text((116, 638), "GitHub repository traffic API · 14 consecutive days", font=font(18), fill="#c1ccda")
    # Accurate zero baseline, no fabricated points or volume scale.
    x_left, x_right, y_base = 745, 1460, 696
    d.line((x_left, y_base, x_right, y_base), fill="#7890a8", width=2)
    for i, row in enumerate(payload["daily"]):
        x = x_left + i * ((x_right - x_left) / 13)
        d.ellipse((x - 5, y_base - 5, x + 5, y_base + 5), fill=MINT)
        if i in (0, 3, 6, 9, 13):
            d.text((x - 34, y_base + 22), row["date"][5:], font=font(12), fill="#d6e0ea")
    d.text((745, 610), "DAILY VIEWS & CLONES", font=font(13, True), fill="#c1ccda")
    return im


def draw_plot(payload, title, eyebrow, primary_label, unique_label):
    im, d = base_slide(title, eyebrow)
    d.text((82, 166), "Daily counts · 14 dates · every reported value is zero", font=font(18), fill=MUTED)
    rounded(d, (82, 220, 1518, 720), 22, WHITE)
    left, right, top, base = 152, 1455, 306, 610
    # The zero baseline is the honest representation of these data; the faint
    # upper guide is a visual reference only and is labeled as such.
    d.line((left, base, right, base), fill="#8191a4", width=2)
    d.line((left, top, right, top), fill="#e8eef4", width=2)
    d.text((99, top - 8), "1", font=font(13), fill=MUTED)
    d.text((99, base - 12), "0", font=font(13), fill=MUTED)
    d.text((85, 255), primary_label.upper(), font=font(13, True), fill=BLUE)
    d.text((261, 255), unique_label.upper(), font=font(13, True), fill="#208d73")
    for i, row in enumerate(payload["daily"]):
        x = left + i * ((right - left) / 13)
        d.line((x, top, x, base), fill="#f3f6f9", width=1)
        # A zero-height bar sits exactly on the axis; the open marker makes the
        # zero visible without inventing a positive bar.
        d.ellipse((x - 6, base - 6, x + 6, base + 6), fill=WHITE, outline=BLUE, width=3)
        d.ellipse((x - 3, base - 3, x + 3, base + 3), fill="#208d73")
        if i % 2 == 0 or i == len(payload["daily"]) - 1:
            d.text((x - 29, base + 25), row["date"][5:], font=font(12), fill=MUTED)
        d.text((x - 6, base - 38), "0", font=font(12, True), fill=INK)
    d.text((112, 665), "VALUE SCALE: 0–1 EVENT (REFERENCE GUIDE ONLY)", font=font(12, True), fill=MUTED)
    rounded(d, (82, 742, 1518, 798), 15, "#e4f7f1")
    d.text((108, 760), "No views or clones were reported for any date in this window.", font=font(17, True), fill="#176554")
    return im


def draw_context(payload):
    im, d = base_slide("Read the signal in context", "03 / Scope & interpretation")
    sections = [
        ("WHAT THIS MEASURES", "GitHub repository page views and clone activity, including their unique counts."),
        ("WHAT THE WINDOW MEANS", "The repository traffic endpoint provides a rolling 14-day view. This snapshot covers 16–29 December 2026."),
        ("WHAT ZERO DOES NOT MEAN", "It is not a lifetime total, a measure of every website visitor, or an estimate of audience outside GitHub."),
    ]
    y = 185
    for heading, body in sections:
        rounded(d, (82, y, 1518, y + 136), 20, WHITE)
        d.rounded_rectangle((82, y, 95, y + 136), radius=7, fill=BLUE)
        d.text((124, y + 22), heading, font=font(15, True), fill=BLUE)
        d.text((124, y + 58), body, font=font(20), fill=INK)
        y += 158
    rounded(d, (82, 676, 1518, 790), 20, NAVY)
    d.text((116, 698), "INTERACTIVITY NOTE", font=font(14, True), fill=MINT)
    d.text((116, 730), "Use the linked HTML dashboard for live hover, zoom, pan, and date filtering.", font=font(18), fill=WHITE)
    return im


def draw_dedication(payload):
    im, d = base_slide("With love and gratitude", "A dedication", True)
    d.text((84, 222), "Dedicated to", font=font(25), fill="#c1ccda")
    d.text((84, 286), "Mr. Prakash Chandra Maitra", font=font(42, True), fill=WHITE)
    d.text((84, 355), "and", font=font(23), fill=MINT)
    d.text((84, 410), "Mrs. Atashi Maitra", font=font(42, True), fill=WHITE)
    d.line((84, 506, 718, 506), fill="#55718b", width=2)
    d.text((84, 546), "A small record, made with care.", font=font(22), fill="#c1ccda")
    d.text((84, 600), "Explore the data and its daily detail in the", font=font(19), fill="#c1ccda")
    d.text((84, 636), "interactive HTML dashboard linked above.", font=font(19), fill="#c1ccda")
    rounded(d, (1050, 270, 1390, 610), 170, "#1c3551", outline="#5cd7b5", width=3)
    d.ellipse((1132, 352, 1308, 528), outline=MINT, width=3)
    d.text((1194, 394), "0", font=font(62, True), fill=WHITE)
    d.text((1158, 477), "REPORTED", font=font(13, True), fill="#c1ccda")
    return im


def add_hyperlink(paragraph, text, target):
    rel_id = paragraph.part.relate_to(
        target,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "3478F6")
    properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(underline)
    run.append(properties)
    content = OxmlElement("w:t")
    content.text = text
    run.append(content)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def build_html(payload):
    dates = [row["date"] for row in payload["daily"]]
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        subplot_titles=("Repository views · daily", "Repository clones · daily"),
        vertical_spacing=0.16,
    )
    for row_num, (key, unique, label, unique_label, color) in enumerate(
        (
            ("views", "unique_views", "Views", "Unique views", BLUE),
            ("clones", "unique_cloners", "Clones", "Unique cloners", "#208d73"),
        ),
        start=1,
    ):
        fig.add_trace(
            go.Bar(x=dates, y=[row[key] for row in payload["daily"]], name=label, marker_color=color, hovertemplate="%{x}<br>" + label + ": %{y}<extra></extra>"),
            row=row_num,
            col=1,
        )
        fig.add_trace(
            go.Scatter(x=dates, y=[row[unique] for row in payload["daily"]], name=unique_label, mode="lines+markers", line={"color": "#5cd7b5", "width": 2}, hovertemplate="%{x}<br>" + unique_label + ": %{y}<extra></extra>"),
            row=row_num,
            col=1,
        )
        fig.update_yaxes(title_text="Events", rangemode="tozero", dtick=1, gridcolor="#e8eef4", row=row_num, col=1)
    fig.update_xaxes(title_text="Date", gridcolor="#f0f3f7")
    fig.update_layout(
        title={"text": "THE-MAITREYAS · GitHub repository traffic", "x": 0.04, "font": {"size": 24, "color": INK}},
        template="plotly_white",
        height=720,
        hovermode="x unified",
        legend={"orientation": "h", "y": -0.15, "x": 0.05},
        margin={"l": 70, "r": 30, "t": 100, "b": 85},
        annotations=[
            {
                "text": "No activity reported in this 14-day window",
                "xref": "paper",
                "yref": "y domain",
                "x": 0.5,
                "y": 0.72,
                "showarrow": False,
                "font": {"size": 13, "color": MUTED},
            }
        ],
    )
    fig.write_html(
        str(HTML_PATH),
        include_plotlyjs=True,
        full_html=True,
        config={"displaylogo": False, "responsive": True},
        auto_open=False,
    )
    html = HTML_PATH.read_text(encoding="utf-8")
    note = (
        "<p style=\"font:14px Arial,sans-serif;color:#65768c;margin:18px 4%;line-height:1.6\">"
        "<b>Window:</b> 16–29 December 2026 (14 days). "
        "<b>Source:</b> GitHub repository traffic API, views and clones. "
        "GitHub exposes repository traffic for a rolling 14-day window; these data are not an all-time or general website audience total. "
        "Dedicated to Mr. Prakash Chandra Maitra and Mrs. Atashi Maitra.</p>"
    )
    html = html.replace("</body>", note + "</body>")
    # Plotly's bundled script includes trailing spaces; trim them for a clean repo diff.
    HTML_PATH.write_text("\n".join(line.rstrip() for line in html.splitlines()) + "\n", encoding="utf-8")


def build_presentation(payload, images):
    prs = Presentation()
    prs.slide_width = PptxInches(13.333333)
    prs.slide_height = PptxInches(7.5)
    blank = prs.slide_layouts[6]
    descriptions = [
        "Cover. A 14-day GitHub repository traffic snapshot for THE-MAITREYAS, 16–29 December 2026. Views, unique views, clones, and unique cloners are all zero. Dedicated to Mr. Prakash Chandra Maitra and Mrs. Atashi Maitra.",
        "Overview. Four measures are shown: views 0, unique views 0, clones 0, unique cloners 0. Reporting dates are 16–29 December 2026, 14 days. The daily views and clones timeline remains at zero.",
        "Daily repository views and unique views from 16–29 December 2026. All 14 daily values are zero; open markers sit on the zero baseline. Source: GitHub repository traffic API.",
        "Daily repository clones and unique cloners from 16–29 December 2026. All 14 daily values are zero; open markers sit on the zero baseline. Source: GitHub repository traffic API.",
        "Scope. GitHub repository page views and clone activity, including unique counts. The source provides a rolling 14-day window. Zero is not a lifetime total or a measure of every website visitor. Use the linked HTML dashboard for interactive details.",
        "Dedication to Mr. Prakash Chandra Maitra and Mrs. Atashi Maitra. The report's four GitHub traffic measures are zero in the stated 14-day window.",
    ]
    for index, image_path in enumerate(images):
        slide = prs.slides.add_slide(blank)
        pic = slide.shapes.add_picture(str(image_path), 0, 0, width=prs.slide_width, height=prs.slide_height)
        pic._element.nvPicPr.cNvPr.set("descr", descriptions[index])
        # Link the visible dashboard call-to-action on each slide.
        hotspot = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            PptxInches(10.43),
            PptxInches(0.375),
            PptxInches(2.23),
            PptxInches(0.49),
        )
        hotspot.fill.solid()
        is_dark_slide = index in (0, 5)
        button_color = "#213953" if is_dark_slide else "#ffffff"
        text_color = "#ffffff" if is_dark_slide else "#3e7df5"
        hotspot.fill.fore_color.rgb = PptxRGB.from_string(button_color.lstrip("#"))
        hotspot.line.color.rgb = PptxRGB.from_string(button_color.lstrip("#"))
        hotspot.text_frame.clear()
        hotspot.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        paragraph = hotspot.text_frame.paragraphs[0]
        paragraph.alignment = PP_ALIGN.CENTER
        run = paragraph.add_run()
        run.text = "OPEN INTERACTIVE HTML  >"
        run.font.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = PptxRGB.from_string(text_color.lstrip("#"))
        hotspot.click_action.hyperlink.address = "viewership_dashboard.html"
        hotspot.name = f"Open interactive HTML dashboard - slide {index + 1}"
    prs.core_properties.title = "THE-MAITREYAS viewership details"
    prs.core_properties.subject = "GitHub repository traffic, 16–29 December 2026"
    prs.core_properties.author = "pralaysmaitra-a11y"
    prs.core_properties.keywords = "GitHub, repository traffic, viewership, 14-day window"
    prs.save(PPTX_PATH)


def build_docx(payload, images):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.62)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor(22, 43, 67)
    title = doc.add_heading("Viewership details", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle = doc.add_paragraph("THE-MAITREYAS · GitHub repository traffic · 16–29 December 2026")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.color.rgb = RGBColor(62, 125, 245)
    subtitle.runs[0].font.size = Pt(13)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Presentation: ")
    add_hyperlink(p, "viewership_details.pptx", "viewership_details.pptx")
    p.add_run("    Interactive chart: ")
    add_hyperlink(p, "viewership_dashboard.html", "viewership_dashboard.html")
    doc.add_heading("Snapshot and scope", level=1)
    doc.add_paragraph(
        "The verified GitHub repository traffic snapshot records zero views, zero unique views, "
        "zero clones, and zero unique cloners on every date from 16 through 29 December 2026. "
        "GitHub traffic is available here for a rolling 14-day window; this is not an all-time "
        "total or a measure of general website audience."
    )
    doc.add_paragraph("The PowerPoint is delivered as a separate file beside this document. The images below reproduce every presentation slide; use the hyperlink above to open the deck.")
    for index, path in enumerate(images, start=1):
        doc.add_page_break()
        doc.add_heading(f"Presentation visual · slide {index}", level=1)
        doc.add_picture(str(path), width=Inches(6.95))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()
    doc.add_heading("Repository README", level=1)
    for line in README_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            para = doc.add_paragraph(line)
            para.paragraph_format.space_after = Pt(2)
        else:
            doc.add_paragraph()
    doc.add_page_break()
    doc.add_heading("MIT License", level=1)
    for line in LICENSE_PATH.read_text(encoding="utf-8").splitlines():
        doc.add_paragraph(line or " ")
    doc.core_properties.title = "Viewership details and repository documents"
    doc.core_properties.author = "pralaysmaitra-a11y"
    doc.save(DOCX_PATH)


def main():
    payload = load_traffic()
    with tempfile.TemporaryDirectory(prefix="viewership-slides-") as temp:
        folder = Path(temp)
        images = [
            draw_cover(payload),
            draw_overview(payload),
            draw_plot(payload, "Repository views · every day", "02 / Daily views", "Views", "Unique views"),
            draw_plot(payload, "Repository clones · every day", "02 / Daily clones", "Clones", "Unique cloners"),
            draw_context(payload),
            draw_dedication(payload),
        ]
        paths = []
        for i, image in enumerate(images, start=1):
            path = folder / f"slide-{i:02}.png"
            image.save(path, format="PNG", optimize=True)
            paths.append(path)
        build_html(payload)
        build_presentation(payload, paths)
        build_docx(payload, paths)
    print(f"Generated {PPTX_PATH.name}, {DOCX_PATH.name}, and {HTML_PATH.name}.")


if __name__ == "__main__":
    main()
