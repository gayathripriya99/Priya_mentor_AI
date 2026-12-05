from database.db import get_connection


def initialize_learning_studio():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS unit_concepts (
                id SERIAL PRIMARY KEY,
                unit_id INTEGER NOT NULL
                    REFERENCES units(id) ON DELETE CASCADE,
                title VARCHAR(250) NOT NULL,
                explanation TEXT NOT NULL,
                key_points JSONB NOT NULL DEFAULT '[]'::jsonb,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (unit_id, sort_order)
            );

            CREATE TABLE IF NOT EXISTS concept_examples (
                id SERIAL PRIMARY KEY,
                concept_id INTEGER NOT NULL
                    REFERENCES unit_concepts(id) ON DELETE CASCADE,
                title VARCHAR(250) NOT NULL,
                explanation TEXT,
                code TEXT,
                language VARCHAR(50) DEFAULT 'text',
                sort_order INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS concept_exercises (
                id SERIAL PRIMARY KEY,
                concept_id INTEGER NOT NULL
                    REFERENCES unit_concepts(id) ON DELETE CASCADE,
                question TEXT NOT NULL,
                exercise_type VARCHAR(30) NOT NULL DEFAULT 'text',
                options JSONB NOT NULL DEFAULT '[]'::jsonb,
                correct_answer TEXT,
                explanation TEXT,
                sort_order INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS concept_progress (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL
                    REFERENCES users(id) ON DELETE CASCADE,
                concept_id INTEGER NOT NULL
                    REFERENCES unit_concepts(id) ON DELETE CASCADE,
                is_completed BOOLEAN NOT NULL DEFAULT FALSE,
                last_accessed_at TIMESTAMPTZ NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMPTZ,
                UNIQUE (user_id, concept_id)
            );

            CREATE INDEX IF NOT EXISTS idx_unit_concepts_unit_id
                ON unit_concepts(unit_id);

            CREATE INDEX IF NOT EXISTS idx_concept_progress_user_id
                ON concept_progress(user_id);
        """)

        conn.commit()
        print("PASS: Learning Studio tables created successfully.")

        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_name IN (
                'unit_concepts',
                'concept_examples',
                'concept_exercises',
                'concept_progress'
              )
            ORDER BY table_name
        """)

        print("\nLearning Studio tables:")
        for row in cur.fetchall():
            print("-", row["table_name"])

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    initialize_learning_studio()
