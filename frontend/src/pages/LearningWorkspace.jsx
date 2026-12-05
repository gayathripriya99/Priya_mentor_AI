import { useState, useCallback } from "react";
import LearningDashboard from "./LearningDashboard";
import AIMentorPanel from "../components/AIMentorPanel";

export default function LearningWorkspace() {
  const [learningContext, setLearningContext] = useState({
    lesson: null,
    chapter: null,
    unit: null,
  });

  const handleContextChange = useCallback((context) => {
    setLearningContext(context);
  }, []);

  return (
    <div className="learning-workspace">
      <section className="workspace-lessons">
        <LearningDashboard onLessonSelect={handleContextChange} />
      </section>

      <AIMentorPanel
        lessonId={learningContext.lesson?.id}
        lessonTitle={learningContext.lesson?.title}
        chapterId={learningContext.chapter?.id}
        unitId={learningContext.unit?.id}
      />
    </div>
  );
}
