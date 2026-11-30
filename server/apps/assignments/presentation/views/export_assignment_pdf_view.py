
from __future__ import annotations

import logging

from django.http import HttpResponse
from django.utils.text import slugify

from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assignments.application.use_cases.export_assignment_pdf_use_case import (
    AssignmentNotFoundError,
)
from apps.assignments.application.ports.assignment_pdf_generator import (
    AssignmentPdfGenerationError,
)
from apps.assignments.infrastructure.dependencies.assignment_pdf_dependency import (
    get_export_assignment_pdf_use_case,
)

logger = logging.getLogger(__name__)


class ExportAssignmentPdfView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, assignment_id: str, *args, **kwargs):
        try:
            # 1. Validate assignment_id
            if not assignment_id or not assignment_id.strip():
                return Response(
                    {
                        "success": False,
                        "message": "Assignment ID không hợp lệ.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # 2. Resolve Use Case
            use_case = get_export_assignment_pdf_use_case()

            if use_case is None:
                logger.error(
                    "Export Assignment PDF Use Case is not configured."
                )
                return Response(
                    {
                        "success": False,
                        "message": "Chức năng xuất PDF chưa được cấu hình.",
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            # 3. Execute Use Case
            result = use_case.execute(
                assignment_id=assignment_id
            )

            pdf_bytes = result["pdf_bytes"]
            subject_name = result.get("subject_name") or "Mon hoc"
            assignment_title = result.get("title") or "Bai tap"

            # 4. Validate generated PDF
            if not isinstance(pdf_bytes, (bytes, bytearray)):
                logger.error(
                    "Invalid PDF output type for assignment %s: %s",
                    assignment_id,
                    type(pdf_bytes).__name__,
                )
                return Response(
                    {
                        "success": False,
                        "message": "Dữ liệu PDF được tạo không hợp lệ.",
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            if not pdf_bytes:
                logger.error(
                    "Empty PDF output for assignment %s",
                    assignment_id,
                )
                return Response(
                    {
                        "success": False,
                        "message": "File PDF được tạo không có dữ liệu.",
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            # 5. Build filename from subject and assignment title
            # Build filename from assignment metadata
            subject_slug = slugify(
                (subject_name or "Mon hoc").replace("đ", "d").replace("Đ", "D"),
                allow_unicode=False,
            ) or "Mon_hoc"

            title_slug = slugify(
                (assignment_title or "Bai tap").replace("đ", "d").replace("Đ", "D"),
                allow_unicode=False,
            ) or "Bai_tap"

            filename = f"{subject_slug}_{title_slug}.pdf"

            # 6. Build HTTP response
            response = HttpResponse(
                bytes(pdf_bytes),
                content_type="application/pdf",
            )

            response["Content-Disposition"] = (
                f'attachment; filename="{filename}"'
            )
            response["Content-Length"] = str(len(pdf_bytes))
            response["X-Content-Type-Options"] = "nosniff"
            response["Cache-Control"] = "private, no-store"
            print(filename)
            return response

        except AssignmentNotFoundError as error:
            logger.warning(
                "Assignment not found during PDF export: %s",
                assignment_id,
            )

            return Response(
                {
                    "success": False,
                    "message": str(error),
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        except PermissionDenied as error:
            logger.warning(
                "Permission denied for assignment PDF export: %s",
                assignment_id,
            )

            return Response(
                {
                    "success": False,
                    "message": str(error),
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        except ValueError as error:
            logger.warning(
                "Invalid input for assignment PDF export %s: %s",
                assignment_id,
                error,
            )

            return Response(
                {
                    "success": False,
                    "message": str(error),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        except AssignmentPdfGenerationError as error:
            logger.exception(
                "PDF generation failed for assignment %s",
                assignment_id,
            )

            return Response(
                {
                    "success": False,
                    "message": str(error),
                },
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        except Exception:
            logger.exception(
                "Unexpected PDF export error for assignment %s",
                assignment_id,
            )

            return Response(
                {
                    "success": False,
                    "message": "Không thể tạo file PDF. Vui lòng thử lại sau.",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
