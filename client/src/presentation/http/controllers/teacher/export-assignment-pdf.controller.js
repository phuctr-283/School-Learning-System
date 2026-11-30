
class ExportAssignmentPdfController {
  constructor(useCase, logger = console) {
    this.useCase = useCase;
    this.logger = logger;
    this.exportPdf = this.exportPdf.bind(this);
  }

  async exportPdf(req, res) {
    try {
      const result = await this.useCase.execute({
        req,
        assignmentId: req.params.assignmentId,
      });

      const headers = result.headers || {};
      const contentType =
        headers["content-type"] || "application/pdf";

      res.status(result.status || 200);
      res.setHeader("Content-Type", contentType);

      // Forward filename from Django backend
      if (headers["content-disposition"]) {
        res.setHeader(
          "Content-Disposition",
          headers["content-disposition"]
        );
      } else {
        res.setHeader(
          "Content-Disposition",
          'attachment; filename="Bai_tap.pdf"'
        );
      }

      res.setHeader(
        "Cache-Control",
        headers["cache-control"] || "private, no-store"
      );

      if (headers["content-length"]) {
        res.setHeader(
          "Content-Length",
          headers["content-length"]
        );
      }

      res.setHeader("X-Content-Type-Options", "nosniff");

      const body = Buffer.isBuffer(result.data)
        ? result.data
        : Buffer.from(result.data || "");

      return res.send(body);

    } catch (error) {
      this.logger.error("EXPORT ASSIGNMENT PDF ERROR:", error);

      const status =
        error.message === "UNAUTHORIZED" ||
        error.message === "SESSION_EXPIRED"
          ? 401
          : 502;

      return res.status(status).type("text/plain").send(
        status === 401
          ? "Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại."
          : "Không thể kết nối đến dịch vụ xuất PDF. Vui lòng thử lại sau."
      );
    }
  }
}

module.exports = ExportAssignmentPdfController;
