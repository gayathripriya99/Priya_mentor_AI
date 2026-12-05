from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from database.db import get_connection
from api.dependencies import get_current_user, require_role

router = APIRouter()


class SupportTicketRequest(BaseModel):
    question: str = Field(min_length=1, max_length=10000)
    system_info: dict = Field(default_factory=dict)


class SupportReplyRequest(BaseModel):
    reply: str = Field(min_length=1, max_length=10000)


@router.post("/support/tickets")
def create_support_ticket(
    request: SupportTicketRequest,
    current_user=Depends(get_current_user)
):
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO support_tickets
                (user_id, question, system_info)
            VALUES (%s, %s, %s)
            RETURNING id, user_id, question, status, created_at
            """,
            (
                current_user["id"],
                request.question.strip(),
                __import__("json").dumps(request.system_info)
            )
        )

        ticket = cur.fetchone()
        conn.commit()

        return {
            "message": "Support ticket created successfully",
            "ticket": ticket
        }

    except Exception:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create support ticket"
        )

    finally:
        conn.close()


@router.get("/support/tickets")
def get_support_tickets(
    current_admin=Depends(require_role("admin"))
):
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute(
            """
            SELECT
                st.id,
                st.user_id,
                u.full_name,
                u.email,
                st.question,
                st.system_info,
                st.status,
                st.admin_reply,
                st.created_at,
                st.updated_at
            FROM support_tickets st
            JOIN users u ON u.id = st.user_id
            ORDER BY st.created_at DESC
            """
        )

        return cur.fetchall()

    finally:
        conn.close()


@router.post("/support/tickets/{ticket_id}/reply")
def reply_to_support_ticket(
    ticket_id: int,
    request: SupportReplyRequest,
    current_admin=Depends(require_role("admin"))
):
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute(
            """
            UPDATE support_tickets
            SET
                admin_reply = %s,
                status = 'answered',
                updated_at = NOW()
            WHERE id = %s
            RETURNING id, status, admin_reply, updated_at
            """,
            (request.reply.strip(), ticket_id)
        )

        ticket = cur.fetchone()

        if not ticket:
            conn.rollback()
            raise HTTPException(
                status_code=404,
                detail="Support ticket not found"
            )

        conn.commit()

        return {
            "message": "Support reply saved successfully",
            "ticket": ticket
        }

    except HTTPException:
        raise

    except Exception:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save support reply"
        )

    finally:
        conn.close()
