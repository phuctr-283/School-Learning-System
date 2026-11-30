from dataclasses import dataclass, field


@dataclass(frozen=True)
class AssignmentPdfOptionDTO:
    option_id: str
    content: str


@dataclass(frozen=True)
class AssignmentPdfQuestionDTO:
    question_id: str
    question_type: str
    question: str
    content: str | None = None
    options: list[AssignmentPdfOptionDTO] = field(default_factory=list)


@dataclass(frozen=True)
class AssignmentPdfDTO:
    title: str
    subject_name: str
    questions: list[AssignmentPdfQuestionDTO]
