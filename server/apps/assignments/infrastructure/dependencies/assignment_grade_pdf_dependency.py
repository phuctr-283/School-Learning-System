from functools import lru_cache

from apps.assignments.infrastructure.persistence.repositories.mongo_assignment_grade_pdf_repository import (
    MongoAssignmentGradePdfRepository,
)
from apps.assignments.infrastructure.services.pdf.reportlab_assignment_grade_pdf_generator import (
    ReportLabAssignmentGradePdfGenerator,
)
from apps.assignments.application.use_cases.export_assignment_grade_pdf_use_case import (
    ExportAssignmentGradePdfUseCase,
)


@lru_cache(maxsize=1)
def get_export_assignment_grade_pdf_use_case():
    repository = MongoAssignmentGradePdfRepository()
    pdf_generator = ReportLabAssignmentGradePdfGenerator()

    return ExportAssignmentGradePdfUseCase(
        repository=repository,
        pdf_generator=pdf_generator,
    )