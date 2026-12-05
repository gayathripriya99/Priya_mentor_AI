import json
from database.db import get_connection

UNIT_SLUG = "react-components"

concepts = [
    {
        "title": "What Are React Components?",
        "explanation": """A React component is an independent, reusable piece of a user interface. Components help divide a large application into smaller parts that are easier to build, test, understand and maintain.

Think about an e-commerce website. It may contain a Header, NavigationBar, ProductCard, ShoppingCart and Footer. Each of these can be implemented as a separate React component.

A component describes what should appear on the screen. React uses the component output to render the interface and update it when its data changes.

In modern React, components are commonly JavaScript functions that return JSX.""",
        "key_points": [
            "Components are reusable building blocks of React applications.",
            "A component usually represents one logical part of the interface.",
            "Components can be combined to create larger interfaces.",
            "Modern React commonly uses function components.",
            "Component names should begin with an uppercase letter."
        ],
        "examples": [
            {
                "title": "Your first React component",
                "explanation": "This function component displays a welcome message. It can be imported and rendered wherever the application needs it.",
                "language": "jsx",
                "code": """function Welcome() {
  return <h1>Welcome to Priya Mentor AI!</h1>;
}

export default Welcome;"""
            },
            {
                "title": "Using a component",
                "explanation": "A component is used like a custom HTML element inside another component's JSX.",
                "language": "jsx",
                "code": """import Welcome from "./Welcome";

function App() {
  return (
    <main>
      <Welcome />
    </main>
  );
}

export default App;"""
            }
        ],
        "exercises": [
            {
                "question": "What is the main purpose of a React component?",
                "exercise_type": "mcq",
                "options": [
                    "To create reusable user interface parts",
                    "To store database passwords",
                    "To replace CSS completely",
                    "To install JavaScript packages"
                ],
                "correct_answer": "To create reusable user interface parts",
                "explanation": "Components divide an interface into reusable and maintainable pieces."
            },
            {
                "question": "Create a function component named Profile that displays your name.",
                "exercise_type": "code",
                "options": [],
                "correct_answer": None,
                "explanation": "Create a JavaScript function named Profile and return JSX containing your name."
            }
        ]
    },
    {
        "title": "Functional Components and JSX",
        "explanation": """A functional component is a JavaScript function that returns React elements. Functional components are the standard approach for writing modern React applications.

JSX stands for JavaScript XML. It is a syntax extension that lets developers describe UI using markup-like syntax inside JavaScript.

JSX is not HTML. It is transformed into JavaScript instructions that React can use. JSX expressions can include JavaScript values by placing expressions inside curly braces.

A component must return valid React content. When returning multiple sibling elements, wrap them in a parent element or a Fragment.""",
        "key_points": [
            "A functional component is a JavaScript function.",
            "Component names start with uppercase letters.",
            "JSX describes the UI returned by a component.",
            "Use className instead of class in JSX.",
            "Use curly braces to insert JavaScript expressions.",
            "Wrap sibling JSX elements in a parent or Fragment."
        ],
        "examples": [
            {
                "title": "JSX with JavaScript expressions",
                "explanation": "The name variable is inserted into JSX using curly braces.",
                "language": "jsx",
                "code": """function Greeting() {
  const name = "Priya";

  return <h1>Hello, {name}!</h1>;
}"""
            },
            {
                "title": "Returning multiple elements",
                "explanation": "A Fragment groups sibling elements without adding an extra DOM element.",
                "language": "jsx",
                "code": """function Profile() {
  return (
    <>
      <h2>Student Profile</h2>
      <p>Learning React components</p>
    </>
  );
}"""
            }
        ],
        "exercises": [
            {
                "question": "What does JSX allow developers to do?",
                "exercise_type": "mcq",
                "options": [
                    "Write UI markup-like syntax inside JavaScript",
                    "Execute SQL queries",
                    "Create server databases automatically",
                    "Replace JavaScript functions"
                ],
                "correct_answer": "Write UI markup-like syntax inside JavaScript",
                "explanation": "JSX makes it convenient to describe React UI within JavaScript."
            }
        ]
    },
    {
        "title": "Component Reusability and Composition",
        "explanation": """Reusability means creating a component once and using it in multiple places. Composition means building a larger component by combining smaller components.

For example, an online learning platform may display a CourseCard for React, Python and FastAPI courses. Instead of writing three separate card implementations, create one reusable CourseCard component and provide different data to it.

Composition helps keep responsibilities separate. A Dashboard can combine a Header, Sidebar, CourseList and Footer.

Reusable components reduce duplication and make application maintenance easier.""",
        "key_points": [
            "Write a component once and reuse it in multiple locations.",
            "Composition combines smaller components into larger interfaces.",
            "Reusable components reduce duplicated code.",
            "Components should have clear responsibilities.",
            "Use props to customize reusable components."
        ],
        "examples": [
            {
                "title": "Reusable course card",
                "explanation": "The same CourseCard component can display different course information.",
                "language": "jsx",
                "code": """function CourseCard({ title }) {
  return (
    <article>
      <h2>{title}</h2>
      <button>Start Learning</button>
    </article>
  );
}

function CourseList() {
  return (
    <>
      <CourseCard title="React" />
      <CourseCard title="FastAPI" />
      <CourseCard title="PostgreSQL" />
    </>
  );
}"""
            }
        ],
        "exercises": [
            {
                "question": "What is component composition?",
                "exercise_type": "mcq",
                "options": [
                    "Combining smaller components to build a larger UI",
                    "Writing all UI inside one function",
                    "Deleting unused components",
                    "Converting JSX into SQL"
                ],
                "correct_answer": "Combining smaller components to build a larger UI",
                "explanation": "Composition lets components work together to form larger interfaces."
            }
        ]
    },
    {
        "title": "Props and Parent–Child Communication",
        "explanation": """Props are read-only inputs passed from a parent component to a child component. They allow a reusable component to display different information depending on the data supplied by its parent.

For example, a parent CourseList can pass a course title to a child CourseCard through a title prop.

Props flow from parent to child. A child should not directly modify the props it receives. If a child needs to request a change, the parent can pass a callback function as a prop.

This one-way data flow makes React applications easier to understand and debug.""",
        "key_points": [
            "Props are inputs passed from parent to child components.",
            "Props are read-only.",
            "Props allow components to be customized.",
            "A parent can pass callback functions to children.",
            "Data normally flows downward through the component tree."
        ],
        "examples": [
            {
                "title": "Passing props",
                "explanation": "The parent passes a title value to the child component.",
                "language": "jsx",
                "code": """function CourseCard({ title }) {
  return <h2>{title}</h2>;
}

function App() {
  return <CourseCard title="React Fundamentals" />;
}"""
            },
            {
                "title": "Passing a callback prop",
                "explanation": "The child calls a function supplied by the parent when the button is clicked.",
                "language": "jsx",
                "code": """function Child({ onNotify }) {
  return (
    <button onClick={onNotify}>
      Notify Parent
    </button>
  );
}

function Parent() {
  function handleNotify() {
    alert("The child sent a notification!");
  }

  return <Child onNotify={handleNotify} />;
}"""
            }
        ],
        "exercises": [
            {
                "question": "Are props directly modifiable by the child component?",
                "exercise_type": "mcq",
                "options": [
                    "Yes, always",
                    "No, props are read-only",
                    "Only when using CSS",
                    "Only inside useEffect"
                ],
                "correct_answer": "No, props are read-only",
                "explanation": "A child should treat received props as read-only inputs."
            }
        ]
    },
    {
        "title": "Component Organization and Best Practices",
        "explanation": """A well-organized React application separates components into logical files and folders. This makes it easier to locate code, reuse components and maintain the application as it grows.

A common project structure contains components for reusable UI, pages for route-level screens, hooks for reusable stateful logic and services for API communication.

Components should have focused responsibilities. Avoid making a single component responsible for unrelated tasks. Use descriptive names and extract repeated UI into reusable components.

Keep business logic, data access and presentation organized according to the needs of the application. There is no single mandatory folder structure; consistency and clarity matter most.""",
        "key_points": [
            "Use meaningful component and file names.",
            "Keep components focused on clear responsibilities.",
            "Extract repeated UI into reusable components.",
            "Organize pages, components, hooks and services logically.",
            "Avoid unnecessarily large components.",
            "Use consistent formatting and code conventions."
        ],
        "examples": [
            {
                "title": "Example project structure",
                "explanation": "This structure separates reusable components, pages, hooks and API services.",
                "language": "text",
                "code": """src/
  components/
    Header.jsx
    CourseCard.jsx
  pages/
    Dashboard.jsx
    Login.jsx
  hooks/
    useCourses.js
  services/
    courseApi.js
  App.jsx
  main.jsx"""
            }
        ],
        "exercises": [
            {
                "question": "Where should reusable UI components normally be organized?",
                "exercise_type": "mcq",
                "options": [
                    "A components folder",
                    "Inside the database",
                    "Inside node_modules",
                    "Inside the .env file"
                ],
                "correct_answer": "A components folder",
                "explanation": "A components folder is a common place for reusable UI components."
            }
        ]
    }
]


def seed():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute(
            "SELECT id FROM units WHERE slug = %s",
            (UNIT_SLUG,)
        )
        unit = cur.fetchone()

        if not unit:
            raise RuntimeError("React Components unit was not found.")

        unit_id = unit["id"]

        for concept_order, concept in enumerate(concepts, start=1):
            cur.execute("""
                INSERT INTO unit_concepts
                    (unit_id, title, explanation, key_points, sort_order)
                VALUES (%s, %s, %s, %s::jsonb, %s)
                ON CONFLICT (unit_id, sort_order)
                DO UPDATE SET
                    title = EXCLUDED.title,
                    explanation = EXCLUDED.explanation,
                    key_points = EXCLUDED.key_points
                RETURNING id
            """, (
                unit_id,
                concept["title"],
                concept["explanation"],
                json.dumps(concept["key_points"]),
                concept_order
            ))

            concept_id = cur.fetchone()["id"]

            for example_order, example in enumerate(
                concept["examples"], start=1
            ):
                cur.execute("""
                    INSERT INTO concept_examples
                        (concept_id, title, explanation, code, language, sort_order)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, (
                    concept_id,
                    example["title"],
                    example["explanation"],
                    example["code"],
                    example["language"],
                    example_order
                ))

            for exercise_order, exercise in enumerate(
                concept["exercises"], start=1
            ):
                cur.execute("""
                    INSERT INTO concept_exercises
                        (concept_id, question, exercise_type, options,
                         correct_answer, explanation, sort_order)
                    SELECT %s, %s, %s, %s::jsonb, %s, %s, %s
                    WHERE NOT EXISTS (
                        SELECT 1 FROM concept_exercises
                        WHERE concept_id = %s AND sort_order = %s
                    )
                """, (
                    concept_id,
                    exercise["question"],
                    exercise["exercise_type"],
                    json.dumps(exercise["options"]),
                    exercise["correct_answer"],
                    exercise["explanation"],
                    exercise_order,
                    concept_id,
                    exercise_order
                ))

        conn.commit()

        cur.execute("""
            SELECT
                c.id,
                c.title,
                COUNT(DISTINCT e.id) AS examples,
                COUNT(DISTINCT x.id) AS exercises
            FROM unit_concepts c
            LEFT JOIN concept_examples e ON e.concept_id = c.id
            LEFT JOIN concept_exercises x ON x.concept_id = c.id
            WHERE c.unit_id = %s
            GROUP BY c.id, c.title, c.sort_order
            ORDER BY c.sort_order
        """, (unit_id,))

        print("\nPASS: React Components content seeded.")
        for row in cur.fetchall():
            print(
                f"{row['title']} | "
                f"Examples: {row['examples']} | "
                f"Exercises: {row['exercises']}"
            )

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    seed()
