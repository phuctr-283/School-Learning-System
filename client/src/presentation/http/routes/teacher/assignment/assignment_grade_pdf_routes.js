const express = require("express");

const router = express.Router();

const exportAssignmentGradePdfController = require(
    "../../../controllers/teacher/export_assignment_grade_pdf_controller"
);

// GET /assignments/applications/:assignmentApplicationId/class-sections/:classSectionId/grades/pdf
router.get(
    "/applications/:assignmentApplicationId/class-sections/:classSectionId/grades/pdf",
    exportAssignmentGradePdfController.handle
);

module.exports = router;