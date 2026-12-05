from fastapi import APIRouter, HTTPException, Depends
from database.db import get_connection
from api.dependencies import get_current_user

router = APIRouter(dependencies=[Depends(get_current_user)])


def fetch_all(query, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def fetch_one(query, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


@router.get("/courses")
def get_courses():
    courses = fetch_all("""
        SELECT id, title, slug, description, sort_order
        FROM courses
        WHERE is_published = TRUE
        ORDER BY sort_order, id
    """)
    return {"success": True, "count": len(courses), "data": courses}


@router.get("/courses/{course_id}/lessons")
def get_lessons(course_id: int):
    course = fetch_one(
        "SELECT id FROM courses WHERE id = %s AND is_published = TRUE",
        (course_id,)
    )
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    lessons = fetch_all("""
        SELECT id, course_id, title, slug, description, sort_order
        FROM lessons
        WHERE course_id = %s
        ORDER BY sort_order, id
    """, (course_id,))

    return {"success": True, "count": len(lessons), "data": lessons}


@router.get("/lessons/{lesson_id}/chapters")
def get_chapters(lesson_id: int):
    lesson = fetch_one(
        "SELECT id FROM lessons WHERE id = %s",
        (lesson_id,)
    )
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    chapters = fetch_all("""
        SELECT id, lesson_id, title, slug, description, sort_order
        FROM chapters
        WHERE lesson_id = %s
        ORDER BY sort_order, id
    """, (lesson_id,))

    return {"success": True, "count": len(chapters), "data": chapters}


@router.get("/chapters/{chapter_id}/units")
def get_units(chapter_id: int):
    chapter = fetch_one(
        "SELECT id FROM chapters WHERE id = %s",
        (chapter_id,)
    )
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    units = fetch_all("""
        SELECT id, chapter_id, title, slug, content,
               duration_minutes, sort_order
        FROM units
        WHERE chapter_id = %s
        ORDER BY sort_order, id
    """, (chapter_id,))

    return {"success": True, "count": len(units), "data": units}


# ==========================================
# LEARNING STUDIO API
# ==========================================

@router.get("/units/{unit_id}/content")
def get_unit_content(
    unit_id: int,
    current_user=Depends(get_current_user)
):
    unit = fetch_one("""
        SELECT
            u.id,
            u.title,
            u.slug,
            u.content,
            u.duration_minutes,
            ch.title AS chapter_title,
            l.title AS lesson_title,
            c.title AS course_title
        FROM units u
        JOIN chapters ch ON ch.id = u.chapter_id
        JOIN lessons l ON l.id = ch.lesson_id
        JOIN courses c ON c.id = l.course_id
        WHERE u.id = %s
          AND c.is_published = TRUE
    """, (unit_id,))

    if not unit:
        raise HTTPException(status_code=404, detail="Unit not found")

    concepts = fetch_all("""
        SELECT
            c.id,
            c.title,
            c.explanation,
            c.key_points,
            c.sort_order,
            COALESCE(cp.is_completed, FALSE) AS is_completed,
            cp.last_accessed_at,
            cp.completed_at
        FROM unit_concepts c
        LEFT JOIN concept_progress cp
            ON cp.concept_id = c.id
           AND cp.user_id = %s
        WHERE c.unit_id = %s
        ORDER BY c.sort_order, c.id
    """, (current_user["id"], unit_id))

    for concept in concepts:
        concept_id = concept["id"]

        concept["examples"] = fetch_all("""
            SELECT id, title, explanation, code, language, sort_order
            FROM concept_examples
            WHERE concept_id = %s
            ORDER BY sort_order, id
        """, (concept_id,))

        # Never expose correct_answer before submission.
        concept["exercises"] = fetch_all("""
            SELECT id, question, exercise_type, options, sort_order
            FROM concept_exercises
            WHERE concept_id = %s
            ORDER BY sort_order, id
        """, (concept_id,))

    return {
        "success": True,
        "unit": unit,
        "count": len(concepts),
        "data": concepts
    }


@router.post("/concepts/{concept_id}/access")
def record_concept_access(
    concept_id: int,
    current_user=Depends(get_current_user)
):
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT id
            FROM unit_concepts
            WHERE id = %s
        """, (concept_id,))

        if not cur.fetchone():
            raise HTTPException(
                status_code=404,
                detail="Concept not found"
            )

        cur.execute("""
            INSERT INTO concept_progress (
                user_id,
                concept_id,
                is_completed,
                last_accessed_at
            )
            VALUES (%s, %s, FALSE, CURRENT_TIMESTAMP)
            ON CONFLICT (user_id, concept_id)
            DO UPDATE SET
                last_accessed_at = CURRENT_TIMESTAMP
            RETURNING id, concept_id, is_completed,
                      last_accessed_at, completed_at
        """, (current_user["id"], concept_id))

        progress = dict(cur.fetchone())
        conn.commit()

        return {
            "success": True,
            "message": "Concept access recorded",
            "data": progress
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


@router.post("/concepts/{concept_id}/complete")
def complete_concept(
    concept_id: int,
    current_user=Depends(get_current_user)
):
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT id
            FROM unit_concepts
            WHERE id = %s
        """, (concept_id,))

        if not cur.fetchone():
            raise HTTPException(
                status_code=404,
                detail="Concept not found"
            )

        cur.execute("""
            INSERT INTO concept_progress (
                user_id,
                concept_id,
                is_completed,
                last_accessed_at,
                completed_at
            )
            VALUES (
                %s, %s, TRUE,
                CURRENT_TIMESTAMP,
                CURRENT_TIMESTAMP
            )
            ON CONFLICT (user_id, concept_id)
            DO UPDATE SET
                is_completed = TRUE,
                last_accessed_at = CURRENT_TIMESTAMP,
                completed_at = CURRENT_TIMESTAMP
            RETURNING id, concept_id, is_completed,
                      last_accessed_at, completed_at
        """, (current_user["id"], concept_id))

        progress = dict(cur.fetchone())
        conn.commit()

        return {
            "success": True,
            "message": "Concept completed successfully",
            "data": progress
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


@router.post("/exercises/{exercise_id}/check")
def check_concept_exercise(
    exercise_id: int,
    payload: dict,
    current_user=Depends(get_current_user)
):
    answer = payload.get("answer")

    if not isinstance(answer, str) or not answer.strip():
        raise HTTPException(
            status_code=422,
            detail="Please submit an answer"
        )

    exercise = fetch_one("""
        SELECT
            id,
            question,
            exercise_type,
            correct_answer,
            explanation
        FROM concept_exercises
        WHERE id = %s
    """, (exercise_id,))

    if not exercise:
        raise HTTPException(
            status_code=404,
            detail="Exercise not found"
        )

    correct_answer = exercise["correct_answer"]

    if correct_answer is None:
        return {
            "success": True,
            "status": "manual_review",
            "message": "Your answer has been submitted for review."
        }

    is_correct = (
        answer.strip().casefold()
        == correct_answer.strip().casefold()
    )

    return {
        "success": True,
        "status": "checked",
        "is_correct": is_correct,
        "correct_answer": correct_answer,
        "explanation": exercise["explanation"],
        "message": (
            "Correct answer!"
            if is_correct
            else "Not quite. Review the explanation and try again."
        )
    }
