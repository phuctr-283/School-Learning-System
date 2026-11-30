from apps.assignments.application.mappers.assignment_grade_pdf_mapper import (
    AssignmentGradePdfMapper,
)


class AssignmentGradePdfNotFoundError(Exception):
    pass


class ExportAssignmentGradePdfUseCase:

    def __init__(
        self,
        *,
        repository,
        pdf_generator,
    ):
        self.repository = repository
        self.pdf_generator = pdf_generator

    def execute(
        self,
        *,
        assignment_application_id: str,
        class_section_id: str,
    ) -> bytes:
        data = self.repository.get_report_data(
            assignment_application_id=assignment_application_id,
            class_section_id=class_section_id,
        )

        if data is None:
            raise AssignmentGradePdfNotFoundError(
                "Không tìm thấy bài được giao hoặc lớp học phần."
            )

        report = AssignmentGradePdfMapper.to_dto(data)

        return self.pdf_generator.generate(report)