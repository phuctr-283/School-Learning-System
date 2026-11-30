from django.http import HttpResponse

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from apps.assignments.infrastructure.dependencies.assignment_grade_pdf_dependency import (
    get_export_assignment_grade_pdf_use_case,
)
from apps.assignments.application.use_cases.export_assignment_grade_pdf_use_case import (
    AssignmentGradePdfNotFoundError,
)


class ExportAssignmentGradePdfView(APIView):

    permission_classes = [IsAuthenticated]

    def get(
        self,
        request,
        assignment_application_id: str,
        class_section_id: str,
    ):
        assignment_application_id = (
            assignment_application_id or ""
        ).strip()

        class_section_id = (
            class_section_id or ""
        ).strip()

        if not assignment_application_id or not class_section_id:
            return Response(
                {
                    "message": "Thiếu mã bài được giao hoặc mã lớp học phần."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            use_case = get_export_assignment_grade_pdf_use_case()

            pdf_bytes = use_case.execute(
                assignment_application_id=assignment_application_id,
                class_section_id=class_section_id,
            )

            response = HttpResponse(
                pdf_bytes,
                content_type="application/pdf",
            )

            response["Content-Disposition"] = (
                'attachment; filename="assignment-grade.pdf"'
            )
            response["Content-Length"] = str(len(pdf_bytes))
            response["X-Content-Type-Options"] = "nosniff"
            response["Cache-Control"] = "private, no-store"

            return response

        except AssignmentGradePdfNotFoundError as exc:
            return Response(
                {"message": str(exc)},
                status=status.HTTP_404_NOT_FOUND,
            )

        except Exception:
            return Response(
                {
                    "message": "Không thể xuất file PDF bảng điểm."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )