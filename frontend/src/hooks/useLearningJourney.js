import { useState } from "react";
import { learningApi } from "../services/learningApi";

export function useLearningJourney() {
  const [courses, setCourses] = useState([]);
  const [lessons, setLessons] = useState([]);
  const [chapters, setChapters] = useState([]);
  const [units, setUnits] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const load = async (request, setter, message) => {
    setLoading(true);
    setError("");

    try {
      const response = await request();
      const data = response.data;
      setter(Array.isArray(data) ? data : data?.data || []);
    } catch (err) {
      setError(err.response?.data?.detail || message);
    } finally {
      setLoading(false);
    }
  };

  return {
    courses,
    lessons,
    chapters,
    units,
    loading,
    error,
    loadCourses: () =>
      load(learningApi.getCourses, setCourses, "Unable to load courses."),
    loadLessons: (id) =>
      load(() => learningApi.getLessons(id), setLessons, "Unable to load lessons."),
    loadChapters: (id) =>
      load(() => learningApi.getChapters(id), setChapters, "Unable to load chapters."),
    loadUnits: (id) =>
      load(() => learningApi.getUnits(id), setUnits, "Unable to load units.")
  };
}
