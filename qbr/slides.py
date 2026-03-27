"""Google Slides presentation builder for QBR data."""

from __future__ import annotations

import uuid

from qbr.models import QBRData

# -- Color palette ----------------------------------------------------------
WHITE = {"red": 1.0, "green": 1.0, "blue": 1.0}
DARK = {"red": 0.15, "green": 0.15, "blue": 0.20}
PRIMARY = {"red": 0.11, "green": 0.31, "blue": 0.85}  # brand blue
ACCENT = {"red": 0.15, "green": 0.68, "blue": 0.38}   # green
LIGHT_GRAY = {"red": 0.94, "green": 0.94, "blue": 0.96}
RED = {"red": 0.85, "green": 0.20, "blue": 0.20}

EMU = 914400  # English Metric Units per inch


def _id() -> str:
    return uuid.uuid4().hex[:12]


def _pt(points: float) -> dict:
    return {"magnitude": points, "unit": "PT"}


def _emu(inches: float) -> dict:
    return {"magnitude": int(inches * EMU), "unit": "EMU"}


# ---------------------------------------------------------------------------
# Helpers to build Slides API request objects
# ---------------------------------------------------------------------------

def _create_slide(slide_id: str, layout: str = "BLANK") -> dict:
    return {
        "createSlide": {
            "objectId": slide_id,
            "slideLayoutReference": {"predefinedLayout": layout},
        }
    }


def _create_textbox(
    page_id: str,
    box_id: str,
    left: float,
    top: float,
    width: float,
    height: float,
) -> dict:
    return {
        "createShape": {
            "objectId": box_id,
            "shapeType": "TEXT_BOX",
            "elementProperties": {
                "pageObjectId": page_id,
                "size": {
                    "width": _emu(width),
                    "height": _emu(height),
                },
                "transform": {
                    "scaleX": 1,
                    "scaleY": 1,
                    "translateX": int(left * EMU),
                    "translateY": int(top * EMU),
                    "unit": "EMU",
                },
            },
        }
    }


def _insert_text(box_id: str, text: str) -> dict:
    return {"insertText": {"objectId": box_id, "text": text, "insertionIndex": 0}}


def _style_text(
    box_id: str,
    bold: bool = False,
    font_size: float = 14,
    color: dict | None = None,
    font_family: str = "Roboto",
) -> dict:
    fields = "bold,fontSize,fontFamily"
    style: dict = {
        "bold": bold,
        "fontSize": _pt(font_size),
        "fontFamily": font_family,
    }
    if color:
        style["foregroundColor"] = {"opaqueColor": {"rgbColor": color}}
        fields += ",foregroundColor"
    return {
        "updateTextStyle": {
            "objectId": box_id,
            "style": style,
            "textRange": {"type": "ALL"},
            "fields": fields,
        }
    }


def _style_paragraph(box_id: str, alignment: str = "START") -> dict:
    return {
        "updateParagraphStyle": {
            "objectId": box_id,
            "style": {"alignment": alignment},
            "textRange": {"type": "ALL"},
            "fields": "alignment",
        }
    }


def _shape_bg(shape_id: str, color: dict) -> dict:
    return {
        "updateShapeProperties": {
            "objectId": shape_id,
            "shapeProperties": {
                "shapeBackgroundFill": {
                    "solidFill": {"color": {"rgbColor": color}}
                }
            },
            "fields": "shapeBackgroundFill.solidFill.color",
        }
    }


def _slide_bg(slide_id: str, color: dict) -> dict:
    return {
        "updatePageProperties": {
            "objectId": slide_id,
            "pageProperties": {
                "pageBackgroundFill": {
                    "solidFill": {"color": {"rgbColor": color}}
                }
            },
            "fields": "pageBackgroundFill.solidFill.color",
        }
    }


def _create_table(
    page_id: str, table_id: str, rows: int, cols: int,
    left: float, top: float, width: float, height: float,
) -> dict:
    return {
        "createTable": {
            "objectId": table_id,
            "elementProperties": {
                "pageObjectId": page_id,
                "size": {"width": _emu(width), "height": _emu(height)},
                "transform": {
                    "scaleX": 1, "scaleY": 1,
                    "translateX": int(left * EMU),
                    "translateY": int(top * EMU),
                    "unit": "EMU",
                },
            },
            "rows": rows,
            "columns": cols,
        }
    }


def _table_text(table_id: str, row: int, col: int, text: str) -> dict:
    return {
        "insertText": {
            "objectId": table_id,
            "cellLocation": {"rowIndex": row, "columnIndex": col},
            "text": text,
            "insertionIndex": 0,
        }
    }


def _table_cell_style(
    table_id: str, row: int, col: int,
    bold: bool = False, font_size: float = 11, color: dict | None = None,
) -> dict:
    fields = "bold,fontSize"
    style: dict = {"bold": bold, "fontSize": _pt(font_size)}
    if color:
        style["foregroundColor"] = {"opaqueColor": {"rgbColor": color}}
        fields += ",foregroundColor"
    return {
        "updateTextStyle": {
            "objectId": table_id,
            "cellLocation": {"rowIndex": row, "columnIndex": col},
            "style": style,
            "textRange": {"type": "ALL"},
            "fields": fields,
        }
    }


# ---------------------------------------------------------------------------
# Slide builders
# ---------------------------------------------------------------------------

def _add_textbox(
    reqs: list, page_id: str,
    text: str, left: float, top: float, width: float, height: float,
    bold: bool = False, font_size: float = 14,
    color: dict | None = None, alignment: str = "START",
    bg_color: dict | None = None,
) -> str:
    box_id = _id()
    reqs.append(_create_textbox(page_id, box_id, left, top, width, height))
    reqs.append(_insert_text(box_id, text))
    reqs.append(_style_text(box_id, bold=bold, font_size=font_size, color=color))
    reqs.append(_style_paragraph(box_id, alignment=alignment))
    if bg_color:
        reqs.append(_shape_bg(box_id, bg_color))
    return box_id


def _build_title_slide(reqs: list, data: QBRData) -> None:
    sid = _id()
    reqs.append(_create_slide(sid))
    reqs.append(_slide_bg(sid, PRIMARY))

    _add_textbox(
        reqs, sid,
        f"{data.company_name}",
        1.0, 1.5, 8.0, 1.0,
        bold=True, font_size=40, color=WHITE, alignment="CENTER",
    )
    _add_textbox(
        reqs, sid,
        f"Quarterly Business Review — {data.quarter} {data.year}",
        1.0, 2.8, 8.0, 0.7,
        font_size=22, color=WHITE, alignment="CENTER",
    )
    subtitle_parts = []
    if data.presenter:
        subtitle_parts.append(data.presenter)
    if data.date:
        subtitle_parts.append(data.date)
    if subtitle_parts:
        _add_textbox(
            reqs, sid,
            " | ".join(subtitle_parts),
            1.0, 3.8, 8.0, 0.5,
            font_size=14, color=WHITE, alignment="CENTER",
        )


def _build_executive_summary_slide(reqs: list, data: QBRData) -> None:
    sid = _id()
    reqs.append(_create_slide(sid))

    _add_textbox(
        reqs, sid, "Executive Summary",
        0.5, 0.3, 9.0, 0.7,
        bold=True, font_size=28, color=PRIMARY,
    )
    # Divider
    div_id = _id()
    reqs.append(_create_textbox(sid, div_id, 0.5, 1.0, 9.0, 0.04))
    reqs.append(_shape_bg(div_id, PRIMARY))

    _add_textbox(
        reqs, sid, data.executive_summary,
        0.5, 1.3, 9.0, 3.5,
        font_size=16, color=DARK,
    )


def _build_financials_slide(reqs: list, data: QBRData) -> None:
    sid = _id()
    reqs.append(_create_slide(sid))

    _add_textbox(
        reqs, sid, "Financial Overview",
        0.5, 0.3, 9.0, 0.7,
        bold=True, font_size=28, color=PRIMARY,
    )
    div_id = _id()
    reqs.append(_create_textbox(sid, div_id, 0.5, 1.0, 9.0, 0.04))
    reqs.append(_shape_bg(div_id, PRIMARY))

    f = data.financials
    metrics = [
        ("Revenue", f"${f.revenue:,.0f}", f"${f.revenue_target:,.0f}"),
        ("Costs", f"${f.costs:,.0f}", "—"),
        ("Gross Margin", f"{f.gross_margin:.1f}%", "—"),
        ("Net Income", f"${f.net_income:,.0f}", "—"),
        ("Revenue Growth", f"{f.revenue_growth_pct:.1f}%", "—"),
    ]

    table_id = _id()
    rows = len(metrics) + 1
    reqs.append(_create_table(sid, table_id, rows, 3, 0.8, 1.4, 8.4, 3.2))

    headers = ["Metric", "Actual", "Target"]
    for ci, h in enumerate(headers):
        reqs.append(_table_text(table_id, 0, ci, h))
        reqs.append(_table_cell_style(table_id, 0, ci, bold=True, font_size=12, color=WHITE))

    for ri, (name, actual, target) in enumerate(metrics, start=1):
        reqs.append(_table_text(table_id, ri, 0, name))
        reqs.append(_table_text(table_id, ri, 1, actual))
        reqs.append(_table_text(table_id, ri, 2, target))
        for ci in range(3):
            reqs.append(_table_cell_style(table_id, ri, ci, font_size=12))


def _build_kpis_slide(reqs: list, data: QBRData) -> None:
    sid = _id()
    reqs.append(_create_slide(sid))

    _add_textbox(
        reqs, sid, "Key Performance Indicators",
        0.5, 0.3, 9.0, 0.7,
        bold=True, font_size=28, color=PRIMARY,
    )
    div_id = _id()
    reqs.append(_create_textbox(sid, div_id, 0.5, 1.0, 9.0, 0.04))
    reqs.append(_shape_bg(div_id, PRIMARY))

    table_id = _id()
    rows = len(data.kpis) + 1
    reqs.append(_create_table(sid, table_id, rows, 4, 0.6, 1.4, 8.8, 3.2))

    for ci, h in enumerate(["KPI", "Actual", "Target", "Status"]):
        reqs.append(_table_text(table_id, 0, ci, h))
        reqs.append(_table_cell_style(table_id, 0, ci, bold=True, font_size=12, color=WHITE))

    for ri, kpi in enumerate(data.kpis, start=1):
        unit = kpi.unit
        status = "On Track" if kpi.actual >= kpi.target else "Needs Attention"
        reqs.append(_table_text(table_id, ri, 0, kpi.name))
        reqs.append(_table_text(table_id, ri, 1, f"{kpi.actual:,.1f}{unit}"))
        reqs.append(_table_text(table_id, ri, 2, f"{kpi.target:,.1f}{unit}"))
        reqs.append(_table_text(table_id, ri, 3, status))
        status_color = ACCENT if kpi.actual >= kpi.target else RED
        reqs.append(_table_cell_style(table_id, ri, 3, bold=True, font_size=11, color=status_color))
        for ci in range(3):
            reqs.append(_table_cell_style(table_id, ri, ci, font_size=11))


def _build_highlights_slide(reqs: list, data: QBRData) -> None:
    sid = _id()
    reqs.append(_create_slide(sid))

    _add_textbox(
        reqs, sid, "Highlights & Challenges",
        0.5, 0.3, 9.0, 0.7,
        bold=True, font_size=28, color=PRIMARY,
    )
    div_id = _id()
    reqs.append(_create_textbox(sid, div_id, 0.5, 1.0, 9.0, 0.04))
    reqs.append(_shape_bg(div_id, PRIMARY))

    # Highlights column
    _add_textbox(
        reqs, sid, "Highlights",
        0.5, 1.3, 4.2, 0.5,
        bold=True, font_size=18, color=ACCENT,
    )
    highlights_text = "\n".join(f"• {h}" for h in data.highlights)
    _add_textbox(
        reqs, sid, highlights_text,
        0.5, 1.9, 4.2, 2.8,
        font_size=14, color=DARK,
    )

    # Challenges column
    _add_textbox(
        reqs, sid, "Challenges",
        5.3, 1.3, 4.2, 0.5,
        bold=True, font_size=18, color=RED,
    )
    challenges_text = "\n".join(f"• {c}" for c in data.challenges)
    _add_textbox(
        reqs, sid, challenges_text,
        5.3, 1.9, 4.2, 2.8,
        font_size=14, color=DARK,
    )


def _build_goals_slide(reqs: list, data: QBRData) -> None:
    sid = _id()
    reqs.append(_create_slide(sid))

    _add_textbox(
        reqs, sid, f"Goals for Next Quarter",
        0.5, 0.3, 9.0, 0.7,
        bold=True, font_size=28, color=PRIMARY,
    )
    div_id = _id()
    reqs.append(_create_textbox(sid, div_id, 0.5, 1.0, 9.0, 0.04))
    reqs.append(_shape_bg(div_id, PRIMARY))

    y = 1.4
    for i, goal in enumerate(data.next_quarter_goals):
        _add_textbox(
            reqs, sid, f"{i + 1}. {goal.title}",
            0.7, y, 8.6, 0.45,
            bold=True, font_size=16, color=DARK,
        )
        y += 0.5
        _add_textbox(
            reqs, sid, goal.description,
            1.0, y, 8.3, 0.4,
            font_size=13, color=DARK,
        )
        y += 0.55


def _build_closing_slide(reqs: list, data: QBRData) -> None:
    sid = _id()
    reqs.append(_create_slide(sid))
    reqs.append(_slide_bg(sid, PRIMARY))

    _add_textbox(
        reqs, sid, "Thank You",
        1.0, 1.8, 8.0, 1.0,
        bold=True, font_size=44, color=WHITE, alignment="CENTER",
    )
    _add_textbox(
        reqs, sid, "Questions & Discussion",
        1.0, 3.0, 8.0, 0.6,
        font_size=22, color=WHITE, alignment="CENTER",
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_qbr_requests(data: QBRData) -> list[dict]:
    """Build a list of Google Slides API batch update requests for a full QBR deck."""
    reqs: list[dict] = []
    _build_title_slide(reqs, data)
    _build_executive_summary_slide(reqs, data)
    _build_financials_slide(reqs, data)
    _build_kpis_slide(reqs, data)
    _build_highlights_slide(reqs, data)
    _build_goals_slide(reqs, data)
    _build_closing_slide(reqs, data)
    return reqs


def create_presentation(
    slides_service,
    data: QBRData,
    title: str | None = None,
) -> str:
    """Create a complete QBR presentation and return its ID.

    Args:
        slides_service: An authorized Google Slides API service instance.
        data: The QBR data to populate the presentation with.
        title: Optional presentation title (defaults to auto-generated).

    Returns:
        The presentation ID (usable in a Google Slides URL).
    """
    if title is None:
        title = f"{data.company_name} — {data.quarter} {data.year} QBR"

    presentation = slides_service.presentations().create(body={"title": title}).execute()
    presentation_id = presentation["presentationId"]

    # Delete the default blank slide
    default_slides = presentation.get("slides", [])
    delete_reqs = [
        {"deleteObject": {"objectId": s["objectId"]}} for s in default_slides
    ]

    requests = delete_reqs + build_qbr_requests(data)

    slides_service.presentations().batchUpdate(
        presentationId=presentation_id,
        body={"requests": requests},
    ).execute()

    return presentation_id
