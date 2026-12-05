
import api from "./api";

export const learningApi = {
  getCourses: async () => {
    const response = await api.get("/api/courses");
    return response.data;
  },

  getLessons: async (courseId) => {
    const response = await api.get(`/api/courses/${courseId}/lessons`);
    return response.data;
  },

  getChapters: async (lessonId) => {
    const response = await api.get(`/api/lessons/${lessonId}/chapters`);
    return response.data;
  },

  getUnits: async (chapterId) => {
    const response = await api.get(`/api/chapters/${chapterId}/units`);
    return response.data;
  },

  completeUnit: async (unitId) => {
    const response = await api.post(
      `/api/progress/units/${unitId}/complete`
    );
    return response.data;
  },

  getProgress: async () => {
    const response = await api.get("/api/progress");
    return response.data;
  },

  getCourseProgress: async (courseId) => {
    const response = await api.get(`/api/progress/courses/${courseId}`);
    return response.data;
  },

  // Learning Studio APIs
  getUnitContent: async (unitId) => {
    const response = await api.get(`/api/units/${unitId}/content`);
    return response.data;
  },

  recordConceptAccess: async (conceptId) => {
    const response = await api.post(`/api/concepts/${conceptId}/access`);
    return response.data;
  },

  completeConcept: async (conceptId) => {
    const response = await api.post(`/api/concepts/${conceptId}/complete`);
    return response.data;
  },

  checkExercise: async (exerciseId, answer) => {
    const response = await api.post(
      `/api/exercises/${exerciseId}/check`,
      { answer }
    );
    return response.data;
  },
};
