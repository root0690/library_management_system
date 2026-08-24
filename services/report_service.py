"""
Report Service
"""

from database import execute_query
from datetime import datetime
import os
from config import REPORTS_DIR

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
)
from reportlab.lib.enums import TA_CENTER


def inventory_report():
    books = execute_query(
        "SELECT BookID, ISBN, Title, Author, Category, Quantity, AvailableQuantity FROM books ORDER BY Title",
        fetchall=True
    )
    stats = execute_query(
        """
        SELECT
            COUNT(*) as total_titles,
            COALESCE(SUM(Quantity), 0) as total_copies,
            COALESCE(SUM(AvailableQuantity), 0) as available_copies,
            COALESCE(SUM(Quantity - AvailableQuantity), 0) as issued_copies
        FROM books
        """,
        fetchone=True
    )
    return {"books": books or [], "stats": stats or {}}


def overdue_report():
    rows = execute_query(
        """
        SELECT i.IssueID, b.Title, s.Name as StudentName, i.IssueDate, i.DueDate,
               DATEDIFF(CURDATE(), i.DueDate) as OverdueDays
        FROM issues i
        JOIN books b ON i.BookID = b.BookID
        JOIN students s ON i.StudentID = s.StudentID
        WHERE i.Status = 'Issued' AND i.DueDate < CURDATE()
        ORDER BY i.DueDate
        """,
        fetchall=True
    )
    return rows or []


def transaction_report(limit=100):
    rows = execute_query(
        """
        SELECT i.IssueID, b.Title, s.Name as StudentName,
               i.IssueDate, i.DueDate, i.ReturnDate, i.Fine, i.Status
        FROM issues i
        JOIN books b ON i.BookID = b.BookID
        JOIN students s ON i.StudentID = s.StudentID
        ORDER BY i.IssueID DESC
        LIMIT %s
        """,
        (limit,),
        fetchall=True
    )
    return rows or []


def student_activity_report(student_id=None):
    if student_id:
        return execute_query(
            """
            SELECT i.IssueID, b.Title, i.IssueDate, i.DueDate, i.ReturnDate, i.Fine, i.Status
            FROM issues i
            JOIN books b ON i.BookID = b.BookID
            WHERE i.StudentID = %s
            ORDER BY i.IssueDate DESC
            """,
            (student_id,),
            fetchall=True
        ) or []
    return execute_query(
        """
        SELECT s.StudentID, s.Name, COUNT(i.IssueID) as TotalIssues,
               SUM(CASE WHEN i.Status='Issued' THEN 1 ELSE 0 END) as CurrentlyIssued
        FROM students s
        LEFT JOIN issues i ON s.StudentID = i.StudentID
        GROUP BY s.StudentID, s.Name
        ORDER BY TotalIssues DESC
        """,
        fetchall=True
    ) or []


def export_report_to_pdf(
    report_name: str,
    headers: list,
    rows: list,
    subtitle: str = None,
    landscape_mode: bool = False,
) -> str:
    """
    Export a tabular report to a PDF file and return the file path.

    headers: list of column header strings
    rows: list of lists/tuples (one per data row), values will be converted to str
    """
    os.makedirs(REPORTS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = report_name.replace(" ", "_")
    filename = f"{safe_name}_{timestamp}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)

    page_size = landscape(A4) if landscape_mode else A4
    doc = SimpleDocTemplate(
        filepath,
        pagesize=page_size,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=16,
        alignment=TA_CENTER,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#444444"),
        spaceAfter=2,
    )
    meta_style = ParagraphStyle(
        "ReportMeta",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#666666"),
        spaceAfter=8,
    )
    cell_style = ParagraphStyle(
        "CellText",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
    )
    header_cell_style = ParagraphStyle(
        "HeaderCell",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
        textColor=colors.white,
        fontName="Helvetica-Bold",
    )

    story = []
    story.append(Paragraph("Library Management System", title_style))
    story.append(Paragraph(report_name.replace("_", " "), subtitle_style))
    if subtitle:
        story.append(Paragraph(subtitle, meta_style))
    story.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            meta_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#2c3e50"), spaceAfter=10))

    # Build table data with Paragraphs for wrapping
    table_data = []
    header_row = [Paragraph(str(h), header_cell_style) for h in headers]
    table_data.append(header_row)

    for row in rows:
        table_data.append([Paragraph(str(v) if v is not None else "", cell_style) for v in row])

    if not rows:
        empty_row = [Paragraph("(No records)", cell_style)] + [""] * (len(headers) - 1)
        table_data.append(empty_row)

    # Column widths – distribute available width
    page_width = page_size[0] - 30 * mm
    col_count = max(len(headers), 1)
    col_width = page_width / col_count

    table = Table(table_data, colWidths=[col_width] * col_count, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b0b0b0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f7")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 12))
    story.append(
        Paragraph(
            f"Total records: {len(rows)}",
            ParagraphStyle("Footer", parent=styles["Normal"], fontSize=9, textColor=colors.gray),
        )
    )

    doc.build(story)
    return filepath


# Keep text export for backward compatibility
def export_report_to_text(report_name: str, content_lines: list) -> str:
    """Save a simple text report and return the file path."""
    os.makedirs(REPORTS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{report_name}_{timestamp}.txt"
    filepath = os.path.join(REPORTS_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"Library Management System - {report_name}\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        for line in content_lines:
            f.write(line + "\n")

    return filepath
