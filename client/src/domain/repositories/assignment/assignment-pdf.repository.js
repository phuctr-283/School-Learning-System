/** Domain contract for retrieving an Assignment PDF by its ID. */
class AssignmentPdfRepository {
  async getPdf(_req, _assignmentId) {
    throw new Error("AssignmentPdfRepository.getPdf() must be implemented.");
  }
}

module.exports = AssignmentPdfRepository;
