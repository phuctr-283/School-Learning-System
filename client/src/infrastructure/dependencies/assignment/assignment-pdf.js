const ExportAssignmentPdfUseCase = require("../../../application/assignments/use_cases/export-assignment-pdf.use-case");
const AssignmentPdfApiRepository = require("../../repositories/assignment/assignment-pdf-api.repository");
const ExportAssignmentPdfController = require("../../../presentation/http/controllers/teacher/export-assignment-pdf.controller");

function createExportAssignmentPdfController({ logger = console } = {}) {
  const repository = new AssignmentPdfApiRepository();
  const useCase = new ExportAssignmentPdfUseCase(repository);
  return new ExportAssignmentPdfController(useCase, logger);
}

module.exports = { createExportAssignmentPdfController };
