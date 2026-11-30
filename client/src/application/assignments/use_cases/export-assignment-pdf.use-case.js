const { createExportAssignmentPdfDTO } = require("../dto/export-assignment-pdf.dto");

class ExportAssignmentPdfUseCase {
  constructor(assignmentPdfRepository) {
    if (!assignmentPdfRepository || typeof assignmentPdfRepository.getPdf !== "function") {
      throw new Error("A valid AssignmentPdfRepository is required.");
    }
    this.assignmentPdfRepository = assignmentPdfRepository;
  }

  async execute({ req, assignmentId } = {}) {
    const dto = createExportAssignmentPdfDTO({ assignmentId });
    return this.assignmentPdfRepository.getPdf(req, dto.assignmentId);
  }
}

module.exports = ExportAssignmentPdfUseCase;
