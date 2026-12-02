import os
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

EXCEL_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PDF_CONTENT_TYPE = "application/pdf"

HEADER_FILL = PatternFill(fill_type="solid", fgColor="17365D")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=10)
BODY_FONT = Font(name="Arial", size=10)
THIN_BORDER = Border(bottom=Side(style="thin", color="D9E2F3"))

PDF_REGULAR_FONT_NAME = "CampusFlowPDF"
PDF_BOLD_FONT_NAME = "CampusFlowPDF-Bold"


def _format_percentage(value):
    return f"{value:.2f}%"


def _safe_excel_text(value):
    """Prevent untrusted text from being interpreted as an Excel formula."""
    if not isinstance(value, str):
        return value

    normalized = value.lstrip()
    if normalized.startswith(("=", "+", "-", "@")):
        return f"'{value}"

    return value


def _build_excel_sheet(workbook, *, title, headers, rows, widths, percentage_columns=()):
    worksheet = workbook.create_sheet(title=title)
    worksheet.append([_safe_excel_text(value) for value in headers])

    for cell in worksheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    worksheet.row_dimensions[1].height = 32

    for row in rows:
        worksheet.append([_safe_excel_text(value) for value in row])

    for row_index in range(2, worksheet.max_row + 1):
        for column_index in range(1, worksheet.max_column + 1):
            cell = worksheet.cell(row=row_index, column=column_index)
            cell.font = BODY_FONT
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if column_index in percentage_columns:
                cell.number_format = '0.00"%"'

    for index, width in enumerate(widths, start=1):
        worksheet.column_dimensions[get_column_letter(index)].width = width

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False
    return worksheet


def build_attendance_excel(analytics, filters=None):
    filters = filters or {}
    workbook = Workbook()
    summary_sheet = workbook.active
    summary_sheet.title = "Tong quan"
    summary = analytics["summary"]

    summary_rows = [
        ("Tổng số lớp học phần", summary["total_sections"]),
        ("Tổng số sinh viên", summary["total_students"]),
        ("Tổng số buổi học", summary["total_sessions"]),
        ("Lượt điểm danh dự kiến", summary["expected_attendance"]),
        ("Số lượt có mặt", summary["present_count"]),
        ("Số lượt vắng", summary["absent_count"]),
        ("Tỷ lệ tham dự", summary["attendance_rate"]),
    ]

    summary_sheet.append(["Chỉ tiêu", "Giá trị"])
    for row in summary_rows:
        summary_sheet.append([_safe_excel_text(value) for value in row])

    for cell in summary_sheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center")

    for row in summary_sheet.iter_rows(min_row=2):
        for cell in row:
            cell.font = BODY_FONT
            cell.border = THIN_BORDER

    summary_sheet["B8"].number_format = '0.00"%"'
    summary_sheet.column_dimensions["A"].width = 32
    summary_sheet.column_dimensions["B"].width = 22
    summary_sheet.freeze_panes = "A2"
    summary_sheet.sheet_view.showGridLines = False
    summary_sheet.append([])
    summary_sheet.append(["Bộ lọc báo cáo", "Giá trị"])

    filter_labels = {
        "term_id": "ID học kỳ",
        "course_section_id": "ID lớp học phần",
        "date_from": "Từ ngày",
        "date_to": "Đến ngày",
    }
    for key, label in filter_labels.items():
        value = filters.get(key)
        if value is not None:
            summary_sheet.append([_safe_excel_text(label), _safe_excel_text(str(value))])

    section_headers = [
        "Mã lớp học phần",
        "Mã học phần",
        "Tên học phần",
        "Học kỳ",
        "Giảng viên",
        "Số sinh viên",
        "Số buổi",
        "Lượt dự kiến",
        "Có mặt",
        "Vắng",
        "Tỷ lệ tham dự",
    ]
    section_rows = [
        [
            item["section_code"],
            item["course_code"],
            item["course_name"],
            item["term_name"],
            item["lecturer_name"],
            item["student_count"],
            item["session_count"],
            item["expected_attendance"],
            item["present_count"],
            item["absent_count"],
            item["attendance_rate"],
        ]
        for item in analytics["section_rows"]
    ]
    _build_excel_sheet(
        workbook,
        title="Theo lop hoc phan",
        headers=section_headers,
        rows=section_rows,
        widths=[22, 18, 28, 25, 25, 14, 12, 16, 12, 12, 18],
        percentage_columns=(11,),
    )

    student_headers = [
        "Mã sinh viên",
        "Tên sinh viên",
        "ID lớp học phần",
        "Số buổi",
        "Lượt dự kiến",
        "Có mặt",
        "Vắng",
        "Tỷ lệ tham dự",
    ]
    student_rows = [
        [
            item["student_code"],
            item["student_name"],
            item["course_section_id"],
            item["session_count"],
            item["expected_attendance"],
            item["present_count"],
            item["absent_count"],
            item["attendance_rate"],
        ]
        for item in analytics["student_rows"]
    ]
    _build_excel_sheet(
        workbook,
        title="Theo sinh vien",
        headers=student_headers,
        rows=student_rows,
        widths=[20, 28, 18, 12, 16, 12, 12, 18],
        percentage_columns=(8,),
    )

    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return output.getvalue()


def _register_pdf_fonts():
    """Register a Vietnamese-capable font on Windows, Linux, or custom hosts."""
    configured_directory = os.getenv("PDF_FONT_DIR", "").strip()
    font_directories = []
    if configured_directory:
        font_directories.append(Path(configured_directory).expanduser())

    windows_directory = Path(os.environ.get("WINDIR", r"C:\Windows"))
    font_directories.append(windows_directory / "Fonts")
    font_directories.extend(
        [
            Path("/usr/share/fonts/truetype/dejavu"),
            Path("/usr/share/fonts/dejavu"),
            Path("/usr/local/share/fonts"),
        ]
    )

    font_candidates = [
        ("arial.ttf", "arialbd.ttf"),
        ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
    ]
    selected_fonts = None
    for directory in font_directories:
        for regular_name, bold_name in font_candidates:
            regular_font = directory / regular_name
            bold_font = directory / bold_name
            if regular_font.is_file() and bold_font.is_file():
                selected_fonts = (regular_font, bold_font)
                break
        if selected_fonts:
            break

    if not selected_fonts:
        raise RuntimeError(
            "Không tìm thấy font hỗ trợ tiếng Việt để xuất PDF. "
            "Hãy cài Arial hoặc DejaVu Sans, hoặc cấu hình PDF_FONT_DIR."
        )

    regular_font, bold_font = selected_fonts
    registered_fonts = set(pdfmetrics.getRegisteredFontNames())
    if PDF_REGULAR_FONT_NAME not in registered_fonts:
        pdfmetrics.registerFont(TTFont(PDF_REGULAR_FONT_NAME, str(regular_font)))
    if PDF_BOLD_FONT_NAME not in registered_fonts:
        pdfmetrics.registerFont(TTFont(PDF_BOLD_FONT_NAME, str(bold_font)))

    pdfmetrics.registerFontFamily(
        PDF_REGULAR_FONT_NAME,
        normal=PDF_REGULAR_FONT_NAME,
        bold=PDF_BOLD_FONT_NAME,
        italic=PDF_REGULAR_FONT_NAME,
        boldItalic=PDF_BOLD_FONT_NAME,
    )


def _pdf_table(data, widths, font_name, font_size=7):
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), PDF_BOLD_FONT_NAME),
                ("FONTNAME", (0, 1), (-1, -1), font_name),
                ("FONTSIZE", (0, 0), (-1, -1), font_size),
                ("LEADING", (0, 0), (-1, -1), font_size + 2),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9E2F3")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, colors.HexColor("#F3F6FA")],
                ),
            ]
        )
    )
    return table


def build_attendance_pdf(analytics, filters=None):
    filters = filters or {}
    _register_pdf_fonts()
    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title="Bao cao thong ke diem danh CampusFlow",
        author="CampusFlow",
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CampusFlowTitle",
        parent=styles["Title"],
        fontName=PDF_BOLD_FONT_NAME,
        fontSize=17,
        leading=22,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=8,
    )
    heading_style = ParagraphStyle(
        "CampusFlowHeading",
        parent=styles["Heading2"],
        fontName=PDF_BOLD_FONT_NAME,
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=8,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "CampusFlowBody",
        parent=styles["BodyText"],
        fontName=PDF_REGULAR_FONT_NAME,
        fontSize=8,
        leading=11,
        alignment=TA_LEFT,
    )
    small_style = ParagraphStyle(
        "CampusFlowSmall",
        parent=body_style,
        fontSize=7,
        leading=9,
    )

    story = [
        Paragraph("BÁO CÁO THỐNG KÊ ĐIỂM DANH", title_style),
        Paragraph(
            f"Ngày xuất báo cáo: {timezone.localtime():%d/%m/%Y %H:%M}",
            body_style,
        ),
        Spacer(1, 5 * mm),
    ]
    summary = analytics["summary"]
    story.append(Paragraph("1. Tổng quan", heading_style))
    summary_data = [
        ["Chỉ tiêu", "Giá trị"],
        ["Tổng số lớp học phần", str(summary["total_sections"])],
        ["Tổng số sinh viên", str(summary["total_students"])],
        ["Tổng số buổi học", str(summary["total_sessions"])],
        ["Lượt điểm danh dự kiến", str(summary["expected_attendance"])],
        ["Số lượt có mặt", str(summary["present_count"])],
        ["Số lượt vắng", str(summary["absent_count"])],
        ["Tỷ lệ tham dự", _format_percentage(summary["attendance_rate"])],
    ]
    story.append(_pdf_table(summary_data, [95 * mm, 45 * mm], PDF_REGULAR_FONT_NAME, 8))

    filter_lines = []
    filter_labels = {
        "term_id": "ID học kỳ",
        "course_section_id": "ID lớp học phần",
        "date_from": "Từ ngày",
        "date_to": "Đến ngày",
    }
    for key, label in filter_labels.items():
        value = filters.get(key)
        if value is not None:
            filter_lines.append(f"{escape(str(label))}: {escape(str(value))}")
    if filter_lines:
        story.extend(
            [
                Spacer(1, 3 * mm),
                Paragraph("Bộ lọc: " + " | ".join(filter_lines), small_style),
            ]
        )

    story.append(Paragraph("2. Thống kê theo lớp học phần", heading_style))
    section_data = [
        [
            "Mã lớp",
            "Mã HP",
            "Tên học phần",
            "Học kỳ",
            "Giảng viên",
            "Sinh viên",
            "Buổi",
            "Dự kiến",
            "Có mặt",
            "Vắng",
            "Tỷ lệ",
        ]
    ]
    for item in analytics["section_rows"]:
        section_data.append(
            [
                escape(str(item["section_code"])),
                escape(str(item["course_code"])),
                Paragraph(escape(str(item["course_name"])), small_style),
                Paragraph(escape(str(item["term_name"])), small_style),
                Paragraph(escape(str(item["lecturer_name"])), small_style),
                str(item["student_count"]),
                str(item["session_count"]),
                str(item["expected_attendance"]),
                str(item["present_count"]),
                str(item["absent_count"]),
                _format_percentage(item["attendance_rate"]),
            ]
        )
    if len(section_data) == 1:
        section_data.append(["Không có dữ liệu"] + [""] * 10)

    section_widths = [
        23 * mm,
        18 * mm,
        35 * mm,
        30 * mm,
        30 * mm,
        13 * mm,
        11 * mm,
        16 * mm,
        13 * mm,
        13 * mm,
        17 * mm,
    ]
    story.append(_pdf_table(section_data, section_widths, PDF_REGULAR_FONT_NAME))

    story.extend(
        [
            PageBreak(),
            Paragraph("3. Thống kê theo sinh viên", heading_style),
        ]
    )
    student_data = [
        [
            "Mã sinh viên",
            "Họ tên",
            "ID lớp học phần",
            "Số buổi",
            "Dự kiến",
            "Có mặt",
            "Vắng",
            "Tỷ lệ",
        ]
    ]
    for item in analytics["student_rows"]:
        student_data.append(
            [
                escape(str(item["student_code"])),
                Paragraph(escape(str(item["student_name"])), small_style),
                str(item["course_section_id"]),
                str(item["session_count"]),
                str(item["expected_attendance"]),
                str(item["present_count"]),
                str(item["absent_count"]),
                _format_percentage(item["attendance_rate"]),
            ]
        )
    if len(student_data) == 1:
        student_data.append(["Không có dữ liệu"] + [""] * 7)

    student_widths = [
        35 * mm,
        55 * mm,
        30 * mm,
        20 * mm,
        23 * mm,
        20 * mm,
        20 * mm,
        25 * mm,
    ]
    story.append(_pdf_table(student_data, student_widths, PDF_REGULAR_FONT_NAME))

    document.build(story)
    output.seek(0)
    return output.getvalue()


def get_export_filename(extension):
    timestamp = timezone.localtime().strftime("%Y%m%d_%H%M%S")
    return f"campusflow_attendance_{timestamp}.{extension}"
