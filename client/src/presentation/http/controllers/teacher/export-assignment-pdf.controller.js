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
      const contentType = headers["content-type"] || "application/pdf";

      res.status(result.status || 200);
      res.setHeader("Content-Type", contentType);

      // Forward filename from Django backend
      if (headers["content-disposition"]) {
        res.setHeader("Content-Disposition", headers["content-disposition"]);
      } else {
        res.setHeader(
          "Content-Disposition",
          'attachment; filename="Bai_tap.pdf"',
        );
      }

      res.setHeader(
        "Cache-Control",
        headers["cache-control"] || "private, no-store",
      );

      if (headers["content-length"]) {
        res.setHeader("Content-Length", headers["content-length"]);
      }

      res.setHeader("X-Content-Type-Options", "nosniff");

      const body = Buffer.isBuffer(result.data)
        ? result.data
        : Buffer.from(result.data || "");

      return res.send(body);
    } catch (error) {
      let upstreamData = error.response?.data;

      // Axios có thể trả dữ liệu lỗi dưới dạng ArrayBuffer
      if (
        upstreamData &&
        (upstreamData instanceof ArrayBuffer || Buffer.isBuffer(upstreamData))
      ) {
        upstreamData = Buffer.from(upstreamData).toString("utf-8");
      }

      this.logger.error("========== EXPORT ASSIGNMENT PDF ERROR ==========");
      this.logger.error("Message:", error.message);
      this.logger.error("Error code:", error.code);
      this.logger.error("Request URL:", error.config?.url);
      this.logger.error("Request method:", error.config?.method);
      this.logger.error("Upstream status:", error.response?.status);
      this.logger.error(
        "Upstream content type:",
        error.response?.headers?.["content-type"],
      );
      this.logger.error("Upstream response:", upstreamData);
      this.logger.error("Stack:", error.stack);
      this.logger.error("==================================================");

      let status = 502;
      let message =
        "Không thể kết nối đến dịch vụ xuất PDF. Vui lòng thử lại sau.";

      if (
        error.message === "UNAUTHORIZED" ||
        error.message === "SESSION_EXPIRED"
      ) {
        status = 401;
        message = "Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.";
      } else if (error.response) {
        const upstreamStatus = error.response.status;

        // Giữ các lỗi nghiệp vụ 4xx từ Backend
        if (upstreamStatus >= 400 && upstreamStatus < 500) {
          status = upstreamStatus;
          message =
            typeof upstreamData === "string" && upstreamData
              ? upstreamData
              : "Yêu cầu xuất PDF không hợp lệ.";
        }
      }

      return res.status(status).type("text/plain").send(message);
    }
  }
}

module.exports = ExportAssignmentPdfController;
