import { useEffect, useState } from "react";
import {
  BookOpen,
  GraduationCap,
  LoaderCircle,
  AlertCircle,
} from "lucide-react";
import { learningApi } from "../services/learningApi";

export default function CoursesPage() {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadCourses() {
      try {
        setLoading(true);
        setError("");

        const result = await learningApi.getCourses();
        setCourses(result.data || []);
      } catch (err) {
        setError(
          err.response?.data?.detail || "Unable to load courses."
        );
      } finally {
        setLoading(false);
      }
    }

    loadCourses();
  }, []);

  if (loading) {
    return (
      <div className="dashboard">
        <LoaderCircle className="spin" />
        <p>Loading courses...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard">
        <p className="ai-error">
          <AlertCircle size={18} /> {error}
        </p>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <section className="welcome-section">
        <div>
          <span className="eyebrow">YOUR LEARNING LIBRARY</span>
          <h1>Explore Courses</h1>
          <p>Discover courses and build your skills.</p>
        </div>
        <div className="welcome-art">
          <GraduationCap size={55} />
        </div>
      </section>

      <section className="journey-section">
        <div className="section-heading">
          <div>
            <h2>Available Courses</h2>
            <p>Courses available in your learning platform.</p>
          </div>
          <span className="lesson-count">
            {courses.length} Courses
          </span>
        </div>

        {courses.length === 0 ? (
          <p>No courses are currently available.</p>
        ) : (
          <div className="journey-list">
            {courses.map((course) => (
              <article className="lesson-card" key={course.id}>
                <BookOpen size={24} />
                <h3>{course.title}</h3>
                <p>
                  {course.description || "Explore this learning course."}
                </p>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}