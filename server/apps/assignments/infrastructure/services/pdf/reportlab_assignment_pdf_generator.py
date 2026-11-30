from __future__ import annotations

import os
import re
import secrets
from io import BytesIO
from pathlib import Path
from typing import Any, Iterable

import bleach
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BalancedColumns,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from apps.assignments.application.ports.assignment_pdf_generator import (
    AssignmentPdfGenerationError,
)
from apps.assignments.application.dto.assignment_pdf_dto import (
    AssignmentPdfDTO,
    AssignmentPdfOptionDTO,
    AssignmentPdfQuestionDTO,
)


_ALLOWED_MARKUP_TAGS = {
    "b", "strong", "i", "em", "u", "br", "p", "div", "span",
    "ul", "ol", "li", "sub", "sup", "pre", "code",
}
_ALLOWED_MARKUP_ATTRIBUTES = {"*": ["class"]}


class ReportLabAssignmentPdfGenerator:
    """Build an A4 PDF from an AssignmentPdfDTO."""

    def __init__(
        self,
        *,
        font_path: str | None = None,
        bold_font_path: str | None = None,
        supplementary_columns: int = 2,
    ) -> None:
        self.font_name = self._register_unicode_font(font_path, bold_font_path)
        self.supplementary_columns = max(1, int(supplementary_columns))
        self.styles = self._build_styles()
        self.cleaner = bleach.Cleaner(
            tags=_ALLOWED_MARKUP_TAGS,
            attributes=_ALLOWED_MARKUP_ATTRIBUTES,
            strip=True,
            strip_comments=True,
        )

    def generate(self, assignment: AssignmentPdfDTO) -> bytes:
        if not assignment.questions:
            raise AssignmentPdfGenerationError(
                "Bài tập chưa có câu hỏi để xuất PDF."
            )

        buffer = BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=48,
            leftMargin=48,
            topMargin=48,
            bottomMargin=48,
            title=assignment.title or "Bài tập",
            author="",
        )

        try:
            document.build(self._build_story(assignment))
        except Exception as exc:
            raise AssignmentPdfGenerationError(
                "Không thể tạo file PDF cho bài tập."
            ) from exc

        return buffer.getvalue()

    # =========================================================
    # RANDOMIZE OPTIONS
    # =========================================================

    @staticmethod
    def _shuffle_options(
        options: Iterable[AssignmentPdfOptionDTO],
    ) -> list[AssignmentPdfOptionDTO]:
        """Shuffle a copy; do not mutate the DTO's original option list."""
        items = list(options or [])
        secrets.SystemRandom().shuffle(items)
        return items

    # =========================================================
    # BUILD PDF CONTENT
    # =========================================================

    def _build_story(self, assignment: AssignmentPdfDTO) -> list[Any]:
        story: list[Any] = [
            Paragraph(
                escape_xml(assignment.subject_name or ""),
                self.styles["subject"],
            ),
            Spacer(1, 4),
            Paragraph(
                escape_xml(assignment.title or ""),
                self.styles["title"],
            ),
            Spacer(1, 12),
        ]

        for index, question in enumerate(assignment.questions, start=1):
            story.extend(self._render_question(question, index))
            story.append(Spacer(1, 10))

        return story

    def _render_question(
        self,
        question: AssignmentPdfQuestionDTO,
        number: int,
    ) -> list[Any]:
        question_type = self._normalise_type(question.question_type)
        prompt = self._to_reportlab_markup(question.question)

        story: list[Any] = [
            Paragraph(
                f"<b>Câu {number}:</b> {prompt}",
                self.styles["question"],
            )
        ]

        # Multiple Choice
        if question_type == "multiple_choice":
            story.extend(self._render_supplement(question.content))
            story.extend(self._render_multiple_choice(question.options))

        # True / False
        elif question_type == "true_false":
            story.extend(self._render_supplement(question.content))
            story.extend(
                self._render_items_with_answer_lines(question.options)
            )

        # Ordering
        elif question_type == "ordering":
            story.extend(self._render_supplement(question.content))
            story.extend(
                self._render_ordering_items(question.options)
            )

        # Drag and Drop
        elif question_type == "drag_and_drop":
            story.extend(
                self._render_drag_template(question.content or "")
            )
            story.extend(
                self._render_answer_bank(question.options)
            )

        # Unknown question types
        else:
            story.extend(self._render_supplement(question.content))
            story.extend(
                self._render_multiple_choice(question.options)
            )

        return story

    # =========================================================
    # SUPPLEMENTARY CONTENT
    # =========================================================

    def _render_supplement(
        self,
        content: str | None,
    ) -> list[Any]:
        if not content or not content.strip():
            return []

        paragraph = Paragraph(
            self._to_reportlab_markup(content),
            self.styles["supplement"],
        )

        if self.supplementary_columns == 1:
            return [
                paragraph,
                Spacer(1, 4),
            ]

        return [
            BalancedColumns(
                [paragraph],
                nCols=self.supplementary_columns,
                needed=0,
                spaceAfter=4,
                innerPadding=12,
            )
        ]

    # =========================================================
    # MULTIPLE CHOICE
    # =========================================================

    def _render_multiple_choice(
        self,
        options: Iterable[AssignmentPdfOptionDTO],
    ) -> list[Any]:
        items = self._shuffle_options(options)

        if not items:
            return []

        paragraphs = [
            Paragraph(
                f"<b>{self._alpha_label(index)}.</b> "
                f"{self._to_reportlab_markup(option.content)}",
                self.styles["option"],
            )
            for index, option in enumerate(items)
        ]

        max_length = max(
            len(str(option.content or "").strip())
            for option in items
        )

        total_options = len(items)

        # Automatically select the number of columns.
        if total_options >= 4 and max_length <= 25:
            columns = 4
        elif total_options >= 2 and max_length <= 65:
            columns = 2
        else:
            columns = 1

        if columns == 1:
            return paragraphs

        rows = []

        for start in range(0, total_options, columns):
            row = paragraphs[start:start + columns]

            while len(row) < columns:
                row.append("")

            rows.append(row)

        available_width = A4[0] - 96
        col_width = available_width / columns

        table = Table(
            rows,
            colWidths=[col_width] * columns,
            hAlign="LEFT",
            splitByRow=1,
        )

        table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))

        return [table]

    # =========================================================
    # TRUE / FALSE
    # =========================================================

    def _render_items_with_answer_lines(
        self,
        options: Iterable[AssignmentPdfOptionDTO],
    ) -> list[Any]:
        """Render True/False items with compact answer lines."""

        items = self._shuffle_options(options)

        if not items:
            return []

        rows = []

        for index, option in enumerate(items, start=1):
            rows.append([
                Paragraph(
                    f"<b>{index}.</b> "
                    f"{self._to_reportlab_markup(option.content)}",
                    self.styles["option"],
                ),
                Paragraph(
                    "................................",
                    self.styles["answer_line"],
                ),
            ])

        table = Table(
            rows,
            colWidths=[350, 145],
            hAlign="LEFT",
            splitByRow=1,
        )

        table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))

        return [table]

    # =========================================================
    # ORDERING
    # =========================================================

    def _render_ordering_items(
        self,
        options: Iterable[AssignmentPdfOptionDTO],
    ) -> list[Any]:
        """
        Render Ordering with:
        - Fixed 45% content column.
        - Fixed 55% answer column.
        - Equal column widths across all rows.
        - Dotted lines repeated when content wraps.
        """

        items = self._shuffle_options(options)

        if not items:
            return []

        available_width = A4[0] - 48 - 48

        # Keep the same column widths for every row.
        content_col_width = available_width * 0.45
        answer_col_width = available_width * 0.55

        padding = 5

        content_width = content_col_width - (2 * padding)
        answer_width = answer_col_width - (2 * padding)

        content_style = ParagraphStyle(
            "OrderingOption",
            parent=self.styles["option"],
            fontSize=10,
            leading=15,
            wordWrap="CJK",
            splitLongWords=1,
            spaceBefore=0,
            spaceAfter=0,
        )

        answer_style = ParagraphStyle(
            "OrderingAnswer",
            parent=self.styles["answer_line"],
            fontSize=9.5,
            leading=15,
            spaceBefore=0,
            spaceAfter=0,
        )

        # Calculate a consistent dotted-line length.
        dot_width = pdfmetrics.stringWidth(
            ".",
            self.font_name,
            answer_style.fontSize,
        )

        dot_count = max(
            1,
            int((answer_width - 8) / dot_width),
        )

        dotted_line = "." * dot_count

        rows = []

        for index, option in enumerate(items, start=1):
            content = Paragraph(
                f"<b>{index}.</b> "
                f"{self._to_reportlab_markup(option.content)}",
                content_style,
            )

            # Calculate the actual number of wrapped content lines.
            content.wrap(content_width, 10000)

            line_count = max(
                1,
                len(content.blPara.lines),
            )

            # Repeat dotted lines according to content line count.
            answer = Paragraph(
                "<br/>".join([dotted_line] * line_count),
                answer_style,
            )

            rows.append([
                content,
                answer,
            ])

        table = Table(
            rows,
            colWidths=[
                content_col_width,
                answer_col_width,
            ],
            hAlign="LEFT",
            splitByRow=1,
        )

        table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), padding),
            ("RIGHTPADDING", (0, 0), (-1, -1), padding),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.lightgrey),
        ]))

        return [table]

    # =========================================================
    # DRAG AND DROP
    # =========================================================

    def _render_drag_template(
        self,
        content: str,
    ) -> list[Any]:
        if not content.strip():
            return []

        markup = self._to_reportlab_markup(content)
        markup = re.sub(
            r"_{3,}",
            "<u>____________</u>",
            markup,
        )

        return [
            Paragraph(
                markup,
                self.styles["drag_template"],
            ),
            Spacer(1, 5),
        ]

    def _render_answer_bank(
        self,
        options: Iterable[AssignmentPdfOptionDTO],
    ) -> list[Any]:
        items = self._shuffle_options(options)

        if not items:
            return []

        paragraphs = [
            Paragraph(
                f"<b>{self._alpha_label(index)}.</b> "
                f"{self._to_reportlab_markup(option.content)}",
                self.styles["option"],
            )
            for index, option in enumerate(items)
        ]

        result: list[Any] = [
            Paragraph(
                "<b>Đáp án:</b>",
                self.styles["bank_title"],
            )
        ]

        if len(paragraphs) > 2:
            midpoint = (len(paragraphs) + 1) // 2

            left = paragraphs[:midpoint]
            right = paragraphs[midpoint:]

            rows = []

            for row_index in range(max(len(left), len(right))):
                rows.append([
                    left[row_index] if row_index < len(left) else "",
                    right[row_index] if row_index < len(right) else "",
                ])

            table = Table(
                rows,
                colWidths=[247, 247],
                hAlign="LEFT",
            )

            table.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.grey),
            ]))

            result.append(table)

        else:
            result.extend(paragraphs)

        return result

    # =========================================================
    # HTML / REPORTLAB MARKUP
    # =========================================================

    def _to_reportlab_markup(
        self,
        value: str | None,
    ) -> str:
        if value is None:
            return ""

        text = str(value).replace("\r\n", "\n").replace("\r", "\n")

        cleaned = self.cleaner.clean(
            text.replace("\n", "<br/>")
        )

        cleaned = re.sub(
            r"<\s*/?\s*(p|div|span)\b[^>]*>",
            "<br/>",
            cleaned,
            flags=re.I,
        )

        cleaned = re.sub(
            r"<\s*li\b[^>]*>",
            "&#8226; ",
            cleaned,
            flags=re.I,
        )

        cleaned = re.sub(
            r"<\s*/\s*li\s*>",
            "<br/>",
            cleaned,
            flags=re.I,
        )

        cleaned = re.sub(
            r"<\s*/?\s*(ul|ol|pre|code)\b[^>]*>",
            "",
            cleaned,
            flags=re.I,
        )

        cleaned = re.sub(
            r"<\s*sup\s*>",
            "<super>",
            cleaned,
            flags=re.I,
        )

        cleaned = re.sub(
            r"<\s*/\s*sup\s*>",
            "</super>",
            cleaned,
            flags=re.I,
        )

        cleaned = re.sub(
            r"<\s*br\s*/?\s*>",
            "<br/>",
            cleaned,
            flags=re.I,
        )

        cleaned = re.sub(
            r"(?:<br/>\s*){3,}",
            "<br/><br/>",
            cleaned,
        )

        return cleaned.strip()

    # =========================================================
    # PDF STYLES
    # =========================================================

    def _build_styles(self) -> dict[str, ParagraphStyle]:
        base = getSampleStyleSheet()

        regular = self.font_name
        bold = f"{self.font_name}-Bold"

        return {
            "subject": ParagraphStyle(
                "Subject",
                parent=base["Normal"],
                fontName=bold,
                fontSize=12,
                leading=16,
                alignment=TA_CENTER,
                spaceAfter=2,
            ),

            "title": ParagraphStyle(
                "AssignmentTitle",
                parent=base["Title"],
                fontName=bold,
                fontSize=17,
                leading=22,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#222222"),
                spaceAfter=4,
            ),

            "question": ParagraphStyle(
                "Question",
                parent=base["BodyText"],
                fontName=regular,
                fontSize=10.5,
                leading=15,
                alignment=TA_LEFT,
                spaceBefore=5,
                spaceAfter=4,
            ),

            "supplement": ParagraphStyle(
                "Supplement",
                parent=base["BodyText"],
                fontName=regular,
                fontSize=9.5,
                leading=13,
                alignment=TA_LEFT,
                spaceBefore=2,
                spaceAfter=3,
            ),

            "option": ParagraphStyle(
                "Option",
                parent=base["BodyText"],
                fontName=regular,
                fontSize=10,
                leading=14,
                leftIndent=8,
                spaceBefore=1,
                spaceAfter=2,
            ),

            "answer_line": ParagraphStyle(
                "AnswerLine",
                parent=base["BodyText"],
                fontName=regular,
                fontSize=9.5,
                leading=14,
                alignment=TA_LEFT,
            ),

            "drag_template": ParagraphStyle(
                "DragTemplate",
                parent=base["BodyText"],
                fontName=regular,
                fontSize=10.5,
                leading=16,
                spaceBefore=4,
                spaceAfter=5,
            ),

            "bank_title": ParagraphStyle(
                "AnswerBankTitle",
                parent=base["BodyText"],
                fontName=bold,
                fontSize=10,
                leading=14,
                spaceBefore=4,
                spaceAfter=3,
            ),
        }

    # =========================================================
    # FONT REGISTRATION
    # =========================================================

    @staticmethod
    def _register_unicode_font(
        font_path: str | None,
        bold_font_path: str | None,
    ) -> str:
        regular_candidates = [
            font_path,
            os.getenv("ASSIGNMENT_PDF_FONT"),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]

        regular_path = next(
            (
                Path(path)
                for path in regular_candidates
                if path and Path(path).is_file()
            ),
            None,
        )

        if regular_path is None:
            raise AssignmentPdfGenerationError(
                "Không tìm thấy font Unicode. Cài DejaVu Sans/Noto Sans hoặc "
                "truyền font_path khi khởi tạo ReportLabAssignmentPdfGenerator."
            )

        bold_candidates = [
            bold_font_path,
            os.getenv("ASSIGNMENT_PDF_BOLD_FONT"),
            str(regular_path.with_name("DejaVuSans-Bold.ttf")),
            str(regular_path.with_name("NotoSans-Bold.ttf")),
            "C:/Windows/Fonts/arialbd.ttf",
        ]

        bold_path = next(
            (
                Path(path)
                for path in bold_candidates
                if path and Path(path).is_file()
            ),
            regular_path,
        )

        family = "AssignmentUnicode"
        bold_family = f"{family}-Bold"

        if family not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont(family, str(regular_path))
            )

        if bold_family not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont(bold_family, str(bold_path))
            )

        pdfmetrics.registerFontFamily(
            family,
            normal=family,
            bold=bold_family,
            italic=family,
            boldItalic=bold_family,
        )

        return family

    # =========================================================
    # QUESTION TYPE NORMALIZATION
    # =========================================================

    @staticmethod
    def _normalise_type(
        value: str | None,
    ) -> str:
        raw = (
            (value or "")
            .strip()
            .lower()
            .replace("-", "_")
            .replace(" ", "_")
        )

        aliases = {
            "multiplechoice": "multiple_choice",
            "mcq": "multiple_choice",
            "truefalse": "true_false",
            "tf": "true_false",
            "drag_drop": "drag_and_drop",
            "fill_blank": "drag_and_drop",
            "fill_in_the_blank": "drag_and_drop",
            "ordering_question": "ordering",
        }

        return aliases.get(raw, raw)

    # =========================================================
    # OPTION LABEL
    # =========================================================

    @staticmethod
    def _alpha_label(index: int) -> str:
        result = ""
        number = index + 1

        while number:
            number, remainder = divmod(number - 1, 26)
            result = chr(97 + remainder) + result

        return result


def escape_xml(value: str) -> str:
    """Escape plain DTO fields before passing them to ReportLab Paragraph."""

    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )