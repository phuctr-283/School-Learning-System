const express = require("express");
const router = express.Router();

const {
  createExportAssignmentPdfController,
} = require("../../../../../infrastructure/dependencies/assignment/assignment-pdf");

// Khởi tạo controller thông qua dependency
const assignmentPdfController =
  createExportAssignmentPdfController();

// Đăng ký route xuất PDF
router.get(
  "/assignments/:assignmentId/pdf/",
  assignmentPdfController.exportPdf
);

module.exports = router;