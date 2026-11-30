const AssignmentPdfRepository = require("../../../domain/repositories/assignment/assignment-pdf.repository");
const assignmentApi = require("../../api/assignment/assignment_api");

class AssignmentPdfApiRepository extends AssignmentPdfRepository {
  async getPdf(req, assignmentId) {
    const response = await assignmentApi.getAssignmentPdf(
      req,
      assignmentId
    );

    return {
      data: response.data,
      status: response.status,
      headers: response.headers || {},
    };
  }
}

module.exports = AssignmentPdfApiRepository;