class ExportAssignmentGradePdfUseCase {
    constructor(repository) {
        this.repository = repository;
    }

    async execute(req, dto) {
        return this.repository.exportPdf(req, dto);
    }
}

module.exports = ExportAssignmentGradePdfUseCase;