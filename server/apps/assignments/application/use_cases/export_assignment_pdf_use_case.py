from apps.assignments.application.mappers.assignment_pdf_mapper import (
    to_assignment_pdf_dto,
)


class AssignmentNotFoundError(Exception):
    pass


class ExportAssignmentPdfUseCase:
    def __init__(self, assignment_repository, pdf_generator):
        self.assignment_repository = assignment_repository
        self.pdf_generator = pdf_generator

    def execute(self, *, assignment_id: str) -> dict:
        assignment = self.assignment_repository.get_assignment_for_pdf(
            assignment_id=assignment_id,
        )

        if assignment is None:
            raise AssignmentNotFoundError(
                "Không tìm thấy bài tập cần xuất PDF."
            )

        pdf_dto = to_assignment_pdf_dto(assignment)

        pdf_bytes = self.pdf_generator.generate(pdf_dto)

        return {
            "pdf_bytes": pdf_bytes,
            "title": pdf_dto.title,
            "subject_name": pdf_dto.subject_name,
        }