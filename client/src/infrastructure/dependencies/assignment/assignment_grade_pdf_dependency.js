const AssignmentGradePdfApiRepository = require(
    "../../api/assignment/assignment_grade_pdf_api_repository"
);

const ExportAssignmentGradePdfUseCase = require(
    "../../../application/assignments/use_cases/export_assignment_grade_pdf_use_case"
);

const getExportAssignmentGradePdfUseCase = () => {
    const repository = new AssignmentGradePdfApiRepository();

    return new ExportAssignmentGradePdfUseCase(repository);
};

module.exports = {
    getExportAssignmentGradePdfUseCase,
};