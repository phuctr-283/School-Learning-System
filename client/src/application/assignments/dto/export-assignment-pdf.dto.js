/** Validate the use-case input. Express request is passed separately to the repository
 * because authenticatedApi needs req.session to read/refresh the access token.
 */
function createExportAssignmentPdfDTO({ assignmentId } = {}) {
  const id = String(assignmentId ?? "").trim();
  if (!id) throw new Error("Thiếu mã bài tập cần xuất PDF.");
  return Object.freeze({ assignmentId: id });
}

module.exports = { createExportAssignmentPdfDTO };
