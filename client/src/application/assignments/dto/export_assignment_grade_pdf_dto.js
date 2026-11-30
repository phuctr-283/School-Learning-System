class ExportAssignmentGradePdfDTO {
    constructor({
        assignmentApplicationId,
        classSectionId,
    }) {
        this.assignmentApplicationId = assignmentApplicationId;
        this.classSectionId = classSectionId;
    }

    validate() {
        if (
            !this.assignmentApplicationId ||
            typeof this.assignmentApplicationId !== "string"
        ) {
            throw new Error("Assignment application ID không hợp lệ.");
        }

        if (
            !this.classSectionId ||
            typeof this.classSectionId !== "string"
        ) {
            throw new Error("Class section ID không hợp lệ.");
        }

        return true;
    }

    static fromRequest(params) {
        return new ExportAssignmentGradePdfDTO({
            assignmentApplicationId: params.assignmentApplicationId,
            classSectionId: params.classSectionId,
        });
    }
}

module.exports = ExportAssignmentGradePdfDTO;