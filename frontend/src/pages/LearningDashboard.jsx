import { useEffect, useState } from "react";
import {
  CheckCircle2,
  Circle,
  PlayCircle,
  Clock,
  BookOpen,
  Layers3,
  GraduationCap,
  LoaderCircle,
  AlertCircle,
} from "lucide-react";
import { learningApi } from "../services/learningApi";

export default function LearningDashboard({ onLessonSelect }) {
  const [course, setCourse] = useState(null);
  const [lessons, setLessons] = useState([]);
  const [chapters, setChapters] = useState([]);
  const [units, setUnits] = useState([]);

  const [selectedLesson, setSelectedLesson] = useState(null);
  const [selectedChapter, setSelectedChapter] = useState(null);
  const [selectedUnit, setSelectedUnit] = useState(null);

  // Student-specific learning progress.
  const [completedUnitIds, setCompletedUnitIds] = useState([]);
  const [progressPercentage, setProgressPercentage] = useState(0);
  const [completedUnits, setCompletedUnits] = useState(0);
  const [totalUnits, setTotalUnits] = useState(0);
  const [completing, setCompleting] = useState(false);
  const [progressError, setProgressError] = useState("");

  const [loading, setLoading] = useState(true);

  // Load saved progress for the current course.
  useEffect(() => {
    if (!course?.id) return;

    let active = true;

    async function loadProgress() {
      try {
        setProgressError("");

        const result = await learningApi.getCourseProgress(course.id);

        if (!active) return;

        const progress = result.course;
        const completedIds = (result.units || [])
          .filter((unit) => unit.is_completed)
          .map((unit) => unit.unit_id);

        setCompletedUnitIds(completedIds);
        setProgressPercentage(progress?.progress_percentage || 0);
        setCompletedUnits(progress?.completed_units || 0);
        setTotalUnits(progress?.total_units || 0);
      } catch (err) {
        if (active) {
          setProgressError(
            err.response?.data?.detail || "Unable to load learning progress."
          );
        }
      }
    }

    loadProgress();

    return () => {
      active = false;
    };
  }, [course?.id]);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");

  // Mark the selected learning unit as completed.
  async function handleCompleteUnit() {
    if (!selectedUnit?.id || completing) return;

    try {
      setCompleting(true);
      setProgressError("");

      await learningApi.completeUnit(selectedUnit.id);

      const result = await learningApi.getCourseProgress(course.id);

      const progress = result.course;
      const completedIds = (result.units || [])
        .filter((unit) => unit.is_completed)
        .map((unit) => unit.unit_id);

      setCompletedUnitIds(completedIds);
      setProgressPercentage(progress?.progress_percentage || 0);
      setCompletedUnits(progress?.completed_units || 0);
      setTotalUnits(progress?.total_units || 0);
    } catch (err) {
      setProgressError(
        err.response?.data?.detail || "Unable to save unit completion."
      );
    } finally {
      setCompleting(false);
    }
  }


  // Load course and its lessons from PostgreSQL.
  useEffect(() => {
    let active = true;

    async function loadJourney() {
      try {
        setLoading(true);
        setError("");

        const courseResult = await learningApi.getCourses();
        const firstCourse = courseResult.data?.[0];

        if (!firstCourse) {
          if (active) setError("No published courses are available yet.");
          return;
        }

        const lessonResult = await learningApi.getLessons(firstCourse.id);

        if (!active) return;

        setCourse(firstCourse);
        setLessons(lessonResult.data || []);

        if (lessonResult.data?.length) {
          setSelectedLesson(lessonResult.data[0]);
        }
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
            "Unable to load your learning journey. Check the backend connection."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadJourney();

    return () => {
      active = false;
    };
  }, []);

  // Load chapters whenever the selected lesson changes.
  useEffect(() => {
    if (!selectedLesson) return;

    let active = true;

    async function loadChapters() {
      try {
        setDetailLoading(true);
        setChapters([]);
        setUnits([]);
        setSelectedChapter(null);
        setSelectedUnit(null);

        const result = await learningApi.getChapters(selectedLesson.id);

        if (!active) return;

        const items = result.data || [];
        setChapters(items);

        if (items.length) setSelectedChapter(items[0]);
      } catch (err) {
        if (active) {
          setError(err.response?.data?.detail || "Unable to load chapters.");
        }
      } finally {
        if (active) setDetailLoading(false);
      }
    }

    loadChapters();

    return () => {
      active = false;
    };
  }, [selectedLesson]);

  // Load units whenever the selected chapter changes.
  useEffect(() => {
    if (!selectedChapter) return;

    let active = true;

    async function loadUnits() {
      try {
        const result = await learningApi.getUnits(selectedChapter.id);

        if (!active) return;

        const items = result.data || [];
        setUnits(items);
        setSelectedUnit(items[0] || null);
      } catch (err) {
        if (active) {
          setError(err.response?.data?.detail || "Unable to load learning units.");
        }
      }
    }

    loadUnits();

    return () => {
      active = false;
    };
  }, [selectedChapter]);

  // Share the current learning context with the AI mentor.
  useEffect(() => {
    onLessonSelect?.({
      lesson: selectedLesson,
      chapter: selectedChapter,
      unit: selectedUnit,
    });
  }, [selectedLesson, selectedChapter, selectedUnit, onLessonSelect]);

  if (loading) {
    return (
      <div className="dashboard">
        <p><LoaderCircle className="spin" /> Loading your learning journey...</p>
      </div>
    );
  }

  if (error && !course) {
    return (
      <div className="dashboard">
        <p className="ai-error"><AlertCircle size={18} /> {error}</p>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <section className="welcome-section">
        <div>
          <span className="eyebrow">YOUR LEARNING JOURNEY</span>
          <h1>Keep growing, keep learning! 👋</h1>
          <p>Your personalized path to mastering new skills.</p>
        </div>
        <div className="welcome-art"><BookOpen size={55} /></div>
      </section>

      <section className="progress-card">
        <div className="progress-heading">
          <div>
            <span>YOUR COURSE</span>
            <h2>{course?.title}</h2>
          </div>
          <GraduationCap size={32} />
        </div>
        <p>{course?.description}</p>
        <div className="progress-track">
          <div
            className="progress-fill"
            style={{ width: `${progressPercentage}%` }}
          />
        </div>
        <p>
          {progressPercentage}% completed · {completedUnits} of {totalUnits} units
        </p>
        {progressError && (
          <p className="ai-error">{progressError}</p>
        )}
      </section>

      <section className="journey-section">
        <div className="section-heading">
          <div>
            <h2>Lesson Journey</h2>
            <p>Choose a lesson to explore its chapters and units.</p>
          </div>
          <span className="lesson-count">{lessons.length} Lessons</span>
        </div>

        {error && <p className="ai-error">{error}</p>}

        <div className="journey-list">
          {lessons.map((lesson, index) => {
            const isSelected = selectedLesson?.id === lesson.id;

            return (
              <div
                key={lesson.id}
                className={`journey-item ${isSelected ? "selected" : ""}`}
              >
                <div className="journey-marker">
                  {isSelected ? (
                    <PlayCircle className="active-icon" />
                  ) : (
                    <Circle />
                  )}
                  {index !== lessons.length - 1 && (
                    <div className="journey-line" />
                  )}
                </div>

                <button
                  className="lesson-card"
                  onClick={() => setSelectedLesson(lesson)}
                >
                  <div className="lesson-card-heading">
                    <div>
                      <span className="lesson-number">
                        LESSON {index + 1}
                      </span>
                      <h3>{lesson.title}</h3>
                    </div>
                    <span className={`lesson-status ${isSelected ? "active" : ""}`}>
                      {isSelected ? "Selected" : "Explore"}
                    </span>
                  </div>
                  <p>{lesson.description}</p>
                </button>
              </div>
            );
          })}
        </div>
      </section>

      {selectedLesson && (
        <section className="lesson-detail">
          <span className="eyebrow">SELECTED LESSON</span>
          <h2>{selectedLesson.title}</h2>
          <p>{selectedLesson.description}</p>

          <h3><Layers3 size={18} /> Chapters</h3>

          {detailLoading ? (
            <p>Loading chapters...</p>
          ) : chapters.length === 0 ? (
            <p>No chapters added to this lesson yet.</p>
          ) : (
            chapters.map((chapter, index) => (
              <button
                className="topic-row"
                key={chapter.id}
                onClick={() => setSelectedChapter(chapter)}
                style={{
                  width: "100%",
                  textAlign: "left",
                  cursor: "pointer",
                  border: selectedChapter?.id === chapter.id
                    ? "1px solid #8b5cf6"
                    : undefined,
                }}
              >
                <span>{index + 1}</span>
                {chapter.title}
                {selectedChapter?.id === chapter.id
                  ? <CheckCircle2 size={17} />
                  : <Circle size={15} />}
              </button>
            ))
          )}

          {selectedChapter && (
            <>
              <h3 style={{ marginTop: 22 }}>Learning Units</h3>
              <p>
                {units.filter((unit) => completedUnitIds.includes(unit.id)).length}
                {" "}of {units.length} units completed in this chapter
              </p>

              {units.length === 0 ? (
                <p>No units added to this chapter yet.</p>
              ) : (
                units.map((unit, index) => (
                  <button
                    className="topic-row"
                    key={unit.id}
                    onClick={() => setSelectedUnit(unit)}
                    style={{
                      width: "100%",
                      textAlign: "left",
                      cursor: "pointer",
                      border: selectedUnit?.id === unit.id
                        ? "1px solid #8b5cf6"
                        : undefined,
                    }}
                  >
                    <span>{index + 1}</span>
                    <div style={{ flex: 1 }}>
                      <strong>{unit.title}</strong>
                      <small style={{ display: "block" }}>
                        <Clock size={12} /> {unit.duration_minutes} minutes
                      </small>
                    </div>
                    {completedUnitIds.includes(unit.id) ? (
                      <CheckCircle2 size={18} color="#16a34a" />
                    ) : selectedUnit?.id === unit.id ? (
                      <PlayCircle size={18} color="#8b5cf6" />
                    ) : (
                      <Circle size={15} />
                    )}
                  </button>
                ))
              )}
            </>
          )}

          {selectedUnit && (
            <div className="unit-content" style={{ marginTop: 20 }}>
              <span className="eyebrow">CURRENT LEARNING UNIT</span>
              <h3>{selectedUnit.title}</h3>
              <p>{selectedUnit.content}</p>

              {completedUnitIds.includes(selectedUnit.id) ? (
                <button
                  type="button"
                  disabled
                  style={{
                    marginTop: 16,
                    padding: "11px 20px",
                    border: "none",
                    borderRadius: 8,
                    background: "#dcfce7",
                    color: "#166534",
                    fontWeight: 600,
                    cursor: "default",
                  }}
                >
                  <CheckCircle2 size={17} style={{ verticalAlign: "middle" }} />
                  {" "}Completed
                </button>
              ) : (
                <button
                  type="button"
                  onClick={handleCompleteUnit}
                  disabled={completing}
                  style={{
                    marginTop: 16,
                    padding: "11px 20px",
                    border: "none",
                    borderRadius: 8,
                    background: completing ? "#9ca3af" : "#7c3aed",
                    color: "#ffffff",
                    fontWeight: 600,
                    cursor: completing ? "not-allowed" : "pointer",
                  }}
                >
                  {completing ? (
                    <>
                      <LoaderCircle
                        size={17}
                        className="spin"
                        style={{ verticalAlign: "middle" }}
                      />
                      {" "}Saving...
                    </>
                  ) : (
                    "Mark as Complete"
                  )}
                </button>
              )}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
