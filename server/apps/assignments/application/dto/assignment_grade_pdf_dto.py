from dataclasses import dataclass


@dataclass(frozen=True)
class AssignmentGradeRowDTO:
    student_id: str
    full_name: str
    score: str | None
    total_score: str | None


@dataclass(frozen=True)
class AssignmentGradePdfDTO:
    title: str
    subject_name: str
    rows: list[AssignmentGradeRowDTO]