# Priya Mentor AI V1

**Your Personal AI Learning Companion**

Priya Mentor AI is an AI-powered learning companion built with React, FastAPI, PostgreSQL, and Ollama. It provides a structured learning journey, user authentication, AI-assisted learning support, and document-based question answering.

## Features

- User registration and login.
- JWT authentication using HS256.
- Password hashing using Argon2.
- Role-based access control (Admin and User).
- Learning dashboard and structured learning journey.
- Courses, lessons, chapters, and units.
- Learning progress tracking.
- AI chat powered by a locally hosted Ollama model.
- PDF, DOCX, and TXT document uploads.
- Document-based question answering.
- Support escalation through email when AI assistance is insufficient.
- Responsive React frontend.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Authentication | JWT (HS256), Argon2 |
| AI inference | Ollama |
| AI model | qwen2.5:1.5b |
| Document extraction | pypdf, python-docx |

## Project Structure

```text
Priya_mentor_AI/
├── backend/
│   ├── api/
│   ├── database/
│   ├── services/
│   ├── create_admin.py
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   ├── package.json
│   └── .env.example
│
└── README.md
```

## Prerequisites

Install the following before running the application:

- Python 3.11 or compatible version.
- Node.js and npm.
- PostgreSQL.
- Ollama.

The configured AI model is `qwen2.5:1.5b`.

## Backend Setup

Open PowerShell:

```powershell
cd backend

# Activate the existing virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

Create the PostgreSQL database named `ai_chat_db` if it does not already exist.

Configure the backend environment:

```powershell
Copy-Item .env.example .env
```

Update `backend/.env` with your actual PostgreSQL connection string, a secure JWT secret, Ollama configuration, and optional SMTP settings.

Start the backend from the project root:

```powershell
cd backend

$env:PYTHONPATH = (Get-Location).Path

python -m uvicorn main:app --reload --port 8000
```

Backend URL: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## Frontend Setup

Open another PowerShell terminal:

```powershell
cd frontend

npm install

Copy-Item .env.example .env

npm run dev
```

Frontend URL: `http://localhost:5173`

Configure `VITE_API_URL` in `frontend/.env` to point to the backend API.

## Admin Account

Use the backend admin provisioning script:

```powershell
cd backend

python create_admin.py
```

Follow its prompts to create an administrator account. Use a strong password.

## Document Upload

Supported formats:

- PDF
- DOCX
- TXT

Maximum upload size: 10 MB.

Uploaded document text is extracted and stored for document-context questions. The application uses extracted text as context for AI responses.

Scanned or image-only PDFs are not supported by the current text-extraction implementation.

## AI Processing

The application uses Ollama for local AI inference.

Configure:

```dotenv
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:1.5b
```

Ensure Ollama is running and the configured model is available.

**Current V1 limitation:** Document-based question answering uses extracted document text in the AI prompt. It should not be described as a FAISS/vector-database RAG implementation.

## Security

- JWT-based authentication.
- Argon2 password hashing.
- Database-backed user and role checks.
- Protected API routes.
- Document ownership validation.
- Environment-based configuration for secrets.
- Local environment files excluded from Git.

Never commit `.env` files, passwords, database credentials, JWT secrets, or SMTP app passwords.

## Build and Quality Checks

Frontend production build:

```powershell
cd frontend
npm run build
```

Frontend lint:

```powershell
npm run lint
```

Backend Python compilation check:

```powershell
cd backend
python -m compileall -q .
```

## Current Project Scope

This repository documents **Priya Mentor AI V1**.

The future full LMS expansion, including separate Admin, Teacher, and Student dashboards and advanced course assignment workflows, is outside the current V1 scope.

## License

Add a license before publicly distributing or reusing this project. Until then, no open-source license is granted by this README.
