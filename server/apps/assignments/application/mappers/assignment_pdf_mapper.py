from __future__ import annotations

from typing import Any, Iterable

from apps.assignments.application.dto.assignment_pdf_dto import (
    AssignmentPdfDTO,
    AssignmentPdfOptionDTO,
    AssignmentPdfQuestionDTO,
)


def _items(value: Any) -> Iterable[Any]:
    '''Support MongoEngine list fields, embedded documents and QuerySets.'''
    if value is None:
        return ()
    all_method = getattr(value, "all", None)
    if callable(all_method):
        return all_method()
    return value


def _resolve(value: Any) -> Any:
    """Dereference MongoEngine LazyReferenceField values when present."""
    fetch = getattr(value, "fetch", None)
    return fetch() if callable(fetch) else value


def to_assignment_pdf_dto(assignment: Any) -> AssignmentPdfDTO:
    '''Map a MongoEngine Assignment Document to the PDF read DTO.

    Expected properties: title, subject.name, questions, question_type,
    question, optional content, options and option.content. Adapt these names
    to match the real MongoEngine Document definitions.
    '''
    subject = _resolve(getattr(assignment, "subject", None))
    print("========== ASSIGNMENT PDF DEBUG ==========")
    print("Assignment ID:", getattr(assignment, "assignment_id", None))
    print("Title:", getattr(assignment, "title", None))
    print("Subject:", subject)
    print("Subject name:", getattr(subject, "name", None))
    print("Questions:", getattr(assignment, "questions", None))
    print("==========================================")
    subject_name = getattr(subject, "name", subject if isinstance(subject, str) else "")
    questions: list[AssignmentPdfQuestionDTO] = []

    for question in _items(getattr(assignment, "questions", None)):
        question = _resolve(question)
        options = [
            AssignmentPdfOptionDTO(
                option_id=str(getattr(option, "option_id", "")),
                content=str(getattr(option, "content", "") or ""),
            )
            for option in (_resolve(item) for item in _items(getattr(question, "options", None)))
        ]
        questions.append(
            AssignmentPdfQuestionDTO(
                question_id=str(getattr(question, "question_id", "")),
                question_type=str(getattr(question, "question_type", "")),
                question=str(getattr(question, "question", "") or ""),
                content=getattr(question, "content", None),
                options=options,
            )
        )

    return AssignmentPdfDTO(
        title=str(getattr(assignment, "title", "") or ""),
        subject_name=str(subject_name or ""),
        questions=questions,
    )
