from apps.assignments.infrastructure.persistence.models.assignment_application_model import (
    AssignmentApplicationModel,
)
from apps.assignments.infrastructure.persistence.models.assignment_attempt_model import (
    AssignmentAttemptModel,
)
from apps.class_sections.infrastructure.persistence.models.class_section_student_model import (
    ClassSectionStudentModel,
)


class MongoAssignmentGradePdfRepository:

    @staticmethod
    def _resolve(value):
        if value is None:
            return None

        if hasattr(value, "fetch"):
            return value.fetch()

        return value

    def get_report_data(
        self,
        *,
        assignment_application_id: str,
        class_section_id: str,
    ):
        application = AssignmentApplicationModel.objects(
            assignment_application_id=assignment_application_id,
        ).first()

        if application is None:
            return None

        # Xác nhận lớp học phần thuộc bài được giao.
        class_section = None

        for item in application.class_sections or []:
            section = self._resolve(item.class_section)

            if (
                section
                and section.class_section_id == class_section_id
            ):
                class_section = section
                break

        if class_section is None:
            return None

        # Lấy toàn bộ sinh viên thuộc lớp, kể cả sinh viên chưa làm.
        class_student_records = (
            ClassSectionStudentModel.objects(
                class_section=class_section,
            )
            .select_related()
        )

        students = [
            self._resolve(item.student)
            for item in class_student_records
        ]

        students = [
            student
            for student in students
            if student is not None
        ]

        students.sort(
            key=lambda student: (
                student.student_id or ""
            ).lower()
        )

        # Chỉ lấy các lượt đã nộp hoặc đã chấm.
        attempts = (
            AssignmentAttemptModel.objects(
                assignment_application=application,
                class_section=class_section,
                status__in=["submitted", "graded"],
            )
            .order_by("-submitted_at", "-created_at")
            .select_related()
        )

        # Mỗi sinh viên lấy lượt nộp mới nhất.
        latest_attempts = {}

        for attempt in attempts:
            student = self._resolve(attempt.student)

            if student is None:
                continue

            student_key = str(student.pk)

            if student_key not in latest_attempts:
                latest_attempts[student_key] = attempt

        assignment = self._resolve(application.assignment)

        if assignment is None:
            return None

        subject = self._resolve(
            getattr(assignment, "subject", None)
        )

        return {
            "application": application,
            "assignment": assignment,
            "subject": subject,
            "students": students,
            "attempts": latest_attempts,
        }