from __future__ import annotations
from abc import ABC, abstractmethod



from typing import Any, Protocol
from apps.assignments.domain.entities.assignment_entity import (
    Assignment,
)

from apps.assignments.application.dto.assignment_list_dto import (
    AssignmentListDTO,
)
from apps.assignments.application.dto.assignment_content_dto import AssignmentContentDTO


class AssignmentRepository(ABC):

    @abstractmethod
    def create_by_teacher_email(
        self,
        assignment: Assignment,
        teacher_email: str,
    ) -> Assignment:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(
        self,
        assignment_id: str,
        university_id: str,
    ) -> Assignment | None:
        raise NotImplementedError

    @abstractmethod
    def get_by_teacher(
        self,
        teacher_id: str,
        university_id: str,
        department_id: str | None = None,
    ) -> list[Assignment]:
        raise NotImplementedError

    @abstractmethod
    def get_assignments(
        self,
        university_id: str,
        teacher_email: str,
    ) -> list[AssignmentListDTO]:
        raise NotImplementedError

    @abstractmethod
    def get_assignments_by_subject(
        self,
        university_id: str,
        teacher_email: str,
        subject_id: str,
    ) -> list[AssignmentListDTO]:
        raise NotImplementedError

    @abstractmethod
    def get_content_by_id(
        self,
        assignment_id: str,
        university_id: str,
    ) -> AssignmentContentDTO | None:
        raise NotImplementedError

    @abstractmethod
    def update_by_teacher_email(
        self,
        assignment_id: str,
        university_id: str,
        teacher_email: str,
        subject_id: str,
        department_id: str,
        title: str,
        description: str | None,
        assignment_type: str,
        questions,
        duration_minutes: int,
        updated_at,
    ):
        pass
    def get_assignment_for_pdf(self, *, assignment_id: str) -> Any | None:
        ...