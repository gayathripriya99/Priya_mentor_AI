from database.db import get_connection

conn = get_connection()

try:
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            slug VARCHAR(200) UNIQUE NOT NULL,
            description TEXT,
            sort_order INTEGER DEFAULT 0,
            is_published BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS lessons (
            id SERIAL PRIMARY KEY,
            course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
            title VARCHAR(200) NOT NULL,
            slug VARCHAR(200) UNIQUE NOT NULL,
            description TEXT,
            sort_order INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS chapters (
            id SERIAL PRIMARY KEY,
            lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
            title VARCHAR(200) NOT NULL,
            slug VARCHAR(200) UNIQUE NOT NULL,
            description TEXT,
            sort_order INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS units (
            id SERIAL PRIMARY KEY,
            chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
            title VARCHAR(200) NOT NULL,
            slug VARCHAR(200) UNIQUE NOT NULL,
            content TEXT,
            duration_minutes INTEGER DEFAULT 10,
            sort_order INTEGER DEFAULT 0
        );
    """)

    def get_or_create_id(table, slug, values):
        cur.execute(
            f"SELECT id FROM {table} WHERE slug = %s",
            (slug,)
        )
        row = cur.fetchone()

        if row:
            return row["id"]

        columns = list(values.keys())
        placeholders = ", ".join(["%s"] * len(columns))
        column_names = ", ".join(columns)

        cur.execute(
            f"INSERT INTO {table} ({column_names}) "
            f"VALUES ({placeholders}) RETURNING id",
            tuple(values.values())
        )
        return cur.fetchone()["id"]

    course_id = get_or_create_id(
        "courses",
        "full-stack-genai",
        {
            "title": "Full Stack Development with GenAI",
            "slug": "full-stack-genai",
            "description": "Learn frontend, backend, databases, APIs and AI-powered application development.",
            "sort_order": 1
        }
    )

    lessons = [
        {
            "title": "Frontend Development",
            "slug": "frontend-development",
            "description": "Build interactive applications with React and Redux Toolkit.",
            "chapters": [
                {
                    "title": "React Fundamentals",
                    "slug": "react-fundamentals",
                    "units": [
                        ("Understanding React Components", "react-components",
                         "React components are reusable building blocks of an application. A component accepts props and returns JSX describing the UI.", 10),
                        ("Props and State", "react-props-state",
                         "Props pass data from parent to child components. State stores data that can change and trigger a re-render.", 15)
                    ]
                },
                {
                    "title": "Redux Toolkit",
                    "slug": "redux-toolkit",
                    "units": [
                        ("Why State Management?", "state-management",
                         "State management helps share application data across components without passing props through every level.", 10),
                        ("Slices and Store", "redux-slices-store",
                         "A Redux slice combines a name, initial state and reducers. The Redux store combines slices and provides application-wide state.", 15)
                    ]
                }
            ]
        },
        {
            "title": "Backend Development",
            "slug": "backend-development",
            "description": "Build REST APIs using Python, FastAPI and PostgreSQL.",
            "chapters": [
                {
                    "title": "FastAPI Fundamentals",
                    "slug": "fastapi-fundamentals",
                    "units": [
                        ("Creating Your First API", "first-fastapi",
                         "FastAPI uses Python functions and decorators such as @app.get and @app.post to expose HTTP endpoints.", 10),
                        ("Request Validation with Pydantic", "pydantic-validation",
                         "Pydantic models validate incoming request data using declared Python types and constraints.", 15)
                    ]
                },
                {
                    "title": "PostgreSQL Integration",
                    "slug": "postgresql-integration",
                    "units": [
                        ("Database Connections", "database-connections",
                         "A database connection allows the backend to execute SQL queries. Always close connections after completing database operations.", 10),
                        ("CRUD Operations", "postgresql-crud",
                         "CRUD means Create, Read, Update and Delete. These operations form the foundation of most database-backed applications.", 15)
                    ]
                }
            ]
        },
        {
            "title": "Generative AI Development",
            "slug": "generative-ai-development",
            "description": "Understand LLMs, embeddings, RAG and AI chatbot integration.",
            "chapters": [
                {
                    "title": "LLM Fundamentals",
                    "slug": "llm-fundamentals",
                    "units": [
                        ("What is an LLM?", "what-is-llm",
                         "A Large Language Model is trained on large amounts of text to understand and generate natural language.", 10),
                        ("Prompt Engineering", "prompt-engineering",
                         "Prompt engineering is the practice of writing clear instructions and providing relevant context to guide model responses.", 15)
                    ]
                },
                {
                    "title": "Retrieval Augmented Generation",
                    "slug": "rag-fundamentals",
                    "units": [
                        ("Understanding RAG", "understanding-rag",
                         "RAG retrieves relevant external information and supplies it as context to an LLM before generating an answer.", 15),
                        ("Embeddings and Vector Search", "embeddings-vector-search",
                         "Embeddings represent text as numerical vectors. Vector search finds semantically similar content using those representations.", 15)
                    ]
                }
            ]
        }
    ]

    for lesson_order, lesson in enumerate(lessons, start=1):
        lesson_id = get_or_create_id(
            "lessons",
            lesson["slug"],
            {
                "course_id": course_id,
                "title": lesson["title"],
                "slug": lesson["slug"],
                "description": lesson["description"],
                "sort_order": lesson_order
            }
        )

        for chapter_order, chapter in enumerate(lesson["chapters"], start=1):
            chapter_id = get_or_create_id(
                "chapters",
                chapter["slug"],
                {
                    "lesson_id": lesson_id,
                    "title": chapter["title"],
                    "slug": chapter["slug"],
                    "description": chapter["title"],
                    "sort_order": chapter_order
                }
            )

            for unit_order, unit in enumerate(chapter["units"], start=1):
                title, slug, content, duration = unit

                get_or_create_id(
                    "units",
                    slug,
                    {
                        "chapter_id": chapter_id,
                        "title": title,
                        "slug": slug,
                        "content": content,
                        "duration_minutes": duration,
                        "sort_order": unit_order
                    }
                )

    conn.commit()

    print("\nSUCCESS: Learning journey tables created.")
    print("Existing roles table preserved.")
    print("\n===== SEEDED LEARNING CONTENT =====")

    for table in ("courses", "lessons", "chapters", "units"):
        cur.execute(f"SELECT COUNT(*) AS total FROM {table}")
        print(f"{table}: {cur.fetchone()['total']} records")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()
