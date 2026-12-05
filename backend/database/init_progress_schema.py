from database.db import get_connection


def initialize_progress_table():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS unit_progress (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL
                    REFERENCES users(id) ON DELETE CASCADE,
                unit_id INTEGER NOT NULL
                    REFERENCES units(id) ON DELETE CASCADE,
                is_completed BOOLEAN NOT NULL DEFAULT TRUE,
                completed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (user_id, unit_id)
            )
        """)

        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_unit_progress_user_id
            ON unit_progress(user_id)
        """)

        conn.commit()
        print("PASS: unit_progress table initialized.")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    initialize_progress_table()
