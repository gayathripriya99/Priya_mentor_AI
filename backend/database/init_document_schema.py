from database.db import get_connection


def initialize_document_schema():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS uploaded_documents (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL
                    REFERENCES users(id) ON DELETE CASCADE,
                filename VARCHAR(255) NOT NULL,
                file_type VARCHAR(10) NOT NULL
                    CHECK (file_type IN ('pdf', 'docx', 'txt')),
                file_size BIGINT NOT NULL,
                extracted_text TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

        cur.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_uploaded_documents_user
            ON uploaded_documents(user_id)
        """)

        conn.commit()
        print("Document database schema: PASS")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    initialize_document_schema()
