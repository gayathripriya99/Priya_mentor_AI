from fastapi import APIRouter, Depends, HTTPException

from database.db import get_connection
from api.dependencies import require_role

router = APIRouter()


@router.post("/progress/units/{unit_id}/complete")
def complete_unit(
    unit_id: int,
    current_user=Depends(require_role("user"))
):
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute(
            "SELECT id FROM units WHERE id = %s",
            (unit_id,)
        )

        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Learning unit not found")

        cur.execute("""
            INSERT INTO unit_progress (user_id, unit_id)
            VALUES (%s, %s)
            ON CONFLICT (user_id, unit_id)
            DO UPDATE SET
                is_completed = TRUE,
                completed_at = CASE
                    WHEN unit_progress.is_completed = TRUE
                    THEN unit_progress.completed_at
                    ELSE CURRENT_TIMESTAMP
                END
            RETURNING id, user_id, unit_id, is_completed, completed_at
        """, (current_user["id"], unit_id))

        progress = cur.fetchone()
        conn.commit()

        return {
            "success": True,
            "message": "Unit marked as completed",
            "data": progress
        }

    except HTTPException:
        conn.rollback()
        raise

    except Exception:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update learning progress"
        )

    finally:
        conn.close()


@router.get("/progress")
def get_student_progress(
    current_user=Depends(require_role("user"))
):
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT
                c.id AS course_id,
                c.title AS course_title,
                COUNT(DISTINCT un.id) AS total_units,
                COUNT(DISTINCT CASE
                    WHEN up.is_completed = TRUE THEN un.id
                END) AS completed_units,
                CASE
                    WHEN COUNT(DISTINCT un.id) = 0 THEN 0
                    ELSE ROUND(
                        100.0 * COUNT(DISTINCT CASE
                            WHEN up.is_completed = TRUE THEN un.id
                        END) / COUNT(DISTINCT un.id)
                    )::INTEGER
                END AS progress_percentage
            FROM courses c
            LEFT JOIN lessons l ON l.course_id = c.id
            LEFT JOIN chapters ch ON ch.lesson_id = l.id
            LEFT JOIN units un ON un.chapter_id = ch.id
            LEFT JOIN unit_progress up
                ON up.unit_id = un.id
                AND up.user_id = %s
            WHERE c.is_published = TRUE
            GROUP BY c.id, c.title
            ORDER BY c.sort_order, c.id
        """, (current_user["id"],))

        return {"success": True, "data": cur.fetchall()}

    finally:
        conn.close()


@router.get("/progress/courses/{course_id}")
def get_course_progress(
    course_id: int,
    current_user=Depends(require_role("user"))
):
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT
                c.id AS course_id,
                c.title AS course_title,
                COUNT(un.id) AS total_units,
                COUNT(un.id) FILTER (
                    WHERE up.is_completed = TRUE
                ) AS completed_units,
                CASE
                    WHEN COUNT(un.id) = 0 THEN 0
                    ELSE ROUND(
                        100.0 * COUNT(un.id) FILTER (
                            WHERE up.is_completed = TRUE
                        ) / COUNT(un.id)
                    )::INTEGER
                END AS progress_percentage
            FROM courses c
            LEFT JOIN lessons l ON l.course_id = c.id
            LEFT JOIN chapters ch ON ch.lesson_id = l.id
            LEFT JOIN units un ON un.chapter_id = ch.id
            LEFT JOIN unit_progress up
                ON up.unit_id = un.id
                AND up.user_id = %s
            WHERE c.id = %s AND c.is_published = TRUE
            GROUP BY c.id, c.title
        """, (current_user["id"], course_id))

        course = cur.fetchone()

        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

        cur.execute("""
            SELECT
                un.id AS unit_id,
                un.title AS unit_title,
                ch.id AS chapter_id,
                ch.title AS chapter_title,
                l.id AS lesson_id,
                l.title AS lesson_title,
                COALESCE(up.is_completed, FALSE) AS is_completed,
                up.completed_at
            FROM lessons l
            JOIN chapters ch ON ch.lesson_id = l.id
            JOIN units un ON un.chapter_id = ch.id
            LEFT JOIN unit_progress up
                ON up.unit_id = un.id
                AND up.user_id = %s
            WHERE l.course_id = %s
            ORDER BY l.sort_order, ch.sort_order, un.sort_order
        """, (current_user["id"], course_id))

        return {
            "success": True,
            "course": course,
            "units": cur.fetchall()
        }

    finally:
        conn.close()
