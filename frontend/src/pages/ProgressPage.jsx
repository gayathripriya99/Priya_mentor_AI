
import { useEffect, useState } from "react";
import {
  Trophy,
  CheckCircle2,
  BookOpen,
  Target,
  LoaderCircle,
  AlertCircle,
} from "lucide-react";
import { learningApi } from "../services/learningApi";

export default function ProgressPage() {
  const [progress, setProgress] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadProgress() {
      try {
        setLoading(true);
        setError("");

        const result = await learningApi.getProgress();
        setProgress(result.data || []);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
            "Unable to load your learning progress."
        );
      } finally {
        setLoading(false);
      }
    }

    loadProgress();
  }, []);

  const totalUnits = progress.reduce(
    (sum, course) => sum + (course.total_units || 0),
    0
  );

  const completedUnits = progress.reduce(
    (sum, course) => sum + (course.completed_units || 0),
    0
  );

  const remainingUnits = totalUnits - completedUnits;

  const overallPercentage =
    totalUnits > 0
      ? Math.round((completedUnits / totalUnits) * 100)
      : 0;

  if (loading) {
    return (
      <div className="dashboard">
        <LoaderCircle className="spin" />
        <p>Loading your progress...</p>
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
          <span className="eyebrow">YOUR ACHIEVEMENTS</span>
          <h1>My Learning Progress 🏆</h1>
          <p>Track your learning journey and celebrate your growth.</p>
        </div>
        <div className="welcome-art">
          <Trophy size={55} />
        </div>
      </section>

      <section className="journey-section">
        <div className="section-heading">
          <div>
            <h2>Overall Progress</h2>
            <p>Your learning completion summary.</p>
          </div>
        </div>

        <div className="progress-card">
          <h2>{overallPercentage}% Completed</h2>

          <div className="progress-track">
            <div
              className="progress-fill"
              style={{ width: `${overallPercentage}%` }}
            />
          </div>

          <p>
            {completedUnits} of {totalUnits} learning units completed
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <article className="progress-card">
            <CheckCircle2 size={28} />
            <h2>{completedUnits}</h2>
            <p>Completed Units</p>
          </article>

          <article className="progress-card">
            <BookOpen size={28} />
            <h2>{remainingUnits}</h2>
            <p>Remaining Units</p>
          </article>

          <article className="progress-card">
            <Target size={28} />
            <h2>{progress.length}</h2>
            <p>Enrolled Courses</p>
          </article>
        </div>
      </section>

      <section className="journey-section">
        <h2>Course-wise Progress</h2>

        {progress.length === 0 ? (
          <p>No learning progress is available yet.</p>
        ) : (
          progress.map((course) => (
            <article className="progress-card" key={course.course_id}>
              <h3>{course.course_title}</h3>

              <div className="progress-track">
                <div
                  className="progress-fill"
                  style={{
                    width: `${course.progress_percentage}%`,
                  }}
                />
              </div>

              <p>
                {course.completed_units} of {course.total_units} units
                completed · {course.progress_percentage}%
              </p>
            </article>
          ))
        )}
      </section>
    </div>
  );
}
