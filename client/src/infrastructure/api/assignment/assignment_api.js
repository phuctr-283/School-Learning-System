const authenticatedApi = require("../authenticated_api");
const publicApi = require("../public_api");
const assignmentApi = {
  async createAssignment(req, payload, config = {}) {
    const response = await authenticatedApi.post(
      req,
      "/assignments/create/",
      payload,
      config,
    );

    return response.data;
  },

  async getAssignments(req, params = {}, config = {}) {
    const response = await authenticatedApi.get(req, "/assignments/list/", {
      ...config,
      params,
    });

    return response.data;
  },

  async getAssignmentsBySubject(req, subjectId, config = {}) {
    if (!subjectId) {
      throw new Error("Thiếu mã môn học.");
    }

    const response = await authenticatedApi.get(
      req,
      `/assignments/list/${encodeURIComponent(subjectId)}/`,
      config,
    );

    return response.data;
  },

  async getAssignmentById(req, assignmentId, config = {}) {
    const id = String(assignmentId ?? "").trim();

    if (!id) {
      throw new Error("Thiếu mã bài tập.");
    }

    const response = await authenticatedApi.get(
      req,
      `/assignments/assignments/${encodeURIComponent(id)}/`,
      config,
    );

    return response.data;
  },
  async applyAssignment(req, payload, config = {}) {
    const response = await authenticatedApi.post(
      req,
      "/assignments/apply/",
      payload,
      config,
    );
    return response.data;
  },
  async getByClassSectionAndLesson(req, classSectionId, lessonId, config = {}) {
    if (!classSectionId) {
      throw new Error("Thiếu mã lớp học phần.");
    }

    if (!lessonId) {
      throw new Error("Thiếu mã lesson.");
    }

    const response = await authenticatedApi.get(
      req,
      "/assignments/applications/",
      {
        ...config,
        params: {
          class_section_id: classSectionId,
          lesson_id: lessonId,
        },
      },
    );
    console.log(
      "[NODE] DJANGO ASSIGNMENT APPLICATIONS RESPONSE:",
      response.data,
    );
    return response.data;
  },
  async updateClassSectionStatus(
    req,
    assignmentApplicationId,
    classSectionId,
    status,
    config = {},
  ) {
    if (!assignmentApplicationId) {
      throw new Error("Thiếu mã application.");
    }

    if (!classSectionId) {
      throw new Error("Thiếu mã lớp học phần.");
    }

    if (!["active", "closed"].includes(status)) {
      throw new Error("Trạng thái phải là active hoặc closed.");
    }

    const response = await authenticatedApi.patch(
      req,
      `/assignments/applications/${encodeURIComponent(
        assignmentApplicationId,
      )}/class-sections/${encodeURIComponent(classSectionId)}/status/`,
      {
        status,
      },
      config,
    );

    return response.data;
  },
  async verifyStudentAssignmentQr(payload, config = {}) {
    const response = await publicApi.post(
      "/assignments/student/qr/verify/",
      payload,
      config,
    );

    return response.data;
  },
  async getStudentAssignmentApplications(
    req,
    classSectionId,
    lessonId,
    config = {},
  ) {
    const response = await authenticatedApi.get(
      req,
      `/assignments/student/applications/class-sections/${encodeURIComponent(
        classSectionId,
      )}/lessons/${encodeURIComponent(lessonId)}/`,
      config,
    );

    return response.data;
  },
  async updateAssignment(req, assignmentId, payload, config = {}) {
    const response = await authenticatedApi.post(
      req,
      `/assignments/assignments/${encodeURIComponent(assignmentId)}/update/`,
      payload,
      config,
    );

    return response.data;
  },
  async getStudentAssignmentAttempts(
    req,
    { assignmentApplicationId, classSectionId, lessonId },
    config = {},
  ) {
    const params = {
      assignment_application_id: assignmentApplicationId,

      class_section_id: classSectionId,

      lesson_id: lessonId,
    };

    const response = await authenticatedApi.get(
      req,
      "/assignments/assignments/student-attempts/",
      {
        ...config,
        params,
      },
    );

    return response.data;
  },
  async getAssignmentPdf(req, assignmentId) {
  try {
    const response = await authenticatedApi.get(
      req,
      `/assignments/assignments/${encodeURIComponent(assignmentId)}/pdf/`,
      {
        responseType: "arraybuffer",
      },
    );

    return response;
  } catch (error) {
    if (error.response) {
      const contentType = error.response.headers?.["content-type"];

      let errorMessage = error.response.data;

      if (
        error.response.data &&
        (error.response.data instanceof ArrayBuffer ||
          Buffer.isBuffer(error.response.data))
      ) {
        errorMessage = Buffer.from(
          error.response.data
        ).toString("utf-8");
      }

      console.error("PDF EXPORT ERROR:", {
        status: error.response.status,
        contentType,
        data: errorMessage,
      });
    } else {
      console.error("PDF EXPORT NETWORK ERROR:", error.message);
    }

    throw error;
  }
},
};

module.exports = assignmentApi;
