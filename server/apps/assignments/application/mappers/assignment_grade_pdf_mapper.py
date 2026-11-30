from apps.assignments.application.dto.assignment_grade_pdf_dto import (
    AssignmentGradePdfDTO,
    AssignmentGradeRowDTO,
)


class AssignmentGradePdfMapper:

    @staticmethod
    def _format_decimal(value):
        if value is None:
            return None

        return f"{float(value):.2f}"

    @classmethod
    def to_dto(cls, data: dict) -> AssignmentGradePdfDTO:
        assignment = data["assignment"]
        subject = data["subject"]
        students = data["students"]
        attempts = data["attempts"]

        rows = []

        for student in students:
            attempt = attempts.get(str(student.pk))

            score = None
            total_score = None

            if attempt is not None:
                score = cls._format_decimal(attempt.score)
                total_score = cls._format_decimal(
                    attempt.total_score
                )

            rows.append(
                AssignmentGradeRowDTO(
                    student_id=student.student_id or "",
                    full_name=student.full_name or "",
                    score=score,
                    total_score=total_score,
                )
            )

        return AssignmentGradePdfDTO(
            title=assignment.title or "Bảng điểm",
            subject_name=(
                getattr(subject, "name", None) or ""
            ),
            rows=rows,
        )