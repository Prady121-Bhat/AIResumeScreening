"""
PDF ATS Report Generator using ReportLab.

Generates a professional, downloadable ATS analysis report.
"""
import io
from datetime import datetime
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT


# ── Color palette ────────────────────────────────────────────────────────────
PRIMARY = colors.HexColor("#1e40af")      # blue-800
ACCENT = colors.HexColor("#10b981")       # emerald-500
DANGER = colors.HexColor("#ef4444")       # red-500
WARNING = colors.HexColor("#f59e0b")      # amber-500
LIGHT_BG = colors.HexColor("#f1f5f9")    # slate-100
DARK_TEXT = colors.HexColor("#1e293b")   # slate-800
MUTED = colors.HexColor("#64748b")       # slate-500


def _score_color(score: int) -> colors.Color:
    if score >= 75:
        return ACCENT
    if score >= 50:
        return WARNING
    return DANGER


def generate_ats_report(data: dict) -> bytes:
    """
    Generate a PDF ATS report.

    Args:
        data: Analysis result dict from the /analyze endpoint.

    Returns:
        PDF bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    story = []

    # ── Custom styles ────────────────────────────────────────────────────────
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Title"],
        fontSize=22,
        textColor=PRIMARY,
        spaceAfter=4,
        alignment=TA_CENTER,
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=MUTED,
        alignment=TA_CENTER,
        spaceAfter=16,
    )
    section_style = ParagraphStyle(
        "Section",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=6,
        borderPad=4,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        textColor=DARK_TEXT,
        spaceAfter=4,
        leading=14,
    )
    label_style = ParagraphStyle(
        "Label",
        parent=styles["Normal"],
        fontSize=10,
        textColor=MUTED,
    )
    value_style = ParagraphStyle(
        "Value",
        parent=styles["Normal"],
        fontSize=10,
        textColor=DARK_TEXT,
    )

    # ── Header ───────────────────────────────────────────────────────────────
    story.append(Paragraph("ATS Resume Analysis Report", title_style))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        subtitle_style,
    ))
    story.append(HRFlowable(width="100%", thickness=2, color=PRIMARY))
    story.append(Spacer(1, 0.4 * cm))

    # ── Candidate Information ────────────────────────────────────────────────
    story.append(Paragraph("Candidate Information", section_style))

    candidate_data = [
        ["Name", data.get("name", "N/A")],
        ["Email", data.get("email", "N/A")],
        ["Phone", data.get("phone", "N/A")],
        ["LinkedIn", data.get("linkedin", "N/A") or "N/A"],
        ["GitHub", data.get("github", "N/A") or "N/A"],
    ]
    candidate_table = Table(candidate_data, colWidths=[4 * cm, 13 * cm])
    candidate_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
        ("TEXTCOLOR", (0, 0), (0, -1), MUTED),
        ("TEXTCOLOR", (1, 0), (1, -1), DARK_TEXT),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(candidate_table)

    # ── ATS Score ────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph("ATS Score & Role Prediction", section_style))

    score = data.get("ats_score", 0)
    role = data.get("predicted_role", "Unknown")
    confidence = data.get("confidence", 0)
    score_color = _score_color(score)

    score_data = [
        ["Predicted Role", role],
        ["Confidence", f"{confidence}%"],
        ["ATS Score", f"{score}%"],
        ["Score Rating", "Excellent" if score >= 75 else "Good" if score >= 50 else "Needs Improvement"],
    ]
    score_table = Table(score_data, colWidths=[4 * cm, 13 * cm])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
        ("TEXTCOLOR", (0, 0), (0, -1), MUTED),
        ("TEXTCOLOR", (1, 0), (1, -1), DARK_TEXT),
        ("TEXTCOLOR", (1, 2), (1, 2), score_color),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("FONTNAME", (1, 2), (1, 2), "Helvetica-Bold"),
        ("FONTSIZE", (1, 2), (1, 2), 14),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(score_table)

    # ── Resume Summary ───────────────────────────────────────────────────────
    summary = data.get("resume_summary", "")
    if summary:
        story.append(Paragraph("Resume Summary", section_style))
        story.append(Paragraph(summary, body_style))

    # ── Matched Skills ───────────────────────────────────────────────────────
    matched = data.get("matched_skills", [])
    if matched:
        story.append(Paragraph(f"Matched Skills ({len(matched)})", section_style))
        skill_names = [s["skill"] if isinstance(s, dict) else s for s in matched]
        # Display as a wrapped table
        row_size = 4
        rows = [skill_names[i:i + row_size] for i in range(0, len(skill_names), row_size)]
        # Pad last row
        if rows and len(rows[-1]) < row_size:
            rows[-1] += [""] * (row_size - len(rows[-1]))
        if rows:
            skill_table = Table(rows, colWidths=[4.25 * cm] * row_size)
            skill_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#d1fae5")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#065f46")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#a7f3d0")),
                ("PADDING", (0, 0), (-1, -1), 5),
                ("ROWBACKGROUNDS", (0, 0), (-1, -1), [
                    colors.HexColor("#d1fae5"), colors.HexColor("#ecfdf5")
                ]),
            ]))
            story.append(skill_table)

    # ── Missing Skills ───────────────────────────────────────────────────────
    missing = data.get("missing_skills", [])
    if missing:
        story.append(Paragraph(f"Missing Skills ({len(missing)})", section_style))
        skill_names = [s["skill"] if isinstance(s, dict) else s for s in missing]
        row_size = 4
        rows = [skill_names[i:i + row_size] for i in range(0, len(skill_names), row_size)]
        if rows and len(rows[-1]) < row_size:
            rows[-1] += [""] * (row_size - len(rows[-1]))
        if rows:
            skill_table = Table(rows, colWidths=[4.25 * cm] * row_size)
            skill_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fee2e2")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#991b1b")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#fca5a5")),
                ("PADDING", (0, 0), (-1, -1), 5),
                ("ROWBACKGROUNDS", (0, 0), (-1, -1), [
                    colors.HexColor("#fee2e2"), colors.HexColor("#fef2f2")
                ]),
            ]))
            story.append(skill_table)

    # ── Strengths ────────────────────────────────────────────────────────────
    strengths = data.get("strengths", [])
    if strengths:
        story.append(Paragraph("Resume Strengths", section_style))
        for s in strengths:
            story.append(Paragraph(f"✓  {s}", body_style))

    # ── Weaknesses ───────────────────────────────────────────────────────────
    weaknesses = data.get("weaknesses", [])
    if weaknesses:
        story.append(Paragraph("Areas for Improvement", section_style))
        for w in weaknesses:
            story.append(Paragraph(f"✗  {w}", body_style))

    # ── Suggestions ──────────────────────────────────────────────────────────
    suggestions = data.get("suggestions", [])
    if suggestions:
        story.append(Paragraph("Recommendations", section_style))
        for i, s in enumerate(suggestions, 1):
            story.append(Paragraph(f"{i}. {s}", body_style))

    # ── Footer ───────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5 * cm))
    story.append(HRFlowable(width="100%", thickness=1, color=MUTED))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        "Generated by AI Resume Screening System",
        ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8,
                       textColor=MUTED, alignment=TA_CENTER),
    ))

    doc.build(story)
    return buffer.getvalue()
