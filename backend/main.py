from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from api.chat import router as chat_router
from api.learning import router as learning_router
from api.auth import router as auth_router
from api.support import router as support_router
from api.progress import router as progress_router
from api.documents import router as documents_router

load_dotenv()

app = FastAPI(
    title="Priya Mentor AI",
    description="Your Personal AI Learning Companion",
    version="1.0.0"
)

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):5173",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(chat_router, prefix="/api")
app.include_router(learning_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(support_router, prefix="/api")
app.include_router(progress_router, prefix="/api")
app.include_router(documents_router, prefix="/api")

@app.on_event("startup")
async def startup():
    from database.db import test_connection
    test_connection()
    from api.auth import initialize_auth_table
    initialize_auth_table()

    from database.init_document_schema import initialize_document_schema
    initialize_document_schema()

@app.get("/")
def root():
    return {"message": "Priya Mentor AI is running!"}

@app.get("/health")
def health():
    return {"status": "healthy", "version": "1.0.0"}
