from database.db import get_connection

def initialize_support_schema():
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS support_tickets (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL
                    REFERENCES users(id) ON DELETE CASCADE,
                question TEXT NOT NULL,
                system_info JSONB NOT NULL DEFAULT '{}'::jsonb,
                status VARCHAR(20) NOT NULL DEFAULT 'open'
                    CHECK (status IN ('open', 'answered', 'closed')),
                admin_reply TEXT,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

        cur.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_support_tickets_status_created
            ON support_tickets(status, created_at DESC)
        """)

        cur.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_support_tickets_user
            ON support_tickets(user_id)
        """)

        conn.commit()
        print("Support-ticket database schema: PASS")

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    initialize_support_schema()
