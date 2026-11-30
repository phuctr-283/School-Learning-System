from functools import lru_cache

from django.conf import settings
from django.utils.module_loading import import_string

from apps.assignments.infrastructure.persistence.repositories.mongo_assignment_repository import (
    MongoAssignmentRepository,
)

from apps.assignments.infrastructure.services.pdf.reportlab_assignment_pdf_generator import (
    ReportLabAssignmentPdfGenerator,
)

from apps.assignments.application.use_cases.export_assignment_pdf_use_case import (
    ExportAssignmentPdfUseCase,
)


def build_export_assignment_pdf_use_case() -> ExportAssignmentPdfUseCase:
    repository = MongoAssignmentRepository()

    pdf_generator = ReportLabAssignmentPdfGenerator()

    return ExportAssignmentPdfUseCase(
        assignment_repository=repository,
        pdf_generator=pdf_generator,
    )


@lru_cache(maxsize=1)
def get_export_assignment_pdf_use_case():
    return build_export_assignment_pdf_use_case()