const ExportAssignmentGradePdfDTO = require(
    "../../../../application/assignments/dto/export_assignment_grade_pdf_dto"
);

const {
    getExportAssignmentGradePdfUseCase,
} = require(
    "../../../../infrastructure/dependencies/assignment/assignment_grade_pdf_dependency"
);

class ExportAssignmentGradePdfController {
    async handle(req, res) {
        try {
            const dto = ExportAssignmentGradePdfDTO.fromRequest(
                req.params
            );

            const useCase =
                getExportAssignmentGradePdfUseCase();

            // Truyền req để authenticatedApi lấy token từ req.session
            const result = await useCase.execute(req, dto);

            if (!result || !result.data) {
                return res.status(404).send(
                    "Không tìm thấy dữ liệu bảng điểm."
                );
            }

            res.setHeader(
                "Content-Type",
                result.contentType
            );

            res.setHeader(
                "Content-Disposition",
                `attachment; filename="${result.filename}"`
            );

            return res.status(200).send(result.data);

        } catch (error) {
            console.error(
                "EXPORT ASSIGNMENT GRADE PDF ERROR:",
                error
            );

            const statusCode =
                error.response?.status || 500;

            if (statusCode === 404) {
                return res.status(404).send(
                    "Không tìm thấy bài tập hoặc lớp học phần."
                );
            }

            if (statusCode === 403) {
                return res.status(403).send(
                    "Bạn không có quyền xuất bảng điểm này."
                );
            }

            if (
                error.message === "UNAUTHORIZED" ||
                error.message === "SESSION_EXPIRED"
            ) {
                return res.redirect("/login");
            }

            return res.status(statusCode).send(
                "Không thể xuất PDF bảng điểm."
            );
        }
    }
}

module.exports = new ExportAssignmentGradePdfController();