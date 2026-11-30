const AssignmentGradePdfRepository = require(
    "../../../domain/repositories/assignment/assignment_grade_pdf_repository"
);

const authenticatedApi = require("../authenticated_api");

class AssignmentGradePdfApiRepository
    extends AssignmentGradePdfRepository {

    async exportPdf(req, dto) {
        const {
            assignmentApplicationId,
            classSectionId,
        } = dto;

        try {
            const response = await authenticatedApi.get(
                req,
                `/assignments/applications/${encodeURIComponent(
                    assignmentApplicationId
                )}/class-sections/${encodeURIComponent(
                    classSectionId
                )}/grades/pdf/`,
                {
                    responseType: "arraybuffer",
                }
            );

            return {
                data: Buffer.from(response.data),
                contentType:
                    response.headers?.["content-type"] ||
                    "application/pdf",
                filename: `Bang_diem_${classSectionId}.pdf`,
            };

        } catch (error) {
            console.error(
                "ASSIGNMENT GRADE PDF API ERROR:",
                error.response?.data || error.message
            );

            throw error;
        }
    }
}

module.exports = AssignmentGradePdfApiRepository;