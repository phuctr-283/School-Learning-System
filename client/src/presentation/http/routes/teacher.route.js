const express = require("express");
const router = express.Router();

const dashboardRouter = require("./teacher/dashboard/dashboard.route");
const assignmentRouter = require("./teacher/assignment/assignment.route");
const historyRouter = require("./teacher/history/history.route")
const importRouter = require("./teacher/import/import.route");
const assignmentPdfRouter = require("./teacher/assignment/assignment-pdf.routes");
const assignmentGradePdfRouter = require("./teacher/assignment/assignment_grade_pdf_routes");

const authMiddleware = require("../middlewares/auth.middleware");
const requireAccountLevel = require("../middlewares/require_account_level");
const AccountLevel = require("../../../domain/enums/account_level");


router.use(authMiddleware, requireAccountLevel(AccountLevel.TEACHER));

router.use("/", dashboardRouter);
router.use("/assignment", assignmentRouter);
router.use("/history", historyRouter);
router.use("/import", importRouter);
router.use("/", assignmentPdfRouter);
router.use("/assignment", assignmentGradePdfRouter);
module.exports = router;
