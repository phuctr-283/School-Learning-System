import os
from pathlib import Path
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    ParagraphStyle,
    getSampleStyleSheet,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from apps.assignments.application.dto.assignment_grade_pdf_dto import (
    AssignmentGradePdfDTO,
)


class ReportLabAssignmentGradePdfGenerator:

    def __init__(
        self,
        *,
        font_path: str | None = None,
        bold_font_path: str | None = None,
    ):
        self.font_name = self._register_font(
            font_path,
            bold_font_path,
        )
        self.styles = self._build_styles()

    def generate(
        self,
        report: AssignmentGradePdfDTO,
    ) -> bytes:
        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=42,
            leftMargin=42,
            topMargin=42,
            bottomMargin=42,
            title=report.title or "Bảng điểm",
            author="School Learning System",
        )

        story = [
            Paragraph(
                self._escape(report.title),
                self.styles["title"],
            ),
            Spacer(1, 5),
            Paragraph(
                self._escape(report.subject_name),
                self.styles["subject"],
            ),
            Spacer(1, 22),
        ]

        rows = [[
            Paragraph("STT", self.styles["table_header"]),
            Paragraph("MSSV", self.styles["table_header"]),
            Paragraph("Họ tên", self.styles["table_header"]),
            Paragraph("Điểm", self.styles["table_header"]),
        ]]

        for index, item in enumerate(report.rows, start=1):
            if item.score is None:
                score_text = "—"
            elif item.total_score is not None:
                score_text = (
                    f"{item.score} / {item.total_score}"
                )
            else:
                score_text = item.score

            rows.append([
                Paragraph(str(index), self.styles["cell_center"]),
                Paragraph(
                    self._escape(item.student_id),
                    self.styles["cell"],
                ),
                Paragraph(
                    self._escape(item.full_name),
                    self.styles["cell"],
                ),
                Paragraph(
                    self._escape(score_text),
                    self.styles["cell_center"],
                ),
            ])

        table = Table(
            rows,
            colWidths=[42, 105, 265, 99],
            repeatRows=1,
            hAlign="LEFT",
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F4F8")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#26364A")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DCE2E8")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("ALIGN", (3, 0), (3, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ("LINEBELOW", (0, 0), (-1, 0), 1, colors.HexColor("#B8C4D1")),
        ]))

        story.append(table)

        document.build(story)

        return buffer.getvalue()

    def _build_styles(self):
        base = getSampleStyleSheet()
        regular = self.font_name
        bold = f"{self.font_name}-Bold"

        return {
            "title": ParagraphStyle(
                "GradePdfTitle",
                parent=base["Title"],
                fontName=bold,
                fontSize=17,
                leading=23,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#24364B"),
            ),
            "subject": ParagraphStyle(
                "GradePdfSubject",
                parent=base["Normal"],
                fontName=regular,
                fontSize=11,
                leading=16,
                alignment=TA_CENTER,
            ),
            "table_header": ParagraphStyle(
                "GradePdfTableHeader",
                parent=base["Normal"],
                fontName=bold,
                fontSize=9.5,
                leading=13,
                alignment=TA_CENTER,
            ),
            "cell": ParagraphStyle(
                "GradePdfCell",
                parent=base["Normal"],
                fontName=regular,
                fontSize=9.5,
                leading=13,
                alignment=TA_LEFT,
            ),
            "cell_center": ParagraphStyle(
                "GradePdfCellCenter",
                parent=base["Normal"],
                fontName=regular,
                fontSize=9.5,
                leading=13,
                alignment=TA_CENTER,
            ),
        }

    @staticmethod
    def _escape(value):
        return (
            str(value or "")
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

    @staticmethod
    def _register_font(
        font_path: str | None,
        bold_font_path: str | None,
    ) -> str:
        regular_candidates = [
            font_path,
            os.getenv("ASSIGNMENT_PDF_FONT"),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]

        regular = next(
            (
                Path(path)
                for path in regular_candidates
                if path and Path(path).is_file()
            ),
            None,
        )

        if regular is None:
            raise RuntimeError(
                "Không tìm thấy font Unicode cho PDF."
            )

        bold_candidates = [
            bold_font_path,
            os.getenv("ASSIGNMENT_PDF_BOLD_FONT"),
            str(regular.with_name("DejaVuSans-Bold.ttf")),
            str(regular.with_name("NotoSans-Bold.ttf")),
            "C:/Windows/Fonts/arialbd.ttf",
        ]

        bold = next(
            (
                Path(path)
                for path in bold_candidates
                if path and Path(path).is_file()
            ),
            regular,
        )

        family = "AssignmentGradeUnicode"
        bold_family = f"{family}-Bold"

        if family not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont(family, str(regular))
            )

        if bold_family not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont(bold_family, str(bold))
            )

        pdfmetrics.registerFontFamily(
            family,
            normal=family,
            bold=bold_family,
            italic=family,
            boldItalic=bold_family,
        )

        return family