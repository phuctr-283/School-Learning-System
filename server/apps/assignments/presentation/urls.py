from django.urls import path

from apps.assignments.presentation.views.create_assignment_view import (
    CreateAssignmentView,
)

from apps.assignments.presentation.views.get_assignments_view import (
    GetAssignmentsView,
)

from apps.assignments.presentation.views.get_assignments_by_subject_view import (
    GetAssignmentsBySubjectView,
)

from apps.assignments.presentation.views.get_assignment_content_view import (
    GetAssignmentContentView,
)
from apps.assignments.presentation.views.apply_assignment_view import (
    ApplyAssignmentView,
)
from apps.assignments.presentation.views.get_assignment_applications_view import (
    GetAssignmentApplicationsView,
)
from apps.assignments.presentation.views.update_assignment_application_class_section_status_view import (
    UpdateAssignmentApplicationClassSectionStatusView,
)
from apps.assignments.presentation.views.verify_student_assignment_qr_view import (
    VerifyStudentAssignmentQrView,
)
from apps.assignments.presentation.views.student_assignment_view import (
    GetStudentAssignmentView,
    SaveStudentAssignmentView,
    SubmitStudentAssignmentView,
)
from apps.assignments.infrastructure.dependencies.student_assignment_dependencies import (
    get_student_assignment_use_case,
    get_save_student_assignment_use_case,
    get_submit_student_assignment_use_case,
)
from apps.assignments.presentation.views.get_student_assignment_application import GetStudentAssignmentApplicationView
from apps.assignments.presentation.views.get_student_assignment_history_view import (
    GetStudentAssignmentHistoryView,
)

from apps.assignments.presentation.views.get_assignment_by_id_view import (
    GetAssignmentByIdView,
)
from apps.assignments.presentation.views.update_assignment_view import UpdateAssignmentView
from apps.assignments.presentation.views.get_student_assignment_attempt_view import (
    GetStudentAssignmentAttemptsView,
)
from apps.assignments.presentation.views.export_assignment_pdf_view import (
    ExportAssignmentPdfView,
)
from apps.assignments.presentation.views.export_assignment_grade_pdf_view import (
    ExportAssignmentGradePdfView,
)
urlpatterns = [
    # ==========================================
    # 1. CREATE / LIST ASSIGNMENTS
    # ==========================================
    path(
        "create/",
        CreateAssignmentView.as_view(),
        name="create-assignment",
    ),
    path(
        "list/",
        GetAssignmentsView.as_view(),
        name="get-assignments",
    ),
    path(
        "list/<str:subject_id>/",
        GetAssignmentsBySubjectView.as_view(),
        name="assignments-by-subject",
    ),

    # ==========================================
    # 2. ASSIGNMENT APPLICATIONS
    # ==========================================
    path(
        "apply/",
        ApplyAssignmentView.as_view(),
        name="apply-assignment",
    ),
    path(
        "applications/",
        GetAssignmentApplicationsView.as_view(),
        name="get-assignment-applications",
    ),
    path(
        "applications/<str:assignment_application_id>/class-sections/"
        "<str:class_section_id>/status/",
        UpdateAssignmentApplicationClassSectionStatusView.as_view(),
        name="update-assignment-application-class-section-status",
    ),

    # ==========================================
    # 3. EXPORT PDF
    # ==========================================
    path(
        "assignments/<str:assignment_id>/pdf/",
        ExportAssignmentPdfView.as_view(),
        name="assignment-pdf",
    ),
    path(
        "applications/<str:assignment_application_id>/"
        "class-sections/<str:class_section_id>/grades/pdf/",
        ExportAssignmentGradePdfView.as_view(),
        name="export-assignment-grade-pdf",
    ),

    # ==========================================
    # 4. ASSIGNMENT STUDENT ATTEMPTS
    # ==========================================
    path(
        "assignments/student-attempts/",
        GetStudentAssignmentAttemptsView.as_view(),
        name="get-student-assignment-attempts",
    ),

    # ==========================================
    # 5. STUDENT ASSIGNMENT
    # ==========================================
    path(
        "student/qr/verify/",
        VerifyStudentAssignmentQrView.as_view(),
        name="verify-student-assignment-qr",
    ),
    path(
        "student/take/",
        GetStudentAssignmentView.as_view(
            get_use_case=get_student_assignment_use_case(),
        ),
        name="student-assignment-take",
    ),
    path(
        "student/take/save/",
        SaveStudentAssignmentView.as_view(
            save_use_case=get_save_student_assignment_use_case(),
        ),
        name="student-assignment-save",
    ),
    path(
        "student/take/submit/",
        SubmitStudentAssignmentView.as_view(
            submit_use_case=get_submit_student_assignment_use_case(),
        ),
        name="student-assignment-submit",
    ),
    path(
        "student/applications/class-sections/<str:class_section_id>/"
        "lessons/<str:lesson_id>/",
        GetStudentAssignmentApplicationView.as_view(),
        name="student-assignment-applications",
    ),
    path(
        "student/assignments/<str:assignment_application_id>/history/"
        "<str:class_section_id>/student/<str:student_id>/",
        GetStudentAssignmentHistoryView.as_view(),
        name="student-assignment-history",
    ),

    # ==========================================
    # 6. ASSIGNMENT DETAIL / UPDATE
    # ==========================================
    path(
        "assignments/<str:assignment_id>/update/",
        UpdateAssignmentView.as_view(),
        name="update-assignment",
    ),
    path(
        "assignments/<str:assignment_id>/",
        GetAssignmentByIdView.as_view(),
        name="get-assignment-by-id",
    ),

    # ==========================================
    # 7. GENERAL ASSIGNMENT CONTENT
    # ==========================================
    path(
        "<str:assignment_id>/",
        GetAssignmentContentView.as_view(),
        name="get-assignment-content",
    ),
]