from __future__ import annotations

from typing import Protocol

from apps.assignments.application.dto.assignment_pdf_dto import AssignmentPdfDTO


class AssignmentPdfGenerationError(Exception):
    """Raised when the PDF output adapter cannot render the document."""


class AssignmentPdfGenerator(Protocol):
    """Output port. Application does not know whether ReportLab or another
    library creates the PDF.
    """

    def generate(self, assignment: AssignmentPdfDTO) -> bytes:
        ...
